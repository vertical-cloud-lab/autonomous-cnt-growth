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
        ("auto_ofat", "conv", "the same one-factor-at-a-time sweeps in both labs")]
POLICY = [("auto", "auto_ofat", "autonomous lab: optimizer over sweeps"),
          ("conv_bo", "conv", "conventional lab: optimizer over sweeps")]
ARM_NAME = {"auto": "autonomous lab, qNIPV then log EI", "conv": "conventional lab, one factor at a time",
            "auto_ofat": "autonomous lab, one factor at a time", "conv_bo": "conventional lab, qNIPV then log EI"}
LAB_OF = {"auto": "autonomous", "auto_ofat": "autonomous", "conv": "conventional", "conv_bo": "conventional"}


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


def from_bench(path: Path) -> dict:
    """Rows of child 5's ``twin/bench.py`` (engine ``twin``), normalized to this module's fields, when the twin has
    labs. Stub rows (``twin/stub.py``) are refused: they are placeholders, not results."""
    A = {}
    if not Path(path).exists():
        return A
    for line in Path(path).read_text().splitlines():
        r = json.loads(line)
        if r.get("cfg", {}).get("engine") != "twin" or "stub" in json.dumps(r.get("source", "")).lower():
            continue
        lab = r.get("lab") or r.get("result", {}).get("lab")
        pol = r.get("policy") or r.get("result", {}).get("policy")
        if lab is None:
            continue
        arm = {("autonomous", "ofat"): "auto_ofat", ("conventional", "ofat"): "conv"}.get((lab, pol))
        arm = arm or ("auto" if lab == "autonomous" else "conv_bo")
        A.setdefault(arm, {})[r["cfg"]["seed"]] = r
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
        t["ready_day"] = _med_rng([r["ready_day"] for r in seeds.values()]) if LAB_OF.get(arm) == "autonomous" else None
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
    levels.update({f"furnace_{p}": (1 - p / 100) * Hfurn / Hmax for p in WITHIN})
    for arm, seeds in A.items():
        o = {}
        for name, lv in levels.items():
            tt = [time_to(r, lv) for r in seeds.values()]
            o[name] = dict(km_median=S.km_median([a for a, _ in tt], [b for _, b in tt]),
                           hit=int(sum(b for _, b in tt)), n=len(tt),
                           horizon=float(min(r["horizon_days"] for r in seeds.values())))
        for y in REPORT_YEARS:
            o[f"best_y{y}"] = _med_rng([best_at(r, y * YEAR) * Hmax for r in seeds.values()
                                        if r["horizon_days"] >= y * YEAR - 1], 0.25, 0.75)
        out[arm] = o
    return out


def factors(A, Hmax, Hfurn, pairs, n_boot=2000, min_seeds=MIN_SEEDS) -> list:
    """Conventional-over-autonomous (or second-over-first) factors on paired seeds, byu-vcl's ``like6.factor``."""
    res = []
    levels = {f"global_{p}": 1 - p / 100 for p in WITHIN}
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


def econ_api():
    """Child 3's twin/econ.py if it has annual(activity), else None (the stand-in is used)."""
    try:
        sys.path.insert(0, str(HERE.parents[1]))
        from twin import econ  # noqa: F401
        return econ if hasattr(econ, "annual") else None
    except Exception:
        return None


