"""Move one arm's runs out of a cut plan into a plan of their own, a fixed number of rows a job, so each part can be
submitted with its own CPUS, MEM and TIME (orc.sh takes one setting of each per plan).

    python twin/orc/split_plan.py twin/out/bench/plans/twin-window-1y.json --arm proposed+qnipv-w24 \\
        --name twin-window-1y-qnipv --rows-per-job 1

Why: in the ORC session of 2026-12-14 the exact-GP qNIPV daily-plan rows kept what each fit left behind (about
45 GB at day 200), so four of them in one four-worker job need more memory than an m12 node has, and the exact-GP
UCB rows had no finished calibration row (its 120-day row ran past 2.5 h on ORC), so they need a long TIME that the
cheap rows don't. Only the plan files change (data, not code): the code tree stays the plan's. Submit the new plan
with CPUS equal to its rows a job (a job runs one row a CPU).
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))


def main(argv=None) -> int:
    from twin import bench as B
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("--arm", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--rows-per-job", type=int, default=1)
    a = ap.parse_args(argv)
    src = Path(a.plan)
    p = json.loads(src.read_text())
    tm = B.timings()
    est = {}
    for j in p["jobs"]:
        for r in j["runs"]:
            est[r] = B.est_seconds(B.parse_id(r), tm) or 3600.0
    mine = [r for j in p["jobs"] for r in j["runs"] if B.parse_id(r)["arm"] == a.arm]
    if not mine:
        print(f"no runs of {a.arm} in {src.name}")
        return 1
    mine.sort(key=lambda r: (-est[r], r))

    def job(i, runs, workers):
        return dict(job=i, est_core_h=round(sum(est[r] for r in runs) / 3600.0, 2),
                    est_wall_h=round(max(max(est[r] for r in runs), sum(est[r] for r in runs) / workers) / 3600.0, 2),
                    max_row_h=round(max(est[r] for r in runs) / 3600.0, 3), runs=runs)
    n = a.rows_per_job
    new = {k: v for k, v in p.items() if k not in ("jobs", "long_rows_apart")}
    new.update(name=a.name, n_runs=len(mine), est_core_h=round(sum(est[r] for r in mine) / 3600.0, 2), workers=n,
               jobs=[job(i, mine[k:k + n], n) for i, k in enumerate(range(0, len(mine), n))],
               split=dict(from_plan=p["name"], arm=a.arm, rows_per_job=n,
                          made_utc=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")))
    keep = []
    for j in p["jobs"]:
        runs = [r for r in j["runs"] if r not in set(mine)]
        if runs:
            keep.append(job(len(keep), runs, p["workers"]))
    p["jobs"] = keep
    p["n_runs"] = sum(len(j["runs"]) for j in keep)
    p["est_core_h"] = round(sum(est[r] for j in keep for r in j["runs"]) / 3600.0, 2)
    p.setdefault("split_out", []).append(dict(arm=a.arm, to_plan=a.name, runs=len(mine)))
    (src.parent / f"{a.name}.json").write_text(json.dumps(new, indent=1) + "\n")
    src.write_text(json.dumps(p, indent=1) + "\n")
    print(f"{a.name}: {len(mine)} runs of {a.arm} in {len(new['jobs'])} jobs of {n}; "
          f"{p['name']} keeps {p['n_runs']} runs in {len(keep)} jobs")
    return 0


if __name__ == "__main__":
    sys.exit(main())
