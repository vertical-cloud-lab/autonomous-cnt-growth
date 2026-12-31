#!/usr/bin/env python3
"""How many distinct recipes each log-EI batch holds (issue 72, 2026-12-31), from decision logs.

    python twin/report/stall/batch_distinct.py <decision-log folder> [...] [--out file.json]

Each folder is one row's decision log (``standin_<arm or fix>_y<years>_s<seed>/``: ``decisions.jsonl`` and one
``d<k>.npz`` per decision, as ``simulation/campaign/engine.py`` ``DecisionLog`` writes them). For every log-EI
decision (``kind`` ``ei`` or ``nei``) it reads the batch's optimized picks (``U_picks``, unit cube) and counts the
distinct recipes: picks closer than ``--tol`` (0.01 of the unit cube, the largest coordinate difference) are the same
recipe, grouped greedily in pick order. It reports, per folder: the EI decisions, picks, distinct recipes across the
year's EI picks, the median distinct recipes per decision and its share of the batch, the median batch, and the median
over decisions of the largest coordinate spread within a batch. Runs a fix gives to something other than EI (the sweep
beside EI) are not EI picks and are not counted.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np


def groups(U, tol):
    """Greedy grouping of rows of U (in order) by the largest coordinate difference < tol; returns the group heads."""
    heads = []
    for u in U:
        if not any(np.abs(u - h).max() < tol for h in heads):
            heads.append(u)
    return heads


def folder_stats(d: Path, tol: float) -> dict:
    lines = [json.loads(x) for x in (d / "decisions.jsonl").read_text().splitlines() if x.strip()]
    per, allp, spread, sizes = [], [], [], []
    for L in lines:
        if L.get("kind") not in ("ei", "nei"):
            continue
        p = d / f"d{int(L['k']):06d}.npz"
        if not p.exists():
            continue
        with np.load(p, allow_pickle=False) as z:
            if "U_picks" not in z.files:
                continue
            U = np.asarray(z["U_picks"], float)
        if not len(U):
            continue
        per.append((len(U), len(groups(U, tol))))
        spread.append(float((U.max(0) - U.min(0)).max()))
        sizes.append(len(U))
        allp.append(U)
    if not per:
        return dict(folder=d.name, ei_decisions=0)
    A = np.vstack(allp)
    return dict(folder=d.name, ei_decisions=len(per), picks=int(len(A)), distinct=len(groups(A, tol)),
                median_distinct_per_decision=float(np.median([b for _, b in per])),
                median_distinct_share=float(np.median([b / a for a, b in per])),
                median_batch=float(np.median(sizes)), max_spread_median=float(np.median(spread)))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folders", nargs="+")
    ap.add_argument("--tol", type=float, default=0.01)
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    rows = [folder_stats(Path(f), a.tol) for f in a.folders]
    for r in rows:
        print(json.dumps(r))
    if a.out:
        Path(a.out).write_text(json.dumps(dict(tol=a.tol, rows=rows), indent=1) + "\n")


if __name__ == "__main__":
    main()
