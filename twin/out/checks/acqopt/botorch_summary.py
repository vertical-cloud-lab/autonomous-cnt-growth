#!/usr/bin/env python3
"""Summarize botorch_check.py's rows: per arm, how often the twin's search and BoTorch's ``optimize_acqf`` reach the
same acquisition value, and which is higher otherwise (issue 72, 2026-12-25).

    python twin/out/checks/acqopt/botorch_summary.py data/botorch_check_truth2.jsonl botorch_check_summary.json

Two values count as the same when they differ by at most 1 % of BoTorch's gain over the best raw start of the pick
(``raw_best``). ``worst_rel`` and ``best_rel`` are the twin's value minus BoTorch's, over that gain.
"""
import json
import sys
from collections import defaultdict

import numpy as np


def main(argv=None):
    argv = argv or sys.argv[1:]
    rows = defaultdict(list)
    for line in open(argv[0]):
        if line.strip():
            r = json.loads(line)
            rows[r["arm"]].append(r)
    out = {}
    for arm, rs in rows.items():
        t = np.array([r["twin"] for r in rs])
        b = np.array([r["botorch"] for r in rs])
        raw = np.array([r["raw_best"] for r in rs])
        gain = np.abs(b - raw)
        rel = (t - b) / np.where(gain > 0, gain, np.nan)
        out[arm] = dict(picks=len(rs), decisions=len({r["decision"] for r in rs}),
                        same_within_1pct_of_gain=int((np.abs(rel) <= 0.01).sum()),
                        twin_better=int((rel > 0.01).sum()), botorch_better=int((rel < -0.01).sum()),
                        median_rel=float(np.nanmedian(rel)), worst_rel=float(np.nanmin(rel)),
                        best_rel=float(np.nanmax(rel)), mean_d=float(np.mean(t - b)),
                        cpu_twin_med=float(np.median([r["twin_cpu_s"] for r in rs])),
                        cpu_bt_med=float(np.median([r["botorch_cpu_s"] for r in rs])))
        print(arm, out[arm])
    if len(argv) > 1:
        json.dump(out, open(argv[1], "w"), indent=1)
    return out


if __name__ == "__main__":
    main()
