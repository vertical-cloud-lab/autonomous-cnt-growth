#!/usr/bin/env python3
"""Surrogate models the CNT twin's policies learn from (twin child 4, issue 72).

A policy sees the recipe space (the instrument's ten inputs, the three-stripe Fe wedge and the cycle time) and what
the lab measured, nothing else. It never calls the truth's functions or reads its parameters; the hidden-truth test
in ``twin/tests/test_policies.py`` makes every truth function raise while a policy decides.

Reused from the campaign-simulation run on PR 70 (``simulation/campaign/``, imported, not copied):

  engine.SparseGP, fit_hypers, Model, greedy_batch, Dataset   the inducing-point GP that scales to years of runs,
                                                              and its greedy batch acquisition (the long-horizon arms)
  surrogates.mech_predict, fit_mech, MECH_X0, fit_nn          the 27-parameter kinetic model a growth expert would
                                                              write down (deliberately not the truth's model) and
                                                              the MLP ensemble

Added here:

  Data        what a policy learns from, as arrays, synced incrementally from the history
  ExactGP     BoTorch SingleTaskGP (Matern-5/2 ARD with BoTorch's dimension-scaled priors) on standardized
              outcomes. Every fit runs inside ``torch.random.fork_rng`` with a seed the caller records, so a replay
              is bit-identical on CPU. Past ``n_fit_max`` observations the hyperparameters come from a seeded
              subset and the model conditions on everything (as the campaign engine does with N_FIT).
  Kinetic     the kinetic model, refitted on a growing schedule and warm-started from its last fit
  PIGP        the physics-informed GP: a GP prior whose mean is the fitted kinetic model, i.e. the kinetic model
              plus an exact GP on its residuals. The mean enters BoTorch's MC acquisitions through an objective
              that adds m(x) to each sample, so qLogNEI and UCB see m + GP and qNIPV (which does not depend on the
              mean) sees the residual GP's variance
  HybridNN    kinetic model plus an MLP ensemble on its residuals (hybrid mechanistic plus residual-ML)
  TwoOutput   height (cheap: every run, three stripes) and modulus (dear: indented stripes only) as one
              multi-task GP (BoTorch MultiTaskGP, ICM), so height-only runs also inform the modulus model
  greedy_ipv  exact greedy integrated-posterior-variance reduction over a joint posterior covariance, per unit
              cost, for any of the GPs above; used by the cost-aware and multi-fidelity qNIPV arms and checked
              against BoTorch's qNegIntegratedPosteriorVariance in the tests
  release     drop a replaced model's prediction caches; ExactGP.fit and TwoOutput.fit also collect the garbage a
              fit leaves (see ``release`` for why: without it a row kept every model it had fitted)

Outputs are modeled as the campaign run models them: ln(H + 1 um) of a stripe at a growth time (the tenth input is
the time of the reading, so in-situ readings at 25, 50 and 75 % of the growth time are extra points of the same
function), ln E (MPa) and logit R of indented stripes.
"""
from __future__ import annotations

import gc
import importlib.util
import math
import sys
import warnings
from pathlib import Path

import numpy as np
import torch

torch.set_default_dtype(torch.float64)
ROOT = Path(__file__).resolve().parent.parent
CAMPAIGN = ROOT / "simulation" / "campaign"


def _load_campaign():
    """Import the campaign run's virtual_lab (recipe space only), engine and surrogates modules."""
    if str(CAMPAIGN) not in sys.path:
        sys.path.insert(0, str(CAMPAIGN))
    import engine as eng  # noqa: E402  (the campaign run's module)
    import virtual_lab as vl  # noqa: E402
    name = "cnt_campaign_surrogates"
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, CAMPAIGN / "surrogates.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
    return vl, eng, sys.modules[name]


VL, ENG, CS = _load_campaign()

# ------------------------------------------------------------------ the recipe space (instrument inputs, not truth)
DIMS = VL.DIMS
NAMES = [d[0] for d in DIMS]
D = len(DIMS)
I_FE, I_TG, I_AL = NAMES.index("Fe"), NAMES.index("t_g"), NAMES.index("AlOx")
N_STRIPES = VL.N_STRIPES
from_unit, to_unit = VL.from_unit, VL.to_unit


