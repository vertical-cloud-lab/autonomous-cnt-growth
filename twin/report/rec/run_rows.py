#!/usr/bin/env python3
"""Run stand-in rows for the recommendation study (issue 72, 2026-12-31) in a stated order, one pool.

    STANDIN_FULL_LOG=<folder> CAMPAIGN_DECISION_LOG=<folder> python twin/report/rec/run_rows.py \
        --tasks s30_sweep_rp:0-3 rp_c8_top2:0-3 ofat:0-15 --years 1 --declog <year-one logs of the unchanged cell> \
        --out <rows> --workers 4

Each task is ``<variant>:<seeds>`` with the variants of twin/report/stall/run_fix.py (``VARIANTS``, ``SCRATCH``,
``SCRATCH_FIX``); the fixes branch from the logged campaign at their switch, as run_fix.py does, and the scratch arms
run from day 0. Tasks start in the order given.
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "stall"))
sys.path.insert(0, str(HERE.parent))

import run_fix  # noqa: E402

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--tasks", nargs="+", required=True)
    ap.add_argument("--years", type=float, default=1.0)
    ap.add_argument("--declog", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    Path(a.out).mkdir(parents=True, exist_ok=True)
    tasks = []
    for t in a.tasks:
        name, seeds = t.split(":")
        for s in run_fix.parse_seeds(seeds):
            tasks.append((name, s, a.years, a.out, a.declog))
    from multiprocessing import get_context
    with get_context("spawn").Pool(a.workers, maxtasksperchild=1) as pool:
        for r in pool.imap_unordered(run_fix.one, tasks):
            print(r, flush=True)
