"""The CNT twin's benchmark grid: arms x seeds x horizon, the rows it makes, and the tools a compute slice needs.
Ported from byu-vcl's ``vertical-lab/twin/bench6.py`` (round 6, branch claude/twin-round6).

    python -m twin.bench status                       # every experiment: rows done and left, estimated hours
    python -m twin.bench run EXPERIMENT [--workers N] [--seeds 0-11]   # an experiment's rows, here
    python -m twin.bench ids FILE|ID ... [--slice K] [--workers N] [--hours H]   # a list of run ids (a compute
                                                      # slice); with --hours, runs not started by then are left
                                                      # for the next job (rows are atomic: a row is whole or absent)
    python -m twin.bench plan EXPERIMENT ... --name NAME [--jobs N] [--workers W] [--hours H]   # a slice plan:
                                                      # the runs packed into jobs by longest-processing-time first,
                                                      # with the code tree it was made for (twin/out/bench/plans/)
    python -m twin.bench timings [EXPERIMENT ...]     # measured seconds per row, by engine, arm and horizon
    python -m twin.bench size                         # the full grid in CPU- and GPU-hours (twin/out/bench/sizing.md)
    python -m twin.bench one ENGINE ARM SEED YEARS    # one run, printed, not kept
    python -m twin.bench smoke [YEARS]                # seed 0 of every arm of every engine, timed, rows not kept

**Engines.** A row is one replicate of one arm: ``simulate(cfg)`` runs it and returns the row. The engines:

* ``campaign70``: the campaign run's virtual lab and sparse-GP engine (simulation/campaign/ on claude/video-v3, the
  run of PR 70 comment 7660594072), used unchanged. Its arms are its policies (sobol, grid, qnipv, qnipv_cost,
  ucb, ei, hybrid) and its clock is the operations model's 5,854 tested forests a year. The adapter adds the twin's
  standards around it without editing it: each BoTorch fit runs inside ``torch.random.fork_rng()`` (the fit still
  seeds itself with the campaign's own ``seed + n``, so the rows are the campaign run's rows), the fits' seeds are
  recorded, and the row says whether anything drew from torch's global generator outside a fit.
* ``twin``: the discrete-event twin of children 1, 2 and 4 (twin/campaign.py, twin/truth_*.py, twin/policies.py),
  through ``twin_engine()``. Until those land it runs ``twin/stub.py``, a placeholder marked as such in every row.

**Rows.** One JSON line per run in ``twin/out/bench/runs/<experiment>.jsonl`` (``<experiment>.slice-<K>.jsonl`` from
a slice, ``.errors.jsonl`` for runs that raised). Every row carries its config, its result, the 1, 2 and 5-year
reports and the time to within 1, 2 and 5 % of the true maximum (where the horizon reaches), its seed record,
whether torch's global generator moved, the machine and pin (``env``, twin/repro.py), the commit and code trees
(``code``), and its timings. ``twin.repro row RUN_ID`` reruns a committed row and compares it bit for bit.

**The lab's twin standards** (issue 72): at least 12 seeds per arm (``FLOOR``; 16 in the full grid), a 5-year
horizon reported at 1, 2 and 5 years plus a decade run for the time to within 1, 2 and 5 % (``full`` runs ten years
and reads the 1, 2 and 5-year reports from the same rows, since nothing in a run depends on its horizon before the
horizon: checked by ``twin/tests/test_bench.py``), no stopping rule, heteroscedastic noise (the engines' own),
seeds set everywhere and recorded, no seed switches mid-replay.
"""
from __future__ import annotations

import os
import sys

if __package__ in (None, ""):                         # python twin/bench.py: make "twin" importable
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from twin import repro as R  # noqa: E402

R.apply()                                              # before numpy, scipy or torch load

import hashlib  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
from datetime import datetime, timezone  # noqa: E402
from pathlib import Path  # noqa: E402

from twin import checkpoint as CK  # noqa: E402  (stdlib only at import: numpy and torch load inside)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CAMPAIGN = ROOT / "simulation" / "campaign"
OUT = Path(os.environ.get("TWIN_BENCH_OUT", HERE / "out" / "bench"))
RUNS = OUT / "runs"
PLANS = OUT / "plans"
FLOOR = 12
YEAR_RUNS = 5854                     # simulation/campaign: the operations model's tested forests a year
REPORT_YEARS = (1, 2, 5, 10)
WITHIN = (1, 2, 5)                   # percent of the true maximum

C70_ARMS = ("sobol", "grid", "qnipv", "qnipv_cost", "ucb", "ei", "hybrid")
C70_OPT_ARMS = ("qnipv~opt", "qnipv_cost~opt", "ucb~opt", "ei~opt", "hybrid~opt")   # the BO arms, new search


def twin_arms() -> tuple:
    """The twin engine's arms: "<facility case>+<policy>" pairs (TWIN_ARMS below)."""
    return TWIN_ARMS


