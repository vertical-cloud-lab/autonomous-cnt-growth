"""Run the preheat-tube matrix: tube_cht.py (OpenFOAM) then exposure.py (random walk) per case, N at a time.

Usage: python run_matrix.py [--workers 3] [--work /tmp/cfd-runs/tube] [--only name1,name2]
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
PY = sys.executable
# (composition, sccm, set point C, mesh, profile shape, g_cap or g100, tag); fine mesh first (the longest)
CASES = [
    ("byuA", 1200, 750, "fine", "chart", 0.5, ""),
    ("byuA", 1200, 750, "medium", "chart", 0.5, ""),
    ("byuA", 1200, 750, "coarse", "chart", 0.5, ""),
    ("byuA", 1200, 1000, "medium", "chart", 0.5, ""),
    ("byuA", 1200, 600, "medium", "chart", 0.5, ""),
    ("byuA", 1200, 900, "medium", "chart", 0.5, ""),
    ("byuA", 1050, 750, "medium", "chart", 0.5, ""),
    ("byuA", 850, 1000, "medium", "chart", 0.5, ""),
    ("byuA", 600, 750, "medium", "chart", 0.5, ""),
    ("byuA", 600, 1000, "medium", "chart", 0.5, ""),
    ("byuA", 200, 750, "medium", "chart", 0.5, ""),
    ("byuA", 200, 1000, "medium", "chart", 0.5, ""),
    ("byuB", 322, 750, "medium", "chart", 0.5, ""),
    ("infil", 389.4, 900, "medium", "chart", 0.5, ""),
    ("mit", 598, 650, "medium", "chart", 0.5, ""),
    ("byuA", 1200, 750, "medium", "chart", 0.3, "gcap03"),
    ("byuA", 1200, 750, "medium", "chart", 0.7, "gcap07"),
    ("byuA", 1200, 750, "medium", "gauss", 0.85, "gauss085"),
]
ITERS = {"coarse": 700, "medium": 1100, "fine": 1800}


def name_of(c):
    comp, q, t, mesh, shape, g, tag = c
    return f"{comp}-{q:g}sccm-{t:g}C-{mesh}" + (f"-{tag}" if tag else "")


def one(c, work, out):
    comp, q, t, mesh, shape, g, tag = c
    nm = name_of(c)
    t0 = time.time()
    log = Path(work) / f"{nm}.driver.log"
    Path(work).mkdir(parents=True, exist_ok=True)
    with open(log, "w") as f:
        r = subprocess.run([PY, str(HERE / "tube_cht.py"), "--case", comp, "--q", str(q), "--tset", str(t), "--mesh",
                            mesh, "--shape", shape, "--gcap" if shape == "chart" else "--g100", str(g),
                            "--iters", str(ITERS[mesh]), "--work", work, "--out", out]
                           + (["--tag", tag] if tag else []), stdout=f, stderr=subprocess.STDOUT)
        if r.returncode == 0:
            r = subprocess.run([PY, str(HERE / "exposure.py"), str(Path(work) / nm), "--tset", str(t), "--case", comp,
                                "--q", str(q), "--n", "20000", "--out", out], stdout=f, stderr=subprocess.STDOUT)
    return nm, r.returncode, time.time() - t0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--work", default="/tmp/cfd-runs/tube")
    ap.add_argument("--out", default=str(HERE / "out"))
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    cases = [c for c in CASES if not a.only or name_of(c) in a.only.split(",")]
    with ThreadPoolExecutor(a.workers) as ex:
        for nm, rc, dt in ex.map(lambda c: one(c, a.work, a.out), cases):
            print(f"{nm}: rc={rc} {dt/60:.1f} min", flush=True)


if __name__ == "__main__":
    main()
