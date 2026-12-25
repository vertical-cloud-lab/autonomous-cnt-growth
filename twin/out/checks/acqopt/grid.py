"""The step-4 measurement grid (issue 72, 2026-12-25): twin/policy_loop.py campaigns in a set order, so that a whole
phase (every seed of its arms) finishes before the next starts.

    OMP_NUM_THREADS=1 python twin/out/checks/acqopt/grid.py LAB RUNS SEEDS WORKERS OUTDIR PHASE1 [PHASE2 ...]

Each PHASE is a comma list of arms (mode tags allowed: "qnipv~old" is qNIPV as on main at ade0b72, same seeds).
Writes OUTDIR/<arm>_s<seed>_<lab>_<runs>.json, one campaign each, as ``policy_loop.py --arms`` does (and skips the
ones already there). TWIN_DECISION_LOG, if set, keeps every new-search decision's raw data (twin/acqopt.py).
"""
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
sys.path.insert(0, ROOT)
from twin import policy_loop as PL  # noqa: E402

def main(argv):
    lab, runs, seeds, workers, outdir = argv[1], int(argv[2]), PL.parse_range(argv[3]), int(argv[4]), argv[5]
    Path(outdir).mkdir(parents=True, exist_ok=True)
    tasks = [(a, s, runs, 7, lab, outdir) for ph in argv[6:] for s in seeds for a in ph.split(",")]
    with ProcessPoolExecutor(workers) as ex:
        futs = {ex.submit(PL._one, t): t for t in tasks}
        for f in as_completed(futs):
            try:
                path, dt, st = f.result()
                print(f"{time.strftime('%H:%M:%S')} {st} {Path(path).name} {dt:.0f}s", flush=True)
            except Exception as e:
                print(f"{time.strftime('%H:%M:%S')} FAILED {futs[f]} {e!r}", flush=True)


if __name__ == "__main__":
    main(sys.argv)