EXPERIMENTS = {
    # the runner's first grid: every arm, 12 seeds, one year (issue 72, child 5)
    "initial": dict(engine="campaign70", arms=C70_ARMS, seeds=list(range(12)), years=1.0),
    # the twin's, on the runner: the cheap arms, 12 seeds, one year. The model-based arms decide about 4,000 times a
    # year as written (5 to 8 CPU-s a decision for the sparse GPs, 10 to 250 for the exact GPs; decision_cost.py),
    # so their rows go to ORC (twin/orc/BRIEF.md): with child 4's decision window (initial_twin_window), and one
    # exact-GP arm as written to see what the window costs in quality (initial_twin_gp)
    "initial_twin": dict(engine="twin", arms="TWIN_CHEAP", seeds=list(range(12)), years=1.0),
    "initial_twin_window": dict(engine="twin", arms="TWIN_WINDOW_INITIAL", seeds=list(range(12)), years=1.0),
    "initial_twin_gp": dict(engine="twin", arms="TWIN_GP_ORC", seeds=list(range(12)), years=1.0),
    # short twin rows for the ORC smoke job: a cheap arm, an exact-GP and a sparse-GP arm with the daily plan, and the
    # manual lab, 120 days (the cell is ready on day 91 and has about 400 results by day 120, so the GPs are fitted)
    "tiny_twin": dict(engine="twin", arms=("proposed+sobol", "proposed+qnipv-w24", "proposed+sparse_qnipv-w24",
                                           "conventional+conventional"),
                      seeds=[0], years=120 / 365.25),
    # the runner's smoke rows of the other model-based arms with the daily plan (120 days, seed 0): with tiny_twin's
    # seed-0 rows, the measured cost of a plan inside the facility for every windowed arm (twin/sizing.py)
    "smoke_model": dict(engine="twin", arms=("proposed+sparse_ucb-w24", "proposed+sparse_hybrid-w24",
                                             "proposed+ucb-w24"),
                        seeds=[0], years=120 / 365.25),
    # the ORC smoke job's twin rows: tiny_twin's arms at seed 1 (seed 0's rows were made on the runner), so the
    # runner reruns rows ORC made (twin/orc/BRIEF.md, steps 2 and 6)
    "smoke_orc": dict(engine="twin", arms=("proposed+sobol", "proposed+qnipv-w24", "proposed+sparse_qnipv-w24",
                                           "conventional+conventional"),
                      seeds=[1], years=120 / 365.25),
    # calibration rows for the ORC sizing (twin/sizing.py; seed 0, on the runner): exact-GP qNIPV with the daily plan
    # to 200 days (tiny_twin's row stops at 120), and qNIPV as written, a decision at every ask, to 105 days (the
    # tier-2 plan twin-gp-asis-1y). With smoke_model's exact-GP UCB to 120 days and the seed-0 one-year rows of the
    # cheap arms (initial_twin) and of the sparse-GP arms with the daily plan (initial_twin_window), every arm the
    # ORC plans run has a row measured inside the facility
    "calib_gp": dict(engine="twin", arms=("proposed+qnipv-w24",), seeds=[0], years=200 / 365.25),
    "calib_asis": dict(engine="twin", arms=("proposed+qnipv",), seeds=[0], years=105 / 365.25),
    # the full grid: every arm, 16 seeds, ten years; the 1, 2 and 5-year reports come from the same rows
    "full": dict(engine="campaign70", arms=C70_ARMS, seeds=list(range(16)), years=10.0),
    # the twin's decade: the cheap arms and the sparse-GP arms with the window; the exact-GP arms' decade (with the
    # window) is sized in twin/out/bench/sizing.md and waits for a cheaper decision or a GPU path (DEC-674)
    "full_twin": dict(engine="twin", arms="TWIN_DECADE", seeds=list(range(16)), years=10.0),
    # tier 2 on ORC: the two exact-GP arms with the daily plan, 16 seeds, ten years (twin/orc/BRIEF.md)
    "full_twin_gp": dict(engine="twin", arms="TWIN_GP_WINDOW", seeds=list(range(16)), years=10.0),
    # short rows the determinism check reruns (twin/gpcheck.py): the GP arms of both engines
    "gpcheck": dict(engine="campaign70", arms=("qnipv", "ucb", "ei"), seeds=[0], years=400 / YEAR_RUNS),
    # the horizon check: the same runs at two horizons must agree up to the shorter one
    "horizon": dict(engine="campaign70", arms=("qnipv", "ucb"), seeds=[1], years=800 / YEAR_RUNS),
    # tiny rows for the slice and ORC tests (twin/tests/test_slices.py): seconds each
    "tiny": dict(engine="campaign70", arms=("sobol", "qnipv"), seeds=[0, 1], years=60 / YEAR_RUNS),
    # measured cost curves for sizing: one ten-year row of every arm (seed 0), timed at every checkpoint
    "scaling": dict(engine="campaign70", arms=C70_ARMS, seeds=[0], years=10.0),
    # issue 72, 2026-12-25: the two BO fixes (landed runs cleared from the pending set by request id; the acquisition
    # optimized over the continuous recipe space, twin/acqopt.py). The 24 exact-GP one-year rows with both fixes, as
    # chained 72 h jobs (twin/out/checks/acqopt/pace_both.json)
    "fix_gp_1y": dict(engine="twin", arms="TWIN_GP_WINDOW", seeds=list(range(12)), years=1.0),
    # what the runner could not redo: child 4's policy grid as loop-engine rows (the virtual lab's 17 arms with both
    # fixes and its 10 BO arms' old code on the same seeds; child 2's truth's physics-mean GP arm, new and old) ...
    "fix_loop_virtual": dict(engine="loop", arms="LOOP_VIRTUAL", seeds=list(range(12)), years=140 / YEAR_RUNS),
    "fix_loop_truth2": dict(engine="loop", arms=("truth2.pigp_qlognei", "truth2.pigp_qlognei~old"),
                            seeds=list(range(12)), years=140 / YEAR_RUNS),
    # ... and child 6's twin year, whose autonomous and like-with-like arms are the sparse-GP qNIPV-then-EI arm
    "fix_child6": dict(engine="twin", arms=("proposed+sparse_hybrid", "conventional+sparse_hybrid"),
                       seeds=list(range(16)), years=1.0),
    # each fix alone and the old code in the facility, where the pending fix acts (in the clockless loop every batch
    # lands before the next decision, so there it changes nothing): one year with the pending fix alone (~list), and
    # the old pending matching (~recipe: the new search alone; ~old: both faults) to day 120, the first weeks of
    # operation, before UCB's old code slows past what a job holds (twin/out/checks/pace)
    "fix_modes_1y": dict(engine="twin", arms=("proposed+qnipv~list-w24", "proposed+ucb~list-w24"),
                         seeds=list(range(12)), years=1.0),
    "fix_modes_120d": dict(engine="twin", arms=("proposed+qnipv~recipe-w24", "proposed+qnipv~old-w24",
                                                "proposed+ucb~recipe-w24", "proposed+ucb~old-w24"),
                           seeds=list(range(12)), years=120 / 365.25),
    # issue 72, 2026-12-25 (second run): the campaign engine's acquisition search fixed (each pick optimized over the
    # continuous recipe space, simulation/campaign/engine.py ``search_batch``; the old list is the untagged arm).
    # The engine's BO arms with the new search, as "initial" (12 seeds, a year: the log-EI year the narrated videos
    # quote) and "full" (16 seeds, ten years). Too slow for the runner; twin/orc/ENGINE_PLAN.md plans them on ORC
    "engine_opt_1y": dict(engine="campaign70", arms="C70_OPT_ARMS", seeds=list(range(12)), years=1.0),
    "engine_opt_10y": dict(engine="campaign70", arms="C70_OPT_ARMS", seeds=list(range(16)), years=10.0),
}


def arms_of(exp: dict) -> tuple:
    if isinstance(exp.get("arms"), str):                 # a named set defined below (TWIN_EXACT_GP, ...)
        return tuple(globals()[exp["arms"]])
    return tuple(exp["arms"]) if exp.get("arms") else twin_arms()


def cfgs_of(name: str, seeds=None) -> list:
    e = EXPERIMENTS[name]
    seeds = list(seeds) if seeds is not None else e["seeds"]
    return [cfg(e["engine"], a, s, e["years"]) for s in seeds for a in arms_of(e)]


def cfg(engine: str, arm: str, seed: int, years: float) -> dict:
    return dict(engine=engine, arm=arm, seed=int(seed), years=float(years))


def _years_tag(y: float, engine: str = "campaign70") -> str:
    if abs(y - round(y)) < 1e-9:
        return f"{int(round(y))}y"
    if engine == "twin":                                  # the twin's clock is calendar days
        return f"{round(y * 365.25)}d"
    return f"{round(y * YEAR_RUNS)}r"                     # the campaign run's clock is runs (5,854 a year)


def run_id(c: dict) -> str:
    short = {"campaign70": "c70", "twin": "twin", "loop": "loop"}[c["engine"]]
    return f"{short}_{c['arm']}_s{c['seed']}_{_years_tag(c['years'], c['engine'])}"


