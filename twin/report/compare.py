"""The autonomous lab against the conventional lab: tables and statistics from the campaign rows.

    python twin/report/compare.py [--rows DIR] [--min-seeds 12]   # -> twin/report/out/summary.json, tables.md

Reads one row per arm and seed. Today the rows are the stand-in campaigns (``standin.py``, on PR 70's virtual lab);
when the twin's own grid has rows from child 1's facility, child 2's truth and child 4's policies (child 5's
``twin/bench.py``, engine ``twin``), ``load_rows`` reads those through ``from_bench`` instead. Costs come from
child 3's ``twin/econ.py`` when it has ``annual(activity)``, else from ``cost_standin.py``.

Conventions (byu-vcl's round 5 and 6 comparisons, ``like6.py``):

* Days count from day 0, the day the money arrives. The autonomous lab is ready on a day between 60 and 100.
* Time to within 5, 2 and 1 % of the true maximum: the first day the recommended recipe's true height (the
  hidden truth, never shown to the policy) is that close; a Kaplan-Meier median over seeds, censored at the horizon.
* A factor is the conventional lab's median over the autonomous lab's on the same seeds, with a 95 % paired
  bootstrap interval; ">=" is a bound when fewer than half the conventional seeds got there.
* Never fewer than 12 seeds per arm: a comparison with fewer is not made.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cost_standin as K  # noqa: E402
import stats as S  # noqa: E402

OUT = HERE / "out"
ROWS = OUT / "standin" / "rows"
YEAR = 365.25
REPORT_YEARS = (1, 2, 5)
WITHIN = (5, 2, 1)
MIN_SEEDS = 12
HEADLINE = ("auto", "conv")                  # each lab with its own policy
LIKE = [("auto", "conv_bo", "the same optimizer (qNIPV, then log EI) in both labs"),
        ("auto_ofat", "conv", "the same one-factor-at-a-time sweeps in both labs"),
        ("auto_ofat", "conv_w", "the same sweeps in both labs, water set in both")]
HEADLINE = [("auto", "conv", "each lab with its own policy"),
            ("auto", "conv_w", "each lab with its own policy, the furnace with water set")]
POLICY = [("auto", "auto_ofat", "autonomous lab: optimizer over sweeps"),
          ("conv_bo", "conv", "conventional lab: optimizer over sweeps")]
ARM_NAME = {"auto": "autonomous lab, qNIPV then log EI", "conv": "conventional lab, one factor at a time",
            "auto_ofat": "autonomous lab, one factor at a time", "conv_bo": "conventional lab, qNIPV then log EI",
            "conv_w": "conventional lab with water set (bubbler), one factor at a time"}
TWIN_POLICY_NAME = {"conventional": "one factor at a time (child 4)", "nipv_then_lognei": "qNIPV then log NEI",
                    "sparse_hybrid": "qNIPV then EI, sparse GP", "sobol": "Sobol recipes (space-filling)"}


def arm_name(s: dict, a: str) -> str:
    """An arm's name in the tables: this report's names, or from child 5's "<case>+<policy>" in twin mode."""
    tw = (s.get("twin_arm_of") or {}).get(a)
    if not tw or "+" not in tw:
        return ARM_NAME.get(a, a)
    case, pol = tw.split("+", 1)
    return ("autonomous lab, " if case == "proposed" else "conventional lab, ") + TWIN_POLICY_NAME.get(
        pol, pol.replace("_", " "))


LAB_OF = {"auto": "autonomous", "auto_ofat": "autonomous", "conv": "conventional", "conv_bo": "conventional",
          "conv_w": "conventional"}


# ------------------------------------------------------------------ rows
def load_rows(rows_dir: Path = ROWS) -> dict:
    """{arm: {seed: row}}, the longest horizon kept when an arm and seed have several."""
    A = {}
    for p in sorted(Path(rows_dir).glob("*.json")):
        r = json.loads(p.read_text())
        a = A.setdefault(r["arm"], {})
        if r["seed"] not in a or r["horizon_days"] > a[r["seed"]]["horizon_days"]:
            a[r["seed"]] = r
    return A


# Child 5's twin engine (claude/twin-repro, twin/bench.py ``_sim_twin``): "<facility case>+<policy>" arms of child 1's
# facility, child 4's policies and child 2's truth. The four that match this report's arms; the others keep their names.
TWIN_ARM = {"proposed+nipv_then_lognei": "auto", "conventional+conventional": "conv",
            "proposed+conventional": "auto_ofat", "conventional+nipv_then_lognei": "conv_bo"}
# The exact-GP arm runs on ORC only, for one year (child 5's DEC-674), so the decade grid's autonomous lab is the same
# policy on the campaign engine's inducing-point GP: qNIPV, then EI after the engine's switch (twin/policies.py
# SparseArm kind "hybrid"). It stands in for "auto" only where the exact-GP arm has no rows; the summary records it.
TWIN_AUTO_FALLBACK = "proposed+sparse_hybrid"
# The like-with-like furnace arm, conventional+nipv_then_lognei, is exact-GP too (ORC only). Its sparse-GP version
# (not in child 5's TWIN_ARMS; run here with ``twin.bench ids``, DEC-688) stands in for it the same way.
TWIN_FALLBACK = {"auto": TWIN_AUTO_FALLBACK, "conv_bo": "conventional+sparse_hybrid"}
TWIN_BASIS = ("child 5's twin engine (children 1, 2 and 4's modules) on child 2's truth. Differences from the stand-in "
              "rows: time to the optimum follows the best recipe tested so far, judged by the truth (the stand-ins "
              "follow the model's recommendation); model error is over 512 held-out recipes of all inputs at the "
              "report years only (no furnace-recipe subset); a forest is any good growth and 'tested' any indented or "
              "SEM-measured one; each seed has its own true maximum")

