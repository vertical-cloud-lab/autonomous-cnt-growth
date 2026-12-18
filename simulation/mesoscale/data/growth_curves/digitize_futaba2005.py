#!/usr/bin/env python3
"""Recover the supergrowth height-vs-time points of Futaba et al. (2005), Fig. 1, from the raster figure.

Source: D. N. Futaba, K. Hata, T. Yamada, K. Mizuno, M. Yumura, S. Iijima, "Kinetics of
water-assisted single-walled carbon nanotube synthesis revealed by a time-evolution analysis",
Phys. Rev. Lett. 95, 056104 (2005), doi:10.1103/PhysRevLett.95.056104. Fig. 1 (p. 056104-2): forest
height against growth time at one fixed condition, with the fit H(t) = beta*tau0*(1 - exp(-t/tau0)),
beta = 207 um/min, tau0 = 4.74 min, R^2 = 0.9940 (text, p. 056104-2). The right axis (yield,
mg/cm2) is a linear rescaling of the left one (3.8 mg/cm2 at 1000 um, i.e. 0.038 g/cm3), not an
independent mass series.

The article is closed access (read on a university network); the PDF is not in this repo. Fig. 1 is
a 618 x 471 one-ink (Separation, Black) raster; the script inverts it, calibrates the axes on the
frame and the inward tick marks (printing the residuals), and finds the open-circle markers as the
enclosed white interiors of the dark mask (area 80-100 px, 11 x 11 px boxes).

    python digitize_futaba2005.py --pdf PATH --out PATH.csv
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import sys
from pathlib import Path

import numpy as np
import pymupdf
from scipy import ndimage as ndi

PDF_SHA256 = "7b8878356b92f5b900bbb217992c0e154a0ddd3b1c5f1f72e61ca2601e7f5fe2"
DOI = "10.1103/PhysRevLett.95.056104"


def runs(idx):
    out, cur = [], []
    for i in idx:
        if cur and i - cur[-1] > 1:
            out.append(cur); cur = []
        cur.append(i)
    if cur:
        out.append(cur)
    return [((c[0] + c[-1]) / 2.0, len(c)) for c in out]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pdf", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    sha = hashlib.sha256(a.pdf.read_bytes()).hexdigest()
    if sha != PDF_SHA256:
        sys.exit(f"{a.pdf}: sha256 {sha} is not the file this script was written for ({PDF_SHA256})")
    doc = pymupdf.open(a.pdf)
    xref = [im for im in doc[1].get_images(full=True) if (im[2], im[3]) == (618, 471)][0][0]
    pix = pymupdf.Pixmap(doc, xref)
    g = 255.0 - np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)[..., 0]
    dark = g < 140
    cols = [c for c, n in runs(np.where(dark.mean(axis=0) > 0.5)[0])]
    rows = [c for c, n in runs(np.where(dark.mean(axis=1) > 0.5)[0])]
    xl, xr, yt, yb = cols[0], cols[-1], rows[0], rows[-1]
    # inward ticks: x ticks in the rows just above the bottom frame, y ticks just right of the left frame
    xt = [c for c, n in runs(np.where(dark[int(yb) - 8:int(yb) - 3, :].mean(axis=0) > 0.99)[0]) if xl + 5 < c < xr - 5]
    yt_ = [c for c, n in runs(np.where(dark[:, int(xl) + 3:int(xl) + 5].mean(axis=1) > 0.99)[0])
           if yt + 5 < c < yb - 5 and n <= 5]
    X = [xl] + xt + [xr]; Xv = [10.0 * k for k in range(len(X))]          # 0, 10, ..., 70 min
    Y = [yb] + sorted(yt_, reverse=True); Yv = [200.0 * k for k in range(len(Y))]  # 0, 200, ..., 1000 um
    if len(X) != 8 or len(Y) != 6:
        sys.exit(f"tick detection failed: x {X}, y {Y}")
    fx = np.polyfit(X, Xv, 1); fy = np.polyfit(Y, Yv, 1)
    rx = float(np.sqrt(np.mean((np.polyval(fx, X) - Xv) ** 2)))
    ry = float(np.sqrt(np.mean((np.polyval(fy, Y) - Yv) ** 2)))
    lab, _ = ndi.label(ndi.binary_fill_holes(dark) & ~dark)
    pts = []
    for i, sl in enumerate(ndi.find_objects(lab)):
        m = lab[sl] == i + 1
        area = int(m.sum()); h = sl[0].stop - sl[0].start; w = sl[1].stop - sl[1].start
        if 80 <= area <= 100 and 10 <= w <= 12 and 10 <= h <= 12:
            cy, cx = ndi.center_of_mass(m)
            cx += sl[1].start; cy += sl[0].start
            if xl < cx < xr and yt < cy < yb:
                pts.append((float(np.polyval(fx, cx)), float(np.polyval(fy, cy))))
    pts.sort()
    ux, uy = 2 * abs(fx[0]), 2 * abs(fy[0])
    with a.out.open("w", newline="") as f:
        f.write(f"# Futaba et al., Phys. Rev. Lett. 95, 056104 (2005), doi:{DOI}; Fig. 1 (p. 056104-2)\n")
        f.write("# water-assisted (supergrowth) SWCNT forest height vs growth time at one fixed condition; each point a separate "
                "growth measured after the run; published fit beta = 207 um/min, tau0 = 4.74 min (Hmax 980 um)\n")
        f.write("# method: open-circle marker centroids from the 618x471 raster (digitize_futaba2005.py); the t = 0 point is hidden "
                "in the axis corner and is not included\n")
        f.write(f"# uncertainty: +/- {ux:.2f} min, +/- {uy:.0f} um (2 px); calibration rms {rx:.2f} min, {ry:.1f} um; "
                "nominal times are round numbers (2, 3, 5, 7, 10, 15, 20, 30, 45, 60 min); mass axis = height x 0.038 g/cm3 "
                "(axis rescaling, not independent)\n")
        w = csv.writer(f)
        w.writerow(["time_min", "height_um", "time_nominal_min", "u_t_min", "u_h_um"])
        for t, h in pts:
            w.writerow([round(t, 2), round(h, 1), int(round(t)), round(ux, 2), round(uy, 0)])
    print(f"source sha256 {sha}")
    print(f"x ticks {X} rms {rx:.3f} min; y ticks {Y} rms {ry:.2f} um; {abs(fx[0]):.4f} min/px, {abs(fy[0]):.3f} um/px")
    print(f"{len(pts)} markers: " + ", ".join(f"({t:.2f}, {h:.0f})" for t, h in pts))
    return 0


if __name__ == "__main__":
    sys.exit(main())