def parse_id(rid: str) -> dict:
    eng, rest = rid.split("_", 1)
    arm, s, tag = rest.rsplit("_", 2)
    years = {"y": 1.0, "d": 1 / 365.25, "r": 1 / YEAR_RUNS}[tag[-1]] * float(tag[:-1])
    return cfg({"c70": "campaign70", "twin": "twin", "loop": "loop"}[eng], arm, int(s[1:]), years)


# ------------------------------------------------------------------------------------------------------ the engines
def _campaign_modules():
    if str(CAMPAIGN) not in sys.path:
        sys.path.insert(0, str(CAMPAIGN))
    import warnings
    warnings.filterwarnings("ignore")
    import campaign as C
    import engine as E
    import virtual_lab as V
    return C, E, V


def _within(curve_years, fracs, levels=WITHIN):
    """Years until the recommendation first comes within each level (percent) of the true maximum, or None."""
    out = {}
    for p in levels:
        t = next((y for y, f in zip(curve_years, fracs) if f >= 1.0 - p / 100.0), None)
        out[f"{p}pct"] = None if t is None else round(float(t), 5)
    return out


# The campaign engine's acquisition search (issue 72, 2026-12-25): a c70 arm without a tag is the old fixed candidate
# list, as every c70 row before the fix was made (their run ids, the gpcheck rows and the ORC decade all replay);
# "<arm>~opt" optimizes each pick over the continuous recipe space (simulation/campaign/engine.py search_batch, the
# engine's default since the fix). The tag keeps the new rows' run ids apart from the committed ones.
C70_SEARCH_TAGS = {"": "list", "opt": "optimize"}


def c70_arm(arm: str) -> tuple:
    """"qnipv~opt" -> ("qnipv", "optimize"); "qnipv" -> ("qnipv", "list")."""
    base, _, tag = str(arm).partition("~")
    if tag not in C70_SEARCH_TAGS:
        raise KeyError(f"unknown c70 tag {tag!r} in {arm!r}; one of {sorted(t for t in C70_SEARCH_TAGS if t)}")
    return base, C70_SEARCH_TAGS[tag]


def _sim_campaign70(c: dict) -> dict:
    import numpy as np
    import torch

    from twin.seeding import SeedRecord, master_seed
    C, E, V = _campaign_modules()
    n_total = int(round(c["years"] * YEAR_RUNS))
    seeds = SeedRecord(master_seed(c["seed"]), arm=c["arm"])
    fit_log = []
    orig_fit = E.fit_hypers
    marks = []                                    # (elapsed s) at each checkpoint's evaluation, in order
    orig_eval = C.evaluate

    gp_hash = hashlib.sha256()
    last = {}

    def fit(X, y, seed, warm=None):               # the campaign's fit, inside a fork: torch's global generator is
        fit_log.append(int(seed))                 # restored after it, so nothing outside a fit sees it move
        with torch.random.fork_rng(devices=[]):
            out = orig_fit(X, y, seed, warm)
        # the GP state: every fit's hyperparameters as exact floats (a last-bit difference in a fit shows here
        # before it changes any decision; byu-vcl's gpcheck6 found row and log hashes alone miss it)
        ls, os_, noise, mean = out
        vals = [float(v).hex() for v in list(np.asarray(ls).reshape(-1)) + [os_, noise, mean]]
        gp_hash.update((",".join(vals) + ";").encode())
        last.update(lengthscales=[float(v) for v in np.asarray(ls).reshape(-1)], outputscale=float(os_),
                    noise=float(noise), mean=float(mean), n_points=int(len(y)))
        return out

    t0 = time.time()

    def evaluate(*a, **k):
        marks.append(round(time.time() - t0, 3))
        return orig_eval(*a, **k)

    # The campaign's SparseGP adds 1e-6 x outputscale to K(Z, Z). On the grid policy's lattice of recipes with long
    # lengthscales that is not enough (c70_grid_s0_10y failed at a checkpoint's property model: "the leading minor of
    # order 92 is not positive-definite"). Only when the factorization fails, retry with 10, 100 and 1000 times the
    # jitter, and record it: a run that never fails is the campaign run's run, bit for bit.
    orig_init = E.SparseGP.__init__
    jitter_log = []

    def init(gp, ls, os_, noise, mean, Z):
        try:
            return orig_init(gp, ls, os_, noise, mean, Z)
        except RuntimeError as e:
            if "positive-definite" not in str(e):
                raise
            last = e
        for jit in (1e-5, 1e-4, 1e-3):
            try:
                gp.ls, gp.os, gp.noise, gp.mean = torch.as_tensor(ls), float(os_), float(noise), float(mean)
                gp.Z = torch.as_tensor(Z)
                Kzz = E.matern52(gp.Z, gp.Z, gp.ls, gp.os) + jit * gp.os * torch.eye(len(gp.Z))
                gp.L = torch.linalg.cholesky(Kzz)
                M = len(gp.Z)
                gp.A, gp.b, gp.n, gp._P = torch.eye(M), torch.zeros(M), 0, None
                jitter_log.append(jit)
                return None
            except RuntimeError as e:
                last = e
        raise last

    E.fit_hypers, C.evaluate, E.SparseGP.__init__ = fit, evaluate, init
    expected = torch.Generator().manual_seed(c["seed"]).get_state()    # torch's state right after C.run seeds it
    tmp = OUT / "tmp" / f"{run_id(c)}.{os.getpid()}.json"
    try:
        policy, search = c70_arm(c["arm"])
        res = C.run(policy, c["seed"], n_total, tmp, search=search)
    finally:
        E.fit_hypers, C.evaluate, E.SparseGP.__init__ = orig_fit, orig_eval, orig_init
        tmp.unlink(missing_ok=True)
    total = time.time() - t0
    moved = not torch.equal(expected, torch.get_rng_state())
    seeds._fit_seeds = [("campaign fit (seed + n)", s) for s in fit_log]
    cps = res["checkpoints"]
    curve = res["rec_curve"]
    years = [float(V.years_from_minutes(cm)) for _, cm, _ in curve]
    fr = [f for _, _, f in curve]
    reports = {}
    for y in REPORT_YEARS:
        r = next((r for r in cps if r["n_runs"] >= y * YEAR_RUNS), None)
        if r is not None and y <= c["years"] + 1e-9:
            reports[f"{y}y"] = {k: r.get(k) for k in ("n_runs", "rmse_logH", "rmse_logH_forest", "cover90",
                                                      "cover90_forest", "rec_frac", "rmse_logE_forest",
                                                      "rmse_logrho_forest", "years_5854", "rel_err_forest_pct")}
    # the recommendation curve, kept at every decision for the first 2,000 runs and every fourth one after
    keep = [i for i, (n, _, _) in enumerate(curve) if n <= 2000 or i % 4 == 0 or i == len(curve) - 1]
    return dict(
        result=dict(H_max_um=res["H_max_um"], n_runs=res["n_runs"], checkpoints=cps,
                    rec_curve=[[curve[i][0], curve[i][1], curve[i][2]] for i in keep],
                    final_rec_frac=fr[-1] if fr else None),
        reports=reports,
        within_years=_within(years, fr),
        seeds=dict(seeds.to_dict(extra=dict(campaign=res["seeds"]))),
        gp_state=dict(fits_sha256=gp_hash.hexdigest(), n_fits=len(fit_log), last_fit=last,
                      **(dict(jitter_retries=jitter_log) if jitter_log else {})),
        torch_rng_used=moved,
        timing=dict(total_s=round(total, 2), acquisition_s=round(res["timing"]["acquisition_s"], 2),
                    hyperfit_s=round(res["timing"]["hyperfit_s"], 2), n_fits=len(fit_log),
                    checkpoint_s=[[r["n_runs"], m] for r, m in zip(cps, marks)]),
        settings=res["settings"],
        versions=res["versions"],
    )


