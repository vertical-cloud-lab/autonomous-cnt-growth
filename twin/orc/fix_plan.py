#!/usr/bin/env python3
"""Cut the one ORC plan for the BO fixes (issue 72, 2026-12-25): the 24 exact-GP one-year rows plus what the runner
could not redo, as a chained plan (twin/orc/CHAINS.md). Nothing is submitted.

    python twin/orc/fix_plan.py [--name twin-fix-chain] [--time 3-00:00:00] [--mem 16G]

Tiers (``TIERS=1,2 bash orc.sh submit ...`` submits only those; twin_orc.py todo):
1. fix_gp_1y: proposed+qnipv-w24 and proposed+ucb-w24, seeds 0 to 11, one year, both fixes; one row a job.
2. What step 5 could not redo here: fix_loop_virtual (child 4's virtual-lab grid, 17 arms with both fixes and the 10
   BO arms' old code), fix_loop_truth2 (the physics-mean GP arm on child 2's truth, new and old), packed into jobs of
   at most PACK_H m12 hours; fix_child6 (child 6's twin year, sparse-GP qNIPV-then-EI), one row a job.
3. The facility half of step 4: fix_modes_1y (the pending fix alone, a year) and fix_modes_120d (the old pending
   matching with and without the new search, to day 120), one row a job.

Estimates are m12 hours (ORC's factor 1.73 on this runner's CPU seconds): tier 1 from
twin/out/checks/acqopt/pace_both.json; the loop rows from the committed rows' wall time (twin/out/policies/rows_*)
times the new-over-old ratio measured on this runner (twin/out/checks/acqopt/data/loop_timing_ratio.json, 2.5 where
an arm was not measured); child 6's rows from their committed CPU time plus a decision count times the sparse
search's measured seconds; tier 3 from the old pace model (twin/out/checks/pace/pace_1y.json) scaled as stated in
each job's ``basis``. Cut it once the code is committed: a job refuses another code tree.
"""
from __future__ import annotations

import argparse
import json
import math
import statistics as st
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT))
from twin import bench as B  # noqa: E402
from twin import repro as R  # noqa: E402

ORC_FACTOR = 1.73
PACK_H = 8.0                     # m12 hours of loop rows a job
CHECKS = ROOT / "twin" / "out" / "checks"
SPARSE_SEARCH_S = 3.0            # CPU-s a sparse-GP decision's search (search_check: 1.0 to 4.5 at decision 10)


