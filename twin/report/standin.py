"""Stand-in campaigns for the autonomous-versus-conventional comparison, on the campaign run's virtual lab.

    python twin/report/standin.py --arms auto,conv --seeds 0-15 --years 5 --workers 4

**What this is.** Until the twin's own campaign runner (child 1, ``twin/campaign.py``), truth (child 2) and policies
(child 4) land, the comparison runs on PR 70's campaign-simulation code (``simulation/campaign/``: the virtual lab,
its sparse-GP model, its greedy batch acquisition and its operations-model throughput). Every stand-in choice is a
named parameter below, recorded in each row under ``standin``, and listed in ``twin/report/README.md``. When a
sibling module lands, ``compare.py`` reads its rows instead and this file stays as the cross-check.

**The two labs (stand-ins, to be replaced by child 1's facility and child 4's manual-lab policy).**

* Autonomous: ready on a day drawn uniformly from 60 to 100 (the twin standard), then runs around the clock at the
  operations model's rate (5,661 tested forests a year at a 65.3-minute cycle for a 10-minute growth, PR 70's ping H;
  9 years in 10 between 4,989 and 6,110, so each seed draws its own rate). Coupons carry three Fe stripes (DEC-201),
  the camera reads height four times a run, and the at-line indenter tests every stripe that grew (DEC-524).
* Conventional: a hot-wall tube furnace that is there on day 0, run by a person on staffed days only (8 am to 5 pm,
  Monday to Friday, less BYU holidays), ``RUNS_PER_STAFFED_DAY`` growths a day (child 3's ``twin/econ.py`` CONV: 2 to 4
  a workday, Oliver et al. 2013); one uniform catalyst film a substrate; height read once, after growth, ex situ;
  half the forests indented at a shared nanoindenter (child 3's assumed share). Its inputs are the
  ones a tube furnace sets: no separate preheater, no helium line, water not controlled (``CONV_FIXED``).
* Decision windows: the conventional lab plans each week's runs on the week's first staffed day from the results so
  far (a person reviews the data: one decision a week). The autonomous lab decides as soon as a batch ends.

**Policies.** ``qnipv_ei``: qNIPV (integrated posterior variance) until the switch, then log EI with local candidates
(the campaign engine's acquisition), switching after ``SWITCH_DAYS`` days of operation in either lab (2,000
autonomous runs is about 129 days at the operations rate). Since issue 72's fix (2026-12-25) each pick is optimized
over the continuous recipe space (``engine.search_batch``; in the furnace, its fixed inputs stay fixed and the
preheat follows the substrate temperature inside the score); an arm tagged ``~list`` (``auto~list``,
``conv_bo~list``) runs the old fixed candidate list on the same seeds. ``random``: random recipes, uniform over the
cell's unit cube, on the BO arms' schedule and throughput (``auto_random``, the baseline every results table shows). ``ofat``: one factor at a time around BYU's baseline
recipe (Song 2011, Moulton 2010), five levels with two replicates a sweep, the tallest level kept, the span narrowed
after each pass over the factors: a stand-in for how forests are grown by hand today.

**No stopping rule, heteroscedastic noise** (the virtual lab's input scatter makes the scatter large where the
response is steep), **seeds everywhere**: the lab's noise, the policy, the Sobol designs, torch before every fit
(the engine seeds each hyperparameter fit with ``seed + n_obs``), the inducing points and the calendar draws all
come from the arm and seed and are written to the row.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import os
import platform
import sys
import time
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import numpy as np  # noqa: E402
import torch  # noqa: E402
from scipy.stats import qmc  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CAMP = ROOT / "simulation" / "campaign"
sys.path.insert(0, str(CAMP))
import campaign as C  # noqa: E402
import engine as E  # noqa: E402
import virtual_lab as V  # noqa: E402

torch.set_num_threads(1)
OUT = HERE / "out" / "standin"

# ------------------------------------------------------------------ stand-in parameters (every one is recorded)
DAY0 = dt.date(2027, 9, 1)            # day 0: the money arrives (stand-in; child 1's facility sets the real one)
READY_DAYS = (60.0, 100.0)            # autonomous facility ready, uniform (the twin standard)
AUTO_FORESTS_PER_YEAR = 5661.0        # operations model, proposed case (PR 70 ping H)
AUTO_RATE_SD = 0.060                  # per-seed spread: 9 years in 10 between 4,989 and 6,110 (ping H)
CYCLE_REF_MIN = 65.3                  # min a run at a 10-min growth (operations; virtual_lab.OPS)
RUNS_PER_STAFFED_DAY = 3              # by hand: 2 to 4 a workday (Oliver et al. 2013, via child 3's twin/econ.py CONV)
CONV_INDENT_SHARE = 0.5               # share of forests tested by hand: 0.3 to 0.8, assumed (child 3's CONV)
CONV_FIXED = {"f_He": 0.0, "water": 10.0}   # no He line; water not set (what the gas lines carry)
CONV_TIED = {"T_p": "T_s"}                  # hot wall: the gas is heated to the furnace temperature on its way in
CONV_WATER_SCATTER = 0.60             # ln-sd of the water a furnace actually has, when it is not controlled
CONV_FIXED_BUBBLER = {"f_He": 0.0}     # arm conv_w: the same furnace with a water bubbler (child 4's policy sweeps water)
CONV_WATER_SCATTER_BUBBLER = 0.30     # ln-sd of the water a bubbler delivers: assumed, between the uncontrolled 0.60
                                      # and the cell's 0.15
SWITCH_DAYS = 129.0                   # qNIPV -> log EI after this many days of operation, both labs
OFAT_LEVELS = 5
OFAT_REPS = 2
OFAT_SPAN0 = 0.30                     # half-width of the first sweep, unit cube
OFAT_SHRINK = 0.6
OFAT_ORDER = ["T_s", "Fe", "x_C2H4", "s_H2", "t_g", "Q", "AlOx", "water", "f_He", "T_p"]   # free ones only
FOREST_UM = 50.0                      # a "forest": at least 50 um tall (the campaign's forest mask)
INDENT_MIN_UM = 20.0                  # the punch needs a forest (virtual_lab.Lab.run)
QUALITY_DAYS = [30, 61, 91, 122, 152, 182, 243, 304, 365, 456, 548, 639, 730, 913, 1095, 1278, 1461, 1643, 1826,
                2191, 2557, 2922, 3287, 3652]
YEAR = 365.25
ANIM_SEEDS = {0, 1, 2, 3}             # seeds whose model snapshots and run lists are kept for the animation
ANIM_DAYS = list(range(7, 731, 7)) + list(range(760, 3653, 30))
SLICE = ("T_s", "Fe")                 # the animation's two inputs; the others at the furnace's best recipe
SLICE_N = 41

LABS = {"autonomous": dict(kind="auto"), "conventional": dict(kind="conv")}
ARMS = {
    "auto": dict(lab="autonomous", policy="qnipv_ei"),
    "conv": dict(lab="conventional", policy="ofat"),
    "auto_ofat": dict(lab="autonomous", policy="ofat"),        # like with like: the lab's effect alone
    "conv_bo": dict(lab="conventional", policy="qnipv_ei"),    # like with like: the policy's effect alone
    "conv_w": dict(lab="conventional", policy="ofat", water="bubbler"),   # the furnace with water set
    "auto_random": dict(lab="autonomous", policy="random"),     # random search in the cell (issue 72, 2026-12-25)
}
ARM_SEED_OFFSET = {"auto": 0, "conv": 0, "auto_ofat": 0, "conv_bo": 0, "conv_w": 0, "auto_random": 0}
#                  same seed -> same noise stream, calendar draws and candidate stream in every arm
SEARCH_TAGS = {"": "optimize", "list": "list"}   # "<arm>~list": the BO arms' old fixed candidate list


def split_arm(arm: str) -> tuple:
    """"auto~list" -> ("auto", "list"); "auto" -> ("auto", "optimize") (the search a BO arm uses)."""
    base, _, tag = str(arm).partition("~")
    if base not in ARMS or tag not in SEARCH_TAGS:
        raise KeyError(f"unknown stand-in arm {arm!r}")
    return base, SEARCH_TAGS[tag]


def furnace_tie_t(fixed):
    """The furnace map of ``furnace_u`` in torch, differentiable, for the acquisition search: the fixed inputs set,
    the tied ones (the preheat) computed from their source in physical units. (b, 10) unit -> (b, 10) unit."""
    fixed_u = {}
    x = V.from_unit(np.full((1, V.D), 0.5))
    for name, val in fixed.items():
        x[0, V.NAMES.index(name)] = val
    u = V.to_unit(x)[0]
    for name in fixed:
        fixed_u[V.NAMES.index(name)] = float(u[V.NAMES.index(name)])
    ties = [(V.NAMES.index(dst), V.NAMES.index(src)) for dst, src in CONV_TIED.items()]

    def phys(uj, j):
        _, _, _, lo, hi, sc = V.DIMS[j]
        return torch.exp(math.log(lo) + uj * (math.log(hi) - math.log(lo))) if sc == "log" else lo + uj * (hi - lo)

    def unit(xj, j):
        _, _, _, lo, hi, sc = V.DIMS[j]
        return (torch.log(xj) - math.log(lo)) / (math.log(hi) - math.log(lo)) if sc == "log" else (xj - lo) / (hi - lo)

    def tie(U):
        cols = [U[..., j] for j in range(V.D)]
        for j, v in fixed_u.items():
            cols[j] = torch.full_like(U[..., j], v)
        for dst, src in ties:
            cols[dst] = unit(phys(cols[src], src), dst)
        return torch.stack(cols, -1)
    return tie


def standin_params() -> dict:
    return dict(day0=DAY0.isoformat(), ready_days=READY_DAYS, auto_forests_per_year=AUTO_FORESTS_PER_YEAR,
                auto_rate_sd=AUTO_RATE_SD, cycle_ref_min=CYCLE_REF_MIN, runs_per_staffed_day=RUNS_PER_STAFFED_DAY,
                conv_indent_share=CONV_INDENT_SHARE, conv_fixed=CONV_FIXED, conv_tied=CONV_TIED, conv_water_scatter=CONV_WATER_SCATTER,
                conv_fixed_bubbler=CONV_FIXED_BUBBLER, conv_water_scatter_bubbler=CONV_WATER_SCATTER_BUBBLER,
                switch_days=SWITCH_DAYS, ofat=dict(levels=OFAT_LEVELS, reps=OFAT_REPS, span0=OFAT_SPAN0,
                                                   shrink=OFAT_SHRINK, order=OFAT_ORDER),
                forest_um=FOREST_UM, indent_min_um=INDENT_MIN_UM)


# ------------------------------------------------------------------ calendar
def byu_holidays() -> set:
    """BYU holidays from the operations model's calendar (PR 70), repeated by month and day for later years."""
    import csv
    p = ROOT / "operations" / "data" / "byu_holidays.csv"
    md = set()
    if p.exists():
        for r in csv.DictReader(p.open()):
            d = dt.date.fromisoformat(r["date"])
            md.add((d.month, d.day))
    return md


