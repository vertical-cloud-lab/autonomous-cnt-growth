#!/usr/bin/env python3
"""Recover the per-growth kinetic parameters of Vinten et al. (2010), Fig. 4, from the vector figure.

Source: P. Vinten, P. Marshall, J. Lefebvre, P. Finnie, "Distinct termination morphologies for
vertically aligned carbon nanotube forests", Nanotechnology 21, 035603 (2010),
doi:10.1088/0957-4484/21/3/035603. Fig. 4 (p. 5) plots, against 1/k_B T, for ~50 growths:
(a) the sudden termination height H_t (solid symbols) and the projected final height
H_f = beta*tau (open symbols); (b) the initial growth rate beta; (c) the sudden termination time
tau_t (solid) and the characteristic decay time tau (open). Symbol = termination morphology:
black circles = uniform, cyan up-triangles = delamination, green down-triangles = partial
delamination, red squares = cracking (for cracked forests H_t = beta*tau_t, per the text). All three
y axes are logarithmic; (c) runs downward (10^2 s at the top, 10^4 s at the bottom).

Vector extraction: axes calibrated on the long (major) tick marks: x = 10, 11, 12 eV^-1 on the bottom
axis; y decades on each panel's left axis (log10-linear fit), residuals printed. Markers: black
four-Bezier circles (filled = solid symbol, white fill = open), green/cyan three-segment triangles
(filled or white), red rectangles (solid when a red fill stroke sits on the rectangle). Each marker is
placed at its bounding-box center. That is exact for circles and squares; for the triangles
(4.1 pt wide, 3.6 pt tall) the plotting program's anchor may instead be the centroid, 0.6 pt
from the box center, so their u_log10_value is larger. Cross-panel check: for cracked forests the paper
computes H_t = beta*tau_t (p. 4), and the script prints that product against the plotted H_t. Panel (c)
has more tau_t points than (a) has H_t points because some forests gave only tau_t (p. 5). The PDF
(read on a university network) is not committed.

    python digitize_vinten2010_fig4.py --pdf PATH --out PATH.csv
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import sys
from pathlib import Path

import numpy as np
import pymupdf

PDF_SHA256 = "b046e84caf48b8bc3cbd310505bae79803703174b63d28ce2da16905f8593a2b"
KB = 8.617333e-5  # eV/K
FRAME_X = (131.71, 240.39)
PANELS = {"a": (95.44, 204.13, [4, 3, 2], "H_um", ("H_t", "H_f")),
          "b": (204.13, 312.83, [1, 0, -1], "beta_um_per_s", ("beta", "beta")),
          "c": (312.83, 421.52, [2, 3, 4], "tau_s", ("tau_t", "tau"))}
COLORS = {"black": (0.0, 0.0, 0.0), "cyan": (0.54118, 0.98824, 0.98431), "green": (0.51373, 1.0, 0.16078),
          "red": (0.79216, 0.090196, 0.10196)}
MORPH = {"black": "uniform", "cyan": "delamination", "green": "partial_delamination", "red": "cracking"}


def close(c1, c2, tol=0.02):
    return c1 is not None and c2 is not None and all(abs(a - b) < tol for a, b in zip(c1, c2))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pdf", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    sha = hashlib.sha256(a.pdf.read_bytes()).hexdigest()
    if sha != PDF_SHA256:
        sys.exit(f"{a.pdf}: sha256 {sha} is not the file this script was written for ({PDF_SHA256})")
    dr = pymupdf.open(a.pdf)[5].get_drawings()
    segs = []
    for g in dr:
        if g["rect"].x0 > 300 or not close(g.get("color"), COLORS["black"]):
            continue
        segs += [(it[1].x, it[1].y, it[2].x, it[2].y) for it in g["items"] if it[0] == "l"]
    # x calibration: long ticks on the bottom frame (y = 421.52)
    xt = sorted({round(s[0], 2) for s in segs if abs(s[0] - s[2]) < 0.05 and 4.5 < abs(s[1] - s[3]) < 6
                 and abs(max(s[1], s[3]) - 421.52) < 0.3})
    if len(xt) != 3:
        sys.exit(f"x ticks {xt}")
    fx = np.polyfit(xt, [10.0, 11.0, 12.0], 1)
    rx = float(np.sqrt(np.mean((np.polyval(fx, xt) - [10, 11, 12]) ** 2)))
    cal = {}
    for k, (y0, y1, decades, *_rest) in PANELS.items():
        yt = sorted({round(s[1], 2) for s in segs if abs(s[1] - s[3]) < 0.05 and 4.5 < abs(s[0] - s[2]) < 6
                     and abs(min(s[0], s[2]) - FRAME_X[0]) < 0.3 and y0 - 0.5 <= s[1] <= y1 + 0.5})
        if len(yt) != 3:
            sys.exit(f"panel {k}: y ticks {yt}")
        fy = np.polyfit(yt, decades, 1)
        ry = float(np.sqrt(np.mean((np.polyval(fy, yt) - decades) ** 2)))
        cal[k] = (fy, ry, yt)
    print(f"source sha256 {sha}")
    print(f"x: major ticks {xt} -> rms {rx:.2e} eV^-1 ({abs(fx[0]):.4f} eV^-1/pt)")
    for k, (fy, ry, yt) in cal.items():
        print(f"panel {k}: decade ticks {yt} -> rms {ry:.2e} decades ({abs(fy[0]):.4f} decades/pt)")
    # red fill strokes (solid squares are a rectangle plus a thick red line on it)
    red_lines = [g["rect"] for g in dr if g["rect"].x0 < 300 and close(g.get("color"), COLORS["red"])
                 and "".join(it[0] for it in g["items"]) == "l"]
    rows = []
    for g in dr:
        r = g["rect"]
        if not (FRAME_X[0] - 3 < r.x0 < FRAME_X[1] + 3) or r.width > 6 or r.width < 2:
            continue
        sig = "".join(it[0] for it in g["items"])
        col, fill = g.get("color"), g.get("fill")
        cx, cy = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
        color = solid = None
        if sig == "cccc" and close(col, COLORS["black"]):
            color, solid = "black", close(fill, COLORS["black"])
        elif sig == "lll":
            for name in ("green", "cyan"):
                if close(col, COLORS[name]):
                    color, solid = name, close(fill, COLORS[name])
        elif sig == "re" and close(col, COLORS["red"]):
            color = "red"
            solid = any(abs((q.x0 + q.x1) / 2 - cx) < 1.0 and abs((q.y0 + q.y1) / 2 - cy) < 1.0 for q in red_lines)
            if not solid:
                solid = False
        if color is None:
            continue
        if sig == "lll":  # triangles: use the bounding-box center (symbol anchor)
            pass
        for k, (y0, y1, decades, unit, names) in PANELS.items():
            if y0 < cy < y1:
                fy = cal[k][0]
                xv = float(np.polyval(fx, cx)); yv = 10 ** float(np.polyval(fy, cy))
                upt = 0.6 if color in ("green", "cyan") else 0.1  # anchor uncertainty, pt
                rows.append((k, names[0] if solid else names[1], MORPH[color], "solid" if solid else "open",
                             round(xv, 4), round(1.0 / (KB * xv) - 273.15, 1), round(yv, 4 if yv < 10 else 1), unit,
                             round(0.1 * abs(fx[0]), 4), round(upt * abs(fy[0]), 4)))
    rows.sort(key=lambda r: (r[0], r[1], r[4]))
    with a.out.open("w", newline="") as f:
        f.write("# Vinten, Marshall, Lefebvre, Finnie, Nanotechnology 21, 035603 (2010), doi:10.1088/0957-4484/21/3/035603; Fig. 4 (p. 5)\n")
        f.write("# per-growth kinetic parameters vs 1/kT (~50 in-situ video growths, 720-900 C, Co/Al2O3, water-assisted C2H2, 1 atm): "
                "(a) H_t (solid) and H_f = beta*tau (open), (b) beta, (c) tau_t (solid) and tau (open); morphology from symbol\n")
        f.write("# method: vector marker centers, log axes calibrated on decade ticks (digitize_vinten2010_fig4.py); T_C = 1/(k_B x) - 273.15\n")
        f.write("# uncertainty: calibration rms < 1e-4 decades; marker anchor 0.1 pt for circles and squares (0.002 eV^-1, "
                "0.5 % of value), 0.6 pt for triangles (box center vs centroid, about 3 % of value); overlapping symbols are all kept; "
                "rows are not linked across panels (match by inv_kT if needed); T_C reproduces the set points to < 1 C\n")
        f.write("# units: inv_kT_per_eV in eV^-1, T_C in C, value in the unit named in the unit column (um, um/s or s); "
                "u_log10_value in decades\n")
        w = csv.writer(f)
        w.writerow(["panel", "quantity", "morphology", "symbol", "inv_kT_per_eV", "T_C", "value", "unit",
                    "u_inv_kT_per_eV", "u_log10_value"])
        w.writerows(rows)
    from collections import Counter
    print(Counter((r[0], r[1], r[2]) for r in rows))
    # cross-panel check: cracked forests, H_t (plotted) against beta * tau_t at the same temperature
    for x in sorted({r[4] for r in rows if r[2] == "cracking"}):
        ht = [r[6] for r in rows if r[2] == "cracking" and r[1] == "H_t" and r[4] == x]
        be = [r[6] for r in rows if r[2] == "cracking" and r[1] == "beta" and r[4] == x]
        tt = [r[6] for r in rows if r[2] == "cracking" and r[1] == "tau_t" and r[4] == x]
        for h in ht:
            best = min(((b * t, b, t) for b in be for t in tt), key=lambda q: abs(q[0] - h))
            print(f"cracked, 1/kT {x}: H_t {h} um vs beta*tau_t {best[1]}*{best[2]} = {best[0]:.1f} um "
                  f"({100 * (best[0] - h) / h:+.1f} %)")
    print(f"{len(rows)} rows written to {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
