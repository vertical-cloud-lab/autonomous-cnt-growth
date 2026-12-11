#!/usr/bin/env python3
"""Recover the growth curves of Xiang et al. (2007 preprint), Fig. S1a,b, from the vector figure.

Source: R. Xiang, Z. Yang, Q. Zhang, G. Luo, W. Qian, F. Wei, M. Kadowaki, E. Einarsson, S. Maruyama,
"Decelerating growth of vertically aligned carbon nanotube arrays: kinetic controlled or diffusion
controlled?", arXiv:0708.0661 (2007); published as "Growth deceleration of vertically aligned carbon
nanotube arrays: catalyst deactivation or feedstock diffusion controlled?", J. Phys. Chem. C 112,
4892-4896 (2008), doi:10.1021/jp710730x. Supporting Fig. S1 (p. 15 of the preprint): (a) in-situ
(optical absorbance) length of a VA-SWNT array from alcohol CVD (ACCVD) vs reaction time, drawn as a
continuous line; (b) MWNT array length from floating-catalyst CVD vs reaction time (squares, each a
separate growth) with a fitted curve.

The figure is vector graphics: the panel (a) curve is one path (its vertices are the data samples)
and the panel (b) markers are filled rectangles. Axes are calibrated by matching each numeric tick
label to the nearest tick segment; the residuals are printed. Panel (a)'s path continues beyond the
plotted 5 min axis (clipped in the figure); only the plotted range is kept. The PDF is not committed;
the script downloads it from arXiv and refuses a file with a different SHA-256.

    python digitize_xiang2007.py [--pdf PATH] --out-dir DIR
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import sys
import urllib.request
from pathlib import Path

import numpy as np
import pymupdf

URL = "https://arxiv.org/pdf/0708.0661"
PDF_SHA256 = "fa551c2ca08428b6664571afa127b517a35b8cb2cd4221c82996ed7d2d339fc2"


def ticks(drawings, box):
    """Short horizontal and vertical line segments (tick marks) inside box."""
    vt, ht = [], []
    for g in drawings:
        for it in g["items"]:
            if it[0] != "l":
                continue
            a, b = it[1], it[2]
            if not (box[0] <= a.x <= box[2] and box[1] <= a.y <= box[3]):
                continue
            if abs(a.x - b.x) < 0.05 and 0.5 < abs(a.y - b.y) < 4:
                vt.append(a.x)
            elif abs(a.y - b.y) < 0.05 and 0.5 < abs(a.x - b.x) < 4:
                ht.append(a.y)
    return vt, ht


def fit(labels, tickpos, axis):
    P, D = [], []
    for w in labels:
        c = (w[0] + w[2]) / 2 if axis == 0 else (w[1] + w[3]) / 2
        j = int(np.argmin([abs(q - c) for q in tickpos]))
        if abs(tickpos[j] - c) < 4:
            P.append(tickpos[j]); D.append(float(w[4]))
    coef = np.polyfit(P, D, 1)
    rms = float(np.sqrt(np.mean((np.polyval(coef, P) - np.array(D)) ** 2)))
    return coef, rms, len(P)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pdf", type=Path, default=None)
    ap.add_argument("--out-dir", type=Path, required=True)
    a = ap.parse_args(argv)
    pdf = a.pdf
    if pdf is None:
        pdf = Path("/tmp/xiang2007/0708.0661.pdf"); pdf.parent.mkdir(parents=True, exist_ok=True)
        if not pdf.exists():
            urllib.request.urlretrieve(URL, pdf)
    sha = hashlib.sha256(pdf.read_bytes()).hexdigest()
    if sha != PDF_SHA256:
        sys.exit(f"{pdf}: sha256 {sha} is not the arXiv file this script was written for ({PDF_SHA256})")
    page = pymupdf.open(pdf)[14]
    dr = page.get_drawings()
    ws = [w for w in page.get_text("words")]
    out = {}
    report = []
    # panel boxes (points): (a) axes 180.9-429.1 x 158.9-341.4; (b) 180.4-428.2 x 384.4-567.5
    for name, box, xrow_y, ylab_x in (("a", (175, 155, 432, 350), 346.3, (160, 176)),
                                      ("b", (175, 380, 432, 575), 572.5, (158, 176))):
        vt, ht = ticks(dr, box)
        xl = [w for w in ws if abs(w[1] - xrow_y) < 1 and box[0] - 8 < w[0] < box[2]]
        yl = [w for w in ws if ylab_x[0] <= w[0] <= ylab_x[1] and box[1] - 6 < w[1] < box[3] and
              w[4].replace(".", "").isdigit()]
        (cx, rx, nx) = fit(xl, sorted(set(round(v, 2) for v in vt)), 0)
        (cy, ry, ny) = fit(yl, sorted(set(round(v, 2) for v in ht)), 1)
        report.append(f"panel {name}: x {nx} ticks rms {rx:.3g}, y {ny} ticks rms {ry:.3g}; "
                      f"{abs(cx[0]):.4f} x-units/pt, {abs(cy[0]):.4f} y-units/pt")
        out[name] = (cx, cy)
    # panel (a): the long path
    g = max(dr, key=lambda d: len(d["items"]))
    pts = []
    for it in g["items"]:
        if it[0] == "l":
            pts += [it[1], it[2]]
        elif it[0] == "c":
            pts += [it[1], it[4]]
    cx, cy = out["a"]
    seen, rows_a = set(), []
    for q in pts:
        key = (round(q.x, 3), round(q.y, 3))
        if key in seen:
            continue
        seen.add(key)
        t, L = float(np.polyval(cx, q.x)), float(np.polyval(cy, q.y))
        if 0 <= t <= 5.0:
            rows_a.append((t, L))
    rows_a.sort()
    # panel (b): filled squares
    cx, cy = out["b"]
    rows_b = sorted((float(np.polyval(cx, (d["rect"].x0 + d["rect"].x1) / 2)), float(np.polyval(cy, (d["rect"].y0 + d["rect"].y1) / 2)))
                    for d in dr if len(d["items"]) == 1 and d["items"][0][0] == "re" and d["rect"].width < 4)
    rows_b = sorted(set((round(t, 4), round(L, 4)) for t, L in rows_b))
    a.out_dir.mkdir(parents=True, exist_ok=True)
    head = ("# Xiang et al., arXiv:0708.0661 (2007) = J. Phys. Chem. C 112, 4892 (2008), doi:10.1021/jp710730x; Fig. S1{p} (preprint p. 15)\n"
            "# {desc}\n"
            "# method: vector path vertices / marker rectangles read from the PDF (digitize_xiang2007.py); axes calibrated on tick labels\n"
            "# uncertainty: {unc}; height only\n")
    with (a.out_dir / "xiang2007_figS1a.csv").open("w", newline="") as f:
        f.write(head.format(p="a", desc="VA-SWNT array length vs reaction time, alcohol CVD (ACCVD), in-situ optical absorbance; continuous trace "
                                        "(path vertices), plotted range 0-5 min only (the path runs on beyond the clipped axis)",
                            unc="vector coordinates, calibration rms below 0.01 axis units; the trace itself is the authors' in-situ record"))
        w = csv.writer(f); w.writerow(["time_min", "length_um"])
        w.writerows([(round(t, 4), round(L, 3)) for t, L in rows_a])
    with (a.out_dir / "xiang2007_figS1b.csv").open("w", newline="") as f:
        f.write(head.format(p="b", desc="MWNT array length vs reaction time, floating-catalyst CVD; squares, each a separate growth (ex situ)",
                            unc="marker centers exact to < 0.01 axis units; scatter of the growths not given"))
        w = csv.writer(f); w.writerow(["time_h", "length_mm"])
        w.writerows(rows_b)
    print(f"source sha256 {sha}")
    print("\n".join(report))
    print(f"panel a: {len(rows_a)} path vertices, t {rows_a[0][0]:.3f}-{rows_a[-1][0]:.3f} min, L end {rows_a[-1][1]:.2f} um")
    print(f"panel b: {len(rows_b)} markers: {rows_b}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