def staffed_days(n_days: int) -> np.ndarray:
    """Day indices (from DAY0) that are staffed: Monday to Friday, not a BYU holiday."""
    hol = byu_holidays()
    out = []
    for k in range(n_days):
        d = DAY0 + dt.timedelta(days=k)
        if d.weekday() < 5 and (d.month, d.day) not in hol:
            out.append(k)
    return np.array(out, int)


# ------------------------------------------------------------------ policies
class OFAT:
    """One factor at a time around BYU's baseline: the stand-in for how forests are grown by hand."""

    def __init__(self, free: list[int], rng):
        self.c = V.to_unit(V.byu_baseline())[0].copy()
        self.free = [i for i in (V.NAMES.index(n) for n in OFAT_ORDER) if i in free]
        self.k = 0
        self.span = OFAT_SPAN0
        self.rng = rng
        self.pending = None

    def propose(self):
        i = self.free[self.k % len(self.free)]
        lv = np.clip(self.c[i] + self.span * np.linspace(-1, 1, OFAT_LEVELS), 0, 1)
        lv = np.unique(np.round(lv, 6))
        U = np.repeat(self.c[None], len(lv) * OFAT_REPS, axis=0)
        U[:, i] = np.repeat(lv, OFAT_REPS)
        self.pending = (i, lv)
        return U

    def update(self, U, y):
        """y: measured ln(H + 1) of the middle stripe at the end of growth (nan for a lost run)."""
        i, lv = self.pending
        means = []
        for v in lv:
            m = np.isclose(U[:, i], v) & np.isfinite(y)
            means.append(np.mean(y[m]) if m.any() else -np.inf)
        self.c[i] = lv[int(np.argmax(means))]
        self.k += 1
        if self.k % len(self.free) == 0:
            self.span = max(0.05, self.span * OFAT_SHRINK)


# ------------------------------------------------------------------ the conventional lab's measurements
class ConvDataset(E.Dataset):
    """One uniform film a substrate (one stripe), height read once after growth (ex situ)."""

    def add(self, U_runs, recs, indent_mask=None):
        UH, yH, UE, yE, yR, Ur, yr, runs, Uend = [], [], [], [], [], [], [], [], []
        for q, (u, rec) in enumerate(zip(U_runs, recs)):
            self.n_runs += 1
            self.cell_min += float(V.cycle_min(V.from_unit(u[None])[0, V.I_TG]))
            if rec is None:
                self.n_fault += 1
                continue
            runs.append(u)
            us = V.to_unit(rec["x_stripes"])[0]
            UH.append(us)
            yH.append(math.log(rec["H_obs"][0, -1] + 1.0))
            Uend.append(us)
            if rec["indented"][0] and (indent_mask is None or indent_mask[q]):
                UE.append(us)
                yE.append(math.log(rec["E_obs"][0]))
                yR.append(math.log(rec["R_obs"][0] / (1 - rec["R_obs"][0])))
                self.n_indent += 1
            Ur.append(us)
            yr.append(math.log(rec["rho_obs"]))
        for k, v in (("runs", runs), ("UH", UH), ("yH", yH), ("UE", UE), ("yE", yE), ("yR", yR),
                     ("Urho", Ur), ("yrho", yr), ("Uend", Uend)):
            if len(v):
                self.blocks[k].append(np.array(v))
        self.cache = {}


