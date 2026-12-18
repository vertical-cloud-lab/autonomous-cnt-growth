#!/usr/bin/env python3
"""Recover the in-situ height curves of Vinten et al. (2010), Fig. 3a,b, from the vector figure.

Source: P. Vinten, P. Marshall, J. Lefebvre, P. Finnie, "Distinct termination morphologies for vertically aligned
carbon nanotube forests", Nanotechnology 21, 035603 (2010), doi:10.1088/0957-4484/21/3/035603.
Fig. 3 (p. 4): (a) forest height H vs growth time t for one forest at 900 C, sampled every 10 s from
an in-situ video (long-focal-length optical microscope, ~5 deg glancing view), with an exponential
fit for t < 220 s and a horizontal line (abrupt termination) after; (b) H vs t for ~50 growths at
720-900 C, line style and color = termination morphology (black solid = uniform; cyan dotted =
delamination; green dot-dash = partial delamination; red dashed = cracking).

The publisher PDF (read on a university network; not committed) draws the figure as vector paths,
with the tick labels as glyph outlines, so the axes are calibrated on the major tick marks (the long
ones) matched in order to the printed values (a: 0-350 s by 50, 0-225 um by 25; b: 0-900 s by 100,
0-650 um by 50), with residuals printed. Panel (a) markers are the filled four-Bezier circles; panel
(b) is exported for the black (uniform-termination) curves only, as the connected polylines of their
path (one polyline per drawn subpath; a growth may be split into several fragments). The dashed
colored curves are drawn as hundreds of dash pieces and are not exported.

    python digitize_vinten2010.py --pdf PATH --out-dir DIR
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
DOI = "10.1088/0957-4484/21/3/035603"
PANELS = {"a": dict(box=(345, 60, 545, 262), dx=50, dy=25), "b": dict(box=(345, 270, 545, 470), dx=100, dy=50)}


def calib(dr, box, dx, dy):
    segs = []
    for g in dr:
        if g.get("color") is None:
            continue
        for it in g["items"]:
            if it[0] == "l":
                a, b = it[1], it[2]
                if box[0] < min(a.x, b.x) and max(a.x, b.x) < box[2] and box[1] < min(a.y, b.y) and max(a.y, b.y) < box[3]:
                    segs.append((a.x, a.y, b.x, b.y))
    frame = [s for s in segs if abs(s[0] - s[2]) > 50 or abs(s[1] - s[3]) > 50]
    yb = max(max(s[1], s[3]) for s in frame if abs(s[1] - s[3]) < 0.05)   # bottom frame line
    xl = min(min(s[0], s[2]) for s in frame if abs(s[0] - s[2]) < 0.05)   # left frame line
    xt = sorted({round(s[0], 2) for s in segs if abs(s[0] - s[2]) < 0.05 and 4 < abs(s[1] - s[3]) < 6
                 and abs(max(s[1], s[3]) - yb) < 0.2})
    yt = sorted({round(s[1], 2) for s in segs if abs(s[1] - s[3]) < 0.05 and 4 < abs(s[0] - s[2]) < 6
                 and abs(min(s[0], s[2]) - xl) < 0.2}, reverse=True)
    xv = [dx * k for k in range(len(xt))]; yv = [dy * k for k in range(len(yt))]
    fx = np.polyfit(xt, xv, 1); fy = np.polyfit(yt, yv, 1)
    rx = float(np.sqrt(np.mean((np.polyval(fx, xt) - xv) ** 2)))
    ry = float(np.sqrt(np.mean((np.polyval(fy, yt) - yv) ** 2)))
    return fx, fy, rx, ry, xt, yt


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pdf", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, required=True)
    a = ap.parse_args(argv)
    sha = hashlib.sha256(a.pdf.read_bytes()).hexdigest()
    if sha != PDF_SHA256:
        sys.exit(f"{a.pdf}: sha256 {sha} is not the file this script was written for ({PDF_SHA256})")
    page = pymupdf.open(a.pdf)[4]
    dr = page.get_drawings()
    cal = {k: calib(dr, p["box"], p["dx"], p["dy"]) for k, p in PANELS.items()}
    for k, (fx, fy, rx, ry, xt, yt) in cal.items():
        print(f"panel {k}: {len(xt)} x major ticks ({min(xt):.1f}-{max(xt):.1f} pt) rms {rx:.3g} s; "
              f"{len(yt)} y major ticks rms {ry:.3g} um; {abs(fx[0]):.3f} s/pt, {abs(fy[0]):.3f} um/pt")
    # panel a markers
    fx, fy = cal["a"][0], cal["a"][1]
    box = PANELS["a"]["box"]
    mk = sorted(((g["rect"].x0 + g["rect"].x1) / 2, (g["rect"].y0 + g["rect"].y1) / 2) for g in dr
                if "".join(it[0] for it in g["items"]) == "cccc" and g["rect"].width < 6 and g.get("fill") is not None
                and box[0] < g["rect"].x0 < box[2] and box[1] < g["rect"].y0 < box[3])
    rows_a = [(round(float(np.polyval(fx, x)), 2), round(float(np.polyval(fy, y)), 2)) for x, y in mk]
    # panel b black curves
    fx, fy = cal["b"][0], cal["b"][1]
    box = PANELS["b"]["box"]
    rows_b, nfrag = [], 0
    for g in dr:
        r = g["rect"]
        if g.get("color") != (0.0, 0.0, 0.0) or abs((g.get("width") or 0) - 0.65) > 0.05:
            continue
        if not (box[0] < r.x0 < box[2] and box[1] < r.y0 < box[3]) or len(g["items"]) < 20:
            continue
        cur = []
        polys = []
        for it in g["items"]:
            if it[0] != "l":
                continue
            p0, p1 = it[1], it[2]
            if cur and (abs(cur[-1].x - p0.x) > 0.01 or abs(cur[-1].y - p0.y) > 0.01):
                polys.append(cur); cur = []
            if not cur:
                cur = [p0]
            cur.append(p1)
        if cur:
            polys.append(cur)
        for q in polys:
            nfrag += 1
            for pt in q:
                rows_b.append((nfrag, round(float(np.polyval(fx, pt.x)), 2), round(float(np.polyval(fy, pt.y)), 2)))
    a.out_dir.mkdir(parents=True, exist_ok=True)
    with (a.out_dir / "vinten2010_fig3a.csv").open("w", newline="") as f:
        f.write(f"# Vinten, Marshall, Lefebvre, Finnie, Nanotechnology 21, 035603 (2010), doi:{DOI}; Fig. 3a (p. 4)\n")
        f.write("# forest height from in-situ video (every 10 s), Co/Al2O3, water-assisted C2H2 CVD, atmospheric pressure, 900 C; "
                "paper: exponential fit H = beta*tau*(1 - exp(-t/tau)) for t < 220 s, then abrupt stop\n")
        f.write("# method: filled-circle marker centers from the vector PDF (digitize_vinten2010.py), major-tick calibration\n")
        f.write("# uncertainty: coordinates exact to < 0.5 s and < 0.3 um; the height itself is limited by the video "
                "(resolution not stated in the paper); height only\n")
        w = csv.writer(f); w.writerow(["time_s", "height_um"]); w.writerows(rows_a)
    with (a.out_dir / "vinten2010_fig3b_uniform.csv").open("w", newline="") as f:
        f.write(f"# Vinten, Marshall, Lefebvre, Finnie, Nanotechnology 21, 035603 (2010), doi:{DOI}; Fig. 3b (p. 4)\n")
        f.write("# H vs t from in-situ video for the uniform-termination growths (black solid lines) of the ~50 growths at 720-900 C; "
                "temperatures of individual curves are not labeled except by a few arrows\n")
        f.write("# method: connected polylines of the black curve path in the vector PDF (digitize_vinten2010.py); a growth may be "
                "split into several fragments (fragment_id); dashed curves (delamination, partial delamination, cracking) not exported\n")
        f.write("# uncertainty: coordinates exact to < 1 s and < 1 um; height only\n")
        w = csv.writer(f); w.writerow(["fragment_id", "time_s", "height_um"]); w.writerows(rows_b)
    print(f"source sha256 {sha}")
    print(f"panel a: {len(rows_a)} markers, t {rows_a[0][0]}-{rows_a[-1][0]} s, H end {rows_a[-1][1]} um")
    print(f"panel b: {nfrag} black polyline fragments, {len(rows_b)} vertices")
    return 0


if __name__ == "__main__":
    sys.exit(main())
