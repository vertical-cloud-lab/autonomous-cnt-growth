#!/usr/bin/env python3
"""Campaign engine: a sparse Gaussian process that scales to years of runs, batch acquisition, policies.

Why a sparse GP: five years at the operations model's 5,854 runs a year is about 29,000 runs, each giving
three stripes and four in-situ readings, so about 350,000 observations. An exact GP refit at that size is
out of reach on a runner (and on most lab servers), so the campaigns use the standard inducing-point
(Nystrom / subset-of-regressors) approximation of the same Matern-5/2 GP: features
phi(x) = L^-1 k(Z, x) with K(Z, Z) = L L^T, a Bayesian linear model on phi, and the diagonal correction
k(x, x) - phi(x)^T phi(x) added to the predictive variance (FITC-style). Hyperparameters come from an
exact BoTorch SingleTaskGP fitted on a random subset of up to N_FIT observations, refitted on a doubling
schedule. validate_botorch.py checks that this engine's qNIPV ranks candidate batches the way BoTorch's
qNegIntegratedPosteriorVariance on the exact GP does, and runs short exact-BoTorch campaigns beside it.

Batch acquisition is greedy and exact for this model: after each pick the posterior covariance is
updated with the picked run's three stripes (their values are not needed for a variance update), so
the next pick sees the information already planned. Criteria:

  qnipv        reduction of the integrated posterior variance of ln(H + 1 um) over a reference set
               (the qNIPV criterion; Seo et al. 2000, BoTorch's qNegIntegratedPosteriorVariance)
  qnipv_cost   the same per minute of cell time (55.3 min + growth time a run, operations model)
  ucb          GP-BUCB (Desautels et al. 2014): mean + 2 sd, with the sd shrunk by the runs already
               picked in the batch; a run's value is its best stripe
  ei           log expected improvement with the kriging believer (mean unchanged, sd shrunk), i.e.
               the greedy-sequential form of qLogNEI's batch EI; incumbent = best posterior mean tested
  hybrid       qnipv for the first HYBRID_SWITCH_RUNS runs, then ei
  sobol, grid  scrambled Sobol designs; a 3-level full factorial over all ten inputs in random order

Acquisition search (issue 72, 2026-12-25). Until then every pick was the best of a fixed list (512 or 1,024 Sobol
runs, plus 256 local ones for ucb, ei and hybrid): ``greedy_batch``, kept unchanged as ``search="list"``. Now each
pick of the greedy batch is optimized over the continuous recipe space (``search_batch``, the default
``SEARCH = "optimize"``): the same list is scored with the same criterion, its best runs start multi-start L-BFGS-B
with autograd gradients through the inducing-point features (twin/acqopt.py: ``SparseRun``, the differentiable form
of these scores, and ``optimize_pick``), and the pick is the best optimized start or list run, whichever scores
higher, so it never scores below the old pick on the same model. A lab whose inputs are fixed or tied (the stand-in
hot-wall furnace in twin/report/standin.py: no He line, water not set, the gas preheated to the furnace temperature)
passes ``tie``, a differentiable map applied inside the score, and ``post``, the same map applied to the pick.
"""
from __future__ import annotations

import math
import time
import warnings

import numpy as np
import torch
from scipy.stats import qmc

import virtual_lab as V

torch.set_default_dtype(torch.float64)
M_IND = 384          # inducing points (features)
N_FIT = 400          # observations used for each exact hyperparameter fit
N_CAND = 1024        # candidate runs per decision (global) ...
N_LOCAL = 256        # ... plus local candidates around the best recipes (ucb, ei, hybrid)
BETA_SQRT = 2.0
HYBRID_SWITCH_RUNS = 2000
# Issue 72, 2026-12-31: a fit on a campaign's first few recipes can send some lengthscales to 1e-7 to 1e-4 alongside
# very long ones (each run's stripes then look identical and K(Z, Z) can't be factorized: the Cholesky failure of four
# tier-2 twin rows). Only when that factorization fails, where the old code raised, is the fit redone from a cold start
# with every lengthscale at least LS_FLOOR (unit cube), and only if K(Z, Z) still fails is the jitter raised 10, 100 and
# 1000 times. A model whose K(Z, Z) factorizes, collapsed lengthscales or not, is the old one bit for bit, so rows that
# ran before are unchanged (twin/tests/test_sparse_cholesky.py).
LS_FLOOR = 1e-2
JITTER_RETRY = (1e-5, 1e-4, 1e-3)
FIX_LOG = []   # every time the fix acts in this process: ("floor", n readings, smallest lengthscale before) or ("jitter", value)
POLICIES = ["sobol", "grid", "qnipv", "qnipv_cost", "ucb", "ei", "hybrid"]
SEARCHES = ("optimize", "list")   # acquisition search: each pick optimized (default), or the old fixed list
SEARCH = "optimize"