# ------------------------------------------------------------------------------------------- the twin engine
# An arm of the twin engine is "<facility case>+<policy>": a case of child 1's twin/campaign.py CASES (``proposed``,
# the autonomous instrument; ``conventional``, Rob's group's manual hot-wall lab) and a policy of child 4's
# twin/policies.py. TWIN_ARMS is the grid's set; any case+policy pair runs with ``twin.bench one twin CASE+POLICY ...``.
TWIN_ARMS = (
    # the autonomous cell (child 1's "proposed" case) with each of child 4's policy families
    "proposed+random", "proposed+sobol", "proposed+heuristic", "proposed+tiered", "proposed+conventional",
    "proposed+qnipv", "proposed+qlognei", "proposed+ucb", "proposed+nipv_then_lognei", "proposed+mf_qnipv",
    "proposed+pigp_qlognei", "proposed+hybrid_ucb", "proposed+sparse_qnipv", "proposed+sparse_ucb",
    "proposed+sparse_hybrid",
    # Rob's group's manual hot-wall lab (the "conventional" case): its own sweeps, a grower, and the optimizer
    # (child 6's like-with-like comparison: each lab with both policies)
    "conventional+conventional", "conventional+heuristic", "conventional+nipv_then_lognei",
)
# The twin arms by cost (measured, twin/out/bench/sizing.md): exact-GP arms in the autonomous cell are the dear ones.
TWIN_EXACT_GP = tuple(a for a in TWIN_ARMS if a.split("+")[1] in (
    "qnipv", "qlognei", "ucb", "nipv_then_lognei", "mf_qnipv", "pigp_qlognei", "hybrid_ucb"))
TWIN_SPARSE = tuple(a for a in TWIN_ARMS if "+sparse_" in a)
TWIN_CHEAP = tuple(a for a in TWIN_ARMS if a not in TWIN_EXACT_GP + TWIN_SPARSE)
# Child 4's decision window (twin/policies.py, 3515aa4): the first ask in a 24 h window plans PLAN_RUNS runs, later
# asks are served from the plan. The facility asks once a result or so (4,023 asks in the measured year), so a
# model-based arm as written decides 4,023 times a year; with the window, 489 times (decision_cost.py). Arms with
# a window are named "<arm>-w24".
PLAN_RUNS = 16
TWIN_SPARSE_WINDOW = tuple(f"{a}-w24" for a in TWIN_SPARSE)
TWIN_GP_WINDOW = tuple(f"{a}-w24" for a in ("proposed+qnipv", "proposed+ucb"))
TWIN_WINDOW_INITIAL = TWIN_SPARSE_WINDOW + TWIN_GP_WINDOW
# the decade: the cheap arms as written and the sparse-GP arms with the window (as written, a sparse decade row is
# about 120 CPU-hours; twin/out/bench/sizing.md)
TWIN_DECADE = TWIN_CHEAP + TWIN_SPARSE_WINDOW
# the exact-GP arms whose one-year row fits a three-day ORC job as written (decision_cost.json, twin/sizing.py)
TWIN_GP_ORC = ("proposed+qnipv",)
# issue 72, 2026-12-25: child 4's policy grid as loop-engine rows ("<lab>.<policy>", twin/policy_loop.py): the virtual
# lab's 17 arms with both fixes, then its 10 BO arms' old code (mode tag ~old: as on main at ade0b72, same seeds)
LOOP_VIRTUAL_BASE = ("random", "sobol", "grid", "heuristic", "tiered", "tiered_mis", "conventional")
LOOP_VIRTUAL_BO = ("cost_aware", "qnipv", "qlognei", "ucb", "pigp_qlognei", "hybrid_ucb", "nipv_then_lognei",
                   "mf_qnipv", "sparse_ei", "sparse_qnipv")
LOOP_VIRTUAL = tuple(f"virtual.{a}" for a in LOOP_VIRTUAL_BASE + LOOP_VIRTUAL_BO) + tuple(
    f"virtual.{a}~old" for a in LOOP_VIRTUAL_BO)
H_YEAR = 365.25 * 24.0


def twin_engine():
    """The discrete-event twin of children 1 and 4 (twin/campaign.py run_one, twin/policies.py make)."""
    from twin import campaign as TC
    TC.ARMS = TWIN_ARMS
    return TC


class _ForkedFits:
    """Inside the block, the campaign engine's hyperparameter fits run in torch.random.fork_rng (as campaign70)."""

    def __init__(self, E, log):
        self.E, self.log, self.orig = E, log, E.fit_hypers

    def __enter__(self):
        import torch
        orig, log = self.orig, self.log

        def fit(X, y, seed, warm=None):
            log.append(int(seed))
            with torch.random.fork_rng(devices=[]):
                return orig(X, y, seed, warm)
        self.E.fit_hypers = fit
        return self

    def __exit__(self, *a):
        self.E.fit_hypers = self.orig


def _model_error(gp, Ut, yt, forest):
    """RMSE of ln(H + 1 um) on the held-out recipes (all, and forests over 50 um) and 90 % coverage: child 4's
    twin/policy_loop.py ``model_error``, copied so the bench does not import a script module."""
    import numpy as np
    mu, sd = gp.predict(Ut, noise=False)
    err = mu - yt
    z = err / np.maximum(sd, 1e-9)
    return dict(rmse=float(np.sqrt(np.mean(err ** 2))), rmse_forest=float(np.sqrt(np.mean(err[forest] ** 2))),
                cover90=float(np.mean(np.abs(z) < 1.645)))


def _gp_mean(gp, U, chunk=4000):
    """The posterior mean of child 4's ExactGP at many points, without the posterior covariance: ``gp.predict`` over
    every tested stripe builds the full n-by-n covariance (about 30 CPU-s and 6 GB at 12,000 stripes; 7 s and 1 GB
    this way). Chunks bound the cross-covariance's memory."""
    import gpytorch
    import numpy as np
    import torch
    out = []
    with torch.no_grad(), gpytorch.settings.skip_posterior_variances(True):
        for i in range(0, len(U), chunk):
            out.append(gp.model(torch.as_tensor(np.asarray(U[i:i + chunk], float))).mean.numpy())
    return np.concatenate(out) * gp.sd + gp.mu


_TEST = {}