# Child 1's facility states (`cell_state_h`) in the groups of hours.png, in its order; a state not listed is its own
# group. Child 1's hand-run furnace logs only its working states, from the day the facility is ready.
STATE_GROUP = {
    "growth run": "growing forests",
    "before the facility is ready": "before the facility is ready",
    "closed (people's hours)": "lab closed (outside people's hours)",
    "waiting for a person (fault)": "waiting for a person after a fault",
    "waiting for a person (gas cylinder empty)": "waiting for a person after a fault",
    "repair by a person": "repairs, recovery and aborted runs",
    "automatic recovery": "repairs, recovery and aborted runs",
    "growth run (aborted by a fault)": "repairs, recovery and aborted runs",
    "no request from the policy": "waiting for the next decision",
    "planned maintenance": "maintenance, checks, gas and unloading",
    "automated self-test and leak test": "maintenance, checks, gas and unloading",
    "pump-down, bake and leak test after work": "maintenance, checks, gas and unloading",
    "gas cylinder change": "maintenance, checks, gas and unloading",
    "unload": "maintenance, checks, gas and unloading",
    "waiting for a part": "waiting for parts, coupons or the robot",
    "no coupons": "waiting for parts, coupons or the robot",
    "hotel empty, coupons in stock": "waiting for parts, coupons or the robot",
    "waiting for the robot": "waiting for parts, coupons or the robot",
}
GROUP_ORDER = ["growing forests", "before the facility is ready", "lab closed (outside people's hours)",
               "waiting for a person after a fault", "repairs, recovery and aborted runs",
               "waiting for the next decision", "maintenance, checks, gas and unloading",
               "waiting for parts, coupons or the robot"]


def state_hours(r: dict) -> dict:
    """Hours by facility state over a twin row's horizon. Child 1's furnace log starts on the ready day, so the hours
    before it are added as "before the facility is ready"; a gap over 0.1 % of the horizon is "not accounted for"."""
    res = r.get("result") or {}
    st = {k: float(v) for k, v in (res.get("cell_state_h") or {}).items()}
    if not st:
        return {}
    if "before the facility is ready" not in st and res.get("ready_day"):
        st["before the facility is ready"] = 24.0 * float(res["ready_day"])
    gap = 24.0 * float(r["horizon_days"]) - sum(st.values())
    if abs(gap) > 0.001 * 24.0 * float(r["horizon_days"]):          # rounding in the log is a few hours a year
        st["not accounted for"] = gap
    return st


def from_twin_row(r: dict) -> dict:
    """One row of child 5's twin engine in this module's fields (``load_rows``'s format)."""
    c = r["cfg"]
    res = r.get("result") or {}
    win = res.get("windows") or {}
    ks = sorted(win, key=lambda k: float(k[:-1]))
    cw = dict(day=[0.0] + [YEAR * float(k[:-1]) for k in ks],
              runs=[0] + [win[k]["results"] for k in ks],
              forests=[0] + [win[k]["forests_grown"] for k in ks],
              tested=[0] + [win[k]["forests_tested"] for k in ks])
    quality = []
    for k, rep in sorted((r.get("reports") or {}).items(), key=lambda kv: float(kv[0][:-1])):
        q = dict(day=int(round(YEAR * float(k[:-1]))), n_runs=rep.get("model_n_results"))
        for src, dst in (("model_rmse_logH", "rmse_logH"), ("model_cover90", "cover90"),
                         ("model_rmse_logH_forest", "rmse_logH_forest"), ("model_rec_frac", "rec_frac")):
            q[dst] = rep.get(src)
        quality.append(q)
    return dict(arm=TWIN_ARM.get(c["arm"], c["arm"]), twin_arm=c["arm"], lab=r.get("lab"), policy=r.get("policy"),
                seed=c["seed"], years=c["years"], horizon_days=r["horizon_days"], ready_day=res.get("ready_day"),
                H_max_um=r["H_max_um"], furnace_max_um=None, best_curve=r.get("best_curve") or [],
                quality=quality, cum_week=cw, run_id=r.get("run_id"), row_sha256=r.get("row_sha256"),
                state_h=state_hours(r), source="twin")


def from_bench(paths) -> dict:
    """{arm: {seed: row}} from child 5's bench rows (jsonl files, engine ``twin`` only; the campaign engine's rows
    have no hand-run lab). The longest horizon is kept when an arm and seed repeat."""
    A = {}
    for path in ([paths] if isinstance(paths, (str, Path)) else paths):
        if str(path).endswith(".errors.jsonl"):             # runs that raised
            continue
        for line in Path(path).read_text().splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            if r.get("cfg", {}).get("engine") != "twin" or "result" not in r or "horizon_days" not in r:
                continue
            x = from_twin_row(r)
            a = A.setdefault(x["arm"], {})
            if x["seed"] not in a or x["horizon_days"] > a[x["seed"]]["horizon_days"]:
                a[x["seed"]] = x
    for arm, alt in TWIN_FALLBACK.items():                # the decade grid: no exact-GP rows
        if arm not in A and alt in A:
            A[arm] = A.pop(alt)
            for x in A[arm].values():
                x["arm"] = arm
    return A