class OneStripe:
    """Make the virtual lab and the acquisition see one uniform stripe a coupon (the conventional lab)."""

    def __enter__(self):
        self.n = V.N_STRIPES
        V.N_STRIPES = 1
        return self

    def __exit__(self, *a):
        V.N_STRIPES = self.n


# ------------------------------------------------------------------ the furnace's settable space
def furnace_x(X, fixed=None):
    """Physical recipes (n, 10) -> what a hot-wall tube furnace actually runs (fixed and tied inputs applied)."""
    X = np.array(X, float, copy=True)
    for name, val in (CONV_FIXED if fixed is None else fixed).items():
        X[:, V.NAMES.index(name)] = val
    for name, src in CONV_TIED.items():
        X[:, V.NAMES.index(name)] = X[:, V.NAMES.index(src)]
    return X


def furnace_u(U, fixed=None):
    return V.to_unit(furnace_x(V.from_unit(U), fixed))


def furnace_test_set(n=2048, seed=778):
    """Held-out recipes a tube furnace can run (the like-with-like test set for dataset quality)."""
    U = furnace_u(qmc.Sobol(V.D, scramble=True, seed=seed).random(n))
    return U, V.Truth().targets(V.from_unit(U))


def furnace_max(cache=OUT / "furnace_max.json"):
    """The tallest forest a hot-wall furnace can grow on this truth (multi-start L-BFGS-B, as the campaign's
    true_max, over the furnace's settable inputs)."""
    if cache.exists():
        return json.loads(cache.read_text())
    from scipy.optimize import minimize
    tr = V.Truth()
    f = lambda u: -tr.targets(V.from_unit(furnace_u(np.clip(u, 0, 1)[None])))["logH"][0]
    U = furnace_u(qmc.Sobol(V.D, scramble=True, seed=1).random(2 ** 14))
    vals = tr.targets(V.from_unit(U))["logH"]
    best = None
    for i in np.argsort(-vals)[:32]:
        r = minimize(f, U[i], method="L-BFGS-B", bounds=[(0, 1)] * V.D)
        if best is None or r.fun < best.fun:
            best = r
    x = furnace_x(V.from_unit(best.x[None]))[0]
    out = dict(H_max_um=float(math.exp(-best.fun) - 1.0), x_star={n: float(v) for n, v in zip(V.NAMES, x)},
               method="multi-start L-BFGS-B from the 32 best of 16,384 Sobol points, furnace inputs applied",
               fixed=CONV_FIXED, tied=CONV_TIED)
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps(out, indent=1))
    return out


def slice_grid():
    """The animation's slice: substrate temperature against Fe thickness, the other inputs at the tallest recipe a
    hot-wall furnace can run on this truth (a region both labs can reach)."""
    fm = furnace_max()
    x0 = np.array([fm["x_star"][n] for n in V.NAMES])
    lo, hi = V.lows_highs()
    i, j = V.NAMES.index(SLICE[0]), V.NAMES.index(SLICE[1])
    a = np.linspace(0, 1, SLICE_N)
    A, Bm = np.meshgrid(a, a, indexing="xy")
    U = np.repeat(V.to_unit(x0[None]), SLICE_N * SLICE_N, axis=0)
    U[:, i] = A.ravel()
    U[:, j] = Bm.ravel()
    U = furnace_u(U)
    return U, (i, j)


# ------------------------------------------------------------------ fixes for the stall (issue 72, 2026-12-31)
class LeaderSweep(E.LeaderSweep):
    """The campaign engine's sweep beside the optimizer (simulation/campaign/engine.py ``LeaderSweep``), cycling
    through the free inputs in the cell's one-factor-at-a-time order (``OFAT_ORDER``). Why: the stand-in's tallest
    forests sit on a preheat peak about 0.1 of the range wide beside the tar cliff, which the sparse GP smooths away,
    so log EI never tests it (twin/report/out_stall/README.md)."""

    def __init__(self, free, **kw):
        super().__init__([i for i in (V.NAMES.index(n) for n in OFAT_ORDER) if i in free], **kw)


class TrustRegion:
    """A TuRBO-style box around the leader for the log-EI search (Eriksson et al. 2019): side ``L`` in the unit cube,
    doubled after ``succ`` decisions in a row that beat the best measured height, halved after ``fail`` that don't,
    restarted at ``L0`` when it falls below ``L_min``."""

    def __init__(self, L0=0.4, L_min=0.05, L_max=1.0, succ=3, fail=5):
        self.L, self.L0, self.L_min, self.L_max, self.succ_t, self.fail_t = L0, L0, L_min, L_max, succ, fail
        self.ns = self.nf = 0
        self.best = -np.inf

    def box(self, c):
        lo = np.clip(c - self.L / 2, 0, 1)
        hi = np.clip(c + self.L / 2, 0, 1)
        return lo, hi

    def update(self, y_batch):
        yb = float(np.nanmax(y_batch)) if np.isfinite(y_batch).any() else -np.inf
        if yb > self.best + 1e-3 * abs(self.best):
            self.ns, self.nf = self.ns + 1, 0
        else:
            self.ns, self.nf = 0, self.nf + 1
        self.best = max(self.best, yb)
        if self.ns >= self.succ_t:
            self.L, self.ns = min(self.L_max, 2 * self.L), 0
        if self.nf >= self.fail_t:
            self.L, self.nf = self.L / 2, 0
            if self.L < self.L_min:
                self.L = self.L0


def leader_run(model, ds):
    """The leader as a run design: the tested stripe with the highest posterior mean (``campaign.recommend``'s pick),
    with that stripe's own Fe as the run's middle stripe."""
    Ue = ds.get("Uend")
    mu = model.mean_end()
    return np.array(Ue[int(torch.argmax(mu))], float)


def top_stripes(model, ds, n):
    """The ``n`` tested stripes with the highest posterior mean (the incumbents of noisy EI)."""
    Ue = ds.get("Uend")
    mu = model.mean_end()
    order = torch.argsort(mu, descending=True)[:n].numpy()
    return np.array(Ue[order], float)


