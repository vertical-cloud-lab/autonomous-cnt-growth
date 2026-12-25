#!/usr/bin/env python3
"""New over old time a policy-loop campaign takes, per BO arm, from a grid run here (issue 72, 2026-12-25): the ratio
twin/orc/fix_plan.py scales the committed rows' times by to size the loop rows it hands to ORC.

    python twin/out/checks/acqopt/timing_ratio.py GRID_DIR OUT.json

GRID_DIR holds grid.py's campaigns, each BO arm untagged (both fixes) and ``<arm>~old`` on the same seeds. For each
arm: the median over seeds of the campaign's wall time with both fixes over its wall time with the old code (same
seed), and the same for the policy's own seconds. Both modes ran side by side on the same runner, so they shared its
CPUs the same way. Arms not measured here keep fix_plan.py's default (2.5).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np


def main(argv):
    rows = {}
    for p in sorted(Path(argv[1]).glob("*.json")):
        r = json.loads(p.read_text())
        rows.setdefault(r["policy"], {})[int(r["seed"])] = r
    out = dict(source=str(argv[1]), note=__doc__.split("\n\n")[0].strip(), arms={})
    ratio = {}
    for x in sorted(k for k in rows if "~" not in k and f"{k}~old" in rows):
        S = sorted(set(rows[x]) & set(rows[f"{x}~old"]))
        tot = [rows[x][s]["timing"]["total_s"] / rows[f"{x}~old"][s]["timing"]["total_s"] for s in S]
        pol = [rows[x][s]["timing"]["policy_s"] / max(rows[f"{x}~old"][s]["timing"]["policy_s"], 1e-9) for s in S]
        out["arms"][x] = dict(seeds=S, total_ratio_median=round(float(np.median(tot)), 3),
                              policy_ratio_median=round(float(np.median(pol)), 3),
                              total_s_new_median=round(float(np.median([rows[x][s]["timing"]["total_s"] for s in S])), 1),
                              total_s_old_median=round(float(np.median([rows[f"{x}~old"][s]["timing"]["total_s"]
                                                                        for s in S])), 1))
        ratio[x] = out["arms"][x]["total_ratio_median"]
    out.update(ratio)                              # fix_plan.py reads ratio[arm] at the top level
    Path(argv[2]).write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(ratio, indent=1))


if __name__ == "__main__":
    main(sys.argv)