# ------------------------------------------------------------------ per-row quantities
def count_in_year(row, key, y) -> float | None:
    """Forests (or runs, or tested forests) in year ``y`` alone (days 365.25(y-1) to 365.25 y)."""
    cw = row["cum_week"]
    d = np.asarray(cw["day"], float)
    v = np.asarray(cw[key], float)

    def at(day):
        if day <= 0:
            return 0.0
        if day > row["horizon_days"] + 1e-6:
            return None
        j = int(np.searchsorted(d, day, side="right")) - 1
        return float(v[j]) if j >= 0 else 0.0
    a, b = at((y - 1) * YEAR), at(y * YEAR)
    if a is None or b is None:
        return None
    return b - a


def best_at(row, day, Hmax=None) -> float:
    """The recommended recipe's true height (fraction of the global maximum) on ``day``."""
    bc = row["best_curve"]
    v = 0.0
    for d, f in bc:
        if d <= day:
            v = f
        else:
            break
    return v


def time_to(row, level_frac: float):
    """(day, reached) the recommendation's true height first reaches ``level_frac`` of the global maximum."""
    for d, f in row["best_curve"]:
        if f >= level_frac - 1e-12:
            return float(d), True
    return float(row["horizon_days"]), False


def quality_at(row, day, key):
    for q in row["quality"]:
        if abs(q["day"] - day) < 0.5:
            return q.get(key)
    return None


def quality_curve(row, key):
    xs, ys = [], []
    for q in row["quality"]:
        if q.get(key) is not None:
            xs.append(q["day"])
            ys.append(q[key])
    return np.array(xs, float), np.array(ys, float)


# ------------------------------------------------------------------ tables
def _med_rng(vals, lo=0.1, hi=0.9):
    v = np.array([x for x in vals if x is not None and np.isfinite(x)], float)
    if len(v) == 0:
        return None
    return dict(median=float(np.median(v)), lo=float(np.quantile(v, lo)), hi=float(np.quantile(v, hi)), n=len(v))


def throughput(A) -> dict:
    out = {}
    for arm, seeds in A.items():
        t = {}
        for y in REPORT_YEARS:
            for key in ("runs", "forests", "tested"):
                t[f"y{y}_{key}"] = _med_rng([count_in_year(r, key, y) for r in seeds.values()])
        for key in ("runs", "forests", "tested"):
            vals = []
            for r in seeds.values():
                if r["horizon_days"] >= 5 * YEAR - 1:
                    vals.append(sum(count_in_year(r, key, y) for y in range(1, 6)) / 5.0)
            t[f"mean5_{key}"] = _med_rng(vals)
        lab = LAB_OF.get(arm) or next(iter(seeds.values())).get("lab")
        t["ready_day"] = _med_rng([r["ready_day"] for r in seeds.values()]) if lab == "autonomous" else None
        out[arm] = t
    return out


def quality(A) -> dict:
    out = {}
    for arm, seeds in A.items():
        q = {}
        for y in (0.5,) + REPORT_YEARS:
            day = {0.5: 182, 1: 365, 2: 730, 5: 1826}[y]
            for key in ("rmse_logH", "cover90", "rmse_logH_furnace", "cover90_furnace", "rel_err_forest_pct",
                        "rel_err_forest_pct_furnace", "mean_z2"):
                q[f"d{day}_{key}"] = _med_rng([quality_at(r, day, key) for r in seeds.values()], 0.25, 0.75)
        out[arm] = q
    return out


def targets(A, Hmax, Hfurn, n_boot=2000) -> dict:
    """Time to within 5, 2 and 1 % of the global maximum and of the furnace's own maximum."""
    out = {}
    levels = {f"global_{p}": 1 - p / 100 for p in WITHIN}
    if Hfurn:
        levels.update({f"furnace_{p}": (1 - p / 100) * Hfurn / Hmax for p in WITHIN})
    for arm, seeds in A.items():
        o = {}
        for name, lv in levels.items():
            tt = [time_to(r, lv) for r in seeds.values()]
            o[name] = dict(km_median=S.km_median([a for a, _ in tt], [b for _, b in tt]),
                           hit=int(sum(b for _, b in tt)), n=len(tt),
                           horizon=float(min(r["horizon_days"] for r in seeds.values())))
        for y in REPORT_YEARS:
            o[f"best_y{y}"] = _med_rng([best_at(r, y * YEAR) * r.get("H_max_um", Hmax) for r in seeds.values()
                                        if r["horizon_days"] >= y * YEAR - 1], 0.25, 0.75)
        out[arm] = o
    return out


def factors(A, Hmax, Hfurn, pairs, n_boot=2000, min_seeds=MIN_SEEDS) -> list:
    """Conventional-over-autonomous (or second-over-first) factors on paired seeds, byu-vcl's ``like6.factor``."""
    res = []
    levels = {f"global_{p}": 1 - p / 100 for p in WITHIN}
    if Hfurn:
        levels.update({f"furnace_{p}": (1 - p / 100) * Hfurn / Hmax for p in WITHIN})
    for a1, a2, what in pairs:
        if a1 not in A or a2 not in A:
            continue
        seeds = sorted(set(A[a1]) & set(A[a2]))
        hz = min(min(A[a1][s]["horizon_days"], A[a2][s]["horizon_days"]) for s in seeds) if seeds else 0
        for name, lv in levels.items():
            t1 = [time_to(A[a1][s], lv) for s in seeds]
            t2 = [time_to(A[a2][s], lv) for s in seeds]
            clip = lambda t: (min(t[0], hz), t[1] and t[0] <= hz)
            t1, t2 = [clip(t) for t in t1], [clip(t) for t in t2]
            f = S.factor([a for a, _ in t2], [b for _, b in t2], [a for a, _ in t1], [b for _, b in t1],
                         n_boot=n_boot, min_seeds=min_seeds)
            res.append(dict(first=a1, second=a2, what=what, target=name, horizon_days=hz, factor=f,
                            text=S.fmt_factor(f)))
    return res