class LocalRecommend:
    """The recommendation re-read by an exact GP on the readings around the leaders (issue 72, 2026-12-31). The
    candidates are the ``k`` tested stripes with the highest sparse-GP mean and the stripes of the ``k`` tallest
    height readings; an exact GP (BoTorch ``SingleTaskGP``, its own hyperparameters, refitted each time) is fitted to
    the ``n`` readings nearest them, and the candidate with its highest posterior mean is recommended. Why: the
    sparse GP's mean lies in the span of its 384 inducing features, which miss the stand-in's narrow preheat peak
    (over 99 % of its variance there is the leftover), so even when the search tests tall forests there, the sparse
    mean stays on the plateau (twin/report/out_stall/README.md)."""

    def __init__(self, k=64, n=600, every=1, keep_last=False):
        self.k, self.n, self.every = int(k), int(n), int(every)
        self.keep_last = bool(keep_last)   # the last recommendation stays a candidate (it can drop out of the k
                                           # tallest readings as noisy plateau readings pile up, and is lost)
        self.calls, self.last = 0, None
        self.fit_s = 0.0

    def pick(self, model, ds, seed):
        Ue = ds.get("Uend")
        mu = model.mean_end().numpy()
        if len(Ue) < 4 * V.N_STRIPES:
            return int(np.argmax(mu))
        self.calls += 1
        if self.last is not None and (self.calls - 1) % self.every:
            return self.last if self.last < len(Ue) else int(np.argmax(mu))
        t0 = time.time()
        U, y = ds.arrays("H")
        top_mu = np.argsort(-mu, kind="stable")[:self.k]
        top_y = np.argsort(-y, kind="stable")[:self.k]
        # each tall reading's stripe: the tested stripe nearest it (its final reading is the stripe itself)
        near = [int(np.argmin(np.abs(Ue - U[i][None]).max(1))) for i in top_y]
        cand = np.unique(np.concatenate([top_mu, near] + ([[self.last]] if self.keep_last and self.last is not None
                                                           and self.last < len(Ue) else [])))
        C_ = Ue[cand]
        d = np.min(np.abs(U[:, None, :] - C_[None, :, :]).max(2), axis=1)
        idx = np.argsort(d, kind="stable")[:self.n]
        import gpytorch
        from botorch.fit import fit_gpytorch_mll
        from botorch.models import SingleTaskGP
        from gpytorch.mlls import ExactMarginalLogLikelihood
        with torch.random.fork_rng():
            torch.manual_seed(seed)
            X = torch.as_tensor(U[idx], dtype=torch.float64)
            Y = torch.as_tensor(y[idx], dtype=torch.float64)[:, None]
            gp = SingleTaskGP(X, Y)
            try:
                fit_gpytorch_mll(ExactMarginalLogLikelihood(gp.likelihood, gp))
            except Exception:       # a fit that fails keeps its starting hyperparameters
                pass
            gp.eval()
            with torch.no_grad(), gpytorch.settings.fast_pred_var():
                m = gp.posterior(torch.as_tensor(C_, dtype=torch.float64)).mean.squeeze(-1).numpy()
        self.last = int(cand[int(np.argmax(m))])
        self.fit_s += time.time() - t0
        return self.last


# ------------------------------------------------------------------ one campaign
def _quality(day, model, ds, Ut, tt, forest_t, Uf, tf, forest_f, frac):
    """The model's error against the hidden truth on held-out recipes, on day ``day`` (data in hand by then)."""
    r = dict(day=day, n_runs=ds.n_runs, n_obs_H=int(len(ds.get("yH"))), n_indent=ds.n_indent, rec_frac=frac)
    if model.gp is None:
        return r
    r.update(C.evaluate(model, Ut, tt, forest_t))
    f = C.evaluate(model, Uf, tf, forest_f)
    r.update({k + "_furnace": v for k, v in f.items()})
    return r


def branched_next(n_bo, until_k):
    """While rebuilding a kept row: the next decision is a replayed log-EI one (the shadow model is needed)."""
    return n_bo >= until_k


