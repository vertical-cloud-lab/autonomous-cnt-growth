"""The ORC brief from its template: cut the plans, then fill every placeholder from the measured sizing.

    python twin/orc/brief.py plans     # the ORC plans (twin/out/bench/plans/<plan>.json) at HEAD's code tree, each
                                       # packed for its own time limit (twin/sizing.py ORC_PLANS and _plan_settings)
    python twin/orc/brief.py render    # twin/orc/BRIEF.md from BRIEF.template.md, twin/out/bench/sizing.json, the plan
                                       # files and the decision costs; exits 1 if any {{PLACEHOLDER}} is left

Run ``python -m twin.bench size`` first (it writes sizing.json), and cut the plans only once the code is committed:
a plan is fixed to the code tree it was cut for, and an ORC job refuses to run on any other (orc.sh submit).
Everything here is simulated, and the hours are estimates from rows measured on the runner and on ORC, with ORC's
measured factor (twin/out/bench/orc_factor.json; twin/sizing.py).
"""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT))
from twin import repro as R  # noqa: E402

R.apply()

TEMPLATE = HERE / "BRIEF.template.md"
BRIEF = HERE / "BRIEF.md"


def _n(v, nd=0) -> str:
    """A number for prose: thousands separated; two significant figures above 100."""
    if v is None:
        return "n/a"
    if nd == 0 and abs(v) >= 100:
        mag = 10 ** (int(math.log10(abs(v))) - 1)
        v = round(v / mag) * mag
    return f"{v:,.{nd}f}"


def _long_rows_apart(p: dict, workers: int) -> dict:
    """Give the plan's long rows (over half a job's packing budget) jobs of their own, one row a worker, and pack the
    rest by LPT as before. A job starts its rows longest first (twin/bench.py _run), so a short row behind long ones
    starts only when a long row ends, and a fifth long row in a four-worker job runs after another long row and can
    pass TIME; with the long rows apart, every long row starts at the job's start."""
    from twin import bench as B
    tm = B.timings()
    est = {r: B.est_seconds(B.parse_id(r), tm) or 3600.0 for j in p["jobs"] for r in j["runs"]}
    lim = p["hours"] * 3600.0 / 2.0
    longs = sorted((r for r in est if est[r] > lim), key=lambda r: (-est[r], r))
    if not longs:
        return p
    shorts = [(r, est[r]) for r in est if est[r] <= lim]
    groups = [longs[i:i + workers] for i in range(0, len(longs), workers)]
    n_short = math.ceil(sum(s for _, s in shorts) / (workers * p["hours"] * 3600.0 * 0.85)) if shorts else 0
    groups += [b[1] for b in B._lpt(shorts, max(1, n_short))] if shorts else []
    p["jobs"] = [dict(job=i, est_core_h=round(sum(est[r] for r in g) / 3600.0, 2),
                      est_wall_h=round(max(max(est[r] for r in g), sum(est[r] for r in g) / workers) / 3600.0, 2),
                      max_row_h=round(max(est[r] for r in g) / 3600.0, 3), runs=g)
                 for i, g in enumerate(groups) if g]
    p["long_rows_apart"] = dict(rows=len(longs), over_runner_h=round(lim / 3600.0, 3))
    (B.PLANS / f"{p['name']}.json").write_text(json.dumps(p, indent=1) + "\n")
    return p


def cmd_plans() -> int:
    from twin import bench as B
    from twin import sizing as S
    t = S.table()
    for order, tier, name, exps, what in ((0, 0, S.SMOKE_PLAN[0], S.SMOKE_PLAN[1], "smoke"),) + S.ORC_PLANS:
        d = t["plans"][name]
        hours = 1.0 / S.ORC_FACTOR if name == S.SMOKE_PLAN[0] else d["pack_h"] / S.ORC_FACTOR
        p = _long_rows_apart(B.plan(list(exps), name, workers=S.JOB_CPUS, hours=round(hours, 3)), S.JOB_CPUS)
        print(f"{name}: {p['n_runs']} runs in {len(p['jobs'])} jobs "
              f"({(p.get('long_rows_apart') or {}).get('rows', 0)} long rows apart), {p['est_core_h']} runner core-h, "
              f"too long: {len(p['too_long'])}; code tree {p['code_tree']}")
    return 0


