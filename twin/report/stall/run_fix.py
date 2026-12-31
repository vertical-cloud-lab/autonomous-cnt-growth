#!/usr/bin/env python3
"""Run the stall fixes on the stand-in cell (issue 72, 2026-12-31).

    python twin/report/stall/run_fix.py --variants base,sweep --seeds 0-3 --years 1.5 \
        --declog <folder with standin_auto_y1_s<seed>/> --out twin/report/out_stall/rows --workers 4

Each fix branches from the logged campaign (``auto``, each pick optimized; the year-one decision logs of the
pre-release ``engine-search-decision-logs-2026-12-25``): the first BO decisions are replayed from the log up to the
fix's branch point (the switch to log EI, or the earlier switch the fix asks for), so every fix and the unchanged
baseline (``base``) start the log-EI phase from the same state, and only that phase is simulated again. Arms that
don't branch (``--scratch``: the old list, one factor at a time, random search) run from day 0 with
``standin.run_arm``. Every row is written as ``<variant>_y<years>_s<seed>.json``.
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
sys.path.insert(0, str(HERE.parent))

# the fixes; every key is a ``standin.run_arm(stall=...)`` option. "base" is the unchanged arm, branched the same way.
VARIANTS = {
    "base": {},
    "switch30": {"switch_days": 30.0},
    "switch0": {"switch_days": 0.0},
    "nei": {"acq": "nei", "n_inc": 32},
    "noleft": {"leftover": False},
    "ind_top": {"inducing": "top", "refit_obs": 12000, "refit_at_branch": True},
    "tr": {"tr": {}},
    "sweep": {"sweep": dict(share=0.25, levels=11, span=0.25, shrink=0.6, center="leader", first="full")},
    "sweep_m": {"sweep": dict(share=0.25, levels=11, span=0.25, shrink=0.6, center="measured", first="full")},
}
# combinations: the earlier switch with the leader sweep, and with the top-weighted inducing points as well
VARIANTS["s30_sweep"] = {**VARIANTS["switch30"], **VARIANTS["sweep"]}
VARIANTS["s30_sweep_top"] = {**VARIANTS["switch30"], **VARIANTS["sweep"], **VARIANTS["ind_top"]}
SCRATCH = {"list": "auto~list", "ofat": "auto_ofat", "random": "auto_random", "default": "auto"}


def branch_k(declog: Path, seed: int, switch_days: float | None) -> int:
    """The first logged BO decision at or after the fix's switch (operating days), from the arm's decision log."""
    from standin import SWITCH_DAYS
    sw = SWITCH_DAYS if switch_days is None else switch_days
    for line in (declog / f"standin_auto_y1_s{seed}" / "decisions.jsonl").read_text().splitlines():
        L = json.loads(line)
        if L["day"] >= sw:
            return int(L["k"])
    raise ValueError("the log ends before the switch")


def one(task):
    name, seed, years, out, declog = task
    import standin as S
    p = Path(out) / f"{name}_y{years:g}_s{seed}.json"
    if p.exists():
        return str(p), "skip"
    t, c = time.time(), time.process_time()
    if name in SCRATCH:
        S.run_arm(SCRATCH[name], seed, years, Path(out), anim_seeds=set(), stall={}, tag=name)
    else:
        fix = VARIANTS[name]
        k = branch_k(Path(declog), seed, fix.get("switch_days"))
        S.run_arm("auto", seed, years, Path(out), anim_seeds=set(), stall=fix,
                  replay=dict(dir=str(Path(declog) / f"standin_auto_y1_s{seed}"), until_k=k), tag=name)
    return str(p), round(time.time() - t, 1), round(time.process_time() - c, 1)


def parse_seeds(s):
    out = []
    for part in s.split(","):
        if "-" in part:
            a, b = part.split("-")
            out += list(range(int(a), int(b) + 1))
        else:
            out.append(int(part))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--variants", default="base")
    ap.add_argument("--seeds", default="0-3")
    ap.add_argument("--years", type=float, default=1.5)
    ap.add_argument("--declog", required=True)
    ap.add_argument("--out", default=str(HERE.parent / "out_stall" / "rows"))
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    Path(a.out).mkdir(parents=True, exist_ok=True)
    tasks = [(v, s, a.years, a.out, a.declog) for v in a.variants.split(",") for s in parse_seeds(a.seeds)]
    if a.workers <= 1:
        for t in tasks:
            print(one(t), flush=True)
    else:
        from multiprocessing import get_context
        with get_context("spawn").Pool(a.workers) as pool:
            for r in pool.imap_unordered(one, tasks):
                print(r, flush=True)