def loop_base_seconds():
    out = defaultdict(list)
    for p in sorted((ROOT / "twin" / "out" / "policies").glob("rows_*_140.jsonl")):
        for line in p.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                out[(r["lab"], r["policy"])].append(float(r["timing"]["total_s"]))
    return {k: st.mean(v) for k, v in out.items()}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--name", default="twin-fix-chain")
    ap.add_argument("--time", default="3-00:00:00")
    ap.add_argument("--mem", default="16G")
    a = ap.parse_args(argv)
    pace = json.loads((CHECKS / "acqopt" / "pace_both.json").read_text())
    old_pace = json.loads((CHECKS / "pace" / "pace_1y.json").read_text())["one_year"]
    ratio_p = CHECKS / "acqopt" / "data" / "loop_timing_ratio.json"
    ratio = json.loads(ratio_p.read_text()) if ratio_p.exists() else {}
    base = loop_base_seconds()
    usable_h = 72.0 - 1.0
    rate_scale = pace["decision_rate"] / 1.17     # decisions a day with both fixes over the old pace model's 1.17
    jobs, k = [], 0

    def add(tier, runs, est_h, basis, chain_jobs=None):
        nonlocal k
        jobs.append(dict(job=k, tier=tier, est_core_h=round(est_h, 2), est_wall_h=round(est_h, 2),
                         est_jobs=chain_jobs or max(1, math.ceil(est_h / usable_h)), basis=basis, runs=runs))
        k += 1

    # ---- tier 1: the 24 exact-GP one-year rows, both fixes
    for c in B.cfgs_of("fix_gp_1y"):
        arm = "qnipv" if "+qnipv" in c["arm"] else "ucb"
        e = pace["arms"].get(arm, {})
        h = e.get("m12_hours")
        add(1, [B.run_id(c)], float(h) if h else 100.0,
            f"pace_both.json {arm}: {h} m12 h (range {e.get('range_m12_hours')})" if h else
            f"pace_both.json has no {arm} estimate yet: 100 m12 h placeholder")
    # ---- tier 2: loop rows, packed
    loop = []
    for n in ("fix_loop_virtual", "fix_loop_truth2"):
        for c in B.cfgs_of(n):
            lab, pol = c["arm"].split(".", 1)
            b, _, tag = pol.partition("~")
            s = base.get((lab, b)) or base.get(("virtual", b)) or 300.0
            f = 1.0 if (tag == "old" or b in B.LOOP_VIRTUAL_BASE) else float(ratio.get(b, 2.5))
            loop.append((B.run_id(c), s * f * ORC_FACTOR / 3600.0))
    loop.sort(key=lambda t: -t[1])
    bins = []                                       # first fit decreasing into PACK_H-hour jobs
    for rid, h in loop:
        for bn in bins:
            if bn[0] + h <= PACK_H:
                bn[0] += h
                bn[1].append(rid)
                break
        else:
            bins.append([h, [rid]])
    for h, rids in bins:
        add(2, rids, h, "committed loop rows' wall time x new/old ratio (loop_timing_ratio.json; 2.5 if unmeasured) "
                        "x 1.73")
    # child 6's twin year: committed CPU + decisions x the sparse search
    c6 = {}
    for p in sorted((ROOT / "twin" / "report" / "out" / "twin" / "rows").glob("*.jsonl")):
        if p.name.endswith(".errors.jsonl"):
            continue
        for line in p.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                if "sparse_hybrid" in r.get("run_id", ""):
                    tm = r.get("timing") or {}
                    c6.setdefault(r["run_id"].split("_s")[0], []).append(
                        (float(tm.get("cpu_s", 0.0)), float(tm.get("n_decisions", 0) or 0)))
    for c in B.cfgs_of("fix_child6"):
        key = B.run_id(c).split("_s")[0]
        v = c6.get(key) or [(700.0, 3300.0)]
        cpu, nd = st.mean(x[0] for x in v), st.mean(x[1] for x in v)
        h = (cpu + nd * SPARSE_SEARCH_S) * ORC_FACTOR / 3600.0
        add(2, [B.run_id(c)], h, f"child 6's rows: {cpu:.0f} CPU-s and {nd:.0f} decisions a row (AMD), plus "
                                 f"{SPARSE_SEARCH_S} s of search a decision, x 1.73")
    # ---- tier 3: each fix alone in the facility
    for c in B.cfgs_of("fix_modes_1y"):
        arm = "qnipv" if "+qnipv" in c["arm"] else "ucb"
        h = old_pace[arm]["if_inflight_cleared_m12_hours"] * rate_scale
        add(3, [B.run_id(c)], h, f"old pace model's 'if in flight cleared' ({old_pace[arm]['if_inflight_cleared_m12_hours']}"
                                 f" m12 h) x {rate_scale:.2f} (decisions a day, both fixes over old)")
    srch = pace["arms"].get("ucb", {})
    ucb_ratio = srch.get("search_over_list_at_400")
    for c in B.cfgs_of("fix_modes_120d"):
        arm = "qnipv" if "+qnipv" in c["arm"] else "ucb"
        h_old = old_pace[arm]["m12_hours_by_day"]["120"]
        if "~old" in c["arm"]:
            h, basis = h_old, f"old pace model to day 120: {h_old} m12 h"
        else:
            r_ = 3.5 if arm == "qnipv" else float(ucb_ratio or 4.0)
            h, basis = h_old * r_, (f"old pace model to day 120 ({h_old} m12 h) x {r_:.1f}, the new search over the old "
                                    "list at 400 results (an estimate: the new search with hundreds of pending runs "
                                    "was not measured)")
        add(3, [B.run_id(c)], h, basis)
    tiers = defaultdict(lambda: dict(jobs=0, rows=0, m12_hours=0.0))
    for j in jobs:
        t = tiers[j["tier"]]
        t["jobs"] += 1
        t["rows"] += len(j["runs"])
        t["m12_hours"] = round(t["m12_hours"] + j["est_core_h"], 1)
    plan = dict(name=a.name, experiments=["fix_gp_1y", "fix_loop_virtual", "fix_loop_truth2", "fix_child6",
                                          "fix_modes_1y", "fix_modes_120d"],
                n_runs=sum(len(j["runs"]) for j in jobs), chain=True, workers=1, job_time=a.time, mem=a.mem,
                code_tree=R.code_tree(), commit=R.code()["commit"],
                made_utc=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                tiers={str(t): v for t, v in sorted(tiers.items())},
                est=dict(basis="m12 hours at ORC's factor 1.73 (twin/orc/BRIEF.md); one core a row (CPUS=1); see each "
                               "job's basis. Estimates, not measurements: the chain ledger (orc.sh chain) gives the "
                               "real core-hours", orc_factor=ORC_FACTOR,
                         core_h=round(sum(j["est_core_h"] for j in jobs), 1),
                         core_h_by_tier={str(t): v["m12_hours"] for t, v in sorted(tiers.items())},
                         usable_hours_a_job=usable_h,
                         mem_note="tier 1 peaks near 1.2 GB a decision (pace_both.json); tier 3's UCB rows on the old "
                                  "pending matching reach about 8.8 GB by day 120 (pace_1y.json), so MEM=16G covers "
                                  "all three tiers and MEM=8G tiers 1 and 2"),
                too_long=[], jobs=jobs)
    out = B.PLANS / f"{a.name}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(plan, indent=1) + "\n")
    print(json.dumps({k_: v for k_, v in plan.items() if k_ != "jobs"}, indent=1))
    print(f"{len(jobs)} jobs -> {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
