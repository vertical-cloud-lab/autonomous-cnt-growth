#!/usr/bin/env python3
"""Coupon size and coupons per run: the numbers behind the IF-01 format proposal (ping I, PR 70).

For a square silicon coupon of side s (mm) with a catalyst square of side a = s - 2 b (b: the bare border the
deposition carrier's ledge masks, 1.0 mm), it computes:

- thermal: the temperature spread (max - min) across the catalyst square on the HeatWave 1 in. button heater,
  from the thermal FE model's coupon top-face nodes (design/substrate/thermal/out/*_top.csv), linearly
  interpolated onto a 0.1 mm grid; REQ-301 allows +/-5 K, so a spread of 10 K;
- indent sites: spots at least 3 punch diameters apart and from the forest's edge (design/mechanical/
  specimen-prep.md section 1, RISK-512), on the catalyst square, for 0.5, 1 and 2 mm flat punches;
- camera: the in-situ camera's field is 14.2 x 10.7 mm (design/in-situ/options.md section 4.2), so a catalyst
  square up to 14.2 mm wide puts the whole forest edge in view;
- coupons per 100 mm wafer: squares on a grid with a 0.1 mm dicing kerf, inside a 3 mm edge exclusion and above
  the 32.5 mm primary flat (SEMI M1 for 100 mm), with the best of four grid offsets;
- carrier: the coupon pocket (s + 0.6 mm) must clear the carrier's V-notch tips (3.0 mm deep in a 32 mm wide
  carrier, so 26 mm between tips) and fit the robot's 25.6 mm pocket today.

Writes out/trade.json and out/trade.csv. The figure is figs/coupon_trade.py.

    python design/substrate/coupon/trade.py
"""
from __future__ import annotations

import csv
import json
import math
import re
from pathlib import Path

import numpy as np
from scipy.interpolate import LinearNDInterpolator

HERE = Path(__file__).resolve().parent
THERMAL = HERE.parent / "thermal" / "out"
THERMAL_MEDIUM = HERE.parent / "thermal" / "out_medium"
OUT = HERE / "out"
CASE = re.compile(r"coupon(?P<s>\d+)_f(?P<f>\d+)_(?P<carrier>[a-z]+)_(?P<gas>[a-z0-9]+)_(?P<tset>\d+)")

BORDER = 1.0            # mm, bare border masked by the deposition carrier's ledge (agent-proposed)
KERF = 0.1              # mm, dicing saw kerf (agent-proposed; scribe-and-break has almost none)
WAFER_D = 100.0         # mm, SEMI 100 mm wafer (growth BOM G31)
EDGE_EXCL = 3.0         # mm, edge exclusion (agent-proposed)
FLAT_L = 32.5           # mm, primary flat length, SEMI M1 for 100 mm
CAM_FIELD = (14.2, 10.7)  # mm, in-situ camera field (design/in-situ/options.md 4.2)
CAM_DOF = 2.1           # mm, +/- depth of field (Edmund 0.50X SilverTL, options.md 4.2)
SPACING = 3.0           # punch diameters between spots and from the edge (specimen-prep.md, RISK-512)
PUNCHES = (0.5, 1.0, 2.0)
CARRIER = dict(w=32.0, notch=3.0, robot_pocket=25.6)
SIDES = np.round(np.arange(6.0, 25.01, 0.5), 2)


def load_field(name: str, folder: Path = THERMAL):
    p = folder / f"{name}_top.csv"
    d = np.genfromtxt(p, delimiter=",", names=True)
    return d["x_mm"], d["y_mm"], d["T_C"]


def summarize(case: str, field) -> dict:
    """One FE run on its own: center temperature, spread over its catalyst square (side - 2 borders), its
    forest square and its whole top face."""
    m = CASE.fullmatch(case)
    s, fw = float(m["s"]), float(m["f"])
    x, y, t = field
    i0 = int(np.argmin(x ** 2 + y ** 2))
    cat = spread(field, s - 2 * BORDER)
    forest = spread(field, fw)
    return dict(case=case, side_mm=s, forest_mm=fw, carrier=m["carrier"], gas=m["gas"], tset_C=int(m["tset"]),
                center_C=round(float(t[i0]), 1), catalyst_mm=s - 2 * BORDER,
                catalyst_K=None if cat is None else round(cat[0], 2),
                forest_K=None if forest is None else round(forest[0], 2),
                whole_K=round(float(t.max() - t.min()), 2), max_C=round(float(t.max()), 1),
                min_C=round(float(t.min()), 1))