def costs(A) -> dict:
    """Cost a year by category, per tested forest and per forest grown, at years 1, 2 and 5, with hours by role and
    task. The autonomous lab's year 1 starts on day 0, so its first 60 to 100 days carry costs and no forests: the
    capital and the fixed yearly lines are charged for the whole year (which counts against the autonomous lab)."""
    out = {}
    econ = econ_api()
    for arm in A:
        lab = LAB_OF[arm]
        o = {}
        for y in REPORT_YEARS:
            act = activity_year(A, arm, y)
            if act is None:
                continue
            if econ is not None:
                c = econ.annual(dict(act, lab=lab, year=y))
            else:
                c = K.year_costs(lab, act)
            tot = c["totals"]
            running = {k: v for k, v in tot.items() if k != "capital (amortized)"}
            sum_lo = sum(v[0] for v in running.values())
            sum_hi = sum(v[1] for v in running.values())
            cap = tot["capital (amortized)"]
            per = lambda x, n: [x[0] / n, x[1] / n] if n else [None, None]
            o[f"y{y}"] = dict(activity=act, totals=tot, total_without_capital=[sum_lo, sum_hi],
                              total_with_capital=[sum_lo + cap[0], sum_hi + cap[1]],
                              per_tested=per([sum_lo, sum_hi], act["tested"]),
                              per_tested_with_capital=per([sum_lo + cap[0], sum_hi + cap[1]], act["tested"]),
                              per_forest=per([sum_lo, sum_hi], act["forests"]),
                              per_tested_by_cat={k: per(v, act["tested"]) for k, v in tot.items()},
                              hours_by_role=c["hours_by_role"], hours_by_task=c["hours_by_task"],
                              hours=c["hours"], gra_equiv=c["gra_equiv"], undergrad_hours=c["undergrad_hours"],
                              lines=c["lines"], source=c["source"])
        out[arm] = o
    return out


def run(rows_dir=ROWS, n_boot=2000, min_seeds=MIN_SEEDS, out=OUT) -> dict:
    A = load_rows(rows_dir)
    A = {a: s for a, s in A.items() if len(s) >= 1}
    any_row = next(iter(next(iter(A.values())).values()))
    Hmax = any_row["H_max_um"]
    Hfurn = any_row["furnace_max_um"]
    seeds = {a: sorted(s) for a, s in A.items()}
    short = {a: len(s) for a, s in A.items() if len(s) < min_seeds}
    summ = dict(
        preliminary=True,
        basis="stand-in campaigns (twin/report/standin.py) on PR 70's campaign virtual lab; not the ORC grid",
        H_max_um=Hmax, furnace_max_um=Hfurn, seeds=seeds, too_few_seeds=short,
        horizons={a: sorted({r["horizon_days"] for r in s.values()}) for a, s in A.items()},
        throughput=throughput(A), quality=quality(A), targets=targets(A, Hmax, Hfurn),
        factors_headline=factors(A, Hmax, Hfurn, [("auto", "conv", "each lab with its own policy")], n_boot,
                                 min_seeds),
        factors_like=factors(A, Hmax, Hfurn, LIKE, n_boot, min_seeds),
        factors_policy=factors(A, Hmax, Hfurn, POLICY, n_boot, min_seeds),
        costs=costs(A),
        standin=any_row.get("standin"), econ="child 3 twin/econ.py" if econ_api() else "cost_standin.py",
        capital_life_years=K.LIFE_YEARS, capital_parts_usd=K.CAPITAL_PARTS, rows_dir=str(rows_dir),
    )
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "summary.json").write_text(json.dumps(summ, indent=1, default=float))
    (out / "tables.md").write_text(tables_md(summ))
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
    lo, hi = r
    if hi < 100:
        return f"${lo:,.2f} to ${hi:,.2f}"
    return f"${lo:,.0f} to ${hi:,.0f}"


