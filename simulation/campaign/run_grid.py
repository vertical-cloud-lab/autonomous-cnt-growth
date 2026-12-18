#!/usr/bin/env python3
"""Run the campaign grid (policies x seeds x horizon) in parallel, or one slice of it.

    python run_grid.py --seeds 0-11 --years 5 --workers 3                  # here, on the runner
    python run_grid.py --seeds 0-15 --years 10 --slice 3/40 --workers 1    # one slice (ORC array task)

The task list is deterministic: seeds outermost, then policies in POLICIES order, so a slice i/n is
tasks i, i + n, i + 2n, ... (the twin-slices pattern: every slice gets a mix of cheap and costly arms).
A task whose JSON already exists is skipped, so a grid can be resumed or topped up with more seeds.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

POLICIES = ["sobol", "grid", "qnipv", "qnipv_cost", "ucb", "ei", "hybrid"]
YEAR_RUNS = 5854
SAVE_DATA = {"sobol", "qnipv"}   # datasets kept for the surrogate comparison


def parse_range(s):
    out = []
    for part in s.split(","):
        if "-" in part:
            a, b = part.split("-")
            out += list(range(int(a), int(b) + 1))
        else:
            out.append(int(part))
    return out


def tasks(seeds, policies, years):
    return [(p, s, int(round(years * YEAR_RUNS))) for s in seeds for p in policies]


def one(task, outdir, tag):
    import warnings
    warnings.filterwarnings("ignore")
    import campaign as C
    p, s, n = task
    out = Path(outdir) / f"{p}_s{s}_{tag}.json"
    if out.exists():
        return str(out), 0.0, "skipped"
    t0 = time.time()
    C.run(p, s, n, out, save_data=p in SAVE_DATA)
    return str(out), time.time() - t0, "done"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", default="0-11")
    ap.add_argument("--policies", default=",".join(POLICIES))
    ap.add_argument("--years", type=float, default=5.0)
    ap.add_argument("--slice", default=None, help="i/n: run only tasks i, i+n, ...")
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--outdir", default=str(Path("/tmp/campaign_runs")))
    a = ap.parse_args()
    tag = f"{a.years:g}y"
    T = tasks(parse_range(a.seeds), a.policies.split(","), a.years)
    if a.slice:
        i, n = (int(z) for z in a.slice.split("/"))
        T = T[i::n]
    Path(a.outdir).mkdir(parents=True, exist_ok=True)
    log = Path(a.outdir) / f"grid_{tag}.log"
    with ProcessPoolExecutor(a.workers) as ex:
        futs = {ex.submit(one, t, a.outdir, tag): t for t in T}
        for f in as_completed(futs):
            try:
                path, dt, st = f.result()
                msg = f"{time.strftime('%H:%M:%S')} {st} {path} {dt:.0f}s"
            except Exception as e:   # keep going; the log says which task failed
                msg = f"{time.strftime('%H:%M:%S')} FAILED {futs[f]} {e!r}"
            print(msg, flush=True)
            with open(log, "a") as fh:
                fh.write(msg + "\n")