def _test_set(truth, seed: int):
    """512 held-out recipes (scrambled Sobol, seed 777, as child 4's policy_loop.test_set) and the noise-free truth."""
    import numpy as np
    from scipy.stats import qmc

    from twin import surrogates as S
    if seed not in _TEST:
        Ut = qmc.Sobol(S.D, scramble=True, seed=777).random(512)
        H = np.asarray(truth.expected_batch(S.from_unit(Ut))["H"], float)
        _TEST[seed] = (Ut, np.log(H + 1.0), H > 50.0)
    return _TEST[seed]


def _score_twin(history, truth, years: float, seed: int, hmax: float, fit_seeds: list) -> dict:
    """Every arm's dataset scored the same way, at each report year the horizon reaches (child 4's policy_loop scoring
    on child 2's truth): an exact GP (surrogates.ExactGP, 600 points for the hyperparameters, 3,000 conditioned) on the
    final height of every stripe landed by then; its error on 512 held-out recipes against the noise-free truth (RMSE
    of ln(H + 1 um), all and forests over 50 um, 90 % coverage); and its recommendation (the tested stripe with the
    highest posterior mean), whose true height over the true maximum is ``rec_frac``. Fit seeds derive from
    (seed, 777, year), apart from the policy's streams, and each fit runs in torch.random.fork_rng."""
    import numpy as np
    import torch

    from twin import surrogates as S
    Ut, yt, forest = _test_set(truth, seed)
    out = {}
    for y in REPORT_YEARS:
        if y > years + 1e-9:
            continue
        cut = [h for h in history if h["t_result_h"] <= y * H_YEAR]
        D = S.Data().sync(cut)
        Ue, ye = D.get("Uend"), D.get("yend")
        rep = dict(n_results=len(cut), n_stripes=int(len(ye)))
        if len(ye) < 2 * S.N_STRIPES:
            out[f"{y}y"] = rep
            continue
        s = int(S.derive_seed(seed, 777, y))
        fit_seeds.append(s)
        with torch.random.fork_rng(devices=[]):
            gp = S.ExactGP(n_fit_max=600, n_cond_max=3000).fit(Ue, ye, s)
            mu = _gp_mean(gp, Ue)
            err = _model_error(gp, Ut, yt, forest)
        j = int(np.argmax(mu))
        Hrec = float(truth.expected(S.from_unit(Ue[j][None])[0])["H"])
        rep.update(rmse_logH=round(err["rmse"], 6), rmse_logH_forest=round(err["rmse_forest"], 6),
                   cover90=round(err["cover90"], 6), rec_H_um=round(Hrec, 4), rec_frac=round(Hrec / hmax, 6),
                   best_obs_H_um=round(float(np.expm1(ye.max())), 4))
        out[f"{y}y"] = rep
    return out


# ---------------------------------------------------------------------------- the true maxima (child 2's oracle)
ORACLE = OUT / "oracle_H.json"


def oracle_H(seed: int, write: bool = False) -> dict:
    """The true maximum forest height of truth seed ``seed``: child 2's ``twin.oracle.search`` (objective H, its own
    settings: 65,536 Sobol points, L-BFGS-B from the best 32, Nelder-Mead, Sobol seed 1000 + seed). Read from
    twin/out/bench/oracle_H.json (``python -m twin.bench oracle 0-15`` writes it) so every row of a seed reads the
    same number; computed in place (and not written) if the file lacks the seed."""
    d = json.loads(ORACLE.read_text()) if ORACLE.exists() else {}
    if str(seed) in d.get("seeds", {}):
        return dict(d["seeds"][str(seed)])
    from twin import oracle as O
    from twin import truth as T
    r = O.search(T.Truth(seed=seed), "H", seed=1000 + seed)
    rec = dict(H_max_um=r["max"], u_star=r["u_star"], within_um=r["within"], on_bounds=r["on_bounds"],
               seconds=r["seconds"], n_sobol=O.N_SOBOL, n_starts=O.N_STARTS, sobol_seed=1000 + seed)
    if write:
        d = json.loads(ORACLE.read_text()) if ORACLE.exists() else dict(
            note="True maximum forest height per truth seed (child 2's twin.oracle.search, objective H), computed "
                 "under the portable pin by twin.bench oracle; rows read it so every arm of a seed shares it.",
            seeds={})
        d["seeds"][str(seed)] = rec
        d["seeds"] = dict(sorted(d["seeds"].items(), key=lambda kv: int(kv[0])))
        ORACLE.parent.mkdir(parents=True, exist_ok=True)
        tmp = ORACLE.with_suffix(".tmp")
        tmp.write_text(json.dumps(d, indent=1) + "\n")
        os.replace(tmp, ORACLE)
    return rec


def _timed(pol, log: list):
    """Record (simulated day, results landed, wall s, CPU s) at each of the policy's decisions: the cost curve the
    sizing reads. The instance's ``propose`` is wrapped; nothing the policy sees or draws changes."""
    orig = pol.propose
    w0, c0 = time.time(), time.process_time()

    def propose(history, budget, rng=None):
        out = orig(history, budget, rng)
        log.append((round(float(budget.get("t_now_h", 0.0)) / 24.0, 3), len(history), round(time.time() - w0, 3),
                    round(time.process_time() - c0, 3)))
        return out
    pol.propose = propose
    return pol


def _facility_seeds(rec, pol_name, TC):
    """Child 1's seed record without what changes between identical reruns: the commit (the row's ``code`` has it)
    and the policy object's repr (its name instead)."""
    d = json.loads(json.dumps(rec, default=TC._json)) if rec else {}
    d.pop("commit", None)
    if "policy" in d:
        d["policy"] = pol_name
    return d


def _decimate(seq, n=150):
    k = max(1, math.ceil(len(seq) / n))
    return [v for i, v in enumerate(seq) if i % k == 0 or i == len(seq) - 1]