def _dc() -> dict:
    from twin import sizing as S
    return S._dc() or {}


def _data_mb(t: dict) -> float:
    """MB of rows the plans bring back: each row at the measured size of a committed row of its engine and horizon
    (twin rows past a year at 1.3 times a one-year row: their curves are decimated to 400 points, and the 2, 5 and
    10-year reports add a few kB)."""
    from twin import bench as B
    sizes = {}
    for p in sorted(B.RUNS.glob("*.jsonl")):
        for line in p.read_text().splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            c = r["cfg"]
            k = (c["engine"], "decade" if c["years"] > 1.5 else "year" if c["years"] > 0.9 else "short")
            sizes.setdefault(k, []).append(len(line.encode()) + 1)
    mean = {k: sum(v) / len(v) for k, v in sizes.items()}
    tw_year = mean.get(("twin", "year"), 40e3)
    est = {("twin", "decade"): mean.get(("twin", "decade"), 1.3 * tw_year), ("twin", "year"): tw_year,
           ("campaign70", "decade"): mean.get(("campaign70", "decade"), 20e3)}
    total = 0.0
    for name, d in t["plans"].items():
        for exp in d["experiments"]:
            e = B.EXPERIMENTS[exp]
            k = (e["engine"], "decade" if e["years"] > 1.5 else "year" if e["years"] > 0.9 else "short")
            per = est.get(k, mean.get(k, 20e3))
            left = sum(1 for c in B.cfgs_of(exp) if B.run_id(c) not in B.rows())
            total += left * per
    return total / 1e6


def _basis(t: dict, arm_key: str) -> str:
    a = t["arms"].get(arm_key) or {}
    src = a.get("source") or ""
    if arm_key.startswith("c70:"):
        from twin import sizing as S
        y = a.get("measured_to_years") or 0.0
        ref = S.C70_REF.get(arm_key[4:], "qnipv")
        return (f"campaign-engine rows to {_horizon(y, 'campaign70')}" + (
            f", past it the ten-year curve of {ref}" if y < 9.99 and ref != arm_key[4:] else ""))
    if "decision_cost" in src:
        if a.get("calib") is not None:
            late = re.search(r"calibrated from day (\d+)", src)
            return (f"measured in the facility to {round((a.get('measured_to_years') or 0) * 365.25)} days, then the "
                    f"plan-cost model x {a['calib']:.2f}" + (
                        f" (the factor from day {late.group(1)} on, past the switch to one tabulated posterior)"
                        if late else ""))
        return "the plan-cost model alone (no row in the facility yet)"
    if a.get("measured_to_years"):
        n = a.get("n_rows")
        return (f"{n} row{'' if n == 1 else 's'} to {_horizon(a['measured_to_years'])}, its own power law past "
                f"{'it' if n == 1 else 'them'}")
    return src or "n/a"


def _horizon(y: float, engine: str = "twin") -> str:
    if y >= 0.999:
        return "1 year" if abs(y - 1.0) < 1e-6 else f"{y:g} years"
    if engine == "campaign70":                          # the campaign engine's clock is runs (5,854 a year)
        return f"{round(y * 5854):,} runs"
    return f"{round(y * 365.25)} days"


def _and(xs) -> str:
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1] if xs else ""


def _cpu_short(cpu: str | None) -> str:
    c = (cpu or "?").replace("(R)", "").replace(" 96-Core Processor", "").replace("  ", " ").strip()
    return c


