#!/usr/bin/env python3
"""Re-cut a twin plan as a chained plan: its rows checkpoint (twin/checkpoint.py) and run across jobs (orc.sh).

    python twin/orc/chain_plan.py SOURCE_PLAN --name NAME --arm ARM [--time 3-00:00:00] [--mem 24G]
        [--pace twin/out/checks/pace/pace_1y.json]

One row a job (a chain per row), ``chain: true`` (orc.sh submit then sets TWIN_CHAIN=1, --signal and --no-requeue),
the code tree and commit of HEAD (cut it only once the code is committed: a job refuses another code tree), and the
estimates the pace model gives for ``ARM`` (ucb or qnipv): m12 hours a row, 72 h jobs a row, core-hours. The
estimates are the pace model's, not a measurement of these rows: the ledger (orc.sh chain) gives the real ones.
Nothing is submitted.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))
from twin import repro as R  # noqa: E402
import twin_orc as O  # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source")
    ap.add_argument("--name", required=True)
    ap.add_argument("--arm", required=True, choices=("ucb", "qnipv"))
    ap.add_argument("--time", default="3-00:00:00")
    ap.add_argument("--mem", default="24G")
    ap.add_argument("--pace", default=str(ROOT / "twin" / "out" / "checks" / "pace" / "pace_1y.json"))
    a = ap.parse_args(argv)
    src = json.loads(Path(a.source).read_text())
    runs = [r for j in src["jobs"] for r in j["runs"]]
    pace_p = Path(a.pace)
    pace = json.loads(pace_p.read_text())
    one = pace["one_year"][a.arm]
    job_h = O.slurm_seconds(a.time) / 3600.0
    usable_h = job_h - 0.5 - 0.5                  # Slurm's warning (CHAIN_WARN_S 1800) and staging (STAGE_MARGIN_S)
    row_h = float(one["m12_hours"])
    jobs_per_row = math.ceil(row_h / usable_h)
    plan = dict(
        name=a.name, experiments=src.get("experiments"), n_runs=len(runs), chain=True, workers=1,
        job_time=a.time, mem=a.mem, code_tree=R.code_tree(), commit=R.code()["commit"],
        made_utc=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        est=dict(basis=f"{pace_p.relative_to(ROOT)} (sha256 {hashlib.sha256(pace_p.read_bytes()).hexdigest()[:16]}): "
                       "the pace model's m12 hours a row, at ORC's factor 1.73; not a measurement of these rows",
                 m12_hours_a_row=row_h, jobs_a_row=jobs_per_row, jobs=jobs_per_row * len(runs),
                 core_h=round(row_h * len(runs), 1), usable_hours_a_job=usable_h,
                 peak_gb_at_day=one.get("peak_gb_at_day"),
                 stalls_at_day=one.get("stalls_on_m12_at_day"),
                 m12_hours_to_stall_a_row=one.get("m12_hours_to_stall"),
                 jobs_to_stall_a_row=(math.ceil(one["m12_hours_to_stall"] / usable_h)
                                      if one.get("m12_hours_to_stall") else None),
                 chain_max_jobs=40,
                 if_inflight_cleared_m12_hours_a_row=one.get("if_inflight_cleared_m12_hours"),
                 verdict=("do not submit: past the stall day one decision takes longer than a job, so the chain "
                          "stops there (and CHAIN_MAX stops it after 40 jobs); see twin/orc/CHAINS.md"
                          if one.get("stalls_on_m12_at_day") else
                          "fits the chain: about {} job(s) a row".format(jobs_per_row))),
        source=dict(plan=Path(a.source).name, code_tree=src.get("code_tree"), commit=src.get("commit")),
        too_long=[],
        jobs=[dict(job=i, est_core_h=row_h, est_wall_h=row_h, est_jobs=jobs_per_row, runs=[r])
              for i, r in enumerate(runs)])
    out = ROOT / "twin" / "out" / "bench" / "plans" / f"{a.name}.json"
    out.write_text(json.dumps(plan, indent=1) + "\n")
    print(json.dumps({k: plan[k] for k in ("name", "n_runs", "code_tree", "commit", "job_time", "mem", "est")},
                     indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