def activity_year(A, arm, y) -> dict | None:
    """Median yearly activity of an arm in year ``y`` (runs, forests, tested), for the costs."""
    vals = {k: [count_in_year(r, k, y) for r in A[arm].values()] for k in ("runs", "forests", "tested")}
    if any(v is None for vv in vals.values() for v in vv):
        return None
    return {k: float(np.median(v)) for k, v in vals.items()}


ECON_ROOT = Path(os.environ.get("TWIN_ECON_ROOT", "/tmp/sib/econ"))   # a checkout of child 3's branch


def econ_api():
    """Child 3's ``twin/econ.py`` (``annual``, ``scale``, ``Activity``): from this tree if it has it, else from a
    checkout of ``claude/twin-econ`` at ``TWIN_ECON_ROOT``. Returns (module, provenance) or (None, None)."""
    import hashlib
    import importlib.util
    import subprocess
    for root in (HERE.parents[1], ECON_ROOT):
        f = root / "twin" / "econ.py"
        if not f.exists():
            continue
        spec = importlib.util.spec_from_file_location("twin_econ_c3", f)
        sys.path.insert(0, str(root))
        try:
            mod = importlib.util.module_from_spec(spec)
            sys.modules[spec.name] = mod                 # dataclasses look their module up while it loads
            spec.loader.exec_module(mod)
        except Exception as e:                                   # noqa: BLE001
            print("child 3's econ did not load:", e)
            continue
        finally:
            sys.path.remove(str(root))
        if not hasattr(mod, "annual") or not hasattr(mod, "scale"):
            continue
        try:
            commit = subprocess.run(["git", "-C", str(root), "rev-parse", "--short=7", "HEAD"], capture_output=True,
                                    text=True).stdout.strip()
        except Exception:                                        # noqa: BLE001
            commit = "?"
        prov = dict(path=str(f.relative_to(root)), root="this tree" if root == HERE.parents[1] else "claude/twin-econ",
                    commit=commit, sha256=hashlib.sha256(f.read_bytes()).hexdigest())
        return mod, prov
    return None, None


TASK_MAP = {"stocking": "stocking", "loading": "loading", "maintenance": "maintenance", "data review": "data_review",
            "decisions": "decisions", "hands-on": "hands_on", "other": "training"}
ROLE_MAP = {"GRA": "gra", "undergraduate": "undergrad", "staff": "staff", "PI": "pi"}


def _econ_c3(E, lab, act, year, ready_day):
    """One year of a lab priced by child 3's econ: its default activity scaled to this row's counts, and its
    calendar-driven parts and hours to the share of the year after ``ready_day``."""
    base = E.autonomous_activity() if lab == "autonomous" else E.conventional_activity()
    f = act["runs"] / max(base.runs, 1e-9)
    d0, d1 = (year - 1) * E.YEAR_D, year * E.YEAR_D        # the share of the year after the ready day
    ff = max(0.0, min(1.0, (d1 - max(d0, ready_day or 0.0)) / E.YEAR_D))
    a = E.scale(base, f, E.YEAR_D, ff)
    a.forests, a.tested = act["forests"], act["tested"]
    if lab == "conventional" and base.tested:
        a.indent_h = base.indent_h * act["tested"] / base.tested       # tests by hand follow the tested count
    L = E.build(a)
    tot = {k: list(v) for k, v in L.totals(include_capital=True).items()}
    lt = L.labor_table()
    hours = {r: {t: v[0] for t, v in d.items()} for r, d in lt.items()}
    by_role = {r: sum(d.values()) for r, d in hours.items()}
    tasks = sorted({t for d in hours.values() for t in d})
    by_task = {t: sum(hours[r].get(t, 0.0) for r in hours) for t in tasks}
    return dict(totals=tot, hours=hours, hours_by_role=by_role, hours_by_task=by_task, gra_equiv=L.gra_fte(),
                undergrad_hours=L.undergrad_hours(), lines=[ln.__dict__ for ln in L.lines],
                source="child 3's twin/econ.py (annual ledger, activity scaled to this arm's counts)")


def _econ_standin(lab, act):
    c = K.year_costs(lab, act)
    tot = {}
    for k, v in c["totals"].items():
        key = "capital" if k.startswith("capital") else k
        tot[key] = [v[0], (v[0] + v[1]) / 2, v[1]]
    hours = {ROLE_MAP[r]: {TASK_MAP[t]: h for t, h in d.items() if h} for r, d in c["hours"].items()}
    by_role = {r: sum(d.values()) for r, d in hours.items()}
    tasks = sorted({t for d in hours.values() for t in d})
    by_task = {t: sum(hours[r].get(t, 0.0) for r in hours) for t in tasks}
    return dict(totals=tot, hours=hours, hours_by_role=by_role, hours_by_task=by_task, gra_equiv=c["gra_equiv"],
                undergrad_hours=c["undergrad_hours"], lines=c["lines"], source=c["source"])


