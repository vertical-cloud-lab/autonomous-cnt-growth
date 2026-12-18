#!/usr/bin/env python3
"""Digitize Tomaraei, Lee, Abdulhafez, Bedewy, J. Micro Nano-Manuf. 9, 011002 (2021), Fig. 7: coefficient
of variation (CV) of CNT forest height and density for three growth setups (baseline, He purifier,
He purifier + new support wafer), coupled recipe at Tc = Tg = 700 C.

    python3 -I digitize_tomaraei2021.py /path/to/tomaraei2021_par10310961.pdf

The NSF PAR public-access PDF (par.nsf.gov/servlets/purl/10310961) embeds Fig. 7 as one raster image
on page 6. Calibration: the major tick marks on the left axis (0.00 to 0.18 in steps of 0.02) found in
the raster; bars are found by color (red = height, blue = density) and their top edge is read.
Prints the calibration residual and one row per bar.
"""
from __future__ import annotations

import argparse
import sys

import fitz  # PyMuPDF
import numpy as np

PAGE = 5  # 0-based


def runs(idx, gap=1):
    if len(idx) == 0:
        return []
    return np.split(idx, np.where(np.diff(idx) > gap)[0] + 1)


def main() -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("pdf"); a = ap.parse_args()
    doc = fitz.open(a.pdf); page = doc[PAGE]
    if "Fig. 7" not in page.get_text():
        sys.exit("Fig. 7 not found on the expected page")
    xref = page.get_images(full=True)[0][0]
    pix = fitz.Pixmap(doc, xref)
    if pix.n - pix.alpha < 3:
        pix = fitz.Pixmap(fitz.csRGB, pix)
    img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, :3].astype(int)
    R, G, B = img[..., 0], img[..., 1], img[..., 2]
    black = (R < 80) & (G < 80) & (B < 80)
    # y axis: the column with the longest black run in the left third
    colsum = black[:, : pix.width // 3].sum(axis=0)
    xa = int(np.argmax(colsum))
    # tick marks: black pixels just left of the axis; major ticks are the longer ones
    lengths = []
    for r in range(pix.height):
        n = 0
        while xa - 1 - n >= 0 and black[r, xa - 1 - n]:
            n += 1
        lengths.append(n)
    lengths = np.array(lengths)
    major_rows = [g.mean() for g in runs(np.where(lengths >= max(4, 0.7 * lengths.max()))[0], gap=2)]
    if len(major_rows) != 10:
        sys.exit(f"expected 10 major ticks, found {len(major_rows)}: {major_rows}")
    yv = np.arange(0.18, -0.001, -0.02)  # top to bottom
    yp = np.array(sorted(major_rows))
    b = np.polyfit(yp, yv, 1); res = yv - np.polyval(b, yp)
    print(f"# image {pix.width}x{pix.height}; axis column {xa}; tick residuals (CV units) {np.round(res, 5).tolist()}")
    red = (R > 150) & (G < 70) & (B < 70)
    blue = (B > 150) & (R < 70) & (G < 120)
    out = []
    for name, m in (("height", red), ("density", blue)):
        cols = np.where(m.sum(axis=0) > 5)[0]
        for g in runs(cols, gap=2):
            if len(g) < 8:
                continue
            # the bar is the colored vertical run that reaches lowest (to the x axis); this skips the legend swatches
            rr = runs(np.where(m[:, g[len(g) // 2]])[0], gap=2)
            bar = max(rr, key=lambda r: r.max())
            if bar.max() - bar.min() < 5:
                continue
            top = bar.min()
            out.append((float(g.mean()), name, float(np.polyval(b, top - 0.5))))
    out.sort()
    setups = ["baseline", "baseline", "He purifier", "He purifier", "He purifier + new support", "He purifier + new support"]
    print("setup,quantity,cv")
    for (x, name, v), s in zip(out, setups):
        print(f"{s},{name},{v:.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
