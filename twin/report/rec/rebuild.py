#!/usr/bin/env python3
"""Rebuild the data of the stall study's fix rows exactly, from their decision logs (issue 72, 2026-12-31).

    STANDIN_FULL_LOG=<folder> python twin/report/rec/rebuild.py --variant s30_sweep_rp --seeds 0-15 \
        --auto-log <year-one logs of the unchanged cell (engine-search-decision-logs-2026-12-25)> \
        --fix-log <the fix rows' logs (stall-decision-logs-2026-12-31: declog/screen and declog/confirm)> \
        --committed twin/report/out_stall/rows --out <rows> --workers 2

A fix row's decision log holds every log-EI pick it made; the sweep's runs, the lab's noise and every other random
number follow from those picks and the seeds. So ``standin.run_arm(replay=dict(dir=<unchanged cell's log>, until_k=K,
then=<fix row's log>))`` makes the row again without its acquisition search (minutes instead of half an hour), and
with ``STANDIN_FULL_LOG`` set it writes the row's full data log, which the stall study did not keep. The rebuilt row
is checked against the committed one: the run count, the recommended recipe's true height and the best recipe tested
at every decision must be the same.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "stall"))
sys.path.insert(0, str(HERE.parent))


def find_fix_log(root: Path, variant: str, seed: int):
    for sub in ("screen", "confirm", ""):
        p = root / sub / f"standin_{variant}_y1_s{seed}"
        if (p / "decisions.jsonl").exists():
            return p
    raise FileNotFoundError(f"no decision log for {variant} seed {seed} under {root}")


def find_committed(root: Path, variant: str, seed: int):
    for sub in ("screen", "confirm"):
        p = root / sub / f"{variant}_y1_s{seed}.json"
        if p.exists():
            return p
    return None


def curve_cmp(a, b, start=0):
    """How a rebuilt curve compares with the kept one (points from ``start`` on): the number of points, how many
    differ and the largest difference (the curves' days must agree)."""
    a, b = json.loads(json.dumps(a)), json.loads(json.dumps(b))
    if len(a) != len(b) or any(x[0] != y[0] for x, y in zip(a, b)):
        return dict(same_days=False)
    diff = [abs(x[1] - y[1]) for x, y in zip(a[start:], b[start:])]
    return dict(same_days=True, n=len(diff), n_diff=int(sum(v > 0 for v in diff)),
                max_diff=round(max(diff), 5) if diff else 0.0)


def one(task):
    try:
        return _one(task)
    except Exception as e:          # one seed's failure must not stop the others
        return dict(variant=task[0], seed=task[1], error=f"{type(e).__name__}: {e}")


def _one(task):
    variant, seed, auto_log, fix_log, committed, out = task
    import run_fix
    import standin as S
    t0 = time.time()
    fix = run_fix.VARIANTS[variant]
    k = run_fix.branch_k(Path(auto_log), seed, fix.get("switch_days"))
    then = find_fix_log(Path(fix_log), variant, seed)
    tag = f"{variant}_rebuilt"
    row = S.run_arm("auto", seed, 1.0, Path(out), anim_seeds=set(), stall=fix,
                    replay=dict(dir=str(Path(auto_log) / f"standin_auto_y1_s{seed}"), until_k=k, then=str(then)),
                    tag=tag)
    res = dict(variant=variant, seed=seed, time_s=round(time.time() - t0, 1), n_runs=row["n_runs"])
    c = find_committed(Path(committed), variant, seed)
    if c is not None:
        ref = json.loads(c.read_text())
        res.update(committed=str(c.relative_to(Path(committed).parents[0])) if Path(committed).parents else str(c),
                   same_n_runs=row["n_runs"] == ref["n_runs"],
                   best_curve_replayed_part=curve_cmp(row["best_curve"][:k], ref["best_curve"][:k]),
                   best_curve_fix_part=curve_cmp(row["best_curve"], ref["best_curve"], start=k),
                   best_tested=curve_cmp(row["best_tested_curve"], ref["best_tested_curve"]),
                   same_by_year=json.loads(json.dumps(row["by_year"])) == ref["by_year"],
                   frac_y1=row["best_curve"][-1][1], ref_frac_y1=ref["best_curve"][-1][1])
    return res


if __name__ == "__main__":
    import run_fix
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", default="s30_sweep_rp")
    ap.add_argument("--seeds", default="0-15")
    ap.add_argument("--auto-log", required=True)
    ap.add_argument("--fix-log", required=True)
    ap.add_argument("--committed", default=str(HERE.parent / "out_stall" / "rows"))
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--report", default=None)
    a = ap.parse_args()
    tasks = [(a.variant, s, a.auto_log, a.fix_log, a.committed, a.out) for s in run_fix.parse_seeds(a.seeds)]
    res = []
    from multiprocessing import get_context
    with get_context("spawn").Pool(a.workers, maxtasksperchild=1) as pool:
        for r in pool.imap_unordered(one, tasks):
            print(json.dumps(r), flush=True)
            res.append(r)
    if a.report:
        Path(a.report).write_text(json.dumps(sorted(res, key=lambda r: r["seed"]), indent=1))