def stripes_unit(U_runs):
    """(C, 10) unit run designs -> (C, 3, 10) unit stripe inputs (the Fe wedge of DEC-201)."""
    Xs = VL.stripes(from_unit(U_runs))
    return np.stack([to_unit(Xs[:, s]) for s in range(N_STRIPES)], axis=1)


def cycle_min(U_runs):
    """Cell minutes a run takes (operations model: 55.3 min + the growth time)."""
    return np.asarray(VL.cycle_min(from_unit(U_runs)[:, I_TG]), float)


def as_recipe(u):
    """A unit design as the named physical recipe the facility and the logs use."""
    x = from_unit(np.asarray(u)[None])[0]
    return {n: float(v) for n, v in zip(NAMES, x)}


# ------------------------------------------------------------------ data
def _obs_dict(obs):
    return obs.to_dict() if hasattr(obs, "to_dict") else obs


def entry(e):
    """One history entry -> (unit run design or None, lab record or None).

    Accepts INTERFACES.md's ``Result`` (v0.2: dict(run_id, request, recipe_nominal, recipe_actual, snapped,
    film_measured, obs, ...); v0.1 without the recipe fields, then ``request["recipe"]``), this module's own loop entry
    dict(u=..., rec=...), or a bare virtual-lab record (which carries ``x_run``). A lost run (``obs["ok"]`` False,
    or a record of None) comes back as (u, None)."""
    if e is None:
        return None, None
    if "request" in e and "obs" in e:
        # v0.2: the policy learns from recipe_nominal (the lot's film after snapping), with the metrology
        # station's measured film when there is one; recipe_actual is the truth's input and is never read here
        x = e.get("recipe_nominal")
        if x is None:
            x = e["request"]["recipe"]
        x = np.array([x[n] for n in NAMES], float) if isinstance(x, dict) else np.asarray(x, float).reshape(-1)
        x = x.copy()
        fm = e.get("film_measured")
        if fm:
            lo, hi = VL.lows_highs()
            if fm.get("Fe_nm") is not None and np.isfinite(fm["Fe_nm"]):
                x[I_FE] = float(np.clip(fm["Fe_nm"], lo[I_FE], hi[I_FE]))
            if fm.get("AlOx_nm") is not None and np.isfinite(fm["AlOx_nm"]):
                x[I_AL] = float(np.clip(fm["AlOx_nm"], lo[I_AL], hi[I_AL]))
        u = to_unit(x[None])[0]
        obs = _obs_dict(e["obs"])
        if obs is None or not bool(obs.get("ok", True)):
            return u, None
        nan3 = np.full(N_STRIPES, np.nan)
        E = np.asarray(obs.get("E_MPa", nan3), float)
        rec = dict(x_run=x, x_stripes=VL.stripes(x[None])[0], t_read=np.asarray(obs["t_read_min"], float),
                   H_obs=np.asarray(obs["H_um"], float), rho_obs=float(obs.get("rho_g_cm3", np.nan)),
                   E_obs=E, R_obs=np.asarray(obs.get("R_recovery", nan3), float), indented=np.isfinite(E) & (E > 0))
        return u, rec
    if "x_run" in e and "rec" not in e:
        return to_unit(e["x_run"][None])[0], e
    rec = e.get("rec", e.get("observation"))
    if e.get("u") is not None:
        u = np.asarray(e["u"], float)
    elif e.get("x") is not None:
        x = e["x"]
        x = np.array([x[n] for n in NAMES]) if isinstance(x, dict) else np.asarray(x, float)
        u = to_unit(x[None])[0]
    elif rec is not None:
        u = to_unit(rec["x_run"][None])[0]
    else:
        u = None
    return u, rec


