#!/usr/bin/env python3
"""Ph9: the narrated videos' Lu 2012 flat-punch match, read from the committed model curves (c0fa957).

v3 (`media/narrated/2026-12-12-v3/script.md:101`) says the forest model's prediction "comes within a few percent of
the pressure Lu and coworkers measured"; v4 (`2026-12-13-v4/script.md:156`) says "0.58 megapascals, inside the 0.50 to
0.60 that Lu and coworkers measured". The 0.58 is the model's mean punch pressure at depth d/2a = 0.10
(`simulation/forest-mechanics/out/indentation/lu2012.json`, case "G x1"). This compares it with the repo's own reading
of Lu's Fig. 2 (`simulation/forest-mechanics/literature/pi-fulltext-notes.md:40-44`: a roughly linear rise to 0.40 MPa
at d/2a = 0.11 for the 215 um forest, a knee at 0.12-0.13, a plateau of 0.55 MPa, band 0.50 to 0.60, from 0.18-0.20).

Reads committed outputs only (the solver needs numba, which this runner lacks):
    simulation/forest-mechanics/out/indentation/lu2012.json and lu2012_curves.csv

    python ph9_lu2012.py      # a second
"""
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[5]
D = ROOT / "simulation/forest-mechanics/out/indentation"
S = json.loads((D / "lu2012.json").read_text())
SY = S["model_sigma_y_MPa"]
NAMES = [c["case"] for c in S["cases"]]
RAW = np.genfromtxt(D / "lu2012_curves.csv", delimiter=",", skip_header=1)   # the header's names contain commas


def curve(n):
    i = NAMES.index(n)
    x, p = RAW[:, 2 * i], RAW[:, 2 * i + 1]
    m = ~np.isnan(x)
    return x[m], p[m]


def window(n, lo, hi):
    """Mean pressure, the zero-depth extrapolation P_m (the case script's `plateau`) and P_m / sigma_y over [lo, hi],
    dropping a case's last sample (where an unstable case stops)."""
    x, p = curve(n)
    s = (x >= lo) & (x <= min(hi, x.max() - 0.002))
    k, b = np.polyfit(x[s], p[s], 1)
    return p[s].mean(), b, b / SY, k, x[s].max()


x1, p1 = curve("G x1")
lu10 = 0.40 * 0.10 / 0.11                      # Lu's reading: linear rise to 0.40 MPa at d/2a = 0.11
print("Lu 2012 (215 um, 100 um flat punch): plateau 0.55 MPa (band 0.50 to 0.60) from d/2a 0.18-0.20; P_m 0.56;"
      " P_m / sigma_y 1.15")
print(f"G x1 at d/2a 0.10: {np.interp(0.10, x1, p1):.4f} MPa (the videos' 0.58); Lu's curve there about {lu10:.2f} MPa,"
      f" so the model is {np.interp(0.10, x1, p1) / lu10:.1f} times Lu at that depth")
print(f"G x1 first reaches 0.55 MPa at d/2a {x1[np.argmax(p1 >= 0.55)]:.3f}; Lu reaches its plateau at 0.18-0.20")
print("\nThe case script's own reading (mean and P_m over 0.15-0.30), and narrower windows:")
for n, lo, hi in (("G x1", 0.15, 0.30), ("G x1", 0.15, 0.26), ("G x1", 0.18, 0.26)):
    m, b, r, k, xe = window(n, lo, hi)
    print(f"  {n:<26} d/2a {lo:.2f}-{xe:.3f}: mean {m:.3f} MPa, P_m {b:.3f}, P_m/sigma_y {r:.2f}, slope {k:+.2f}")
xs = x1 > 0.26
print(f"  G x1 past d/2a 0.26: largest step between samples {np.abs(np.diff(p1[xs])).max():.3f} MPa "
      f"(the run's end oscillates; the case was flagged stable to full depth)")
print("\nMean pressure at Lu's plateau depths (from 0.18, or 0.15 for the finer mesh, to each case's end):")
for n in NAMES:
    lo = 0.15 if "mesh h/2" in n and "G x1" in n else 0.18
    x, _ = curve(n)
    if x.max() - 0.002 < lo + 0.01:
        print(f"  {n:<26} stops at d/2a {x.max():.3f}, before Lu's plateau depths")
        continue
    hi = 0.26 if n == "G x1" else 0.30
    m, b, r, k, xe = window(n, lo, hi)
    print(f"  {n:<26} d/2a {lo:.2f}-{xe:.3f}: {m:.3f} MPa ({100 * (m / 0.55 - 1):+.0f} % against 0.55)")
