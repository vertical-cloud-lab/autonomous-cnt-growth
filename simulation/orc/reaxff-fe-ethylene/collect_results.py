#!/usr/bin/env python3
"""Gather the ORC ReaxFF results (run 8) into the layout simulation/md/runner/summarize.py reads.

For every line of cases.csv whose task wrote runs/<tag>/analysis/metrics.json (job.slurm runs
analyze.py on the node), copy timeseries.csv and metrics.json to OUT/<tag>/ and write a done.json
with the case's parameters and the LAMMPS wall time. Then summarize over the full 1 ns:

    python collect_results.py --runs runs --out ../../md/runner/out-orc
    python ../../md/runner/summarize.py --out ../../md/runner/out-orc --twin 1000

Tasks with no analysis are listed as missing; nothing is deleted.
"""
import argparse
import csv
import json
import re
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent


def wall_seconds(log):
    m = re.search(r"Total wall time: (\d+):(\d+):(\d+)", log.read_text()) if log.exists() else None
    return int(m[1]) * 3600 + int(m[2]) * 60 + int(m[3]) if m else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default=str(HERE / "runs"))
    ap.add_argument("--cases", default=str(HERE / "cases.csv"))
    ap.add_argument("--out", default=str(HERE.parent.parent / "md" / "runner" / "out-orc"))
    a = ap.parse_args()
    runs, out = Path(a.runs), Path(a.out)
    done, missing = 0, []
    for c in csv.DictReader(open(a.cases)):
        src = runs / c["tag"] / "analysis"
        if not (src / "metrics.json").exists():
            missing.append(c["tag"])
            continue
        dst = out / c["tag"]
        dst.mkdir(parents=True, exist_ok=True)
        for f in ("timeseries.csv", "metrics.json"):
            shutil.copy(src / f, dst / f)
        rec = {"set": c["set"], "tag": c["tag"], "T": int(c["T_K"]), "seed": int(c["seed"]),
               "radius": float(c["radius_A"]), "box": float(c["box_A"]), "n_c2h4": int(c["n_c2h4"]),
               "n_h2": int(c["n_h2"]), "ps": float(c["ns"]) * 1000.0, "ranks": int(c["ranks"]), "dt_fs": 0.25,
               "wall_s": wall_seconds(runs / c["tag"] / "log.lammps") or 0, "source": "ORC"}
        (dst / "done.json").write_text(json.dumps(rec, indent=1) + "\n")
        done += 1
    print(f"{done} tasks collected into {out}; {len(missing)} missing" + (f": {' '.join(missing)}" if missing else ""))


if __name__ == "__main__":
    main()
