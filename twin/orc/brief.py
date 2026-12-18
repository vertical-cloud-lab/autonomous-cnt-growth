"""The ORC brief from its template: cut the plans, then fill every placeholder from the measured sizing.

    python twin/orc/brief.py plans     # the ORC plans (twin/out/bench/plans/<plan>.json) at HEAD's code tree, each
                                       # packed for its own time limit (twin/sizing.py ORC_PLANS and _plan_settings)
    python twin/orc/brief.py render    # twin/orc/BRIEF.md from BRIEF.template.md, twin/out/bench/sizing.json, the plan
                                       # files and the decision costs; exits 1 if any {{PLACEHOLDER}} is left

Run ``python -m twin.bench size`` first (it writes sizing.json), and cut the plans only once the code is committed:
a plan is fixed to the code tree it was cut for, and an ORC job refuses to run on any other (orc.sh submit).
Everything here is simulated, and the hours are estimates from rows measured on the runner (twin/sizing.py).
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


def cmd_plans() -> int:
    from twin import bench as B
    from twin import sizing as S
    t = S.table()
    for order, tier, name, exps, what in ((0, 0, S.SMOKE_PLAN[0], S.SMOKE_PLAN[1], "smoke"),) + S.ORC_PLANS:
        d = t["plans"][name]
        hours = 1.0 / S.ORC_FACTOR if name == S.SMOKE_PLAN[0] else d["time_h"] / S.ORC_FACTOR
        p = B.plan(list(exps), name, workers=S.JOB_CPUS, hours=round(hours, 3))
        print(f"{name}: {p['n_runs']} runs in {len(p['jobs'])} jobs, {p['est_core_h']} runner core-h, "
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
        return f"campaign-engine rows to {a.get('measured_to_years')} years"
    if "decision_cost" in src:
        if a.get("calib") is not None:
            return (f"measured in the facility to {round((a.get('measured_to_years') or 0) * 365.25)} days, then the "
                    f"plan-cost model x {a['calib']:.2f}")
        return "the plan-cost model alone (no row in the facility yet)"
    if a.get("measured_to_years"):
        return f"{a.get('n_rows')} row(s) to {a.get('measured_to_years')} years, own power law past it"
    return src or "n/a"


def cmd_render() -> int:
    from twin import bench as B
    from twin import sizing as S
    t = json.loads((B.OUT / "sizing.json").read_text())
    dc = _dc()
    plans = {n: json.loads((B.PLANS / f"{n}.json").read_text()) for n in t["plans"] if (B.PLANS / f"{n}.json").exists()}
    t1, t2 = t["tiers"]["1"], t["tiers"]["2"]
    long_name, long_d = max(((n, d) for n, d in t["plans"].items() if d["order"]), key=lambda kv: kv[1]["time_h"])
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
    notes = [
        f"- **Where measured:** this runner ({cpu}), one thread a row under the portable pin (`twin/repro.py`), so "
        "CPU seconds are the work. The runner has two physical cores; the plan costs were measured two at a time, "
        "but some smoke rows shared it with up to three other jobs, so their CPU seconds may read high (on the safe "
        "side).",
        f"- **The plan-cost model** (`twin/decision_cost.py`, `decision_cost.json`). It uses a ten-year history of the "
        f"autonomous cell on child 2's truth: {_n(hist.get('n_results'))} results and {_n(hist.get('n_decisions'))} asks "
        f"of the policy over {hist.get('years', '?'):g} years, ready on day {hist.get('ready_day')}. With child 4's daily "
        f"plan (24 h window, 16 runs) the asks become {_n(win.get('decisions'))} plans. A plan was timed at "
        f"{_n(min(st) if st else None)} to {_n(max(st) if st else None)} tested stripes: {sp[0]:.1f} to {sp[1]:.1f} "
        f"CPU-s for the sparse GPs and {ex[0]:.1f} to {ex[1]:.1f} for exact-GP qNIPV and UCB at steady state, with a "
        "refit at every 20 % of growth. Past the largest size, the cost follows the last measured segment's power.",
        "- **Calibrated in the facility.** Each model-based arm's policy seconds are measured inside child 1's "
        "facility up to its longest committed row and follow the model beyond it, scaled by the measured over the "
        f"modeled seconds ({cal}). The factor is below 1 because the facility often asks for a plan with nothing new "
        "to learn (a catalyst lot changed, a window closed), and child 4's policies answer those without a refit.",
        "- **Cheap arms and the manual lab:** one-year rows (seed 0), extrapolated with their own cost-a-day power law. "
        "The scoring adds one exact-GP fit per report year. **Campaign engine:** its ten-year rows (seed 0, every arm).",
        f"- **ORC:** the runner's core-hours times {S.ORC_FACTOR}, a planning factor (m8's older Xeons and m12's Zen 3 "
        "are slower per core). The smoke job's GP check measures it. `TIME` covers a plan's longest row on ORC with a "
        "fifth to spare plus half an hour, so short plans get short jobs, which Slurm starts sooner and spreads "
        "over more nodes. `MEM` covers four rows at their measured peak with a "
        "quarter to spare. With a measured factor above 2, cut the decade plans again before submitting them "
        f"(`python twin/orc/brief.py plans` with `ORC_FACTOR` set in `twin/sizing.py`).",
        "- **What is least certain:** decade rows past the largest measured size (they end near "
        f"{_n(max((v.get('stripes_end') or 0) for v in t['arms'].values()))} stripes), and calibrations made on rows "
        "of 120 days to a year. Rows record their CPU seconds at every plan, so the first fetched decade rows resize "
        "the rest (`python -m twin.bench size`).",
    ]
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


def _row_h(t: dict, arm: str, horizon: str) -> float:
    v = (t["arms"].get(f"twin:{arm}") or {}).get(horizon) or {}
    return v.get("cpu_h") or 0.0


def main(argv) -> int:
    if argv and argv[0] == "plans":
        return cmd_plans()
    if argv and argv[0] == "render":
        return cmd_render()
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