class Data:
    """Everything measured so far, as growing arrays (unit-cube inputs). ``sync(history)`` adds only new entries,
    so a policy called with the whole history each time does work in proportion to what is new."""

    KEYS = ("runs", "yrun", "UH", "yH", "Uend", "yend", "UE", "yE", "yR", "Urho", "yrho", "Uall")

    def __init__(self, insitu=True):
        self.insitu = insitu
        self.blocks = {k: [] for k in self.KEYS}
        self.cache = {}
        self.n_seen = 0
        self.n_runs = 0
        self.n_fault = 0
        self.n_indent = 0
        self.cell_min = 0.0

    def sync(self, history):
        new = history[self.n_seen:]
        if not len(new):
            return self
        rows = {k: [] for k in self.KEYS}
        for e in new:
            u, rec = entry(e)
            self.n_runs += 1
            if u is not None:
                rows["Uall"].append(u)
                self.cell_min += float(cycle_min(u[None])[0])
            if rec is None:
                self.n_fault += 1
                continue
            rows["runs"].append(u)
            Hf = np.asarray(rec["H_obs"], float)[:, -1]
            rows["yrun"].append(float(np.mean(np.log(np.clip(Hf[np.isfinite(Hf)], 0, None) + 1.0)))
                                if np.isfinite(Hf).any() else np.nan)
            Us = to_unit(rec["x_stripes"])
            t_read = np.asarray(rec["t_read"], float)
            ok_t = t_read >= DIMS[I_TG][3] - 1e-9
            ut = ENG.u_time(np.maximum(t_read, 1e-3))
            H = np.asarray(rec["H_obs"], float)
            last = len(t_read) - 1
            for s in range(N_STRIPES):
                if np.isfinite(H[s, last]):
                    rows["Uend"].append(Us[s])
                    rows["yend"].append(math.log(max(H[s, last], 0.0) + 1.0))
                for j in np.nonzero(ok_t & np.isfinite(H[s]))[0]:
                    if j != last and not self.insitu:
                        continue
                    us = Us[s].copy()
                    us[I_TG] = ut[j]
                    rows["UH"].append(us)
                    rows["yH"].append(math.log(max(H[s, j], 0.0) + 1.0))
                if rec["indented"][s] and np.isfinite(rec["E_obs"][s]) and rec["E_obs"][s] > 0:
                    rows["UE"].append(Us[s])
                    rows["yE"].append(math.log(rec["E_obs"][s]))
                    r = float(np.clip(rec["R_obs"][s], 1e-3, 1 - 1e-3)) if np.isfinite(rec["R_obs"][s]) else 0.5
                    rows["yR"].append(math.log(r / (1.0 - r)))
                    self.n_indent += 1
            if np.isfinite(rec["rho_obs"]) and rec["rho_obs"] > 0:
                rows["Urho"].append(Us[1])
                rows["yrho"].append(math.log(rec["rho_obs"]))
        for k, v in rows.items():
            if v:
                self.blocks[k].append(np.array(v))
        self.cache = {}
        self.n_seen = len(history)
        return self

    def get(self, k):
        if k not in self.cache:
            b = self.blocks[k]
            if b:
                self.cache[k] = np.concatenate(b)
            else:
                self.cache[k] = np.empty((0, D)) if (k.startswith("U") or k == "runs") else np.empty(0)
        return self.cache[k]

    def height(self, insitu=None):
        """(U, y) of ln(H + 1): every reading (in-situ and final) or the final readings only."""
        use = self.insitu if insitu is None else insitu
        return (self.get("UH"), self.get("yH")) if use else (self.get("Uend"), self.get("yend"))

    def best_observed(self):
        """The tested stripe with the tallest final reading: (unit stripe input, ln(H + 1))."""
        y = self.get("yend")
        if not len(y):
            return None, -np.inf
        j = int(np.argmax(y))
        return self.get("Uend")[j], float(y[j])


# ------------------------------------------------------------------ seeds
def derive_seed(*keys):
    """A 31-bit seed from integer keys (policy seed, decision, purpose): the same keys give the same seed."""
    return int(np.random.SeedSequence([int(k) & 0xFFFFFFFF for k in keys]).generate_state(1)[0] & 0x7FFFFFFF)


