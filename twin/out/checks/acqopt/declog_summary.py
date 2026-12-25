#!/usr/bin/env python3
"""Every pick of every logged decision (issue 72, 2026-12-25): how often the new search beat the old candidate list's
best on the same fitted model, by how much, and how its starts agreed.

    python twin/out/checks/acqopt/declog_summary.py DECLOG_DIR [DECLOG_DIR ...] --out declog_summary.json

DECLOG_DIR holds one folder per campaign (<arm>_s<seed>/decisions.jsonl, written by twin/acqopt.py ``DecisionLog``
when TWIN_DECISION_LOG is set). For each pick: ``value`` is the search's end point, ``raw_best`` the best run of the
arm's old candidate list scored on the same model with the same earlier picks and pending runs (the list the old
code picked from), ``end_values`` where each start ended. Gains are differences for log-scale acquisitions (qLogNEI,
log EI) and ratios otherwise.
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

LOG_KINDS = ("qlognei", "logei", "lognei", "sparse_ei", "ei")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("dirs", nargs="+")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    by = defaultdict(lambda: dict(picks=0, beat=0, tie=0, below=0, gains=[], agree=[], polish_moved=0, cpu=[],
                                  decisions=0, campaigns=set(), status_nonzero=0))
    for d in a.dirs:
        for f in sorted(Path(d).glob("*/decisions.jsonl")):
            camp = f.parent.name
            for line in f.read_text().splitlines():
                if not line.strip():
                    continue
                r = json.loads(line)
                arm = r.get("policy", camp.rsplit("_s", 1)[0])
                kind = r.get("kind", "")
                b = by[arm]
                b["decisions"] += 1
                b["campaigns"].add(camp)
                for p in r.get("picks", []):
                    v, rb = p.get("value"), p.get("raw_best")
                    if v is None or rb is None or not np.isfinite(v) or not np.isfinite(rb):
                        continue
                    b["picks"] += 1
                    tol = 1e-9 * max(1.0, abs(rb))
                    if v > rb + tol:
                        b["beat"] += 1
                    elif v >= rb - tol:
                        b["tie"] += 1
                    else:
                        b["below"] += 1
                    if kind in LOG_KINDS or rb < 0:
                        b["gains"].append(v - rb)
                    elif rb > 0:
                        b["gains"].append(v / rb)
                    ev = [x for x in (p.get("end_values") or []) if x is not None and np.isfinite(x)]
                    if ev:
                        best = max(ev)
                        scale = max(abs(best - rb), 1e-12)
                        b["agree"].append(sum(1 for x in ev if best - x <= 1e-3 * scale) / len(ev))
                    for pl in p.get("polish") or []:
                        if pl.get("after", 0) > pl.get("before", 0) + 1e-12:
                            b["polish_moved"] += 1
                            break
                    if p.get("status") not in (0, None):
                        b["status_nonzero"] += 1
                    if p.get("cpu_s") is not None:
                        b["cpu"].append(p["cpu_s"])
    out = {}
    for arm, b in sorted(by.items()):
        g = np.array(b["gains"], float)
        log_scale = arm in ("qlognei", "nipv_then_lognei", "pigp_qlognei", "sparse_ei", "cost_aware")
        out[arm] = dict(campaigns=len(b["campaigns"]), decisions=b["decisions"], picks=b["picks"],
                        beat_list=b["beat"], tied_list=b["tie"], below_list=b["below"],
                        share_beat=round(b["beat"] / max(1, b["picks"]), 3),
                        gain_kind="difference (log scale)" if log_scale else "ratio, or difference when negative",
                        gain_median=round(float(np.median(g)), 4) if len(g) else None,
                        gain_quartiles=[round(float(np.percentile(g, q)), 4) for q in (25, 75)] if len(g) else None,
                        starts_within_0p1pct_median=round(float(np.median(b["agree"])), 3) if b["agree"] else None,
                        polish_improved_share=round(b["polish_moved"] / max(1, b["picks"]), 3),
                        optimizer_status_nonzero=b["status_nonzero"],
                        cpu_s_a_pick_median=round(float(np.median(b["cpu"])), 3) if b["cpu"] else None)
    Path(a.out).write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
