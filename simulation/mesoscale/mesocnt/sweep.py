#!/usr/bin/env python3
"""Run-9 forest sweep on the runner: areal density (pitch) x waviness amplitude x seed, plus the
checks (loading rate, temperature, lateral size). Each job is one forest.py process on one core.

    python sweep.py --workers 4                 # about 4 h on the 4-vCPU runner (the 100 A pair takes most of it)
    python sweep.py --only p200_a30_s1 --workers 1
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out" / "forest"
BASE = dict(nx=6, ny=6, height=2000, max_strain=0.15, load_ns=6.0, T=10.0, relax_ps=300.0, bin_strain=0.001,
            wl_min=1000, wl_max=3000, jitter=0.15)


def job(name, **kw):
    p = dict(BASE)
    p.update(kw)
    return name, p


JOBS = [
    job("p200_a40_s1", pitch=200, amp=40, seed=1, nve_ps=50.0),
    job("p100_a40_s1", pitch=100, amp=40, seed=1),
    job("p300_a40_s1", pitch=300, amp=40, seed=1),
    job("p200_a10_s1", pitch=200, amp=10, seed=1),
    job("p100_a10_s1", pitch=100, amp=10, seed=1),
    job("p300_a10_s1", pitch=300, amp=10, seed=1),
    job("p200_a40_s1_rate2", pitch=200, amp=40, seed=1, rate_factor=2.0),
    job("p200_a40_s2", pitch=200, amp=40, seed=2),
    job("p100_a40_s2", pitch=100, amp=40, seed=2),
    job("p300_a40_s2", pitch=300, amp=40, seed=2),
    job("p300_a10_s2", pitch=300, amp=10, seed=2),  # added at 07:35: second seeds at the cheapest pitch
    job("p200_a40_s1_T300", pitch=200, amp=40, seed=1, T=300.0),
    job("p200_a40_s1_rate0.5", pitch=200, amp=40, seed=1, rate_factor=0.5),
    job("p200_a40_s1_10x10", pitch=200, amp=40, seed=1, nx=10, ny=10),
]


def run(name, p, py, lmp):
    out = OUT / f"{name}.json"
    if out.exists():
        return name, "exists", 0.0
    args = [py, str(HERE / "forest.py"), "--work", f"/tmp/run9/forest/{name}", "--out", str(out)]
    if lmp:
        args += ["--lmp", lmp]
    for k, v in p.items():
        args += [f"--{k.replace('_', '-')}", str(v)]
    t0 = time.time()
    r = subprocess.run(args, capture_output=True, text=True)
    (OUT / "logs").mkdir(parents=True, exist_ok=True)
    (OUT / "logs" / f"{name}.txt").write_text(r.stdout[-4000:] + "\n" + r.stderr[-4000:])
    return name, ("ok" if r.returncode == 0 else f"failed rc={r.returncode}"), time.time() - t0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--lmp", default=None)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = [j for j in JOBS if not a.only or j[0] in a.only]
    with ThreadPoolExecutor(a.workers) as ex:
        futs = [ex.submit(run, n, p, sys.executable, a.lmp) for n, p in jobs]
        for f in futs:
            n, status, dt = f.result()
            print(f"{time.strftime('%H:%M:%S')} {n}: {status} ({dt / 60:.1f} min)", flush=True)


if __name__ == "__main__":
    main()