# ------------------------------------------------------------------ kernel and features
def matern52(X1, X2, ls, os_):
    d = torch.cdist(X1 / ls, X2 / ls)
    s5 = math.sqrt(5.0) * d
    return os_ * (1.0 + s5 + 5.0 / 3.0 * d ** 2) * torch.exp(-s5)


class SparseGP:
    """Bayesian linear model on Nystrom features of a Matern-5/2 ARD kernel (unit-cube inputs)."""

    def __init__(self, ls, os_, noise, mean, Z, jitters=(1e-6,)):
        self.ls = torch.as_tensor(ls)
        self.os = float(os_)
        self.noise = float(noise)
        self.mean = float(mean)
        self.Z = torch.as_tensor(Z)
        K0 = matern52(self.Z, self.Z, self.ls, self.os)
        for i, jit in enumerate(jitters):     # the first is the old 1e-6; more only from build_sparse's last resort
            try:
                self.L = torch.linalg.cholesky(K0 + jit * self.os * torch.eye(len(self.Z)))
                self.jitter = jit
                break
            except RuntimeError as e:
                if "positive-definite" not in str(e) or i == len(jitters) - 1:
                    raise
        M = len(self.Z)
        self.A = torch.eye(M)
        self.b = torch.zeros(M)
        self.n = 0
        self._P = None

    def feat(self, X):
        K = matern52(self.Z, torch.as_tensor(X), self.ls, self.os)          # (M, n)
        return torch.linalg.solve_triangular(self.L, K, upper=False).T       # (n, M)

    def add(self, X, y, w=None):
        """Add observations y at X with weights w = 1/noise variance (default 1/self.noise)."""
        if len(X) == 0:
            return
        F = self.feat(X)
        w = torch.full((len(X),), 1.0 / self.noise) if w is None else torch.as_tensor(w)
        r = torch.as_tensor(y) - self.mean
        self.A += (F * w[:, None]).T @ F
        self.b += F.T @ (w * r)
        self.n += len(X)
        self._P = None

    @property
    def P(self):
        if self._P is None:
            Lc = torch.linalg.cholesky(self.A)
            self._P = torch.cholesky_inverse(Lc)
        return self._P

    def predict(self, X, F=None):
        F = self.feat(X) if F is None else F
        mu = self.mean + F @ (self.P @ self.b)
        var = (F @ self.P * F).sum(1) + torch.clamp(self.os - (F * F).sum(1), min=0.0)
        return mu, var


def fit_hypers(X, y, seed, warm=None, floor=None):
    """Exact BoTorch GP (Matern-5/2 ARD, constant mean, Gaussian noise) on (X, y); returns
    (lengthscales, outputscale, noise, mean) in the original y units. ``floor``: every lengthscale at least this
    (build_sparse's refit after a failed factorization; None, the default, is the old fit)."""
    from botorch.fit import fit_gpytorch_mll
    from botorch.models import SingleTaskGP
    from gpytorch.constraints import GreaterThan
    from gpytorch.kernels import MaternKernel, ScaleKernel
    from gpytorch.mlls import ExactMarginalLogLikelihood

    torch.manual_seed(seed)
    Xt = torch.as_tensor(X)
    yt = torch.as_tensor(y)[:, None]
    mu, sd = yt.mean(), yt.std().clamp(min=1e-6)
    ys = (yt - mu) / sd
    kern = (MaternKernel(nu=2.5, ard_num_dims=Xt.shape[1]) if floor is None else
            MaternKernel(nu=2.5, ard_num_dims=Xt.shape[1], lengthscale_constraint=GreaterThan(floor)))
    model = SingleTaskGP(Xt, ys, covar_module=ScaleKernel(kern), outcome_transform=None)
    if warm is not None:
        model.covar_module.base_kernel.lengthscale = torch.as_tensor(warm[0])
        model.covar_module.outputscale = torch.as_tensor(warm[1] / sd.item() ** 2)
        model.likelihood.noise = torch.as_tensor([max(warm[2] / sd.item() ** 2, 1.1e-4)])
    mll = ExactMarginalLogLikelihood(model.likelihood, model)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            fit_gpytorch_mll(mll, optimizer_kwargs={"options": {"maxiter": 100}})
        except Exception:
            pass
    ls = model.covar_module.base_kernel.lengthscale.detach().reshape(-1).clone()
    os_ = model.covar_module.outputscale.detach().item() * sd.item() ** 2
    noise = model.likelihood.noise.detach().item() * sd.item() ** 2
    mean = model.mean_module.constant.detach().item() * sd.item() + mu.item()
    return ls.numpy(), os_, noise, mean


