"""What a decision costs with the campaign engine's new search (issue 72, 2026-12-25), from the decision logs of the
stand-in rows made on the runner (``CAMPAIGN_DECISION_LOG``, kept out of git) and the rows' own timings.

    python twin/out/checks/engine_search/pick_cost.py [LOG_DIR]      # default /tmp/declogs -> pick_cost.json

Per arm, acquisition kind and batch size: decisions, picks, the optimizer's CPU seconds a pick (``optimize_pick``,
one thread), the wall seconds a pick between one decision's log and the next (the whole loop: the list's scores, the
optimizer, the variance update, the log, and the lab's runs and model updates in between), and how the picks
compare with the list's best under the same model. Per row: the acquisition seconds the row measured
(``timing.acquisition_s``: every decision's whole search) over its picks. The runner ran four rows at once on its
four vCPUs (two cores with SMT), so these are loaded-runner seconds; twin/orc/engine_plan.py turns them into ORC
estimates.
"""
from __future__ import annotations

import json
import os
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
ROWS = ROOT / "twin" / "report" / "out" / "standin_fix" / "rows"


def one_log(d: Path) -> dict:
    L = [json.loads(x) for x in (d / "decisions.jsonl").read_text().splitlines() if x.strip()]
    ts = []
    for x in L:
        p = d / f"d{x['k']:06d}.npz"
        ts.append(os.path.getmtime(p) if p.exists() else None)
    by = {}
    for i, x in enumerate(L):
        key = f"{x['kind']}_B{len(x['picks'])}"
        a = by.setdefault(key, dict(decisions=0, picks=0, cpu_s=0.0, wall_s=0.0, wall_picks=0, optimized=0,
                                    above=0, equal=0, ratios=[], log_gains=[]))
        a["decisions"] += 1
        a["picks"] += len(x["picks"])
        a["cpu_s"] += sum(float(p.get("cpu_s", 0.0)) for p in x["picks"])
        if i > 0 and ts[i] is not None and ts[i - 1] is not None:
            a["wall_s"] += ts[i] - ts[i - 1]
            a["wall_picks"] += len(x["picks"])
        for p in x["picks"]:
            v, r = p.get("value"), p.get("raw_best")
            a["optimized"] += p.get("src") == "optimized"
            if v is None or r is None:
                continue
            if v > r * (1 + 1e-12) if r >= 0 else v > r + 1e-12:
                a["above"] += 1
            elif abs(v - r) <= 1e-12 * max(1.0, abs(r)):
                a["equal"] += 1
            if x["kind"].startswith("qnipv") and r > 0:
                a["ratios"].append(v / r)
            elif x["kind"] in ("ei", "ucb"):
                a["log_gains"].append(v - r)
    out = {}
    for key, a in by.items():
        out[key] = dict(decisions=a["decisions"], picks=a["picks"],
                        cpu_s_per_pick=round(a["cpu_s"] / max(a["picks"], 1), 4),
                        wall_s_per_pick=round(a["wall_s"] / a["wall_picks"], 4) if a["wall_picks"] else None,
                        optimized_share=round(a["optimized"] / max(a["picks"], 1), 4),
                        above_list_share=round(a["above"] / max(a["picks"], 1), 4),
                        equal_list_share=round(a["equal"] / max(a["picks"], 1), 4))
        if a["ratios"]:
            q = sorted(a["ratios"])
            out[key]["qnipv_over_list"] = dict(median=round(st.median(q), 4), p10=round(q[len(q) // 10], 4),
                                               p90=round(q[(9 * len(q)) // 10], 4))
        if a["log_gains"]:
            q = sorted(a["log_gains"])
            out[key]["log_value_gain"] = dict(median=round(st.median(q), 4), p10=round(q[len(q) // 10], 4),
                                              p90=round(q[(9 * len(q)) // 10], 4))
    return dict(n_decisions=len(L), by_kind=out)


def main(argv) -> int:
    logs = Path(argv[1]) if len(argv) > 1 else Path("/tmp/declogs")
    res = dict(source="decision logs of the runner's stand-in rows (CAMPAIGN_DECISION_LOG), released as a "
                      "pre-release asset (twin/out/checks/engine_search/README.md)", rows={}, arms={})
    pooled = {}
    for d in sorted(logs.glob("standin_*")):
        if not (d / "decisions.jsonl").exists():
            continue
        tag = d.name[len("standin_"):]
        arm = tag.rsplit("_y", 1)[0]
        r = one_log(d)
        row = ROWS / f"{tag}.json"
        if row.exists():
            R = json.loads(row.read_text())
            picks = sum(v["picks"] for v in r["by_kind"].values())
            r["row"] = dict(total_s=R["timing"]["total_s"], acquisition_s=R["timing"]["acquisition_s"],
                            acquisition_s_per_pick=round(R["timing"]["acquisition_s"] / max(picks, 1), 4),
                            n_runs=R["n_runs"], horizon_days=R["horizon_days"])
        res["rows"][tag] = r
        for key, v in r["by_kind"].items():
            p = pooled.setdefault((arm, key), dict(decisions=0, picks=0, cpu=0.0, wall=[], rows=0))
            p["decisions"] += v["decisions"]
            p["picks"] += v["picks"]
            p["cpu"] += v["cpu_s_per_pick"] * v["picks"]
            p["rows"] += 1
            if v["wall_s_per_pick"] is not None:
                p["wall"].append(v["wall_s_per_pick"])
    for (arm, key), p in sorted(pooled.items()):
        res["arms"].setdefault(arm, {})[key] = dict(
            rows=p["rows"], decisions=p["decisions"], picks=p["picks"],
            cpu_s_per_pick=round(p["cpu"] / max(p["picks"], 1), 4),
            wall_s_per_pick_median=round(st.median(p["wall"]), 4) if p["wall"] else None)
    for arm in res["arms"]:
        acq = [v["row"]["acquisition_s_per_pick"] for k, v in res["rows"].items()
               if k.rsplit("_y", 1)[0] == arm and "row" in v]
        tot = [v["row"]["total_s"] for k, v in res["rows"].items() if k.rsplit("_y", 1)[0] == arm and "row" in v]
        res["arms"][arm]["_rows"] = dict(n=len(acq), acquisition_s_per_pick_median=round(st.median(acq), 4) if acq
                                         else None, total_s_median=round(st.median(tot), 1) if tot else None)
    (HERE / "pick_cost.json").write_text(json.dumps(res, indent=1) + "\n")
    for arm, v in res["arms"].items():
        print(arm, json.dumps(v))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