# ------------------------------------------------------------------ freeing what a fit replaces
def release(model):
    """Drop a GPyTorch model's prediction caches now: the training covariance, its Cholesky factor and the other
    n-by-n products its first prediction built (``prediction_strategy``; up to about 0.4 GB at 4,000 conditioned
    points). The model rebuilds them, with the same numbers, if it predicts again.

    Why the fits call it (issue 72, after PR 102): every GPyTorch module registers one of its own bound methods as a
    ``load_state_dict`` hook (gpytorch/module.py, ``_load_state_hook_ignore_shapes``), so each model, likelihood and
    kernel is a reference cycle that only Python's cyclic garbage collector frees. Under Python 3.14 the collector
    never reached them during a row: a daily-plan row kept every model it had fitted, with those caches (31 models
    and 3.7 GB of tensors by day 118 of the exact-GP qNIPV row), so its memory grew with the fits, to 74 GB at
    day 200. ExactGP.fit and TwoOutput.fit now release the model they replace and collect the garbage a fit leaves
    (the replaced model, the hyperparameter-subset model, the marginal likelihood). Neither touches a number the
    policy uses, and the rows are bit for bit what they were (twin/out/checks/memory/)."""
    if model is not None and getattr(model, "prediction_strategy", None) is not None:
        model.prediction_strategy = None


# ------------------------------------------------------------------ exact BoTorch GP
class ExactGP:
    """A BoTorch SingleTaskGP on standardized outcomes, refitted with a recorded seed.

    fit(X, y, seed, refit=True): hyperparameters by marginal likelihood (L-BFGS-B, BoTorch's
    fit_gpytorch_mll) inside torch.random.fork_rng(seed); when refit is False the last hyperparameters are kept and
    only the data change. The fitted model is ``self.model`` (standardized scale, what the acquisitions see);
    ``predict`` returns mean and sd in the original units. Each fit releases the model it replaces and collects the
    garbage the fit left (``release``), so a row holds one model and its caches, not every model it fitted."""

    def __init__(self, n_fit_max=600, n_cond_max=4000):
        self.n_fit_max = n_fit_max
        self.n_cond_max = n_cond_max
        self.model = None
        self.hyp = None
        self.mu, self.sd = 0.0, 1.0
        self.n_fits = 0

    def _build(self, X, ys):
        from botorch.models import SingleTaskGP
        from botorch.models.utils.gpytorch_modules import get_covar_module_with_dim_scaled_prior
        covar = get_covar_module_with_dim_scaled_prior(ard_num_dims=X.shape[-1], use_rbf_kernel=False)
        return SingleTaskGP(torch.as_tensor(X), torch.as_tensor(ys)[:, None], covar_module=covar,
                            outcome_transform=None)

    def fit(self, X, y, seed, refit=True):
        from botorch.fit import fit_gpytorch_mll
        from gpytorch.mlls import ExactMarginalLogLikelihood
        release(self.model)                          # the outgoing model's caches go before this fit allocates
        X = np.asarray(X, float)
        y = np.asarray(y, float)
        rng = np.random.default_rng(seed)
        if len(y) > self.n_cond_max:                 # keep the newest half, a seeded sample of the rest
            keep_new = self.n_cond_max // 2
            old = rng.choice(len(y) - keep_new, self.n_cond_max - keep_new, replace=False)
            idx = np.sort(np.concatenate([old, np.arange(len(y) - keep_new, len(y))]))
            X, y = X[idx], y[idx]
        self.mu, self.sd = float(y.mean()), float(max(y.std(), 1e-6))
        ys = (y - self.mu) / self.sd
        with torch.random.fork_rng():
            torch.manual_seed(seed)
            if refit or self.hyp is None:
                idx = np.arange(len(y))
                if len(y) > self.n_fit_max:
                    idx = np.sort(rng.choice(len(y), self.n_fit_max, replace=False))
                m = self._build(X[idx], ys[idx])
                mll = ExactMarginalLogLikelihood(m.likelihood, m)
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    try:
                        fit_gpytorch_mll(mll, optimizer_kwargs={"options": {"maxiter": 150}})
                    except Exception:   # keep the prior-mode hyperparameters; recorded as a failed fit
                        self.fit_failed = getattr(self, "fit_failed", 0) + 1
                self.hyp = {k: v.detach().clone() for k, v in m.state_dict().items()}
                self.n_fits += 1
                if len(idx) == len(y):
                    self.model = m
                else:
                    self.model = self._build(X, ys)
                    self.model.load_state_dict(self.hyp, strict=False)
                del m, mll                           # cycles: freed by the collection below, not one fit later
            else:
                self.model = self._build(X, ys)
                self.model.load_state_dict(self.hyp, strict=False)
        self.model.eval()
        self.X, self.ys = X, ys
        gc.collect()                                 # the replaced model, the subset model and the likelihood
        return self

    def predict(self, U, noise=False, mean_only=False, chunk=4096):
        """Posterior mean and sd at U, in chunks of ``chunk`` points so the predictive covariance stays small
        (child 5 measured 6 GB at 12,000 stripes unchunked). ``mean_only`` skips the variances (sd is None)."""
        import gpytorch
        U = np.asarray(U, float)
        mus, sds = [], []
        with torch.no_grad(), gpytorch.settings.skip_posterior_variances(bool(mean_only)):
            for i in range(0, max(len(U), 1), chunk):
                p = self.model.posterior(torch.as_tensor(U[i:i + chunk]), observation_noise=noise and not mean_only)
                mus.append(p.mean.squeeze(-1).numpy() * self.sd + self.mu)
                if not mean_only:
                    sds.append(np.sqrt(np.clip(p.variance.squeeze(-1).numpy(), 1e-12, None)) * self.sd)
        mu = np.concatenate(mus) if len(mus) > 1 else mus[0]
        if mean_only:
            return mu, None
        return mu, (np.concatenate(sds) if len(sds) > 1 else sds[0])

    def noise(self):
        """Observation noise variance on the standardized scale."""
        return float(self.model.likelihood.noise.detach().reshape(-1)[0])

    def lengthscales(self):
        return self.model.covar_module.base_kernel.lengthscale.detach().reshape(-1).numpy()