def _rows_table(t: dict) -> str:
    """The measured rows the sizes rest on: for every arm the ORC plans run, the rows the sizing extrapolates from
    (twin: the arm's longest rows; campaign engine: every row of the arm, averaged at each checkpoint), with their
    horizon, seconds, peak memory, CPU model and commit."""
    from twin import bench as B
    from twin import sizing as S
    inherited = S._inherited()
    want = []
    for n, d in sorted(t["plans"].items(), key=lambda kv: kv[1]["order"]):
        if not d["order"]:
            continue
        for a in d["by_arm"]:
            eng = "campaign70" if n.startswith("c70") else "twin"
            if (eng, a) not in want:
                want.append((eng, a))
    L = ["| Arm | Rows the sizing uses | Horizon | Seconds a row | Peak a row (GB) | Made on | At commit |",
         "|---|---|---|---|---|---|---|"]
    for eng, arm in want:
        rs = [r for r in B.rows().values() if r["cfg"]["engine"] == eng and r["cfg"]["arm"] == arm]
        key = f"{'c70' if eng == 'campaign70' else 'twin'}:{arm}"
        if not rs:
            L.append(f"| {key} | none (the plan-cost model alone) | | | | | |")
            continue
        if eng == "twin":
            H = max(r["cfg"]["years"] for r in rs)
            rs = [r for r in rs if r["cfg"]["years"] >= H - 1e-9]
        groups = {}
        for r in rs:                                   # one line per horizon
            groups.setdefault(round(r["cfg"]["years"], 6), []).append(r)
        for y, g in sorted(groups.items(), key=lambda kv: -kv[0]):
            tm = [r.get("timing") or {} for r in g]
            cpu = [x["cpu_s"] for x in tm if x.get("cpu_s") is not None]
            if cpu:
                sim = [x.get("sim_cpu_s") for x in tm if x.get("sim_cpu_s") is not None]
                secs = (f"{sum(cpu) / len(cpu):,.0f} CPU" + (f" ({sum(sim) / len(sim):,.0f} simulation)"
                                                             if sim and sum(cpu) - sum(sim) > 0.5 else ""))
            else:
                w = [x["total_s"] for x in tm]
                secs = f"{sum(w) / len(w):,.0f} wall (no CPU record)"
            own = [((r.get("timing") or {}).get("maxrss_mb") or 0.0) for r in g if r["run_id"] not in inherited] or [0.0]
            peak = f"{max(own) / 1024:.1f}" if max(own) > 0 else ""
            seeds = sorted(r["cfg"]["seed"] for r in g)
            sd = f"seed {seeds[0]}" if len(seeds) == 1 else f"seeds {seeds[0]} to {seeds[-1]} ({len(seeds)})"
            cpus = sorted({_cpu_short((r.get("env") or {}).get("cpu")) for r in g})
            commits = sorted({((r.get("code") or {}).get("commit") or "?")[:7] for r in g})
            L.append(f"| {key} | {sd} | {_horizon(y, eng)} | {secs} | {peak} | {', '.join(cpus)} | "
                     f"{', '.join(commits)} |")
    return "\n".join(L)