def costs(A, use_econ=True) -> dict:
    """Cost a year by category (consumables, running, labor, capital amortized and kept apart), per tested forest
    and per forest grown, at years 1, 2 and 5, with hours by role and task, priced by child 3's econ when it
    loads (else ``cost_standin.py``). Each is [low, mid, high] in US dollars."""
    out = {}
    E, prov = econ_api() if use_econ else (None, None)
    for arm in A:
        lab = LAB_OF.get(arm) or next(iter(A[arm].values())).get("lab")
        r0 = next(iter(A[arm].values()))
        # The cell waits for its facility; in the twin the hand-run lab does too (child 1's ready day), while the
        # stand-ins' furnace runs from day 0. Calendar-driven costs and hours count from that day.
        rd = (float(np.median([r["ready_day"] for r in A[arm].values()]))
              if lab == "autonomous" or r0.get("source") == "twin" else 0.0)
        o = {}
        for y in REPORT_YEARS:
            act = activity_year(A, arm, y)
            if act is None:
                continue
            c = _econ_c3(E, lab, act, y, rd) if E is not None else _econ_standin(lab, act)
            tot = c["totals"]
            run = [sum(tot[k][i] for k in ("consumables", "running", "labor")) for i in range(3)]
            withc = [run[i] + tot["capital"][i] for i in range(3)]
            per = lambda x, n: [v / n for v in x] if n else [None] * 3
            o[f"y{y}"] = dict(activity=act, totals=tot, total_without_capital=run, total_with_capital=withc,
                              per_tested=per(run, act["tested"]), per_tested_with_capital=per(withc, act["tested"]),
                              per_forest=per(run, act["forests"]), per_forest_with_capital=per(withc, act["forests"]),
                              per_tested_by_cat={k: per(v, act["tested"]) for k, v in tot.items()},
                              hours_by_role=c["hours_by_role"], hours_by_task=c["hours_by_task"], hours=c["hours"],
                              gra_equiv=c["gra_equiv"], undergrad_hours=c["undergrad_hours"], source=c["source"])
        out[arm] = o
    out["_econ"] = prov or dict(root="twin/report/cost_standin.py")
    return out


def hours(A) -> dict:
    """Instrument hours by facility state (child 5's twin rows only): per arm, the median and 10th to 90th
    percentile over seeds of each state and of each group in STATE_GROUP, the horizon's hours and the ready day."""
    out = {}
    for a, S in A.items():
        rows = [r for r in S.values() if r.get("state_h")]
        if not rows:
            continue
        states = sorted({k for r in rows for k in r["state_h"]})
        groups = sorted({STATE_GROUP.get(k, k) for k in states},
                        key=lambda g: (GROUP_ORDER.index(g) if g in GROUP_ORDER else 99, g))
        out[a] = dict(
            n=len(rows), horizon_h=float(np.median([24 * r["horizon_days"] for r in rows])),
            ready_day=_med_rng([r.get("ready_day") for r in rows]),
            states={k: _med_rng([r["state_h"].get(k, 0.0) for r in rows]) for k in states},
            groups={g: _med_rng([sum(v for k, v in r["state_h"].items() if STATE_GROUP.get(k, k) == g)
                                 for r in rows]) for g in groups})
    return out


def seed_floor(A: dict, min_seeds: int = MIN_SEEDS) -> tuple[dict, dict]:
    """The arms with at least ``min_seeds`` seeds, and {arm: seeds} for those left out. Nothing is reported for an
    arm below the floor (the twin standard: at least 12 seeds an arm, never fewer)."""
    short = {a: len(s) for a, s in A.items() if len(s) < min_seeds}
    return {a: s for a, s in A.items() if a not in short}, short


def _like_pairs(A) -> list:
    """LIKE, with the optimizer's name as the twin's sparse-GP fallbacks ran it when both labs use them."""
    tw = {a: next(iter(A[a].values())).get("twin_arm") for a in ("auto", "conv_bo") if a in A}
    if tw.get("auto") == TWIN_FALLBACK["auto"] and tw.get("conv_bo") == TWIN_FALLBACK["conv_bo"]:
        return [(a, b, d.replace("(qNIPV, then log EI)", "(qNIPV then EI, sparse GP)")) for a, b, d in LIKE]
    return LIKE