def build_sparse(hyp, Z, X, y, seed):
    """The SparseGP of the fitted ``hyp`` on inducing points ``Z``, and the hyperparameters it uses. Only when K(Z, Z)
    can't be factorized (where the old code raised) is the fit on (X, y) redone from a cold start with LS_FLOOR, the
    same torch seed, and only if that still fails is the jitter raised (JITTER_RETRY); FIX_LOG records each."""
    try:
        return hyp, SparseGP(*hyp, Z=Z)
    except RuntimeError as e:
        if "positive-definite" not in str(e):
            raise
    FIX_LOG.append(("floor", int(len(y)), float(np.min(hyp[0]))))
    hyp = fit_hypers(X, y, seed, warm=None, floor=LS_FLOOR)
    gp = SparseGP(*hyp, Z=Z, jitters=(1e-6,) + tuple(JITTER_RETRY))
    if gp.jitter != 1e-6:
        FIX_LOG.append(("jitter", gp.jitter))
    return hyp, gp


def choose_inducing(Xobs, m, rng):
    """Half k-means++-style picks from the data (where the model needs resolution), half Sobol fill."""
    m_data = min(m // 2, len(Xobs))
    Z = []
    if m_data > 0:
        idx = rng.choice(len(Xobs), size=min(len(Xobs), 20 * m_data), replace=False)
        P = Xobs[idx]
        first = rng.integers(len(P))
        Z = [P[first]]
        d2 = ((P - P[first]) ** 2).sum(1)
        for _ in range(m_data - 1):
            j = int(rng.choice(len(P), p=d2 / d2.sum())) if d2.sum() > 0 else int(rng.integers(len(P)))
            Z.append(P[j])
            d2 = np.minimum(d2, ((P - P[j]) ** 2).sum(1))
    d = Xobs.shape[1]
    fill = qmc.Sobol(d, scramble=True, seed=int(rng.integers(1 << 30))).random(m - len(Z))
    return np.vstack([np.array(Z).reshape(-1, d), fill]) if len(Z) else fill


# ------------------------------------------------------------------ the campaign's dataset
LN_TG = (math.log(V.DIMS[V.I_TG][3]), math.log(V.DIMS[V.I_TG][4]))


def u_time(t_min):
    return (np.log(t_min) - LN_TG[0]) / (LN_TG[1] - LN_TG[0])


class Dataset:
    """Everything a campaign has measured, kept as growing numpy blocks."""

    def __init__(self):
        self.blocks = {k: [] for k in ("runs", "UH", "yH", "UE", "yE", "yR", "Urho", "yrho", "Uend")}
        self.cache = {}
        self.cell_min = 0.0
        self.n_runs = 0
        self.n_fault = 0
        self.n_indent = 0

    def add(self, U_runs, recs):
        UH, yH, UE, yE, yR, Ur, yr, runs, Uend = [], [], [], [], [], [], [], [], []
        for u, rec in zip(U_runs, recs):
            self.n_runs += 1
            self.cell_min += float(V.cycle_min(V.from_unit(u[None])[0, V.I_TG]))
            if rec is None:
                self.n_fault += 1
                continue
            runs.append(u)
            Us = V.to_unit(rec["x_stripes"])
            ok_t = rec["t_read"] >= V.DIMS[V.I_TG][3] - 1e-9
            ut = u_time(np.maximum(rec["t_read"], 1e-3))
            for s in range(V.N_STRIPES):
                for j in np.nonzero(ok_t)[0]:
                    us = Us[s].copy()
                    us[V.I_TG] = ut[j]
                    UH.append(us)
                    yH.append(math.log(rec["H_obs"][s, j] + 1.0))
                Uend.append(Us[s])
                if rec["indented"][s]:
                    UE.append(Us[s])
                    yE.append(math.log(rec["E_obs"][s]))
                    yR.append(math.log(rec["R_obs"][s] / (1 - rec["R_obs"][s])))
                    self.n_indent += 1
            Ur.append(Us[1])
            yr.append(math.log(rec["rho_obs"]))
        for k, v in (("runs", runs), ("UH", UH), ("yH", yH), ("UE", UE), ("yE", yE), ("yR", yR),
                     ("Urho", Ur), ("yrho", yr), ("Uend", Uend)):
            if len(v):
                self.blocks[k].append(np.array(v))
        self.cache = {}

    def get(self, k):
        if k not in self.cache:
            b = self.blocks[k]
            dim = V.D if k.startswith("U") or k == "runs" else None
            if b:
                self.cache[k] = np.concatenate(b)
            else:
                self.cache[k] = np.empty((0, dim)) if dim else np.empty(0)
        return self.cache[k]

    def arrays(self, which="H"):
        if which == "H":
            return self.get("UH"), self.get("yH")
        if which == "E":
            return self.get("UE"), self.get("yE")
        if which == "R":
            return self.get("UE"), self.get("yR")
        return self.get("Urho"), self.get("yrho")


# ------------------------------------------------------------------ one factor at a time beside the optimizer
class LeaderSweep:
    """One factor at a time around the leader, run beside the optimizer (issue 72, 2026-12-31): a share of every
    log-EI decision's runs sweeps one input across ``levels`` values with the others at the leader (the tested stripe
    with the highest posterior mean, as the campaign recommends), cycling through ``order`` (input indices); the
    first pass spans each input's whole range, later passes ``span`` either side of the center, narrowed by
    ``shrink`` after each pass. ``center="measured"`` moves each input of the sweep's own center to its tallest
    measured level (as one factor at a time does) instead of re-reading the leader."""

    def __init__(self, order, levels=11, span=0.25, shrink=0.6, span_min=0.04, center="leader", first="full"):
        self.free = list(order)
        self.levels, self.span, self.shrink, self.span_min = int(levels), float(span), float(shrink), float(span_min)
        self.center_mode, self.first = center, first
        self.k = 0
        self.passes = 0
        self.queue = []
        self.c = None
        self.cur = None          # (input, levels)
        self.got = []

    def _start(self, leader_u):
        i = self.free[self.k % len(self.free)]
        if self.center_mode == "leader" or self.c is None:
            self.c = np.array(leader_u, float).copy()
        if self.passes == 0 and self.first == "full":
            lv = np.linspace(0.0, 1.0, self.levels)
        else:
            sp = self.span * self.shrink ** max(0, self.passes - (1 if self.first == "full" else 0))
            lv = np.unique(np.round(np.clip(self.c[i] + max(self.span_min, sp) * np.linspace(-1, 1, self.levels),
                                            0, 1), 6))
        U = np.repeat(self.c[None], len(lv), axis=0)
        U[:, i] = lv
        self.queue = list(U)
        self.cur = (i, lv)
        self.got = []
        self.k += 1
        if self.k % len(self.free) == 0:
            self.passes += 1

    def take(self, n, leader_u):
        out = []
        while len(out) < n:
            if not self.queue:
                self._start(leader_u)
            out.append(self.queue.pop(0))
        return np.array(out)

    def update(self, U, y):
        """Measured ln(H + 1) of the sweep runs' middle stripes (nan for a lost run); moves the center (measured
        mode) once the current input's levels are all back."""
        if self.cur is None:
            return
        i, lv = self.cur
        for u, v in zip(U, y):
            self.got.append((float(u[i]), v))
        if self.center_mode == "measured" and len(self.got) >= len(lv) and not self.queue:
            best, bv = None, -np.inf
            for x in lv:
                vals = [v for a, v in self.got if abs(a - x) < 1e-9 and np.isfinite(v)]
                if vals and np.mean(vals) > bv:
                    best, bv = x, float(np.mean(vals))
            if best is not None:
                self.c[i] = best


# ------------------------------------------------------------------ a model that refits on a schedule
def choose_inducing_top(Xobs, yobs, m, rng, top=0.10):
    """Inducing points placed where the optimizer works (issue 72, 2026-12-31): half k-means++-style picks from the
    readings in the top ``top`` share of y (the tallest forests and their neighbors), a quarter from all the data, a
    quarter Sobol fill. ``choose_inducing`` spreads its data half over all readings, so near the best recipes, where
    an optimizer's later runs crowd, the features stay coarse and the leftover variance stays high."""
    n = len(Xobs)
    if n < 8:
        return choose_inducing(Xobs, m, rng)
    cut = np.quantile(yobs, 1.0 - top)
    it = np.nonzero(yobs >= cut)[0]
    m_top = min(m // 2, len(it))
    m_all = min(m // 4, n)
    Zt = choose_inducing(Xobs[it], 2 * m_top, rng)[:m_top] if m_top > 0 else np.empty((0, Xobs.shape[1]))
    Za = choose_inducing(Xobs, 2 * m_all, rng)[:m_all] if m_all > 0 else np.empty((0, Xobs.shape[1]))
    d = Xobs.shape[1]
    fill = qmc.Sobol(d, scramble=True, seed=int(rng.integers(1 << 30))).random(m - len(Zt) - len(Za))
    return np.vstack([Zt, Za, fill])


class Model:
    """The campaign's height model, refitted on a doubling schedule and updated in between. It also keeps
    the features of every tested stripe so the posterior mean over all of them is one matrix product.

    Options (issue 72, 2026-12-31; the defaults are the model every row so far used): ``inducing="top"`` places
    half the inducing points among the tallest readings (``choose_inducing_top``); ``refit_obs``: refit at least every
    this many new readings as well as on the doubling schedule (the doubling schedule alone leaves the inducing points
    and hyperparameters fixed for years once a campaign holds 100,000 readings)."""

    def __init__(self, seed, m=M_IND, inducing="default", refit_obs=None, fit_subset="random"):
        self.rng = np.random.default_rng(seed + 9173)
        self.seed = seed
        self.m = m
        self.gp = None
        self.n_added = 0
        self.next_refit = 30
        self.hyp = None
        self.fit_s = 0.0
        self.F_end = None
        self.n_end = 0
        self.inducing = inducing
        self.refit_obs = refit_obs
        self.n_fit = 0
        self.force = False
        self.fit_subset = fit_subset   # "random": N_FIT readings at random; "top": half of them from the top 10 %

    def _fit_idx(self, y):
        n = len(y)
        if self.fit_subset != "top" or n <= N_FIT:
            return self.rng.choice(n, size=min(n, N_FIT), replace=False)
        k = N_FIT // 2
        top = np.argsort(-np.asarray(y), kind="stable")[:max(k, n // 10)]
        a = self.rng.choice(top, size=k, replace=False)
        b = self.rng.choice(np.setdiff1d(np.arange(n), a), size=N_FIT - k, replace=False)
        return np.concatenate([a, b])

    def update(self, U, y, Uend=None):
        """Bring the model up to date with all observations (U, y) (the dataset's full arrays)."""
        n = len(y)
        if n == 0:
            return
        first = self.gp is None
        sched = n >= self.next_refit
        due = self.refit_obs is not None and not first and n >= self.n_fit + self.refit_obs
        if first or sched or due or self.force:
            t0 = time.time()
            idx = self._fit_idx(y)
            self.hyp = fit_hypers(U[idx], y[idx], self.seed + n, warm=self.hyp)
            if self.inducing == "top":
                Z = choose_inducing_top(U, y, self.m, self.rng)
            else:
                Z = choose_inducing(U, self.m, self.rng)
            self.hyp, self.gp = build_sparse(self.hyp, Z, U[idx], y[idx], self.seed + n)
            for a in range(0, n, 50000):
                self.gp.add(U[a:a + 50000], y[a:a + 50000])
            self.n_added = n
            if first or sched:
                self.next_refit = max(self.next_refit * 2, n + 1)
            self.n_fit = n
            self.force = False
            self.F_end, self.n_end = None, 0
            self.fit_s += time.time() - t0
        elif n > self.n_added:
            self.gp.add(U[self.n_added:], y[self.n_added:])
            self.n_added = n
        if Uend is not None and len(Uend) > self.n_end:
            Fn = torch.cat([self.gp.feat(torch.as_tensor(Uend[a:a + 50000]))
                            for a in range(self.n_end, len(Uend), 50000)])
            Fn = Fn.float()
            self.F_end = Fn if self.F_end is None else torch.cat([self.F_end, Fn])
            self.n_end = len(Uend)

    def mean_end(self):
        """Posterior mean of ln(H + 1) at every tested stripe."""
        return self.gp.mean + (self.F_end @ (self.gp.P @ self.gp.b).float()).double()


# ------------------------------------------------------------------ batch acquisition (greedy, exact for the model)
def stripe_feats(gp, Ucand_runs):
    """(C, 10) unit run designs -> list of 3 (C, M) feature blocks and (3, C, 10) stripe inputs."""
    Xs = V.stripes(V.from_unit(Ucand_runs))             # (C, 3, 10) physical
    Us = np.stack([V.to_unit(Xs[:, s]) for s in range(V.N_STRIPES)])   # (3, C, 10)
    return [gp.feat(Us[s]) for s in range(V.N_STRIPES)], Us


def greedy_batch(gp, Ucand, B, kind, Uref=None, cost=None, best=None, beta_sqrt=BETA_SQRT):
    """Pick B candidate runs greedily. kind in {qnipv, qnipv_cost, ucb, ei}."""
    F, _ = stripe_feats(gp, Ucand)
    F = [f.float() for f in F]
    C = len(Ucand)
    S = len(F)
    noise = gp.noise
    P = gp.P.clone().float()
    V_ = [f @ P for f in F]                                   # (C, M) each
    if kind.startswith("qnipv"):
        if getattr(gp, "_SR", None) is None:
            Fr = gp.feat(Uref)
            gp._SR = Fr.T @ Fr / len(Fr)
        SR = gp._SR.float()
        W_ = [v @ SR for v in V_]
    else:
        mu = [gp.mean + f @ (P @ gp.b.float()) for f in F]
        kdiag = [torch.clamp(gp.os - (f * f).sum(1), min=0.0) for f in F]
    picked = []
    avail = torch.ones(C, dtype=torch.bool)
    eye = torch.eye(S, dtype=torch.float32)
    for _ in range(min(B, C)):
        if kind.startswith("qnipv"):
            G = torch.stack([torch.stack([(V_[s] * F[t]).sum(1) for t in range(S)], 1) for s in range(S)], 1)
            H = torch.stack([torch.stack([(W_[s] * V_[t]).sum(1) for t in range(S)], 1) for s in range(S)], 1)
            Kn = G + noise * eye
            score = torch.diagonal(torch.linalg.solve(Kn, H), dim1=1, dim2=2).sum(1)
            if kind == "qnipv_cost":
                score = score / torch.as_tensor(cost, dtype=torch.float32)
        else:
            sd = [torch.sqrt((V_[s] * F[s]).sum(1).clamp(min=1e-12) + kdiag[s]) for s in range(S)]
            if kind == "ucb":
                score = torch.stack([mu[s] + beta_sqrt * sd[s] for s in range(S)], 1).max(1).values
            else:   # log EI, kriging believer
                vals = []
                for s in range(S):
                    z = (mu[s] - best) / sd[s]
                    ei = sd[s] * (z * torch.special.ndtr(z) + torch.exp(-0.5 * z ** 2) / math.sqrt(2 * math.pi))
                    vals.append(torch.log(ei.clamp(min=1e-300)))
                score = torch.stack(vals, 1).max(1).values
        score = torch.where(avail, score, torch.full_like(score, -float("inf")))
        j = int(torch.argmax(score))
        picked.append(j)
        avail[j] = False
        # covariance update with run j's stripes
        Fj = torch.stack([F[s][j] for s in range(S)])           # (S, M)
        U_ = P @ Fj.T                                            # (M, S)
        K = Fj @ U_ + noise * eye                                # (S, S)
        Kinv = torch.linalg.inv(K)
        P = P - U_ @ Kinv @ U_.T
        for s in range(S):
            FU = F[s] @ U_                                       # (C, S)
            V_[s] = V_[s] - FU @ Kinv @ U_.T
            if kind.startswith("qnipv"):
                W_[s] = W_[s] - FU @ Kinv @ (U_.T @ SR)
    return np.array(picked)


# ------------------------------------------------------------------ acquisition search (issue 72, 2026-12-25)
_ACQOPT = None


def acqopt():
    """twin/acqopt.py, imported on first use (twin/surrogates.py imports this module, so not at import time)."""
    global _ACQOPT
    if _ACQOPT is None:
        import sys
        from pathlib import Path
        root = str(Path(__file__).resolve().parents[2])
        if root not in sys.path:
            sys.path.insert(0, root)
        from twin import acqopt as A
        _ACQOPT = A
    return _ACQOPT


def stripes_t(U):
    """(..., 10) unit run designs -> (..., N_STRIPES, 10) unit stripe inputs, differentiable: the torch form of
    ``to_unit(stripes(from_unit(U)))`` for the lab's current number of stripes (3 on the cell's wedge coupons; 1 for
    the stand-in furnace's uniform film, twin/report/standin.py ``OneStripe``)."""
    U = torch.as_tensor(U, dtype=torch.float64)
    q = V.N_STRIPES
    lo, hi = V.lows_highs()
    dfe = math.log(V.WEDGE) / (math.log(hi[V.I_FE]) - math.log(lo[V.I_FE]))
    off = dfe * torch.arange(-(q // 2), q // 2 + 1, dtype=U.dtype)
    Xs = U.unsqueeze(-2).expand(*U.shape[:-1], q, V.D).clone()
    Xs[..., V.I_FE] = (U[..., V.I_FE].unsqueeze(-1) + off).clamp(0.0, 1.0)
    return Xs


def search_batch(gp, Ucand, B, kind, Uref=None, best=None, beta_sqrt=BETA_SQRT, box=None, tie=None, post=None,
                 cfg=None, scorer=None):
    """Pick B runs greedily as ``greedy_batch`` does (the variance update after each pick, the mean fixed: kriging
    believer), but optimize each pick over the continuous recipe space: the list ``Ucand`` is scored with the same
    criterion (twin/acqopt.py ``SparseRun``, float64), its best runs start L-BFGS-B (``optimize_pick``: 8 starts, the
    best two polished alone), and the pick is the best optimized start or list run. ``box``: (lo, hi) unit bounds
    (equal bounds pin an input); ``tie``: a differentiable map (b, 10) -> (b, 10) applied inside the score (the
    lab's fixed and tied inputs), ``post``: the same map in numpy for the pick. qnipv_cost divides by the run's cell
    minutes inside the score, as ``greedy_batch`` does with ``cost``. Returns (U (B, 10), one record per pick, the
    list's values at each pick)."""
    A = acqopt()
    # ``scorer``: extra SparseRun options (issue 72, 2026-12-31: ``leftover``, ``incumbents`` for kind "nei"); None
    # scores exactly as before
    sc = A.SparseRun(gp, kind, Uref=Uref, best=best, beta_sqrt=beta_sqrt, stripes=stripes_t, **(scorer or {}))
    fun = sc.score if tie is None else (lambda U: sc.score(tie(U)))
    Uc = np.asarray(Ucand, float)
    Uc_t = torch.as_tensor(Uc)
    picks, recs, v_raws, taken = [], [], [], set()
    for _ in range(min(B, len(Uc))):
        with torch.no_grad():
            v_raw = fun(Uc_t).numpy()
        # The search runs on the values divided by the list's largest |value|, so they are of order one. qNIPV's
        # variance removed falls to 1e-6 and below once the model holds thousands of readings, under L-BFGS-B's
        # gradient tolerance (1e-5): unscaled, the optimizer stopped at its starts and every pick came from the list
        # (the same-model check of 2026-12-25 found it). The scale does not change which run is best.
        fin = np.isfinite(v_raw)
        scale = float(np.max(np.abs(v_raw[fin]))) if fin.any() else 1.0
        scale = scale if scale > 0 else 1.0
        u, val, rec = A.optimize_pick(lambda U: fun(U) / scale, Uc, v_raw / scale, box=box, lot_units=None, cfg=cfg,
                                      grad="autograd", taken=taken)
        val *= scale
        rec.update(value=rec["value"] * scale, raw_best=rec["raw_best"] * scale, scale=scale,
                   start_values=[None if x is None else x * scale for x in rec["start_values"]],
                   end_values=[x * scale for x in rec["end_values"]])
        if rec["src"] == "raw":
            taken.add(rec["raw_best_row"])
        if post is not None:
            u = np.asarray(post(np.asarray(u, float)[None]), float)[0]
        sc.add(u)
        picks.append(np.asarray(u, float))
        recs.append(rec)
        v_raws.append(v_raw)
    return np.array(picks), recs, v_raws


def pick_batch(gp, Ucand, B, kind, search=SEARCH, Uref=None, cost=None, best=None, beta_sqrt=BETA_SQRT, box=None,
               tie=None, post=None, cfg=None, log=None, meta=None, scorer=None):
    """The next decision's B runs. ``search="list"``: the old greedy batch over the fixed list (``greedy_batch``, bit
    for bit as before the fix); ``"optimize"``: every pick optimized (``search_batch``). ``log``: a ``DecisionLog``
    (written when it is on). Returns (U (B, 10), per-pick records or None)."""
    if search == "list":
        idx = greedy_batch(gp, Ucand, B, kind, Uref=Uref, cost=cost, best=best, beta_sqrt=beta_sqrt)
        return np.asarray(Ucand)[idx], None
    if search != "optimize":
        raise ValueError(f"unknown search {search!r}; one of {SEARCHES}")
    U, recs, v_raws = search_batch(gp, Ucand, B, kind, Uref=Uref, best=best, beta_sqrt=beta_sqrt, box=box, tie=tie,
                                   post=post, cfg=cfg, scorer=scorer)
    if log is not None and log.on():
        log.write(gp, kind, Ucand, v_raws, recs, U, meta or {})
    return U, recs


class DecisionLog:
    """The raw record of every optimized decision, written when the environment variable ``CAMPAIGN_DECISION_LOG``
    names a folder (else off): per decision an ``.npz`` (the list and its values at every pick, every start and
    where it ended, the optimizer's evaluations, the picks) and a line of ``decisions.jsonl`` (values, convergence,
    timings, the caller's ``meta``: seeds, data size); every ``CAMPAIGN_DECISION_LOG_MODEL_EVERY`` decisions (default
    10) the sparse GP's state (``gp_dNNNNNN.npz``: hyperparameters, inducing points, the posterior's A and b).
    Large: keep it out of git (twin/PROVISIONAL.md says where the logs are kept)."""

    def __init__(self, tag):
        import os
        from pathlib import Path
        root = os.environ.get("CAMPAIGN_DECISION_LOG")
        self.dir = None if not root else Path(root) / tag
        self.every = int(os.environ.get("CAMPAIGN_DECISION_LOG_MODEL_EVERY", "10"))
        self.k = 0
        if self.dir is not None:
            self.dir.mkdir(parents=True, exist_ok=True)

    def on(self):
        return self.dir is not None

    def write(self, gp, kind, Ucand, v_raws, recs, U, meta):
        import json
        k = self.k
        self.k += 1
        if self.dir is None:
            return
        ends = [np.asarray(r["U_end"]) for r in recs]
        arrays = dict(U_raw=np.asarray(Ucand, np.float64), v_raw=np.array(v_raws, np.float64),
                      U_picks=np.asarray(U, np.float64), U_end=np.array(ends, np.float64),
                      end_values=np.array([r["end_values"] for r in recs], np.float64),
                      starts=np.array([r["starts"] for r in recs], np.int64),
                      traces=np.array([np.array(r["trace"], np.float64).reshape(-1, 3) for r in recs], dtype=object))
        np.savez_compressed(self.dir / f"d{k:06d}.npz", **arrays)
        line = dict(k=k, kind=kind, **meta,
                    picks=[{a: b for a, b in r.items() if a not in ("trace", "U_end")} for r in recs])
        with open(self.dir / "decisions.jsonl", "a") as fh:
            fh.write(json.dumps(line, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o)) + "\n")
        if self.every > 0 and k % self.every == 0:
            np.savez_compressed(self.dir / f"gp_d{k:06d}.npz", ls=gp.ls.numpy(), os=gp.os, noise=gp.noise,
                                mean=gp.mean, Z=gp.Z.numpy(), A=gp.A.numpy(), b=gp.b.numpy(), n=gp.n)


# ------------------------------------------------------------------ designs
def grid_order(rng):
    """3-level full factorial over the ten inputs (59,049 recipes), random order, endless."""
    levels = np.array([1 / 6, 0.5, 5 / 6])
    while True:
        for idx in rng.permutation(3 ** V.D):
            digits = np.array([(idx // 3 ** j) % 3 for j in range(V.D)])
            yield levels[digits]


def local_candidates(Ubest, n, rng, scale=0.06):
    if len(Ubest) == 0:
        return np.empty((0, V.D))
    base = Ubest[rng.integers(len(Ubest), size=n)]
    return np.clip(base + rng.normal(0, scale, base.shape) * rng.choice([0.25, 1.0, 2.0], (n, 1)), 0, 1)


def schedule(n_runs):
    """(runs in the next decision, replicates of each design): one evaporator batch (7 coupons) for the
    first 560 runs, a day's runs (16) to 2,000, a week's runs (112) to two years (11,708 runs), then two
    weeks' runs (224) as 56 designs grown 4 times each. The same schedule for every policy."""
    if n_runs < 560:
        return 7, 1
    if n_runs < 2000:
        return 16, 1
    if n_runs < 11708:
        return 112, 1
    return 224, 4


def n_candidates(B):
    return 512 if B < 50 else 1024