def _sim_twin(c: dict) -> dict:
    import numpy as np

    from twin import campaign as TC
    from twin import policies as P
    from twin.seeding import SeedRecord, master_seed
    case, pol_name = c["arm"].split("+", 1)
    pol_name, _, w = pol_name.partition("-w")             # "qnipv-w24": child 4's decision window of 24 h
    # "qnipv~list-w24": a mode tag (twin/policies.py MODE_TAGS) selects the old code paths on the same seeds
    window = dict(window_h=float(w), plan_runs=PLAN_RUNS) if w else {}
    seed = master_seed(c["seed"])
    try:
        from twin.truth import Truth                       # child 2's truth (INTERFACES v0.2, section 2)
        truth, truth_src = Truth(seed=seed), "twin.truth.Truth (child 2)"
        orc = oracle_H(seed)
        hmax = float(orc["H_max_um"])
    except ImportError:                                    # before child 2 lands: the campaign run's virtual lab
        from twin.stubs import StubTruth
        truth, truth_src = StubTruth(), "twin.stubs.StubTruth (virtual_lab)"
        C, E, V = _campaign_modules()
        orc = dict(H_max_um=C.true_max()["H_max_um"], source="simulation/campaign truth_max")
        hmax = float(orc["H_max_um"])
    sr = SeedRecord(seed, arm=c["arm"])
    tlog = []
    pol = P.make(pol_name, seed=c["seed"], seed_record=sr, **window)
    # checkpoints (twin/checkpoint.py) when TWIN_CKPT_DIR is set: the journal wraps the policy, resumes the row from
    # its newest checkpoint and keeps the timing log across the chain of jobs; otherwise the row runs as before
    J = CK.open_row(pol, run_id(c), c, log=_log)
    if J is None:
        pol = _timed(pol, tlog)
    expected = R.torch_rng_state()
    t0, c0 = time.time(), time.process_time()
    with CK.bound(J):
        s, f = TC.run_one(case=case, policy=pol, seed=seed, years=c["years"], truth=truth, score=True)
    t_sim, c_sim = time.time() - t0, time.process_time() - c0
    moved = R.torch_rng_used(expected)
    chain = None
    if J is not None:                                      # the chain's record, and the restored seed record
        chain = J.finish()
        tlog = J.tlog
        sr = pol.sr
    fit_seeds = []
    quality = _score_twin(f.history, truth, c["years"], seed, hmax, fit_seeds)
    t_score = time.time() - t0 - t_sim
    best = s.get("best_so_far_H_um") or []
    yrs = [t / H_YEAR for t, _ in best]
    fr = [b / hmax for _, b in best]
    reports = {}
    for k, w in (s.get("windows") or {}).items():
        prior = [f_ for y_, f_ in zip(yrs, fr) if y_ <= float(k[:-1]) + 1e-9]
        reports[k] = dict(w, **{f"model_{kk}": vv for kk, vv in (quality.get(k) or {}).items()},
                          best_tested_frac=round(prior[-1], 6) if prior else None)
    result = json.loads(json.dumps(s, default=TC._json))
    result.pop("seed_record", None)
    facility_wall = result.pop("wall_s", None)              # a timing, not a result (repro.NESTED_VOLATILE)
    result["best_so_far_H_um"] = _decimate([[round(t, 3), round(b, 4)] for t, b in best], 400)
    lab = "conventional" if TC.CASES[case].kind == "conventional" else "autonomous"
    pe = getattr(pol, "row_extra", None)            # a policy's own counters (only when it has any: rows unchanged)
    pe = pe() if callable(pe) else None
    if pe and callable(getattr(pol, "final_picks", None)):
        # issue 72, 2026-12-31: the policy's own final pick (its rule) and the highest-mean pick, scored on the truth
        # as the scorer's pick is; the scorer's reports judge the data, not the policy's recommendation rule
        fp = pol.final_picks(f.history)
        if fp:
            from twin import surrogates as S_
            for k in ("rec", "def"):
                H_ = float(truth.expected(S_.from_unit(np.asarray(fp[k + "_u"], float)[None])[0])["H"])
                fp[k + "_H_um"], fp[k + "_frac"] = round(H_, 4), round(H_ / hmax, 6)
        pe = dict(pol.row_extra(), final=fp)
    return dict(
        lab=lab, policy="ofat" if pol_name == "conventional" else pol_name, twin_policy=pol_name, case=case,
        **({"decision_window": window} if window else {}),
        **({"policy_extra": pe} if pe else {}),
        horizon_days=round(c["years"] * 365.25, 3),
        best_curve=_decimate([[round(t / 24.0, 3), round(v, 6)] for t, v in zip([t for t, _ in best], fr)], 400),
        result=result, reports=reports, within_years=_within(yrs, fr), H_max_um=hmax,
        truth=dict(source=truth_src, seed=seed, oracle=orc),
        seeds=sr.to_dict(extra=dict(facility=_facility_seeds(s.get("seed_record"), pol_name, TC),
                                    scorer_fit_seeds=fit_seeds, policy_seed_log=_seed_log(pol))),
        torch_rng_used=moved,
        timing=_timing(t0, c0, t_sim, c_sim, t_score, sr.n_fits, facility_wall, tlog, chain),
        engine_module="twin.campaign + twin.facility (child 1), twin.policies (child 4), " + truth_src,
        versions=dict(numpy=np.__version__, interfaces=s.get("interfaces"),
                      policies_interfaces=getattr(P, "INTERFACES", None)),
    )


def _timing(t0, c0, t_sim, c_sim, t_score, n_fits, facility_wall, tlog, chain) -> dict:
    """A row's timing (volatile: not in its hash). A row made in a chain of jobs (twin/checkpoint.py) costs what the
    whole chain spent on it, the re-simulations included: total_s and cpu_s are the chain's, segment_* this job's."""
    out = dict(total_s=round(time.time() - t0, 2), cpu_s=round(time.process_time() - c0, 2), sim_s=round(t_sim, 2),
               sim_cpu_s=round(c_sim, 2), score_s=round(t_score, 2), n_fits=n_fits, facility_wall_s=facility_wall,
               n_decisions=len(tlog), decisions=_decimate(tlog))
    if chain is not None:
        out.update(total_s=round(chain["cum_wall_s"] + time.time() - t0 - t_sim, 2),
                   cpu_s=round(chain["cum_cpu_s"] + time.process_time() - c0 - c_sim, 2),
                   segment_s=out["total_s"], segment_cpu_s=out["cpu_s"], checkpoints=chain)
    return out


def _seed_log(pol):
    log = getattr(pol, "seed_log", None)
    if not log:
        return None
    try:
        txt = json.dumps(log, default=str)
    except Exception:
        txt = repr(log)
    return dict(n=len(log), sha256=hashlib.sha256(txt.encode()).hexdigest(), first=json.loads(txt)[:5]
                if txt.startswith("[") else None)


def _sim_loop(c: dict) -> dict:
    """A campaign of twin/policy_loop.py, the clockless loop of child 4's policy grid (issue 72, 2026-12-25), as a
    bench row, so the grid's arms can go into an ORC plan with the twin's rows. The arm is "<lab>.<policy>" (a mode
    tag allowed: "virtual.qnipv~old"); the horizon is runs (years x YEAR_RUNS, the tag "140r"); batches of 7. The
    campaign's own record (curve, decisions, seeds, versions) is kept whole under "loop"; twin/out/checks/acqopt/
    fold_loop.py writes it back as policy_loop.py's file for twin/figures/policies_regret.py and effect.py."""
    from twin import policy_loop as PL
    lab, pol = c["arm"].split(".", 1)
    n = int(round(c["years"] * YEAR_RUNS))
    t0, c0 = time.time(), time.process_time()
    r = PL.run(pol, int(c["seed"]), n, batch=7, lab=lab)
    r.pop("code", None)                                  # the row's own "code" (R.code()) describes it
    return dict(loop=r, timing=dict(total_s=round(time.time() - t0, 2), cpu_s=round(time.process_time() - c0, 2),
                                    policy_s=round(r["timing"]["policy_s"], 2)))


ENGINES = {"campaign70": _sim_campaign70, "twin": _sim_twin, "loop": _sim_loop}