def cmd_render() -> int:
    from twin import bench as B
    from twin import sizing as S
    t = json.loads((B.OUT / "sizing.json").read_text())
    dc = _dc()
    plans = {n: json.loads((B.PLANS / f"{n}.json").read_text()) for n in t["plans"] if (B.PLANS / f"{n}.json").exists()}
    t1, t2 = t["tiers"]["1"], t["tiers"]["2"]
    long_name, long_d = max(((n, d) for n, d in t["plans"].items() if d["tier"] == 1), key=lambda kv: kv[1]["time_h"])
    vals = dict(TOTAL_ORC_H=_n(t1["orc_core_h"]), TOTAL_RUNNER_H=_n(t1["runner_core_h"]),
                TIER2_ORC_H=_n(t2["orc_core_h"]), WALL_25=_n(t1["wall_h_25"], 0 if t1["wall_h_25"] >= 10 else 1),
                LONGEST_H=_n(t1["longest_row_orc_h"], 1), LONG_PLAN=f"`{long_name}`",
                LONG_TIME=f"`--time={long_d['time']}` (its longest row is about {_n(long_d['longest_row_orc_h'], 0)} "
                          f"hours on ORC)")
    # the plan table (inside step 3's list item: three spaces)
    L = []
    for n, d in sorted(t["plans"].items(), key=lambda kv: kv[1]["order"]):
        if not d["order"]:
            continue
        p = plans.get(n, {})
        L.append(f"   | {d['order']} | `{n}.json` | {d['what']} | {d['rows']} in {len(p.get('jobs', [])) or '?'} jobs | "
                 f"{_n(d['orc_core_h'])} | `TIME={d['time']} MEM={d['mem_gb']}G` |")
    vals["PLAN_TABLE"] = "\n".join(L)
    # the hours by plan and arm
    H = ["| Plan | Tier | Arm | Rows | Runner core-h a row | ORC core-h, all its rows | Peak a row (GB) | Basis |",
         "|---|---|---|---|---|---|---|---|"]
    for n, d in sorted(t["plans"].items(), key=lambda kv: kv[1]["order"]):
        for arm, a in sorted(d["by_arm"].items(), key=lambda kv: -kv[1]["runner_core_h"]):
            eng = "c70" if n.startswith("c70") or arm in B.C70_ARMS else "twin"
            key = f"{eng}:{arm}"
            peak = (t["arms"].get(key) or {}).get("maxrss_mb")
            H.append(f"| {n} | {d['tier'] or 'smoke'} | {arm} | {a['rows']} | {a['row_runner_h']:.2f} | "
                     f"{_n(a['runner_core_h'] * S.ORC_FACTOR, 1)} | {'' if not peak else f'{peak / 1024:.1f}'} | "
                     f"{_basis(t, key)} |")
        H.append(f"| **{n}** | | **all** | **{d['rows']}** | longest {d['longest_row_runner_h']:.2f} | "
                 f"**{_n(d['orc_core_h'], 1)}** | {d['peak_row_mb'] / 1024:.1f} | `TIME={d['time']} MEM={d['mem_gb']}G`, "
                 f"{d['wall_h_25']:g} h of wall with 25 jobs |")
    vals["HOURS_TABLE"] = "\n".join(H)
    # notes: the basis of every number
    hist = dc.get("history") or {}
    arms = dc.get("arms") or {}
    win = (dc.get("windows") or {}).get("24h/16") or {}
    cal = ", ".join(f"{k.split('+', 1)[1]} {v['calib']:.2f}" for k, v in t["arms"].items()
                    if v.get("calib") is not None)

    def rng(keys, field="steady_cpu_s"):
        v = [x[field] for k in keys if k in arms for x in arms[k].get("sizes", [])]
        return (min(v), max(v)) if v else (None, None)
    sp = rng(["sparse_qnipv-w24", "sparse_ucb-w24", "sparse_hybrid-w24"])
    ex = rng(["qnipv-w24", "ucb-w24"])
    st = [x["stripes"] for k in arms for x in arms[k].get("sizes", [])]
    cpu = (dc.get("env") or {}).get("cpu")
    plan_arms = {(("c70:" if n.startswith("c70") else "twin:") + a) for n, d in t["plans"].items() if d["order"]
                 for a in d["by_arm"]}
    calibs = [v["calib"] for k, v in t["arms"].items() if v.get("calib") is not None and k in plan_arms]
    late = [k.split("+", 1)[1] for k, v in t["arms"].items() if k in plan_arms and "past the switch" in (v.get("source") or "")]
    c70_10 = [k[4:] for k, v in t["arms"].items() if k.startswith("c70:") and (v.get("measured_to_years") or 0) >= 9.99]
    c70_short = [k[4:] for k, v in t["arms"].items() if k.startswith("c70:") and 0 < (v.get("measured_to_years") or 0) < 9.99]
    tw_h = [t["arms"][k]["measured_to_years"] for k in plan_arms if k.startswith("twin:")
            and (t["arms"].get(k) or {}).get("measured_to_years")]
    from twin import sizing as S2
    score = S2._score_cost("proposed")
    if calibs and max(calibs) > 1.0 and min(calibs) < 1.0:
        why_cal = ("A factor below 1 means the facility often asks for a plan with nothing new to learn (a catalyst lot "
                   "changed, a window closed), which child 4's policies answer without a refit; above 1, the arm's plans "
                   "cost more inside the facility than on the replayed history.")
    elif calibs and max(calibs) > 1.0:
        why_cal = "Every factor is above 1: the arms' plans cost more inside the facility than on the replayed history."
    else:
        why_cal = ("The factor is below 1 because the facility often asks for a plan with nothing new to learn (a catalyst "
                   "lot changed, a window closed), and child 4's policies answer those without a refit.")
    notes = [
        f"- **Where measured:** this runner ({cpu}: two physical cores, four hardware threads), one thread a row under "
        "the portable pin (`twin/repro.py`), so CPU seconds are the work. The plan costs were measured two at a time, "
        "and the calibration rows ran in two lanes, each pinned to its own physical core. The 120-day `tiny_twin` rows "
        "shared the cores with up to three other jobs, so theirs may read high (on the safe side). The rows are listed "
        "under \"The rows the sizes rest on\".",
        f"- **The plan-cost model** (`twin/decision_cost.py`, `decision_cost.json`). It uses a ten-year history of the "
        f"autonomous cell on child 2's truth: {_n(hist.get('n_results'))} results and {_n(hist.get('n_decisions'))} asks "
        f"of the policy over {hist.get('years', '?'):g} years, ready on day {hist.get('ready_day')}. With child 4's daily "
        f"plan (24 h window, 16 runs) the asks become {_n(win.get('decisions'))} plans. A plan was timed at "
        f"{_n(min(st) if st else None)} to {_n(max(st) if st else None)} tested stripes: {sp[0]:.1f} to {sp[1]:.1f} "
        f"CPU-s for the sparse GPs and {ex[0]:.1f} to {ex[1]:.1f} for exact-GP qNIPV and UCB at steady state, with a "
        "refit at every 20 % of growth. Past the largest size, the cost follows the last measured segment's power. "
        "qNIPV as written (a plan at every ask) has its own plan costs (`decision_cost_asis.json`).",
        "- **Calibrated in the facility.** Each model-based arm's policy seconds are measured inside child 1's "
        "facility up to its longest committed row and follow the model beyond it, scaled by the measured over the "
        f"modeled seconds ({cal}). {why_cal}"
        + (f" Exact-GP {' and '.join(late)} take{'s' if len(late) == 1 else ''} the factor only from the part of the "
           "row past 512 tested stripes, where child 4's code switches to one tabulated posterior a plan: below it, "
           "every candidate is scored jointly with every pending run, a fixed cost the plan-cost model doesn't "
           "describe (DEC-677)." if late else ""),
        "- **Cheap arms and the manual lab:** one-year rows (seed 0), extrapolated with their own cost-a-day power law. "
        f"The scoring adds one exact-GP fit per report year ({score:.0f} CPU-s, the median over the one-year rows). "
        f"**Campaign engine:** ten-year rows of {_and(c70_10) or 'no arm'} (seed 0)"
        + (f"; {_and(c70_short)} from their one-year rows, scaled past a year by the ten-year curve of their kind "
           "(Sobol for grid, qNIPV for the GP arms)" if c70_short else "")
        + ". The rows made on the AMD runner record wall seconds only, with three to six rows sharing four cores, so "
        "they overstate the work by up to about 1.5 times (kept as margin).",
        _orc_note(S) + " `TIME` covers a plan's longest row on ORC with a "
        "fifth to spare plus half an hour, so short plans get short jobs, which Slurm starts sooner and spreads "
        "over more nodes; a row whose horizon is more than three times the longest its arm was measured to (or "
        "whose arm has no row) gets twice its estimate instead, since a row is atomic and one cut off at `TIME` is "
        "lost whole. Jobs are still packed to the fifth-more budget, so the wider limit is slack, not room for more "
        "rows. `MEM` covers four rows at their peak (below) with a "
        "quarter to spare. If a later session measures a factor above 2, cut the decade plans again before "
        "submitting them (`python twin/orc/brief.py plans` after updating `twin/out/bench/orc_factor.json`).",
        "- **Memory:** until issue 72's fix (after PR 102), an exact-GP row kept every model it had fitted, with the "
        "n-by-n caches its predictions had built: 6.3 GB at day 120 after 50 fits on the runner, and ORC's first "
        "calibration copy of the 200-day row passed 27 GB and was killed at its 32 GB (the finished copy peaked at "
        "74 GB). GPyTorch makes every model a reference cycle, and under Python 3.14 the cycle collector never reached "
        "them during a row. Each fit now frees the model it replaces (`twin/surrogates.py`, `release`) and the rows "
        "come out the same bit for bit: on the runner, qNIPV with the daily plan stayed under 1.7 GB to day 95 and "
        "day 120 (seeds 1 and 0), where it had reached 12.1 and 6.5 GB (`twin/out/checks/memory/`). So a row's memory "
        "no longer grows with its horizon: `MEM` takes one plan's measured peak, "
        f"{_n(_plan_gb(t, 'proposed+qnipv-w24'), 1)} GB for exact-GP qNIPV and "
        f"{_n(_plan_gb(t, 'proposed+ucb-w24'), 1)} GB for UCB at any data size (`decision_cost.json`), so about "
        f"{_n(t['plans']['twin-window-1y']['peak_row_mb'] / 1024, 1)} GB a row at a year and "
        f"{_n(t['plans']['twin-gp-decade']['peak_row_mb'] / 1024, 1)} GB at ten years (it was 180 and 2,300 GB). "
        "Memory no longer keeps tier 2's exact-GP decade off ORC; CPU time does. A qNIPV decade row is "
        f"{_n(_row_h(t, 'proposed+qnipv-w24', '10y') * t['orc_factor'], 0)} ORC core-hours "
        f"({_n(_row_h(t, 'proposed+qnipv-w24', '10y') * t['orc_factor'] / 24, 1)} days on one core), or about "
        f"{_n(_row_h(t, 'proposed+qnipv-w24', '10y') * t['orc_factor'] * 2.6 / 24, 0)} days if the estimate is 2.6 "
        "times low past day 200, as issue 84's session found; a UCB decade row is "
        f"{_n(_row_h(t, 'proposed+ucb-w24', '10y') * t['orc_factor'], 0)} "
        f"({_n(_row_h(t, 'proposed+ucb-w24', '10y') * t['orc_factor'] / 24, 0)} days), far past any job's time limit. "
        "Rows made before the fix (every committed exact-GP row, and any made from a plan cut before it) still "
        "replay bit for bit; only their recorded peaks read high. These sizes hold only for plans cut on the fixed "
        "code: a plan cut before it (every plan now in `twin/out/bench/plans/`, code tree 622b4eb1e1499b99, and "
        "issue 84's one-year reruns) runs the old code, whose exact-GP rows still grow (about 180 GB a row at a "
        "year), so cut such a plan again first (`orc.sh submit` refuses a plan from another code tree) or keep the "
        "memory it was given. The sparse arms were not changed: their decade rows peak at 12 to 20 GB.",
        "- **What is least certain:** decade rows past the largest measured size (they end near "
        f"{_n(max((v.get('stripes_end') or 0) for v in t['arms'].values()))} stripes), and calibrations made on rows "
        f"of {_horizon(min(tw_h)) if tw_h else '?'} to {_horizon(max(tw_h)) if tw_h else '?'}. Rows record their CPU "
        "seconds at every plan, so the first fetched decade rows resize the rest (`python -m twin.bench size`).",
    ]
    vals.update(_orc_vals(S))
    vals["SMOKE_MEM"] = f"{max(32, t['plans'][S.SMOKE_PLAN[0]]['mem_gb'])}G"
    vals["ROWS_TABLE"] = _rows_table(t)
    vals["HOURS_NOTES"] = "\n".join(notes)
    vals["DATA_MB"] = _n(_data_mb(t), 0)
    ref = json.loads((ROOT / "twin/out/checks/gpcheck.json").read_text())
    vals["REF_CPU"] = (ref.get("env") or {}).get("cpu") or "unknown CPU"
    chk = json.loads((ROOT / "twin/out/checks/gpcheck_runner.json").read_text())   # the check run on the runner
    vals["GPCHECK_S"] = f"{chk['secs']:.0f}"
    vals["WHY_ORC"] = (
        f"the twin's model-based arms ask the policy {_n(hist.get('n_decisions', 0) / max(hist.get('years', 1), 1e-9))} "
        "times a simulated year (after almost every result). With child 4's daily plan, the asks become "
        f"{_n(win.get('decisions', 0) / max(hist.get('years', 1), 1e-9))} plans a year, and a plan costs "
        f"{sp[0]:.0f} to {sp[1]:.0f} CPU-s for a sparse GP and {ex[0]:.0f} to {ex[1]:.0f} for an exact GP. Measured "
        "inside the facility, many plans are cheaper than that (nothing new has landed). A one-year row of an exact-GP "
        f"arm takes {_n(_row_h(t, 'proposed+qnipv-w24', '1y'), 1)} to {_n(_row_h(t, 'proposed+ucb-w24', '1y'), 1)} "
        "runner-hours, and a decade row of a sparse GP "
        f"{_n(min(_row_h(t, a, '10y') for a in B.TWIN_SPARSE_WINDOW), 1)} to "
        f"{_n(max(_row_h(t, a, '10y') for a in B.TWIN_SPARSE_WINDOW), 1)} runner-hours. The grid's {t1['rows']} "
        "tier-1 rows are far more than the runner's two cores can do")
    text = TEMPLATE.read_text()
    for k, v in vals.items():
        text = text.replace("{{" + k + "}}", v)
    left = sorted(set(re.findall(r"\{\{([A-Z0-9_]+)\}\}", text)))
    head = ("<!-- Rendered by `python twin/orc/brief.py render` from BRIEF.template.md, twin/out/bench/sizing.json "
            "and the plan files; edit the template, not this file. -->\n")
    BRIEF.write_text(head + text)
    if left:
        print("placeholders left: " + ", ".join(left))
        return 1
    print(f"wrote {BRIEF.relative_to(ROOT)}: tier 1 {vals['TOTAL_ORC_H']} ORC core-h, tier 2 {vals['TIER2_ORC_H']}, "
          f"wall {vals['WALL_25']} h with 25 jobs, longest row {vals['LONGEST_H']} h; no placeholder left")
    return 0