# ------------------------------------------------------------------ one joint posterior per decision
_TABULATED = None


def _tabulated_class():
    global _TABULATED
    if _TABULATED is None:
        from botorch.models.model import Model
        from botorch.posteriors.gpytorch import GPyTorchPosterior
        from gpytorch.distributions import MultivariateNormal
        from linear_operator.operators import DenseLinearOperator

        class Tabulated(Model):
            """A GP's joint posterior over a fixed table of points, served by row number: an input is a
            ``(..., q, 1)`` tensor of rows, and ``posterior`` returns the slice of the table's mean and covariance
            (the same multivariate normal the GP would return for those points, up to round-off)."""
            _num_outputs = 1

            def __init__(self, mean, cov):
                super().__init__()
                self.register_buffer("mean_", mean)
                self.register_buffer("cov_", cov)

            @property
            def num_outputs(self):
                return 1

            @property
            def batch_shape(self):
                return torch.Size([])

            def posterior(self, X, output_indices=None, observation_noise=False, posterior_transform=None, **kw):
                i = X[..., 0].round().long()
                cov = DenseLinearOperator(self.cov_[i.unsqueeze(-1), i.unsqueeze(-2)])   # lazy: Cholesky with jitter
                post = GPyTorchPosterior(MultivariateNormal(self.mean_[i], cov))                # as the GP's own
                return post if posterior_transform is None else posterior_transform(post)

        _TABULATED = Tabulated
    return _TABULATED


def tabulate(model, X):
    """The joint posterior of a BoTorch ``model`` over the rows of ``X``, computed once, as a model served by row
    number. BoTorch's qLogNEI and qUCB otherwise recompute the posterior over (baseline, pending, candidate) points
    for every batch of candidates they score, each time against every conditioning point: at 850 tested stripes one
    forward over 128 candidate runs took 1 s with no pending stripes and 5 s with 45, and a 16-run decision makes
    about a hundred of them. With the table each forward only slices it. Returns the model and the row numbers
    ``(len(X), 1)`` to use as its inputs."""
    with torch.no_grad():
        p = model.posterior(X)
        mean, cov = p.mean.squeeze(-1), p.distribution.covariance_matrix
    rows = torch.arange(len(X), dtype=X.dtype).unsqueeze(-1)
    return _tabulated_class()(mean.detach(), cov.detach()), rows