def simulate(c: dict) -> dict:
    """One row: run the config and wrap the engine's output with the run id, environment and code."""
    from twin.seeding import seed_globals
    code = R.code()                                    # the code as the run starts (and as it was imported)
    seed_globals(c["seed"])
    c0 = time.process_time()
    body = ENGINES[c["engine"]](c)
    body.setdefault("timing", {}).setdefault("cpu_s", round(time.process_time() - c0, 2))   # one thread: the work
    import resource                                    # the process's peak: the row's own under _run (a process a row)
    body["timing"]["maxrss_mb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1)
    row = dict(run_id=run_id(c), cfg=dict(c), **body)
    row["env"] = _env_short()
    row["code"] = code
    row["made_utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    row["row_sha256"] = R.row_hash(row)
    return row


_ENV = {}


def _env_short() -> dict:
    if not _ENV:
        fp = R.fingerprint()
        _ENV.update({k: fp.get(k) for k in ("python", "cpu", "cpu_vendor", "pin", "hash_pinned", "numpy", "scipy",
                                            "torch", "botorch", "gpytorch", "torch_cpu", "glibc")})
        _ENV["numpy_simd"] = (fp.get("numpy_simd") or {}).get("enabled")
        _ENV["blas"] = [f"{d['api']}:{d['arch']}:{d['threads']}" for d in fp.get("blas") or []]
        _ENV["mkl_cnr"] = (fp.get("mkl") or {}).get("cnr")
        _ENV["problems"] = R.problems(fp)
    return dict(_ENV)


# ------------------------------------------------------------------------------------------------- rows on disk
_CACHE = {}


def _lines(p: Path) -> list:
    """The rows of one file, cached by its size and modification time."""
    if not p.exists():
        return []
    st = p.stat()
    key = (str(p), st.st_size, st.st_mtime_ns)
    if key not in _CACHE:
        _CACHE[key] = [json.loads(l) for l in p.read_text().splitlines() if l.strip()]
    return _CACHE[key]


def rows(name: str | None = None) -> dict:
    """run id -> row, from every rows file of the experiment (or of all experiments)."""
    out = {}
    if not RUNS.exists():
        return out
    for p in sorted(RUNS.glob("*.jsonl")):
        if p.name.endswith(".errors.jsonl"):
            continue
        if name and not (p.name == f"{name}.jsonl" or p.name.startswith(f"{name}.slice-")):
            continue
        for r in _lines(p):
            out.setdefault(r["run_id"], r)
    return out


def find_row(rid: str, path: str | None = None) -> dict | None:
    if path:
        return next((r for r in _lines(Path(path)) if r["run_id"] == rid), None)
    return rows().get(rid)


def experiment_of(rid: str) -> str:
    for name in EXPERIMENTS:
        try:
            if any(run_id(c) == rid for c in cfgs_of(name)):
                return name
        except Exception:
            continue
    return "adhoc"


def _append(path: Path, row: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a") as fh:
        fh.write(json.dumps(row, separators=(",", ":")) + "\n")


def _safe(c):
    try:
        return simulate(c)
    except CK.Stop as e:                    # stopped at a call boundary with a checkpoint: the next job resumes it
        return dict(cfg=c, run_id=run_id(c), suspended=e.info)
    except Exception:
        import traceback
        return dict(cfg=c, run_id=run_id(c), error=traceback.format_exc()[-4000:])


def _log(*a):
    print(*a, flush=True)


def _run(todo: list, workers: int, dest, stop_at=None, log=_log) -> dict:
    """Run configs in a process pool, longest first; append each row as it lands. ``dest(cfg) -> Path``."""
    tm = timings()
    todo = sorted(todo, key=lambda c: -(est_seconds(c, tm) or 0.0))
    done, failed, left, suspended = 0, 0, [], []
    started = time.time()
    # one fresh (spawned) process a row: a row's maxrss_mb is its own peak, not the high-water mark of the rows a
    # worker made before it (twin/sizing.py _inherited), and no row inherits another's caches or allocations
    with ProcessPoolExecutor(max(1, workers), max_tasks_per_child=1) as ex:
        futs = {}
        queue = list(todo)

        def submit():
            while queue and len(futs) < max(1, workers):
                c = queue.pop(0)
                if stop_at is not None and time.time() >= stop_at:
                    left.append(c)
                    log(f"{run_id(c)}: not started (the slice's hours are up)")
                    continue
                futs[ex.submit(_safe, c)] = c

        submit()
        while futs:
            for f in as_completed(list(futs)):
                c = futs.pop(f)
                r = f.result()
                p = dest(c)
                if "suspended" in r:
                    suspended.append(r["run_id"])
                    sp = r["suspended"]
                    log(f"{r['run_id']}: suspended at day {sp.get('day')} after {sp.get('n_calls')} calls "
                        f"({sp.get('why')}); its checkpoint resumes it")
                elif "error" in r:
                    failed += 1
                    _append(p.with_name(p.name.replace(".jsonl", ".errors.jsonl")), r)
                    log(f"{r['run_id']}: FAILED {r['error'].strip().splitlines()[-1][:200]}")
                else:
                    done += 1
                    _append(p, r)
                    log(f"{r['run_id']}: row in {r['timing']['total_s']:.0f} s "
                        f"({done + failed}/{len(todo)}, {time.time() - started:.0f} s)")
                break
            submit()
    return dict(done=done, failed=failed, suspended=suspended, not_started=[run_id(c) for c in left])


def run(name: str, workers: int = 4, seeds=None) -> dict:
    have = rows(name)
    todo = [c for c in cfgs_of(name, seeds) if run_id(c) not in have]
    print(f"{name}: {len(todo)} rows to make ({len(have)} already)", flush=True)
    return _run(todo, workers, lambda c: RUNS / f"{name}.jsonl")


def run_ids(ids: list, workers: int = 4, slice_k: str | None = None, hours: float | None = None) -> dict:
    have = rows()
    todo = [parse_id(r) for r in ids if r not in have]
    stop_at = time.time() + hours * 3600.0 if hours else None
    suffix = f".slice-{slice_k}" if slice_k else ""
    print(f"{len(todo)} of {len(ids)} runs to make{f' (slice {slice_k})' if slice_k else ''}", flush=True)
    return _run(todo, workers, lambda c: RUNS / f"{experiment_of(run_id(c))}{suffix}.jsonl", stop_at=stop_at)


# ------------------------------------------------------------------------------------------- timings and sizing
def timings(names=None) -> dict:
    """(engine, arm, years) -> list of measured seconds, from every committed row."""
    out = {}
    for r in rows().values():
        c = r["cfg"]
        if names and experiment_of(r["run_id"]) not in names:
            continue
        out.setdefault((c["engine"], c["arm"], round(c["years"], 6)), []).append(r["timing"]["total_s"])
    return out


def per_year_cost(arm: str, engine: str = "campaign70", tm=None) -> dict | None:
    """Seconds of a row by horizon, from the checkpoint times of the longest rows of the arm: the measured part of
    the curve and a linear extrapolation of its last year (``size`` explains the model)."""
    tm = tm if tm is not None else timings()
    best = None
    for r in rows().values():
        c = r["cfg"]
        if c["engine"] == engine and c["arm"] == arm and r["timing"].get("checkpoint_s"):
            if best is None or c["years"] > best["cfg"]["years"]:
                best = r
    return best


def est_seconds(c: dict, tm=None) -> float | None:
    """A row's expected seconds: the mean of measured rows of the same engine, arm and horizon; else scaled from
    the longest measured horizon of the arm by the number of decisions (see ``size``); else None."""
    tm = tm if tm is not None else timings()
    k = (c["engine"], c["arm"], round(c["years"], 6))
    if tm.get(k):
        return sum(tm[k]) / len(tm[k])
    from twin import sizing
    return sizing.estimate(c, tm)


def _lpt(est: list, n: int) -> list:
    """Longest processing time first: (run id, seconds) into n bins of about equal total."""
    bins = [[0.0, []] for _ in range(n)]
    for rid, s in sorted(est, key=lambda x: -x[1]):
        b = min(bins, key=lambda x: x[0])
        b[0] += s
        b[1].append(rid)
    return bins


def plan(names: list, name: str, jobs: int | None = None, workers: int = 4, hours: float = 5.2,
         max_row_h: float | None = None) -> dict:
    """A slice plan: the experiments' runs without rows, packed into jobs of ``workers`` processes by LPT so each
    job's work fits ``hours`` of wall time (by estimate), with the code tree the estimates belong to. A run whose
    estimate exceeds ``max_row_h`` (default 90 % of ``hours``) can't finish in a job and is listed in ``too_long``
    instead (ORC runs those with a longer limit)."""
    have = rows()
    tm = timings()
    est, too_long = [], []
    max_row_h = 0.9 * hours if max_row_h is None else max_row_h
    for n in names:
        for c in cfgs_of(n):
            rid = run_id(c)
            if rid in have:
                continue
            s = est_seconds(c, tm) or 3600.0
            (too_long if s > max_row_h * 3600.0 else est).append((rid, s))
    total = sum(s for _, s in est)
    if jobs is None:
        jobs = max(1, math.ceil(total / (workers * hours * 3600.0 * 0.85)))
    bins = _lpt(est, jobs)
    p = dict(name=name, experiments=names, n_runs=len(est), est_core_h=round(total / 3600.0, 2),
             workers=workers, hours=hours, code_tree=R.code_tree(), commit=R.code()["commit"],
             made_utc=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
             too_long=[dict(run=r, est_h=round(s / 3600.0, 2)) for r, s in too_long],
             jobs=[dict(job=i, est_core_h=round(b[0] / 3600.0, 2),
                        est_wall_h=round(b[0] / 3600.0 / workers, 2),
                        max_row_h=round(max([dict(est)[r] for r in b[1]] + [0.0]) / 3600.0, 3), runs=b[1])
                   for i, b in enumerate(bins)])
    PLANS.mkdir(parents=True, exist_ok=True)
    (PLANS / f"{name}.json").write_text(json.dumps(p, indent=1) + "\n")
    return p


def status() -> str:
    have = rows()
    tm = timings()
    L = ["| Experiment | Engine | Arms | Seeds | Years | Rows | Left | Est. core-hours left |", "|---|---|---|---|---|---|---|---|"]
    for name, e in EXPERIMENTS.items():
        try:
            cs = cfgs_of(name)
        except Exception as ex:
            L.append(f"| {name} | {e['engine']} | ? | | | | | ({ex!r}) |")
            continue
        left = [c for c in cs if run_id(c) not in have]
        est = sum(est_seconds(c, tm) or 0.0 for c in left) / 3600.0
        L.append(f"| {name} | {e['engine']} | {len(arms_of(e))} | {len(e['seeds'])} | {e['years']:g} | "
                 f"{len(cs) - len(left)} | {len(left)} | {est:.1f} |")
    return "\n".join(L)


def main(argv) -> int:
    import argparse
    R.reexec_pinned("twin.bench")
    ap = argparse.ArgumentParser(prog="python -m twin.bench")
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("status")
    p = sub.add_parser("run")
    p.add_argument("experiment")
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--seeds", default=None)
    p = sub.add_parser("ids")
    p.add_argument("ids", nargs="+")
    p.add_argument("--slice", default=None)
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--hours", type=float, default=None)
    p = sub.add_parser("plan")
    p.add_argument("experiments", nargs="+")
    p.add_argument("--name", required=True)
    p.add_argument("--jobs", type=int, default=None)
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--hours", type=float, default=5.2)
    p.add_argument("--max-row-h", type=float, default=None)
    sub.add_parser("timings")
    sub.add_parser("size")
    p = sub.add_parser("oracle")
    p.add_argument("seeds", nargs="?", default="0-15")
    p = sub.add_parser("one")
    p.add_argument("engine")
    p.add_argument("arm")
    p.add_argument("seed", type=int)
    p.add_argument("years", type=float)
    a = ap.parse_args(argv)
    if a.cmd == "status" or a.cmd is None:
        print(status())
        return 0
    if a.cmd == "run":
        seeds = None
        if a.seeds:
            seeds = [int(x) for part in a.seeds.split(",") for x in
                     (range(int(part.split("-")[0]), int(part.split("-")[1]) + 1) if "-" in part else [part])]
        r = run(a.experiment, a.workers, seeds)
        print(json.dumps(r))
        return 1 if r["failed"] else 0
    if a.cmd == "ids":
        ids = []
        for x in a.ids:
            ids += Path(x).read_text().split() if Path(x).exists() else [x]
        r = run_ids(ids, a.workers, a.slice, a.hours)
        print(json.dumps(r))
        return 1 if r["failed"] else 3 if r.get("suspended") else 0      # 3: checkpointed rows to resume
    if a.cmd == "plan":
        p = plan(a.experiments, a.name, a.jobs, a.workers, a.hours, a.max_row_h)
        print(json.dumps({k: v for k, v in p.items() if k != "jobs"} | dict(n_jobs=len(p["jobs"]))))
        return 0
    if a.cmd == "timings":
        for k, v in sorted(timings().items()):
            print(k, f"n={len(v)} mean={sum(v) / len(v):.1f}s max={max(v):.1f}s")
        return 0
    if a.cmd == "oracle":
        lo, _, hi = a.seeds.partition("-")
        for sd in range(int(lo), int(hi or lo) + 1):
            r = oracle_H(sd, write=True)
            print(f"seed {sd}: H_max {r['H_max_um']:.2f} um ({r.get('seconds')} s)", flush=True)
        return 0
    if a.cmd == "size":
        from twin import sizing
        print(sizing.write())
        return 0
    if a.cmd == "one":
        try:
            r = simulate(cfg(a.engine, a.arm, a.seed, a.years))
        except CK.Stop as e:
            print(json.dumps(dict(suspended=e.info)))
            return 3
        print(json.dumps({k: r[k] for k in ("run_id", "reports", "within_years", "timing", "torch_rng_used")}))
        return 0
    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