def _orc_note(S) -> str:
    """The ORC factor's basis: measured (twin/out/bench/orc_factor.json) or the planning factor."""
    o = S.ORC
    if not o:
        return (f"- **ORC:** the runner's core-hours times {S.ORC_FACTOR}, a planning factor (m8's older Xeons and "
                "m12's Zen 3 are slower per core). The smoke job's GP check measures it.")
    g = [m for m in o["measured"] if m["kind"] == "gpcheck"]
    rows = [m for m in o["measured"] if m["kind"] == "row"]
    parts = []
    if g:
        lo, hi = min(m["orc_s"] for m in g), max(m["orc_s"] for m in g)
        parts.append(f"the GP check took {lo:.0f} to {hi:.0f} s in {len(g)} jobs, against {g[0]['runner_s']:.0f} s on "
                     f"the runner ({min(m['ratio'] for m in g):.2f} to {max(m['ratio'] for m in g):.2f})")
    for m in rows:
        parts.append(f"{m['arm']} seed {m['seed']} took {m['orc_cpu_s']:,.0f} CPU-s to day {m['day']:.0f} against "
                     f"{m['runner_cpu_s']:,.0f} on the runner ({m['ratio']:.2f}; {m['orc_results']} and "
                     f"{m['runner_results']} results by then)")
    return (f"- **ORC:** an ORC core takes {S.ORC_FACTOR:.2f} times the runner's time. This was measured on "
            f"{_cpu_short(o['machines'][0]['cpu'])} nodes ({o['machines'][0].get('where', 'm12')}) in the ORC session "
            f"of {o['session']['date']}: {'; '.join(parts)}. The sizes take the largest ratio (the safe side). Rows "
            "made on ORC count at the seconds they took there.")