def tabulated_objective(objective, X):
    """An MC objective of the form samples + g(x) (the PI-GP's: residual GP plus the kinetic mean m(x)), served by
    row number of the table over ``X``: g is evaluated once per decision instead of once per forward."""
    from botorch.acquisition.objective import GenericMCObjective
    Xb = X.unsqueeze(0)
    z = torch.zeros(1, len(X), 1, dtype=X.dtype)
    with torch.no_grad():
        g = objective(z, X=Xb)[0]
        if not torch.allclose(objective(z + 1.0, X=Xb)[0] - g, torch.ones_like(g)):
            raise ValueError("tabulated_objective needs an objective of the form samples + g(x)")

    def f(samples, X=None):
        base = samples[..., 0]
        return base if X is None else base + g[X[..., 0].round().long()]
    return GenericMCObjective(f)


# ------------------------------------------------------------------ the kinetic model, refitted on a schedule
class Kinetic:
    """The campaign run's kinetic model (H = v0 * int exp(-(s/tau)^k) ds with Arrhenius rate and lifetime, water,
    carbon and forest terms; 27 parameters), least-squares fitted to the height readings. Before ``n_min`` readings
    it uses the expert starting point MECH_X0; afterward it refits whenever the readings have grown by ``grow``,
    warm-started from the last fit (one start; two on the first fit)."""

    def __init__(self, n_min=60, grow=1.5, n_max_fit=1500, theta0=None):
        self.theta = np.array(CS.MECH_X0 if theta0 is None else theta0, float)
        self.n_min, self.grow, self.n_max_fit = n_min, grow, n_max_fit
        self.next_fit = n_min
        self.fitted = False
        self.resid_rms = None
        self.n_fits = 0

    def update(self, U, y, seed):
        n = len(y)
        if n >= self.next_fit:
            th, rms = CS.fit_mech(U, y, seed, n_max=self.n_max_fit, x0=self.theta if self.fitted else None,
                                  n_starts=1 if self.fitted else 2)
            self.theta, self.resid_rms, self.fitted = th, rms, True
            self.next_fit = int(math.ceil(self.grow * n))
            self.n_fits += 1
        return self

    def __call__(self, U):
        return CS.mech_predict(self.theta, np.asarray(U, float))


class PIGP:
    """Physics-informed GP: prior mean = the kinetic model m (fitted on a schedule), an exact GP on y - m.

    The posterior of a GP with prior mean m given y equals m plus the posterior of a GP given y - m, so this is the
    standard construction. Before the kinetic model's first fit the mean is the expert starting point (MECH_X0)
    shrunk by ``w0`` (0 = plain GP until the first fit)."""

    def __init__(self, kinetic=None, w0=0.0, **gp_kw):
        self.kin = kinetic or Kinetic()
        self.gp = ExactGP(**gp_kw)
        self.w0 = w0

    def m(self, U):
        w = 1.0 if self.kin.fitted else self.w0
        if w == 0.0:
            return np.zeros(len(U))
        return w * self.kin(U)

    def fit(self, U, y, seed, refit=True):
        self.kin.update(U, y, seed)
        self.gp.fit(U, y - self.m(U), seed, refit=refit or self.kin.n_fits != getattr(self, "_kin_fits", -1))
        self._kin_fits = self.kin.n_fits
        return self

    @property
    def model(self):
        return self.gp.model

    def predict(self, U, noise=False, mean_only=False):
        mu, sd = self.gp.predict(U, noise, mean_only=mean_only)
        return mu + self.m(U), sd

    def objective(self):
        """BoTorch MC objective: sample of the residual GP (standardized) -> height model value in units of the
        residual GP's standard deviation, m(x) added. Affine in the samples, so EI and UCB rank as on m + GP."""
        from botorch.acquisition.objective import GenericMCObjective
        sd, mu = self.gp.sd, self.gp.mu

        def f(samples, X=None):
            base = samples[..., 0]
            if X is None:
                return base
            flat = X.detach().reshape(-1, X.shape[-1]).numpy()
            mm = torch.as_tensor((self.m(flat) + mu) / sd).reshape(X.shape[:-1])
            return base + mm
        return GenericMCObjective(f)