def run(rows_dir=ROWS, n_boot=2000, min_seeds=MIN_SEEDS, out=OUT, bench=None, drop=None) -> dict:
    """The summary, tables and headline table. ``bench``: child 5's twin rows (jsonl paths) instead of ``rows_dir``.
    ``drop``: {arm or twin arm: reason}, arms left out on purpose (recorded in the summary and printed in the tables)."""
    A = from_bench(bench) if bench else load_rows(rows_dir)
    drop = drop or {}
    dropped = {}
    for a in list(A):
        tw = next(iter(A[a].values())).get("twin_arm")
        why = drop.get(a) or (drop.get(tw) if tw else None)
        if why:
            dropped[tw or a] = why
            del A[a]
    A, short = seed_floor(A, min_seeds)
    if not A:
        raise SystemExit(f"no arm has {min_seeds} seeds (left out: {short})")
    any_row = next(iter(next(iter(A.values())).values()))
    Hmax = (float(np.median([r["H_max_um"] for s in A.values() for r in s.values()])) if bench
            else any_row["H_max_um"])
    Hfurn = any_row["furnace_max_um"]
    seeds = {a: sorted(s) for a, s in A.items()}
    summ = dict(
        preliminary=True,
        basis=(TWIN_BASIS + "; rows: " + ", ".join(map(str, bench if isinstance(bench, (list, tuple)) else [bench]))
               if bench else
               "stand-in campaigns (twin/report/standin.py) on PR 70's campaign virtual lab; not the ORC grid"),
        H_max_um=Hmax, furnace_max_um=Hfurn, seeds=seeds, too_few_seeds=short, min_seeds=min_seeds,
        **({"dropped": dropped} if dropped else {}),
        horizons={a: sorted({r["horizon_days"] for r in s.values()}) for a, s in A.items()},
        throughput=throughput(A), quality=quality(A), targets=targets(A, Hmax, Hfurn),
        factors_headline=factors(A, Hmax, Hfurn, HEADLINE, n_boot, min_seeds),
        factors_like=factors(A, Hmax, Hfurn, _like_pairs(A), n_boot, min_seeds),
        factors_policy=factors(A, Hmax, Hfurn, POLICY, n_boot, min_seeds),
        costs=costs(A),
        costs_standin=costs(A, use_econ=False),
        standin={a: next(iter(s.values())).get("standin") for a, s in A.items()},       # per arm: grids differ
        capital_life_years=K.LIFE_YEARS, capital_parts_usd=K.CAPITAL_PARTS, rows_dir=None if bench else str(rows_dir),
        bench=[str(x) for x in bench] if bench else None,
        twin_arm_of={a: next(iter(s.values())).get("twin_arm") for a, s in A.items()} if bench else None,
        **({"hours": H} if (H := hours(A)) else {}),
    )
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "summary.json").write_text(json.dumps(summ, indent=1, default=float))
    (out / "tables.md").write_text(tables_md(summ))
    (out / "headline.md").write_text(headline_md(summ))
    return summ


# ------------------------------------------------------------------ markdown
def _f(x, nd=0):
    if x is None:
        return "-"
    if isinstance(x, dict):
        return f"{x['median']:,.{nd}f} ({x['lo']:,.{nd}f} to {x['hi']:,.{nd}f})"
    if not math.isfinite(x):
        return "not reached"
    return f"{x:,.{nd}f}"


def _usd(r):
    if r is None or r[0] is None:
        return "-"
    lo, hi = r[0], r[-1]
    if hi < 100:
        return f"${lo:,.2f} to ${hi:,.2f}"
    return f"${lo:,.0f} to ${hi:,.0f}"


def headline_md(s) -> str:
    """The README's comparison table: the autonomous lab against each furnace, one column an arm."""
    twin = s["basis"].startswith("child 5's twin engine")
    cols = [a for a in ("auto", "conv", "conv_w") if a in s["throughput"]]
    sparse = twin and (s.get("twin_arm_of") or {}).get("auto") == TWIN_AUTO_FALLBACK
    head = ({"auto": "Autonomous lab (child 1's proposed case" + (", sparse-GP policy)" if sparse else ")"),
             "conv": "Conventional lab (child 1's conventional case)"}
            if twin else
            {"auto": "Autonomous lab", "conv": "Furnace, water not set", "conv_w": "Furnace, water set (bubbler)"})
    Hmax = s["H_max_um"]
    yc = 2 if any(s["throughput"][a].get("y2_tested") for a in cols) else 1      # one-year rows: year 1
    hz = min(min(s["horizons"][a]) for a in cols)
    best_what = "Best recipe tested, its true height" if twin else "Best recipe's true height"
    rel = lambda x: 100.0 * (math.exp(x) - 1.0)

    def cnt(a, k):
        d = s["throughput"][a].get(k)
        return f"{d['median']:,.0f} ({d['lo']:,.0f} to {d['hi']:,.0f})" if d else "-"

    def err(a, k):
        d = s["quality"][a].get(k)
        return f"{rel(d['median']):,.0f} % ({rel(d['lo']):,.0f} to {rel(d['hi']):,.0f})" if d else "-"

    def cov(a, k):
        d = s["quality"][a].get(k)
        return f"{100 * d['median']:.0f} %" if d else "-"

    def hit(a, k):
        d = s["targets"][a].get(k)
        if not d:
            return "-"
        m = d["km_median"]
        when = f"day {m:,.0f}" if math.isfinite(m) else "median not reached"
        return f"{d['hit']} of {d['n']} ({when})"

    def best(a, y):
        d = s["targets"][a].get(f"best_y{y}")
        return f"{d['median']:,.0f} µm ({100 * d['median'] / Hmax:.0f} %)" if d else "-"

    def money(a, k, y=2):
        c = s["costs"].get(a, {}).get(f"y{y}")
        if not c:
            return "-"
        lo, mid, hi = c["totals"][k]
        return f"${mid / 1000:,.1f}k (${lo / 1000:,.1f}k to ${hi / 1000:,.1f}k)"

    def per(a, k, y=2):
        c = s["costs"].get(a, {}).get(f"y{y}")
        if not c:
            return "-"
        lo, mid, hi = c[k]
        return f"${mid:,.0f} (${lo:,.0f} to ${hi:,.0f})"

    def labor(a, y=2):
        c = s["costs"].get(a, {}).get(f"y{y}")
        return f"{c['gra_equiv']:.2f} GRA-equivalents; {c['undergrad_hours']:,.0f} undergraduate h" if c else "-"

    rows = [
        (f"Forests grown, year {yc}", lambda a: cnt(a, f"y{yc}_forests")),
        (f"Tested forests, year {yc}", lambda a: cnt(a, f"y{yc}_tested")),
        ("Model error on held-out furnace recipes, day 365", lambda a: err(a, "d365_rmse_logH_furnace")),
        ("the same, year 5", lambda a: err(a, "d1826_rmse_logH_furnace")),
        ("Model error over all inputs, day 365" if twin else "Model error over all ten inputs, day 365",
         lambda a: err(a, "d365_rmse_logH")),
        ("Truths inside the 90 % interval (all inputs), day 365", lambda a: cov(a, "d365_cover90")) if twin else None,
        ("Truths inside the 90 % interval (furnace recipes), day 365 and year 5",
         lambda a: cov(a, "d365_cover90_furnace") + " and " + cov(a, "d1826_cover90_furnace")),
        (f"Seeds within 5 % of the true maximum ({Hmax:,.0f} µm{', median over seeds' if twin else ''}) in "
         + ("one year" if round(hz / YEAR) == 1 else f"{hz / YEAR:.0f} years"), lambda a: hit(a, "global_5")),
        ("within 2 %", lambda a: hit(a, "global_2")),
        ("within 1 %", lambda a: hit(a, "global_1")),
        (f"{best_what}, year 1", lambda a: best(a, 1)),
        (f"{best_what}, year 5", lambda a: best(a, 5)),
        (f"Year {yc} cost, consumables (midpoint, range)", lambda a: money(a, "consumables", yc)),
        ("running (power, cooling, exhaust, cylinders)", lambda a: money(a, "running", yc)),
        ("labor", lambda a: money(a, "labor", yc)),
        ("capital, amortized over 7 years, kept apart", lambda a: money(a, "capital", yc)),
        ("Per tested forest, without capital", lambda a: per(a, "per_tested", yc)),
        ("Per tested forest, with capital", lambda a: per(a, "per_tested_with_capital", yc)),
        (f"Labor, year {yc}", lambda a: labor(a, yc)),
    ]
    L = ["| Measure | " + " | ".join(head[a] for a in cols) + " |", "|---" * (len(cols) + 1) + "|"]
    for row in rows:
        if row is None:
            continue
        name, f = row
        cells = [f(a) for a in cols]
        if all(c in ("-", "- and -") for c in cells):       # a measure these rows don't have
            continue
        L.append(f"| {name} | " + " | ".join(cells) + " |")
    return "\n".join(L) + "\n"