def run_arm(arm: str, seed: int, years: float, out_dir: Path = OUT, verbose=False, anim_seeds=None,
            replay=None, tag=None, stall=None) -> dict:
    """``stall`` (issue 72, 2026-12-31; None runs the arm exactly as before): a dict of the stall fixes tested in
    twin/report/stall/, applied to the log-EI phase of a BO arm: ``switch_days`` (qNIPV to log EI), ``acq`` ("ei" or
    "nei", noisy EI over the ``n_inc`` top tested stripes), ``leftover`` (False: score with the variance data can
    reduce), ``inducing`` ("top") and ``refit_obs`` (the model's inducing points and refits), ``refit_at_branch``,
    ``tr`` (a ``TrustRegion``'s options), ``sweep`` (a ``LeaderSweep``'s options plus ``share`` of each decision).
    ``replay``: dict(dir=<decision-log folder of this arm and seed>, until_k=K): the first K BO decisions take their
    runs from the log (every random number is drawn as before), so a fix branches from the logged campaign's exact
    state; ``tag`` names the row file. Rows with ``stall`` or a replay also carry ``best_tested_curve``: the noise-free
    height of the best stripe tested so far (for the report only; no policy reads it).

    Issue 72, 2026-12-31, how the cell chooses its final recipe (twin/report/recrules.py; both off by default):
    ``rec`` names the recommendation rule (``recrules.recommend``: "mean" is the default's pick, "corr", "corr_lcb",
    ...) with ``rec_opts``; with a rule the leader sweep centers on the rule's recipe. ``confirm``: dict(share=, and
    ``recrules.confirm_picks`` options): that share of each log-EI decision's runs (of each batch, from
    ``switch_days`` of operation, in the one-factor and random arms) repeats the leading recipes. The environment
    variable ``STANDIN_FULL_LOG`` (a folder) writes ``recrules.FullLog``, the data and the model's view at every
    decision, for replaying rules afterward."""
    base, search = split_arm(arm)
    spec = ARMS[base]
    lab, pol = spec["lab"], spec["policy"]
    t_start = time.time()
    s = seed + ARM_SEED_OFFSET[base]
    rng = np.random.default_rng(s)
    np.random.seed(s)
    torch.manual_seed(s)
    cal_rng = np.random.default_rng(50_000 + s)          # facility draws: ready day, rate (shared by both labs)
    ready = float(cal_rng.uniform(*READY_DAYS))
    rate = AUTO_FORESTS_PER_YEAR * float(np.clip(1.0 + AUTO_RATE_SD * cal_rng.standard_normal(), 0.75, 1.25))
    pol_rng = np.random.default_rng(70_000 + s)
    ind_rng = np.random.default_rng(80_000 + s)
    horizon = years * YEAR
    truth = V.Truth()
    Hmax = C.true_max()["H_max_um"]
    Ut, tt = C.test_set()
    forest_t = tt["H"] > FOREST_UM
    Uref = qmc.Sobol(V.D, scramble=True, seed=4242 + s).random(1024)
    conv = lab == "conventional"
    free = list(range(V.D))
    Uf, tf = furnace_test_set()
    forest_f = tf["H"] > FOREST_UM
    bubbler = spec.get("water") == "bubbler"
    fixed = CONV_FIXED_BUBBLER if bubbler else CONV_FIXED
    fix = (lambda U: furnace_u(U, fixed)) if conv else (lambda U: U)
    if conv:
        free = [i for i in range(V.D) if V.NAMES[i] not in fixed and V.NAMES[i] not in CONV_TIED]
    noise = dict(dW=CONV_WATER_SCATTER_BUBBLER if bubbler else CONV_WATER_SCATTER) if conv else None
    vlab = V.Lab(seed=10_000 + s, noise=noise, wedge=1.0 if conv else V.WEDGE)
    ds = ConvDataset() if conv else E.Dataset()
    model = E.Model(s)
    ofat = OFAT(free, pol_rng) if pol == "ofat" else None
    fx = dict(stall or {})
    diag = stall is not None or replay is not None
    n_fix0 = len(E.FIX_LOG)        # the Cholesky fix's actions during this row (engine.FIX_LOG, per process)
    until_k = int(replay["until_k"]) if replay is not None else 0
    # replay["then"] (issue 72, 2026-12-31): the decision-log folder of a fix row made from this branch; its log-EI
    # picks are replayed too, while the sweep's runs, the confirmation runs and every random number are made here as
    # the row made them, so the row's data are rebuilt exactly without its acquisition search (each decision's run
    # count is checked against that log)
    then_dir = Path(replay["then"]) if replay is not None and replay.get("then") else None
    then_meta = ([json.loads(x) for x in (then_dir / "decisions.jsonl").read_text().splitlines()]
                 if then_dir is not None else None)
    shadow = None
    if then_dir is not None and replay.get("sync_gp", True):
        import recrules as RR_
        shadow = RR_.Shadow(then_dir, E)
    mview = model                    # the model every rule reads (the shadow's view while rebuilding a kept row)
    branched = until_k == 0
    switch_days = float(fx.get("switch_days", SWITCH_DAYS))
    sweep = None
    tr = None
    loc_rec = LocalRecommend(**fx["rec_local"]) if fx.get("rec_local") is not None else None
    rec_rule = fx.get("rec")                 # None: campaign.recommend, the sparse GP's highest mean (as before)
    rec_opts = dict(fx.get("rec_opts") or {})
    conf = dict(fx["confirm"]) if fx.get("confirm") else None
    conf_share = float(conf.pop("share", 0.125)) if conf is not None else 0.0
    # ``watch``: the confirmation runs may also repeat the ``watch`` tallest stripes of the last ``watch_last`` sweep
    # runs (a narrow peak the sweep crosses is read once and ranks low in the model; this lets it earn repeats)
    conf_watch = int(conf.pop("watch", 0)) if conf is not None else 0
    conf_watch_last = int(conf.pop("watch_last", 22)) if conf is not None else 0

    def _watch():
        if not conf_watch or book is None:
            return None
        idx = np.flatnonzero(np.asarray(book.role) == 3)[-3 * conf_watch_last:]
        if not len(idx):
            return None
        y_ = np.asarray(book.yend)[idx]
        return idx[np.argsort(-y_, kind="stable")[:conf_watch]].tolist()
    book = flog = RR = None
    if not conv and (rec_rule is not None or conf is not None or os.environ.get("STANDIN_FULL_LOG")):
        import recrules as RR
        book = RR.Book()
        flog = RR.FullLog(f"{tag or arm}_y{years:g}_s{seed}")
    conf_rng = np.random.default_rng(90_000 + s)        # the confirmation runs' draws (their own stream)
    j_rec = None
    n_conf_total = 0
    rec_track = []
    n_bo = 0
    best_tested, best_tested_curve, pick_log = 0.0, [], []
    sweep_rows = 0

    def _branch():
        # the fix's model options start here (the replayed part keeps the logged campaign's model)
        if fx.get("inducing") or fx.get("refit_obs") or fx.get("fit_subset"):
            model.inducing = fx.get("inducing", "default")
            model.refit_obs = fx.get("refit_obs")
            model.fit_subset = fx.get("fit_subset", "random")
        if fx.get("refit_at_branch") and model.gp is not None:
            model.force = True
            model.update(*ds.arrays("H"), Uend=ds.get("Uend"))
    init = qmc.Sobol(V.D, scramble=True, seed=99_000 + s).random(8)[:7]
    # calendar
    n_days = int(math.ceil(horizon)) + 30
    staffed = staffed_days(n_days) if conv else None
    R = RUNS_PER_STAFFED_DAY
    win_rng = np.random.default_rng(60_000 + s)          # decision windows (people's reviews)
    auto_min_per_day = rate * CYCLE_REF_MIN / YEAR      # cell minutes of growing a day at the operations rate
    day = ready                                         # autonomous: the cell's clock
    slot = 0                                            # conventional: next free run slot (R a staffed day)
    best_curve, quality, per_run = [], [], []
    qdays = [d for d in QUALITY_DAYS if d <= horizon + 1e-9]
    hits = {}
    n_dec = 0
    acq_s = 0.0
    windows = []
    frac_prev = 0.0
    anim = seed in (ANIM_SEEDS if anim_seeds is None else anim_seeds)
    tie_t = furnace_tie_t(fixed) if conv else None
    dlog = E.DecisionLog(f"standin_{tag or arm}_y{years:g}_s{seed}")   # a fix's tag keeps its log apart
    n_picks_opt, n_picks_raw = 0, 0
    if anim:
        Us, _ = slice_grid()
        Us_t = torch.as_tensor(Us)
        adays = [d for d in ANIM_DAYS if d <= horizon + 1e-9]
        snaps, snap_days, snap_n, run_days = [], [], [], []
    cm = OneStripe() if conv else None
    if cm:
        cm.__enter__()
    try:
        while True:
            # ---- size of the next decision and when it starts
            if conv:
                if slot // R >= len(staffed) or staffed[slot // R] >= horizon:
                    break
                start_day = float(staffed[slot // R])
                B, rep = OFAT_LEVELS * OFAT_REPS, 1       # a week's runs at two a day, the same for both policies
                op_days = start_day
            else:
                if day >= horizon:
                    break
                B, rep = E.schedule(ds.n_runs)
                op_days = day - ready
            Bd = max(1, B // rep)
            t0 = time.time()
            n_cf = 0
            roles = None
            kind_now = "ofat" if ofat is not None else ("random" if pol == "random" else "init")
            if ofat is not None:
                Ub = fix(ofat.propose())
                roles = np.full(len(Ub), 5)
                B, rep = len(Ub), 1          # the sweep carries its own replicates; the schedule's 56 x 4 is not
                #                              for sweeps (before this fix the autonomous sweeps arm ran only the two
                #                              lowest levels after 11,708 runs and walked into dead recipes)
            elif pol == "random":            # random search: uniform recipes on the BO arms' schedule
                Ub = fix(rng.random((Bd, V.D)))
                roles = np.full(len(Ub), 6)
            elif ds.n_runs == 0:
                U0 = init[:Bd] if len(init) >= Bd else qmc.Sobol(V.D, scramble=True, seed=99_000 + s).random(Bd)
                Ub = fix(U0)
                roles = np.zeros(len(Ub), int)
            if conf is not None and pol in ("ofat", "random") and not conv and ds.n_runs > 0 and op_days >= switch_days:
                n_cf = max(1, int(round(conf_share * len(Ub)))) if pol == "ofat" else int(round(conf_share * len(Ub)))
                if n_cf > 0:
                    Uc, _, _ = RR.confirm_picks(mview, ds.get("Uend"), book.arrays()[0], n_cf, conf_rng, **conf)
                    Ub = np.vstack([Ub, Uc]) if pol == "ofat" else np.vstack([Ub[:len(Ub) - n_cf], Uc])
                    roles = np.concatenate([roles if pol == "ofat" else roles[:len(roles) - n_cf], np.full(n_cf, 4)])
                    B = len(Ub) if pol == "ofat" else B
            if ofat is not None or pol == "random" or ds.n_runs == 0:
                pass
            else:
                if not branched and n_bo >= until_k:
                    branched = True
                    _branch()
                elif branched and n_bo == 0 and diag:
                    _branch()
                kind = "qnipv" if op_days < (switch_days if branched else SWITCH_DAYS) else "ei"
                kind_now = kind
                Ucand = qmc.Sobol(V.D, scramble=True, seed=int(rng.integers(1 << 30))).random(E.n_candidates(Bd))
                best = None
                if kind == "ei":
                    mu = model.mean_end()
                    order = torch.argsort(mu, descending=True)[:10].numpy()
                    best = float(mu[order[0]])
                    per = 1 if conv else V.N_STRIPES
                    runs_of_best = np.repeat(ds.get("runs"), per, axis=0)[order]
                    Ucand = np.vstack([Ucand, E.local_candidates(runs_of_best, E.N_LOCAL, rng)])
                Ucand = fix(Ucand)
                n_sw = 0
                box = None
                scorer = None
                kind_q = kind
                if branched and kind == "ei" and not conv:
                    if fx.get("sweep"):
                        sw = dict(fx["sweep"])
                        share = float(sw.pop("share", 0.25))
                        if sweep is None:
                            sweep = LeaderSweep(free, **sw)
                        n_sw = int(round(share * Bd))
                    if conf is not None:
                        n_cf = int(round(conf_share * Bd))
                    if fx.get("tr") is not None:          # {} is the default trust region
                        if tr is None:
                            tr = TrustRegion(**fx["tr"])
                        lo_, hi_ = tr.box(leader_run(model, ds))
                        Ucand = lo_ + (hi_ - lo_) * Ucand
                        box = (lo_, hi_)
                    if fx.get("acq") == "nei":
                        kind_q = "nei"
                        scorer = dict(incumbents=top_stripes(model, ds, int(fx.get("n_inc", 32))))
                    if fx.get("leftover") is False:
                        scorer = dict(scorer or {}, leftover=False)
                    if fx.get("repel"):
                        scorer = dict(scorer or {}, repel=float(fx["repel"]))
                if not branched:
                    z_ = np.load(Path(replay["dir"]) / f"d{n_bo:06d}.npz", allow_pickle=False)
                    Ub, recs_ = np.array(z_["U_picks"], float), None
                    roles = np.full(len(Ub), 1 if kind == "qnipv" else 2)
                else:
                    if then_dir is not None and (shadow is None or shadow.diverged is None):
                        k_then = n_bo - until_k
                        if k_then >= len(then_meta) or then_meta[k_then]["n_runs"] != ds.n_runs:
                            raise RuntimeError(f"replay out of step at decision {k_then}: {ds.n_runs} runs here")
                        z_ = np.load(then_dir / f"d{k_then:06d}.npz", allow_pickle=False)
                        Ub, recs_ = np.array(z_["U_picks"], float), None
                        if len(Ub) != Bd - n_sw - n_cf:
                            raise RuntimeError(f"replay out of step at decision {k_then}: {len(Ub)} picks logged")
                    else:
                        Ub, recs_ = E.pick_batch(model.gp, Ucand, Bd - n_sw - n_cf, kind_q, search=search, Uref=Uref,
                                                 best=best, tie=tie_t, post=(fix if conv else None), log=dlog, box=box,
                                                 scorer=scorer,
                                                 meta=dict(arm=arm, seed=seed, day=round(op_days, 3), n_runs=ds.n_runs,
                                                           n_obs=int(len(ds.get("yH")))))
                    roles = np.full(len(Ub), 1 if kind == "qnipv" else 2)
                    if n_sw > 0:
                        if loc_rec is not None and loc_rec.last is not None:
                            lead = np.array(ds.get("Uend")[loc_rec.last], float)
                        elif rec_rule is not None and j_rec is not None:     # the sweep follows the rule's leader
                            lead = np.array(ds.get("Uend")[j_rec], float)
                        else:
                            lead = leader_run(mview, ds)
                        Ub = np.vstack([Ub, sweep.take(n_sw, lead)])
                        roles = np.concatenate([roles, np.full(n_sw, 3)])
                    if n_cf > 0:
                        Uc, _, _ = RR.confirm_picks(mview, ds.get("Uend"), book.arrays()[0], n_cf, conf_rng,
                                                    extra=_watch(), **conf)
                        if n_sw > 0:       # the sweep's rows stay last (sweep.update reads the batch's last rows)
                            Ub = np.vstack([Ub[:len(Ub) - n_sw], Uc, Ub[len(Ub) - n_sw:]])
                            roles = np.concatenate([roles[:len(roles) - n_sw], np.full(n_cf, 4), roles[len(roles) - n_sw:]])
                        else:
                            Ub = np.vstack([Ub, Uc])
                            roles = np.concatenate([roles, np.full(n_cf, 4)])
                    sweep_rows = n_sw
                    if diag and kind == "ei":
                        pick_log.append((round(op_days, 2), len(Ub), round(float(np.median(Ub[:, V.NAMES.index("T_p")])), 3),
                                         round(float(np.mean(Ub[:, V.NAMES.index("T_p")] >= 0.75)), 3), n_sw))
                n_bo += 1
                if recs_ is not None:
                    n_picks_opt += sum(r["src"] == "optimized" for r in recs_)
                    n_picks_raw += sum(r["src"] == "raw" for r in recs_)
            Ub = np.repeat(Ub, rep, axis=0)[:B]
            if roles is not None:
                roles = np.repeat(np.asarray(roles), rep)[:len(Ub)]
            n_conf_total += int(np.sum(roles == 4)) if roles is not None else 0
            sweep_rows *= rep
            acq_s += time.time() - t0
            n_dec += 1
            # ---- run the batch on the calendar
            X = V.from_unit(Ub)
            if conv:
                X = furnace_x(X, fixed)
            recs = vlab.run(X)
            if conv:
                q_day = [(slot + q) // R for q in range(len(Ub))]
                days_run = np.array([float(staffed[k]) + 1.0 if k < len(staffed) else np.inf for k in q_day])
                slot += len(Ub)
                ind_mask = ind_rng.random(len(Ub)) < CONV_INDENT_SHARE
                t_end = float(days_run[np.isfinite(days_run)].max()) if np.isfinite(days_run).any() else np.inf
                # a person reviews the results and plans the next batch: a decision window of half a day to three
                # days of calendar time; the next batch starts on the first staffed day after it
                w = float(win_rng.uniform(0.5, 3.0))
                windows.append(round(w, 3))
                nxt = int(np.searchsorted(staffed, t_end - 1.0 + w, side="left"))
                slot = max(slot, nxt * R)
            else:
                ind_mask = None
                mins = V.cycle_min(X[:, V.I_TG])
                days_run = day + np.cumsum(mins) / auto_min_per_day
                t_end = float(days_run[-1])
                day = t_end
            if anim:
                while adays and t_end > adays[0]:
                    d_ = adays.pop(0)
                    if model.gp is not None:
                        mu_, var_ = model.gp.predict(Us_t)
                        snaps.append(np.stack([mu_.numpy(), np.sqrt(np.maximum(var_.numpy(), 0))]).astype(np.float32))
                    else:
                        snaps.append(np.full((2, len(Us)), np.nan, np.float32))
                    snap_days.append(d_)
                    snap_n.append(ds.n_runs)
                run_days.extend([float(d) if np.isfinite(d) else -1.0 for d, r in zip(days_run, recs) if r is not None])
            # checkpoints that fall before this batch's results: the model as it stood
            while qdays and t_end > qdays[0]:
                quality.append(_quality(qdays.pop(0), model, ds, Ut, tt, forest_t, Uf, tf, forest_f, frac_prev))
            # per-run counters (one coupon = one forest when any stripe is 50 um or taller)
            for q, rec in enumerate(recs):
                if not np.isfinite(days_run[q]) or days_run[q] > horizon:
                    continue
                if rec is None:
                    per_run.append((days_run[q], 0, 0))
                    continue
                grown = int(float(np.max(rec["H_obs"][:, -1])) >= FOREST_UM)
                if conv:
                    tested = int(bool(rec["indented"][0]) and bool(ind_mask[q]))
                else:
                    tested = int(bool(np.any(rec["indented"])))
                per_run.append((days_run[q], grown, tested))
            if conv:
                ds.add(Ub, recs, indent_mask=ind_mask)
            else:
                n_end_before = len(ds.get("Uend"))
                ds.add(Ub, recs)
                if book is not None:
                    roles_ = roles if roles is not None else np.full(len(Ub), -1)
                    book.add(recs, roles_, np.full(len(Ub), n_dec - 1), days_run, ds.n_runs - len(Ub), truth, V)
                    flog.run_rows(Ub, roles_, np.full(len(Ub), n_dec - 1), days_run, [r is None for r in recs])
                    assert len(book.yend) == len(ds.get("Uend")), (len(book.yend), len(ds.get("Uend")), n_end_before)
            if ofat is not None:
                mid = 0 if conv else 1
                yb = np.array([math.log(r["H_obs"][mid, -1] + 1.0) if r is not None else np.nan for r in recs])
                own = roles == 5 if roles is not None else np.ones(len(Ub), bool)   # confirmation runs aren't its levels
                ofat.update(Ub[own], yb[own])
            if diag or sweep is not None or tr is not None:
                ymid = np.array([math.log(r["H_obs"][min(1, r["H_obs"].shape[0] - 1), -1] + 1.0) if r is not None
                                 else np.nan for r in recs])
                if sweep is not None and sweep_rows > 0:
                    sweep.update(Ub[-sweep_rows:], ymid[-sweep_rows:])
                if tr is not None and branched:
                    tr.update(ymid)
                if diag:
                    hs = [float(truth.targets(r["x_stripes"])["H"].max()) for r in recs if r is not None]
                    if hs:
                        best_tested = max(best_tested, max(hs) / Hmax)
                    if t_end <= horizon:
                        best_tested_curve.append((round(t_end, 3), round(best_tested, 5)))
            sweep_rows = 0
            model.update(*ds.arrays("H"), Uend=ds.get("Uend"))
            if shadow is not None and n_bo - until_k >= 0 and n_bo >= until_k and branched_next(n_bo, until_k):
                shadow.after_update(n_bo - until_k, model, ds)
                mview = shadow.view() if shadow.diverged is None else model     # parted: the row goes on by itself
            if loc_rec is not None and branched and len(ds.get("Uend")):
                j_rec = loc_rec.pick(model, ds, seed=10_000 * s + n_dec)
                frac = float(truth.targets(V.from_unit(ds.get("Uend")[j_rec][None]))["H"][0]) / Hmax
            elif rec_rule is not None and len(ds.get("Uend")) and model.gp is not None:
                j_rec, _ = RR.recommend(rec_rule, mview, ds.get("Uend"), book.arrays()[0], rec_opts)
                frac = float(truth.targets(V.from_unit(ds.get("Uend")[j_rec][None]))["H"][0]) / Hmax
            else:
                frac, _ = C.recommend(mview, ds, truth, Hmax)
            if (diag or flog is not None) and model.gp is not None and len(ds.get("Uend")):
                j_def = int(torch.argmax(mview.mean_end()))
                j_now = j_def if (rec_rule is None and loc_rec is None) or j_rec is None else int(j_rec)
                if t_end <= horizon:
                    rec_track.append([round(t_end, 3), j_now] + [round(float(v), 6) for v in ds.get("Uend")[j_now]])
                if flog is not None and flog.on():
                    f_def = float(truth.targets(V.from_unit(ds.get("Uend")[j_def][None]))["H"][0]) / Hmax
                    flog.decision(mview, ds, t_end, kind_now, len(Ub),
                                  int(np.sum(roles == 3)) if roles is not None else 0,
                                  int(np.sum(roles == 4)) if roles is not None else 0, j_def, j_now, f_def, float(frac))
            frac_prev = float(frac)
            if t_end <= horizon:
                best_curve.append((round(t_end, 3), round(float(frac), 5)))
                for pct in (5, 2, 1):
                    if str(pct) not in hits and frac >= 1 - pct / 100:
                        hits[str(pct)] = round(t_end, 3)
            if verbose and quality:
                q = quality[-1]
                print(arm, seed, q["day"], f"{time.time() - t_start:.0f}s", q["n_runs"], q.get("rmse_logH"),
                      q.get("cover90"), round(frac_prev, 3), flush=True)
        while qdays:                                     # the horizon: the model with everything in hand
            quality.append(_quality(qdays.pop(0), model, ds, Ut, tt, forest_t, Uf, tf, forest_f, frac_prev))
    finally:
        if cm:
            cm.__exit__()
    # daily counters
    per_run = np.array(per_run) if per_run else np.zeros((0, 3))
    edges = np.arange(0, int(math.ceil(horizon)) + 1)
    cnt = lambda w: np.histogram(per_run[:, 0], bins=edges, weights=w)[0] if len(per_run) else np.zeros(len(edges) - 1)
    runs_d = np.cumsum(cnt(np.ones(len(per_run)))).astype(int)
    grown_d = np.cumsum(cnt(per_run[:, 1] if len(per_run) else None)).astype(int)
    tested_d = np.cumsum(cnt(per_run[:, 2] if len(per_run) else None)).astype(int)
    by_year = {}
    for yv in (1, 2, 5, 10):
        k = int(round(yv * YEAR)) - 1
        if k < len(runs_d):
            by_year[str(yv)] = dict(runs=int(runs_d[k]), forests=int(grown_d[k]), tested=int(tested_d[k]))
    import botorch
    row = dict(
        arm=arm, lab=lab, policy=pol, seed=seed, years=years, horizon_days=horizon, ready_day=round(ready, 3),
        search=(search if pol == "qnipv_ei" else None),
        search_picks=(dict(optimized=n_picks_opt, raw=n_picks_raw) if pol == "qnipv_ei" and search != "list"
                      else None),
        water=("set by a bubbler" if bubbler else "not set") if conv else "set", conv_fixed=fixed if conv else None,
        auto_rate_forests_per_year=round(rate, 1) if not conv else None,
        n_runs=ds.n_runs, n_fault=ds.n_fault, n_indent=ds.n_indent, n_decisions=n_dec, H_max_um=Hmax,
        hits=hits, decision_windows_days=windows[:200], best_curve=best_curve, quality=quality, by_year=by_year,
        cum_week=dict(day=edges[1::7].tolist(), runs=runs_d[::7].tolist(), forests=grown_d[::7].tolist(),
                      tested=tested_d[::7].tolist()),
        seeds=dict(arm_seed=s, lab_noise=10_000 + s, policy=s, ofat=70_000 + s, indent_draw=80_000 + s,
                   calendar=50_000 + s, decision_windows=60_000 + s, sobol_scramble="from the policy Generator", init_sobol=99_000 + s,
                   reference_set=4242 + s, torch=s, botorch_fit="torch.manual_seed(seed + n_obs) before each fit",
                   inducing=s + 9173, test_set=777),
        standin=standin_params(),
        furnace_max_um=furnace_max()["H_max_um"],
        source=dict(truth="simulation/campaign/virtual_lab.py (PR 70 campaign run), stand-in for child 2",
                    policy=("simulation/campaign/engine.py acquisition (" + ("the old fixed candidate list"
                            if search == "list" else "each pick optimized, engine.search_batch") +
                            "); OFAT and random here; stand-in for child 4"),
                    facility="operations model rate and BYU calendar (PR 70 ping H), stand-in for child 1",
                    oracle="simulation/campaign/out/truth_max.json"),
        timing=dict(total_s=round(time.time() - t_start, 2), acquisition_s=round(acq_s, 2),
                    hyperfit_s=round(model.fit_s, 2)),
        versions=dict(python=platform.python_version(), numpy=np.__version__, torch=torch.__version__,
                      botorch=botorch.__version__),
    )
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    if anim:
        runs_U = ds.get("runs").astype(np.float32)
        yH = ds.get("yH")
        per = 1 if conv else V.N_STRIPES * int(np.sum(V.INSITU_FRAC * 1.0 >= 0))
        np.savez_compressed(out_dir / f"{arm}_y{years:g}_s{seed}_anim.npz", snaps=np.array(snaps, np.float32),
                            snap_days=np.array(snap_days, np.float32), snap_n=np.array(snap_n, np.int32),
                            runs_U=runs_U, run_days=np.array(run_days[:len(runs_U)], np.float32),
                            slice_U=Us.astype(np.float32))
        row["anim_file"] = f"{arm}_y{years:g}_s{seed}_anim.npz"
    if diag:
        row.update(stall=stall, replay=(None if replay is None else dict(dir=Path(replay["dir"]).name, until_k=until_k,
                                                                          then=(None if then_dir is None else then_dir.name))),
                   tag=tag, best_tested_curve=best_tested_curve, ei_picks=pick_log,
                   tr_final=(None if tr is None else dict(L=tr.L)),
                   sweep_state=(None if sweep is None else dict(passes=sweep.passes, k=sweep.k)),
                   rec_local=(None if loc_rec is None else dict(calls=loc_rec.calls, fit_s=round(loc_rec.fit_s, 1))),
                   cholesky_fix_log=[list(x) for x in E.FIX_LOG[n_fix0:]])
        if shadow is not None:
            row["shadow"] = dict(resyncs=shadow.resync, fits=shadow.n_fit, z_near=shadow.z_near,
                                 z_dmax=shadow.z_dmax, rel_b_max=shadow.rel_b_max, rel_A_max=shadow.rel_A_max,
                                 diverged=shadow.diverged)
    if diag or flog is not None:
        row.update(rec_rule=rec_rule, rec_opts=rec_opts or None,
                   confirm=(None if conf is None else dict(conf, share=conf_share, **(dict(
                       watch=conf_watch, watch_last=conf_watch_last) if conf_watch else {}))),
                   n_confirm_runs=n_conf_total,
                   rec_track=rec_track)
    if flog is not None and flog.on():
        row["full_log"] = Path(flog.save(ds, book, dict(arm=arm, seed=seed, years=years, tag=tag, stall=stall,
                                                         Hmax=Hmax, ready=ready))).name
    (out_dir / f"{tag or arm}_y{years:g}_s{seed}.json").write_text(json.dumps(row))
    return row


def _one(task):
    arm, seed, years, out_dir = task[:4]
    anim_seeds = task[4] if len(task) > 4 else None
    p = Path(out_dir) / f"{arm}_y{years:g}_s{seed}.json"
    if p.exists():
        return str(p), "skip"
    t = time.time()
    c = time.process_time()
    run_arm(arm, seed, years, Path(out_dir), anim_seeds=anim_seeds)
    return str(p), round(time.time() - t, 1), round(time.process_time() - c, 1)


def parse_seeds(s: str):
    out = []
    for part in s.split(","):
        if "-" in part:
            a, b = part.split("-")
            out += list(range(int(a), int(b) + 1))
        else:
            out.append(int(part))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--arms", default="auto,conv")
    ap.add_argument("--seeds", default="0-11")
    ap.add_argument("--years", type=float, default=5.0)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--out", default=str(OUT / "rows"))
    ap.add_argument("--verbose", action="store_true")
    ap.add_argument("--anim-seeds", default=None, help="seeds whose animation snapshots are kept (default 0-3)")
    a = ap.parse_args()
    an = None if a.anim_seeds is None else set(parse_seeds(a.anim_seeds)) if a.anim_seeds else set()
    tasks = [(arm, sd, a.years, a.out, an) for arm in a.arms.split(",") for sd in parse_seeds(a.seeds)]
    # longest first: autonomous arms before conventional ones
    tasks.sort(key=lambda t: (ARMS[split_arm(t[0])[0]]["lab"] != "autonomous", t[1]))
    if a.workers <= 1:
        for t in tasks:
            print(_one(t), flush=True)
    else:
        from multiprocessing import get_context
        with get_context("spawn").Pool(a.workers) as pool:
            for r in pool.imap_unordered(_one, tasks):
                print(r, flush=True)