def spread(field, a: float, step: float = 0.1):
    """Max - min of T over the centered square of side a (None if it runs past the modeled coupon)."""
    x, y, t = field
    half_cov = min(np.abs(x).max(), np.abs(y).max())
    if a / 2 > half_cov + 1e-6:
        return None
    f = LinearNDInterpolator(np.c_[x, y], t)
    g = np.arange(-a / 2, a / 2 + 1e-9, step)
    X, Y = np.meshgrid(g, g)
    v = f(X, Y)
    v = v[np.isfinite(v)]
    return float(v.max() - v.min()), float(v.mean())


def sites(a: float, d: float) -> int:
    span = a - 2 * SPACING * d
    if span < 0:
        return 0
    n = int(math.floor(span / (SPACING * d) + 1e-9)) + 1
    return n * n


def per_wafer(s: float) -> int:
    p = s + KERF
    r = WAFER_D / 2 - EDGE_EXCL
    y_flat = -math.sqrt((WAFER_D / 2) ** 2 - (FLAT_L / 2) ** 2) + EDGE_EXCL
    best = 0
    for ox in (0.0, p / 2):
        for oy in (0.0, p / 2):
            n = 0
            k = int(r // p) + 2
            for i in range(-k, k + 1):
                for j in range(-k, k + 1):
                    x0, y0 = i * p + ox - s / 2, j * p + oy - s / 2
                    corners = [(x0, y0), (x0 + s, y0), (x0, y0 + s), (x0 + s, y0 + s)]
                    if all(math.hypot(cx, cy) <= r for cx, cy in corners) and y0 >= y_flat:
                        n += 1
            best = max(best, n)
    return best


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cases = sorted(p.name[:-8] for p in THERMAL.glob("*_top.csv"))
    fields = {c: load_field(c) for c in cases}
    rows = []
    for s in SIDES:
        a = s - 2 * BORDER
        r = dict(side_mm=float(s), catalyst_mm=float(a), per_wafer=per_wafer(s),
                 in_camera_field=bool(a <= CAM_FIELD[0] + 1e-9),
                 fits_robot_pocket=bool(s + 0.6 <= CARRIER["robot_pocket"] + 1e-9),
                 clears_notches=bool(s + 0.6 <= CARRIER["w"] - 2 * CARRIER["notch"] + 1e-9))
        for d in PUNCHES:
            r[f"sites_{d:g}mm"] = sites(a, d)
        for c, f in fields.items():
            sp = spread(f, a)
            r[f"spread_K_{c}"] = None if sp is None else round(sp[0], 2)
        rows.append(r)
    # the largest coupon whose catalyst square stays within +/-5 K (10 K spread), per case
    largest = {}
    for c in cases:
        ok = [r["side_mm"] for r in rows if r[f"spread_K_{c}"] is not None and r[f"spread_K_{c}"] <= 10.0]
        largest[c] = max(ok) if ok else None
    # each modeled coupon on its own: the FE run for that coupon size, so the coupon's own heat flow is in the field
    matched = [summarize(c, f) for c, f in fields.items() if CASE.fullmatch(c)]
    matched.sort(key=lambda m: (m["carrier"], m["tset_C"], m["side_mm"], m["forest_mm"]))
    # mesh check: the same cases on the medium mesh, where they were run
    mesh = []
    for p in sorted(THERMAL_MEDIUM.glob("*_top.csv")) if THERMAL_MEDIUM.exists() else []:
        c = p.name[:-8]
        if c in fields:
            a, b = summarize(c, fields[c]), summarize(c, load_field(c, THERMAL_MEDIUM))
            mesh.append(dict(case=c, **{f"coarse_{k}": a[k] for k in ("center_C", "catalyst_K", "whole_K")},
                             **{f"medium_{k}": b[k] for k in ("center_C", "catalyst_K", "whole_K")}))
    out = dict(
        inputs=dict(border_mm=BORDER, kerf_mm=KERF, wafer_mm=WAFER_D, edge_exclusion_mm=EDGE_EXCL, flat_mm=FLAT_L,
                    camera_field_mm=CAM_FIELD, camera_dof_mm=CAM_DOF, spacing_punch_diameters=SPACING,
                    punches_mm=PUNCHES, carrier=CARRIER, thermal_cases=cases),
        largest_side_within_10K=largest, matched=matched, mesh_check=mesh, rows=rows)
    for m in matched:
        print("matched", m)
    for m in mesh:
        print("mesh", m)
    (OUT / "trade.json").write_text(json.dumps(out, indent=1) + "\n")
    with open(OUT / "trade.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print("largest coupon side with the catalyst square within 10 K:", largest)
    for r in rows:
        if r["side_mm"] in (10.0, 12.0, 14.0, 15.0, 16.0, 18.0, 20.0):
            print({k: v for k, v in r.items() if not k.startswith("spread") or "950" in k or "750" in k})


if __name__ == "__main__":
    main()
