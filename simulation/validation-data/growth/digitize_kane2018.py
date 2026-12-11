#!/usr/bin/env python3
"""Digitize Kane (2018) BYU MS thesis, Fig. 3: average MWCNT diameter (nm) against depth in the forest
(um), forest grown 50 min at 750 C from 4 nm Fe on 50 nm Al2O3 with C2H4:H2 = 1.08:1 (649 sccm total).

    python3 -I digitize_kane2018.py /path/to/kane2018_etd7124.pdf [--plot out.png]

The figure is one embedded raster image (gnuplot output: black frame with inside ticks, red error
bars). Calibration uses the tick marks found in the raster: x ticks at 0, 100, 200, 300 um plus the
frame edges (-100, 400 um); y ticks at 5, 10, 15 nm plus the frame edges (0, 20 nm). Each red error
bar is one connected component; its vertical midpoint is reported as the mean and half its length as
the error bar (the thesis does not say whether bars are standard deviations or standard errors).
Prints CSV rows and the calibration residuals; saves only a re-plot of the digitized points.
"""
from __future__ import annotations

import argparse
import sys

import fitz  # PyMuPDF
import numpy as np
from scipy import ndimage

PAGE = 14  # 0-based page index of Fig. 3 in the ScholarsArchive PDF


def runs(idx: np.ndarray, gap: int = 2) -> list[np.ndarray]:
    if idx.size == 0:
        return []
    return np.split(idx, np.where(np.diff(idx) > gap)[0] + 1)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("--plot", default=None)
    a = ap.parse_args()
    doc = fitz.open(a.pdf)
    page = doc[PAGE]
    if "average nanotube diameter as a function of depth" not in page.get_text():
        sys.exit("Fig. 3 caption not found on the expected page")
    xref = page.get_images(full=True)[0][0]
    pix = fitz.Pixmap(doc, xref)
    if pix.n - pix.alpha < 3:
        pix = fitz.Pixmap(fitz.csRGB, pix)
    img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, :3].astype(int)
    R, G, B = img[..., 0], img[..., 1], img[..., 2]
    black = (R < 90) & (G < 90) & (B < 90)
    red = (R > 150) & (G < 110) & (B < 110)

    # frame: longest black rows/columns
    rowfrac = black.mean(axis=1); colfrac = black.mean(axis=0)
    frame_rows = [g.mean() for g in runs(np.where(rowfrac > 0.35)[0])]
    frame_cols = [g.mean() for g in runs(np.where(colfrac > 0.35)[0])]
    if len(frame_rows) < 2 or len(frame_cols) < 2:
        sys.exit(f"frame not found: rows {frame_rows}, cols {frame_cols}")
    yt, yb = frame_rows[0], frame_rows[-1]
    xl, xr = frame_cols[0], frame_cols[-1]
    # x ticks: black pixels a few px above the bottom frame line
    r = int(round(yb)) - 6
    xs = [g.mean() for g in runs(np.where(black[r, int(xl) + 4:int(xr) - 4])[0]) ]
    xs = [x + int(xl) + 4 for x in xs]
    # y ticks: black pixels a few px right of the left frame line
    c = int(round(xl)) + 6
    ys = [g.mean() for g in runs(np.where(black[int(yt) + 4:int(yb) - 4, c])[0])]
    ys = [y + int(yt) + 4 for y in ys]
    if len(xs) != 4 or len(ys) != 3:
        sys.exit(f"tick detection failed: x ticks {xs}, y ticks {ys}")
    xp = np.array([xl] + xs + [xr]); xv = np.array([-100, 0, 100, 200, 300, 400.0])
    yp = np.array([yb] + sorted(ys, reverse=True) + [yt]); yv = np.array([0, 5, 10, 15, 20.0])
    bx = np.polyfit(xp, xv, 1); by = np.polyfit(yp, yv, 1)
    rx = xv - np.polyval(bx, xp); ry = yv - np.polyval(by, yp)
    print(f"# image {pix.width}x{pix.height} px; frame cols {xl:.1f},{xr:.1f}; rows {yt:.1f},{yb:.1f}")
    print(f"# x residuals (um) {np.round(rx, 2).tolist()}; y residuals (nm) {np.round(ry, 3).tolist()}; "
          f"scale {abs(bx[0]):.4f} um/px, {abs(by[0]):.5f} nm/px")
    lab, n = ndimage.label(red, structure=np.ones((3, 3)))
    pts = []
    for k, sl in enumerate(ndimage.find_objects(lab), start=1):
        if (lab[sl] == k).sum() < 20:
            continue
        rows_k, cols_k = np.where(lab == k)
        top, bot = rows_k.min(), rows_k.max()
        xc = np.median(cols_k)
        mid = (top + bot) / 2
        pts.append((float(np.polyval(bx, xc)), float(np.polyval(by, mid)),
                    float(abs(by[0]) * (bot - top) / 2)))
    pts.sort()
    print("depth_um,diameter_nm,error_bar_half_nm")
    for d, dia, e in pts:
        print(f"{d:.1f},{dia:.2f},{e:.2f}")
    if a.plot:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(4.2, 3.2), dpi=150)
        ax.errorbar([p[0] for p in pts], [p[1] for p in pts], yerr=[p[2] for p in pts], fmt="o", color="#1f5fa8", capsize=3)
        ax.set_xlabel("depth below the forest top (um)"); ax.set_ylabel("mean CNT diameter (nm)")
        ax.set_xlim(-100, 400); ax.set_ylim(0, 20); ax.grid(alpha=0.3)
        ax.set_title("digitized from Kane 2018 (BYU MS thesis), Fig. 3", fontsize=8)
        fig.tight_layout(); fig.savefig(a.plot)
    return 0


if __name__ == "__main__":
    sys.exit(main())