class HybridNN:
    """Kinetic model plus an MLP ensemble on its residuals (five members, 2 x 64 units, scikit-learn, seeded): the
    hybrid mechanistic plus residual-ML model. Its interval is the ensemble spread plus the residual noise."""

    def __init__(self, kinetic=None, n_members=5, n_max=6000):
        self.kin = kinetic or Kinetic()
        self.n_members = n_members
        self.n_max = n_max
        self.pred = None
        self.noise_sd = 0.3

    def fit(self, U, y, seed):
        self.kin.update(U, y, seed)
        r = y - self.kin(U)
        if len(y) > self.n_max:
            idx = np.random.default_rng(seed).choice(len(y), self.n_max, replace=False)
            U, r = U[idx], r[idx]
        # the campaign run's fit_nn seeds member i with seed * 10 + i, which must stay below 2**32
        self.pred = CS.fit_nn(U, r, int(seed) % 400_000_000, n_members=self.n_members)
        mu_r, _ = self.pred(U)
        self.noise_sd = float(np.sqrt(np.mean((r - mu_r) ** 2)) + 1e-6)
        return self

    def predict(self, U, mean_only=False):
        mu_r, sd_r = self.pred(U)
        return self.kin(U) + mu_r, sd_r


# ------------------------------------------------------------------ two outputs: height (cheap), modulus (dear)
class TwoOutput:
    """ln(H + 1) of every stripe (task 0) and ln E of indented stripes (task 1) in one multi-task GP (BoTorch
    MultiTaskGP, intrinsic coregionalization), each task standardized on its own. Height-only runs inform the
    modulus through the learned task correlation."""

    def __init__(self, n_fit_max=700):
        self.n_fit_max = n_fit_max
        self.model = None
        self.stats = {}

    def fit(self, UH, yH, UE, yE, seed):
        from botorch.fit import fit_gpytorch_mll
        from botorch.models import MultiTaskGP
        from gpytorch.mlls import ExactMarginalLogLikelihood
        release(self.model)                          # as ExactGP.fit: one model and its caches at a time
        rng = np.random.default_rng(seed)
        parts = []
        for t, (U, y) in enumerate(((UH, yH), (UE, yE))):
            U, y = np.asarray(U, float), np.asarray(y, float)
            if len(y) == 0:
                continue
            mu, sd = float(y.mean()), float(max(y.std(), 1e-6)) if len(y) > 1 else 1.0
            self.stats[t] = (mu, sd)
            if len(y) > self.n_fit_max:
                idx = np.sort(rng.choice(len(y), self.n_fit_max, replace=False))
                U, y = U[idx], y[idx]
            parts.append((np.column_stack([U, np.full(len(U), t)]), (y - mu) / sd))
        X = np.vstack([p[0] for p in parts])
        Y = np.concatenate([p[1] for p in parts])
        with torch.random.fork_rng():
            torch.manual_seed(seed)
            m = MultiTaskGP(torch.as_tensor(X), torch.as_tensor(Y)[:, None], task_feature=-1,
                            outcome_transform=None, all_tasks=[0, 1])
            mll = ExactMarginalLogLikelihood(m.likelihood, m)
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                try:
                    fit_gpytorch_mll(mll, optimizer_kwargs={"options": {"maxiter": 150}})
                except Exception:
                    pass
        m.eval()
        self.model = m
        del m, mll                                   # as ExactGP.fit: freed now, not one fit later
        gc.collect()
        return self

    def joint_cov(self, Xt):
        """Joint posterior covariance (standardized scales) at points with the task in the last column, and each
        point's observation-noise variance."""
        with torch.no_grad():
            Xt = torch.as_tensor(Xt)
            p = self.model.posterior(Xt)
            S = p.distribution.covariance_matrix
            pn = self.model.posterior(Xt, observation_noise=True)
            nv = (pn.variance - p.variance).reshape(-1).clamp(min=1e-8)
        return S, nv

    def predict(self, U, task):
        X = np.column_stack([np.asarray(U, float), np.full(len(U), task)])
        with torch.no_grad():
            p = self.model.posterior(torch.as_tensor(X))
            mu, sd = self.stats.get(task, (0.0, 1.0))
            return (p.mean.reshape(-1).numpy() * sd + mu,
                    np.sqrt(np.clip(p.variance.reshape(-1).numpy(), 1e-12, None)) * sd)