def tables_md(s) -> str:
    L = ["# Twin report tables (preliminary: stand-in campaigns, not the ORC grid)", "",
         f"Made by `python twin/report/compare.py` from {s['basis']}. Seeds per arm: "
         + ", ".join(f"{a} {len(v)}" for a, v in s["seeds"].items())
         + f". True maximum {s['H_max_um']:,.0f} um; the hot-wall furnace's own maximum {s['furnace_max_um']:,.0f} um.",
         ""]
    L += ["## 1. Throughput (median over seeds, 10th to 90th percentile)", "",
          "| Arm | Year 1 forests | Year 1 tested | Year 2 forests | Year 2 tested | Year 5 forests | Year 5 tested |",
          "|---|---|---|---|---|---|---|"]
    for a, t in s["throughput"].items():
        L.append(f"| {ARM_NAME.get(a, a)} | " + " | ".join(_f(t.get(f"y{y}_{k}")) for y in REPORT_YEARS
                                                            for k in ("forests", "tested")) + " |")
    L += ["", "## 2. Dataset quality: model error against the hidden truth (median, interquartile range)", "",
          "RMSE of ln(height + 1 um) on 2,048 held-out recipes. *All recipes*: the whole 10-input space. *Furnace "
          "recipes*: recipes a hot-wall tube furnace can run (no He, water not set, gas heated with the substrate), "
          "the like-with-like test set. Coverage: share of held-out truths inside the 90 % interval (0.90 is "
          "calibrated).", "",
          "| Arm | Day 182 all | Day 365 all | Day 730 all | Day 1826 all | Day 365 furnace | Day 1826 furnace | Coverage day 365 | Coverage day 1826 |",
          "|---|---|---|---|---|---|---|---|---|"]
    for a, q in s["quality"].items():
        L.append(f"| {ARM_NAME.get(a, a)} | " + " | ".join(
            _f(q.get(k), 2) for k in ("d182_rmse_logH", "d365_rmse_logH", "d730_rmse_logH", "d1826_rmse_logH",
                                      "d365_rmse_logH_furnace", "d1826_rmse_logH_furnace", "d365_cover90",
                                      "d1826_cover90")) + " |")
    L += ["", "## 3. Time to the optimum (Kaplan-Meier median day; seeds that got there)", "",
          "| Arm | Within 5 % of the true max | 2 % | 1 % | Within 5 % of the furnace max | 2 % | 1 % | Best at year 1 (um) | year 5 |",
          "|---|---|---|---|---|---|---|---|---|"]
    for a, o in s["targets"].items():
        cells = []
        for k in ("global_5", "global_2", "global_1", "furnace_5", "furnace_2", "furnace_1"):
            v = o[k]
            m = v["km_median"]
            cells.append((f"day {m:,.0f}" if math.isfinite(m) else f"> day {v['horizon']:,.0f}")
                         + f"; {v['hit']}/{v['n']}")
        L.append(f"| {ARM_NAME.get(a, a)} | " + " | ".join(cells) + f" | {_f(o.get('best_y1'))} | {_f(o.get('best_y5'))} |")
    for title, key in (("Each lab with its own policy (conventional over autonomous)", "factors_headline"),
                       ("Like with like: the same policy in both labs (conventional over autonomous)", "factors_like"),
                       ("The policy's effect within a lab (sweeps over optimizer)", "factors_policy")):
        L += ["", f"### {title}", "", "| Pair | Target | Factor (95 % interval); seeds there, first vs second |",
              "|---|---|---|"]
        for f in s[key]:
            L.append(f"| {f['what']} | {f['target'].replace('_', ', within ')} % | {f['text']} |")
    L += ["", "## 4. Cost by category, a year and per tested forest (stand-in prices; capital apart)", ""]
    L += ["| Arm | Year | Consumables | Running | Labor | Capital (amortized) | Per tested forest, no capital | with capital | GRA equivalents | Undergraduate h |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for a, o in s["costs"].items():
        for y in REPORT_YEARS:
            c = o.get(f"y{y}")
            if not c:
                continue
            t = c["totals"]
            L.append(f"| {ARM_NAME.get(a, a)} | {y} | {_usd(t.get('consumables'))} | {_usd(t.get('running'))} | "
                     f"{_usd(t.get('labor'))} | {_usd(t.get('capital (amortized)'))} | {_usd(c['per_tested'])} | "
                     f"{_usd(c['per_tested_with_capital'])} | {c['gra_equiv']:.2f} | {c['undergrad_hours']:,.0f} |")
    L.append("")
    return "\n".join(L)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", default=str(ROWS))
    ap.add_argument("--min-seeds", type=int, default=MIN_SEEDS)
    ap.add_argument("--boot", type=int, default=2000)
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args()
    s = run(Path(a.rows), a.boot, a.min_seeds, Path(a.out))
    print((Path(a.out) / "tables.md").read_text())
