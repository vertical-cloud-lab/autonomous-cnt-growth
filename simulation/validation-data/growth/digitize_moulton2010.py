#!/usr/bin/env python3
"""Digitize Moulton (2010) BYU MS thesis, Fig. 2.10: CNT forest growth rate (um/s, 5 min growth)
against iron catalyst thickness (nm), Fe on 30 nm Al2O3, 750 C, H2 400 + C2H4 600 sccm, 1 in. tube.

    python3 -I digitize_moulton2010.py /path/to/moulton2010_etd2413.pdf [--plot out.png]

The PDF is the BYU ScholarsArchive thesis (etd/2413). The plot area is a raster image; tick labels
are PDF text. Calibration:
  - y: the four horizontal gridlines (0.1, 0.2, 0.3, 0.4 um/s) found in the rendered raster;
  - x: centers of the x tick labels (2, 4, 6, 8, 10 nm) from the PDF text layer (the raster has no
    x tick marks); markers are black filled circles, separated from the dark-gray fit curve by a
    gray-level threshold and connected-component size/shape filters.
Prints one CSV row per marker plus the calibration residuals. No image of the figure is saved
unless --plot is given, and then only a re-plot of the digitized points.
"""
from __future__ import annotations

import argparse
import sys

import fitz  # PyMuPDF
import numpy as np
from scipy import ndimage

PAGE = 31                      # 0-based page index of Fig. 2.10 in the ScholarsArchive PDF
CLIP = (190.0, 55.0, 420.0, 225.0)  # points
DPI = 600
NOMINAL_FE = [2, 3, 4, 5, 7.5, 10, 20]  # thesis text p. 12-13: first-study Fe thicknesses


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("--plot", default=None)
    a = ap.parse_args()
    doc = fitz.open(a.pdf)
    page = doc[PAGE]
    if "Figure 2.10" not in page.get_text():
        sys.exit("Figure 2.10 not found on the expected page")
    s = DPI / 72.0
    pix = page.get_pixmap(dpi=DPI, clip=fitz.Rect(*CLIP), colorspace=fitz.csGRAY)
    img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width)

    # --- x calibration from tick-label text centers (points -> pixels in the clip)
    xt = {}
    for x0, y0, x1, y1, w, *_ in page.get_text("words"):
        if w in {"2", "4", "6", "8", "10"} and 185 < y0 < 200:
            xt[float(w)] = ((x0 + x1) / 2 - CLIP[0]) * s
    xv = np.array(sorted(xt)); xp = np.array([xt[v] for v in xv])
    bx = np.polyfit(xp, xv, 1)
    rx = xv - np.polyval(bx, xp)

    # --- y calibration from the gridlines: rows where most of the plot width is dark
    inner = img[:, 400:1800]
    frac = (inner < 140).mean(axis=1)
    rows = np.where(frac > 0.8)[0]
    groups = np.split(rows, np.where(np.diff(rows) > 3)[0] + 1)
    centers = [g.mean() for g in groups if len(g)]
    # frame top, 4 gridlines, frame bottom expected; keep the thin lines (gridlines) only
    thin = [g.mean() for g in groups if 0 < len(g) <= 4]
    if len(thin) != 4:
        sys.exit(f"expected 4 gridlines, found {len(thin)} (all line centers {centers})")
    yv = np.array([0.4, 0.3, 0.2, 0.1]); yp = np.array(sorted(thin))
    by = np.polyfit(yp, yv, 1)
    ry = yv - np.polyval(by, yp)

    # --- markers: black blobs (curve is dark gray ~50, markers ~0)
    mask = img < 12
    lab, n = ndimage.label(mask)
    out = []
    for k, sl in enumerate(ndimage.find_objects(lab), start=1):
        h = sl[0].stop - sl[0].start; w = sl[1].stop - sl[1].start
        area = (lab[sl] == k).sum()
        if 14 <= h <= 45 and 14 <= w <= 45 and area / (h * w) > 0.55:
            cy, cx = ndimage.center_of_mass(lab == k)
            out.append((float(np.polyval(bx, cx)), float(np.polyval(by, cy)), h, w))
    out.sort()
    print(f"# x calibration: tick-label centers {dict(zip(xv.tolist(), np.round(xp, 1).tolist()))}; "
          f"residuals {np.round(rx, 4).tolist()} nm")
    print(f"# y calibration: gridline rows {np.round(yp, 1).tolist()} px; residuals {np.round(ry, 5).tolist()} um/s; "
          f"scale {abs(by[0]) * 1000:.3f} (um/s)/1000 px")
    print("fe_digitized_nm,fe_nominal_nm,rate_um_per_s,marker_px")
    for x, y, h, w in out:
        nom = min(NOMINAL_FE, key=lambda v: abs(v - x))
        print(f"{x:.3f},{nom},{y:.4f},{h}x{w}")
    if a.plot:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(4.5, 3.2), dpi=150)
        ax.plot([o[0] for o in out], [o[1] for o in out], "o", color="#1f5fa8")
        ax.set_xlabel("Fe catalyst thickness (nm)"); ax.set_ylabel("growth rate (um/s), 5 min growth")
        ax.set_xlim(1, 11); ax.set_ylim(0, 0.5); ax.grid(alpha=0.3)
        ax.set_title("digitized from Moulton 2010 (BYU MS thesis), Fig. 2.10", fontsize=8)
        fig.tight_layout(); fig.savefig(a.plot)
    return 0


if __name__ == "__main__":
    sys.exit(main())