# ------------------------------------------------------------------ exact greedy IPV per cost
def greedy_ipv(S, noise, n_ref, groups, cost, B, weights=None, run_of=None, pre=None):
    """Greedy batch by integrated-posterior-variance reduction per unit cost, exact for a GP.

    S: joint posterior covariance over [reference points (first n_ref); every candidate observation point];
    noise: (n_obs,) observation-noise variances of the candidate observation points; groups: list of index arrays
    (into the candidate points, 0-based after the reference block), one per option (an option is a run with all
    the readings it would give, e.g. its three stripes, or its three stripes plus three indentations); cost: (n_opt,)
    cost of each option; weights: (n_ref,) weights of the reference points (default equal). Picks B options; after
    each pick S is conditioned on the picked option's readings (the values are not needed: a GP's posterior
    covariance does not depend on them). Options with the same ``run_of`` entry are exclusive (the same run grown
    with or without indentation): picking one retires the others. Returns (picked option indices, their IPV
    reductions). ``pre``: candidate-point indices to condition on before picking (runs still in flight)."""
    S = torch.as_tensor(S).clone()
    noise = torch.as_tensor(noise)
    if pre is not None and len(pre):
        g = torch.as_tensor(np.asarray(pre)) + n_ref
        Soo = S[g][:, g] + torch.diag(noise[g - n_ref])
        Sg = S[:, g]
        S = S - Sg @ torch.linalg.solve(Soo, Sg.T)
    w = torch.full((n_ref,), 1.0 / n_ref) if weights is None else torch.as_tensor(weights) / float(np.sum(weights))
    cost = torch.as_tensor(np.asarray(cost, float))
    picked, gains = [], []
    alive = torch.ones(len(groups), dtype=torch.bool)
    sizes = sorted({len(g) for g in groups})
    for _ in range(min(B, len(groups))):
        score = torch.full((len(groups),), -float("inf"))
        red_all = torch.zeros(len(groups))
        for k in sizes:
            ids = [i for i, g in enumerate(groups) if len(g) == k and alive[i]]
            if not ids:
                continue
            G = torch.as_tensor(np.array([groups[i] for i in ids])) + n_ref          # (m, k)
            Soo = S[G[:, :, None], G[:, None, :]] + torch.diag_embed(noise[G - n_ref])  # (m, k, k)
            Sro = S[:n_ref][:, G].permute(1, 0, 2)                                    # (m, n_ref, k)
            Lc = torch.linalg.cholesky(Soo)
            Z = torch.cholesky_solve(Sro.transpose(1, 2), Lc)                         # (m, k, n_ref)
            red = ((Sro * Z.transpose(1, 2)).sum(2) * w[None, :]).sum(1)              # (m,)
            red_all[ids] = red
            score[ids] = red / cost[ids]
        j = int(torch.argmax(score))
        if not torch.isfinite(score[j]):
            break
        picked.append(j)
        gains.append(float(red_all[j]))
        g = torch.as_tensor(groups[j]) + n_ref
        Soo = S[g][:, g] + torch.diag(noise[g - n_ref])
        Sg = S[:, g]
        S = S - Sg @ torch.linalg.solve(Soo, Sg.T)
        alive[j] = False
        if run_of is not None:
            alive[torch.as_tensor(np.asarray(run_of) == run_of[j])] = False
    return picked, gains