def _orc_vals(S) -> dict:
    """The template's words for the factor: measured or planning."""
    o = S.ORC
    f = f"{S.ORC_FACTOR:.2f}" if o else f"{S.ORC_FACTOR:g}"
    if o:
        speed = (f"ORC's cores take {f} times the runner's time, as measured in the ORC session of "
                 f"{o['session']['date']}")
        basis = ("Every number is an estimate from rows measured on the runner and on ORC "
                 "(\"The rows the sizes rest on\").")
        who = "The runner and the first ORC session made the smoke rows and the rows that size the grid"
    else:
        speed = f"ORC's cores are taken as {f} times slower until the smoke job measures it"
        basis = "Every number is an estimate from rows measured on the runner."
        who = "The runner made the smoke rows and one seed of each arm that sizes the grid"
    return dict(ORC_FACTOR=f, ORC_SPEED=speed, SIZE_BASIS=basis, WHO_MEASURED=who)


def _row_h(t: dict, arm: str, horizon: str) -> float:
    v = (t["arms"].get(f"twin:{arm}") or {}).get(horizon) or {}
    return v.get("cpu_h") or 0.0


def _plan_gb(t: dict, arm: str) -> float:
    """The arm's estimated peak a row (MB in sizing.json) in GB: one plan's measured peak since issue 72's fix."""
    return ((t["arms"].get(f"twin:{arm}") or {}).get("maxrss_mb") or 0.0) / 1024


def main(argv) -> int:
    if argv and argv[0] == "plans":
        return cmd_plans()
    if argv and argv[0] == "render":
        return cmd_render()
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