def tables_md(s) -> str:
    twin = s["basis"].startswith("child 5's twin engine")
    fm = s.get("furnace_max_um")
    L = ["# Twin report tables (preliminary: " + ("child 5's twin engine" if twin else
                                                 "stand-in campaigns, not the ORC grid") + ")", "",
         f"Made by `python twin/report/compare.py` from {s['basis']}. Seeds per arm: "
         + ", ".join(f"{a} {len(v)}" for a, v in s["seeds"].items())
         + (f". True maximum {s['H_max_um']:,.0f} um" + (" (median over the seeds' truths)" if twin else ""))
         + (f"; the hot-wall furnace's own maximum {fm:,.0f} um." if fm else "; no furnace maximum is known.")
         + (f" The autonomous lab's arm here is {TWIN_AUTO_FALLBACK} (qNIPV, then EI, on the campaign engine's "
            "inducing-point GP): the exact-GP arm runs on ORC for one year only (child 5's DEC-674)."
            if twin and (s.get("twin_arm_of") or {}).get("auto") == TWIN_AUTO_FALLBACK else "")
         + (f" The furnace-with-optimizer arm here is {TWIN_FALLBACK['conv_bo']}, the same sparse-GP policy as the "
            "cell's (child 5's conventional+nipv_then_lognei is exact-GP and runs on ORC; DEC-688)."
            if twin and (s.get("twin_arm_of") or {}).get("conv_bo") == TWIN_FALLBACK["conv_bo"] else "")
         + (" Left out for having fewer than " + str(s.get("min_seeds", MIN_SEEDS)) + " seeds: "
            + ", ".join(f"{a} ({n})" for a, n in s["too_few_seeds"].items()) + "." if s.get("too_few_seeds") else "")
         + (" Left out on purpose: " + "; ".join(f"{a} ({why})" for a, why in s["dropped"].items()) + "."
            if s.get("dropped") else ""),
         ""]
    L += ["## 1. Throughput (median over seeds, 10th to 90th percentile)", "",
          "| Arm | Year 1 forests | Year 1 tested | Year 2 forests | Year 2 tested | Year 5 forests | Year 5 tested |",
          "|---|---|---|---|---|---|---|"]
    for a, t in s["throughput"].items():
        L.append(f"| {arm_name(s, a)} | " + " | ".join(_f(t.get(f"y{y}_{k}")) for y in REPORT_YEARS
                                                            for k in ("forests", "tested")) + " |")
    L += ["", "## 2. Dataset quality: model error against the hidden truth (median, interquartile range)", "",
          ("RMSE of ln(height + 1 um) on child 5's 512 held-out recipes over all inputs, from one exact GP fitted to "
           "each arm's data at the report years (child 5's scorer); no furnace-recipe set. Coverage: share of "
           "held-out truths inside the 90 % interval (0.90 is calibrated)." if twin else
           "RMSE of ln(height + 1 um) on 2,048 held-out recipes. *All recipes*: the whole 10-input space. *Furnace "
           "recipes*: recipes a hot-wall tube furnace can run (no He, water not set, gas heated with the substrate), "
           "the like-with-like test set. Coverage: share of held-out truths inside the 90 % interval (0.90 is "
           "calibrated)."), "",
          "| Arm | Day 182 all | Day 365 all | Day 730 all | Day 1826 all | Day 365 furnace | Day 1826 furnace | Coverage day 365 | Coverage day 1826 |",
          "|---|---|---|---|---|---|---|---|---|"]
    for a, q in s["quality"].items():
        L.append(f"| {arm_name(s, a)} | " + " | ".join(
            _f(q.get(k), 2) for k in ("d182_rmse_logH", "d365_rmse_logH", "d730_rmse_logH", "d1826_rmse_logH",
                                      "d365_rmse_logH_furnace", "d1826_rmse_logH_furnace", "d365_cover90",
                                      "d1826_cover90")) + " |")
    L += ["", "## 3. Time to the optimum (Kaplan-Meier median day; seeds that got there)", "",
          "| Arm | Within 5 % of the true max | 2 % | 1 % | Within 5 % of the furnace max | 2 % | 1 % | Best at year 1 (um) | year 5 |",
          "|---|---|---|---|---|---|---|---|---|"]
    for a, o in s["targets"].items():
        cells = []
        for k in ("global_5", "global_2", "global_1", "furnace_5", "furnace_2", "furnace_1"):
            v = o.get(k)
            if v is None:
                cells.append("-")
                continue
            m = v["km_median"]
            cells.append((f"day {m:,.0f}" if math.isfinite(m) else f"> day {v['horizon']:,.0f}")
                         + f"; {v['hit']}/{v['n']}")
        L.append(f"| {arm_name(s, a)} | " + " | ".join(cells) + f" | {_f(o.get('best_y1'))} | {_f(o.get('best_y5'))} |")
    for title, key in (("Each lab with its own policy (conventional over autonomous)", "factors_headline"),
                       ("Like with like: the same policy in both labs (conventional over autonomous)", "factors_like"),
                       ("The policy's effect within a lab (sweeps over optimizer)", "factors_policy")):
        L += ["", f"### {title}", "", "| Pair | Target | Factor (95 % interval); seeds there, first vs second |",
              "|---|---|---|"]
        for f in s[key]:
            L.append(f"| {f['what']} | {f['target'].replace('_', ', within ')} % | {f['text']} |")
    src = s["costs"].get("_econ", {})
    L += ["", "## 4. Cost by category, a year and per tested forest (low to high; capital amortized, apart)", "",
          "Priced by " + (f"child 3's `twin/econ.py` ({src.get('root')} at {src.get('commit')})" if src.get("commit")
                          else "the stand-in `cost_standin.py`") + ", each lab's activity scaled to its arm's counts."
          + (" Calendar-driven parts and hours count from each lab's ready day: in the twin the hand-run lab waits "
             "for the facility too." if twin else ""),
          ""]
    L += ["| Arm | Year | Consumables | Running | Labor | Capital (amortized) | Per tested forest, no capital | with capital | GRA equivalents | Undergraduate h |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for a, o in s["costs"].items():
        if a.startswith("_"):
            continue
        for y in REPORT_YEARS:
            c = o.get(f"y{y}")
            if not c:
                continue
            t = c["totals"]
            L.append(f"| {arm_name(s, a)} | {y} | {_usd(t.get('consumables'))} | {_usd(t.get('running'))} | "
                     f"{_usd(t.get('labor'))} | {_usd(t.get('capital'))} | {_usd(c['per_tested'])} | "
                     f"{_usd(c['per_tested_with_capital'])} | {c['gra_equiv']:.2f} | {c['undergrad_hours']:,.0f} |")
    H = s.get("hours") or {}
    if H:
        arms = list(H)
        L += ["", "## 5. Where the instrument's hours go (child 1's facility states; median, 10th to 90th percentile)",
              "", "Hours over each row's horizon, by the state child 1's facility logs (`cell_state_h`). The hand-run "
              "furnace's log starts on the day the facility is ready; the hours before it are added as \"before the "
              "facility is ready\". A dash: the arm logs no such state. *Group* is the row of `hours.png`.", "",
              "| State | Group | " + " | ".join(arm_name(s, a) for a in arms) + " |", "|---|---|" + "---|" * len(arms)]
        order = {k: i for i, k in enumerate(GROUP_ORDER)}
        states = sorted({k for a in arms for k in H[a]["states"]},
                        key=lambda k: (order.get(STATE_GROUP.get(k, k), 99),
                                       -max((H[a]["states"].get(k) or {"median": 0})["median"] for a in arms)))

        def hr(d):
            return "-" if d is None else f"{d['median']:,.0f} ({d['lo']:,.0f} to {d['hi']:,.0f})"
        for k in states:
            L.append(f"| {k} | {STATE_GROUP.get(k, k)} | " + " | ".join(hr(H[a]["states"].get(k)) for a in arms)
                     + " |")
        L.append("| Hours in the horizon | | " + " | ".join(f"{H[a]['horizon_h']:,.0f}" for a in arms) + " |")
    L.append("")
    return "\n".join(L)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", default=str(ROWS))
    ap.add_argument("--min-seeds", type=int, default=MIN_SEEDS)
    ap.add_argument("--boot", type=int, default=2000)
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--bench", nargs="*", default=None,
                    help="child 5's twin rows (jsonl, e.g. twin/out/bench/runs/initial_twin.jsonl) instead of --rows")
    ap.add_argument("--drop", nargs="*", default=[], metavar="ARM=REASON",
                    help="leave an arm out on purpose (its rows' arm or twin arm), with the reason the tables print")
    a = ap.parse_args()
    drop = dict(d.split("=", 1) if "=" in d else (d, "left out on purpose") for d in a.drop)
    s = run(Path(a.rows), a.boot, a.min_seeds, Path(a.out), bench=a.bench, drop=drop)
    print((Path(a.out) / "tables.md").read_text())
