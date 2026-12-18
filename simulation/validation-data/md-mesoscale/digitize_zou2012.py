#!/usr/bin/env python3
"""Vector-extract the QM vs ReaxFF bar charts and curves of Zou, van Duin & Sorescu (2012).

    python3 -I digitize_zou2012.py /path/to/zou2012.pdf > rows.csv

Source: Top. Catal. 55, 391-401 (2012), doi:10.1007/s11244-012-9796-0, open copy from OSTI
(https://www.osti.gov/servlets/purl/1081572, the 11-page published PDF). The PDF stays outside the repo.

The figures are vector graphics (Excel charts) with tick labels drawn as glyph outlines, so the
tick *positions* come from the PDF's tick-mark rectangles and the tick *values* were read from a
rendered image of the page (listed below). Each axis is calibrated by a least-squares line through
all its ticks; the residual is printed to stderr. Bars are the filled rectangles of the two series
colors (QM lavender, ReaxFF maroon); a bar's value is its end away from the zero line. Curve markers
(Fig. 5b-d) are the filled squares (ReaxFF) and diamonds (QM); the value is the marker center.

Category labels are as printed in the figure. Fig. 3 prints "(110)" twice. Fig. 5a labels only every
second bar pair, so the unlabeled pairs are given as "unlabeled" with their position.
"""
from __future__ import annotations

import csv
import sys

import numpy as np
import pymupdf

QM_BAR = (0.5725, 0.5765, 0.8314)
RX_BAR = (0.6, 0.2, 0.4)
QM_MARK = (0.2196, 0.1490, 0.5216)
RX_MARK = (0.7294, 0.2863, 0.6823)
LEGEND_5D = pymupdf.Rect(473.0, 266.2, 530.7, 300.2)  # legend box of Fig. 5d (page 396): skip its markers


def close(c, ref, tol=0.02):
    return c is not None and len(c) == 3 and all(abs(a - b) < tol for a, b in zip(c, ref))


def calib(px, val):
    px, val = np.asarray(px, float), np.asarray(val, float)
    a, b = np.polyfit(px, val, 1)
    res = val - (a * px + b)
    return a, b, float(np.max(np.abs(res)))


def bars(page, clip, color, y0px):
    """Filled rectangles of one series color with one end on the zero line (skips legend swatches)."""
    out = []
    for d in page.get_drawings():
        if close(d.get("fill"), color) and all(it[0] == "re" for it in d["items"]):
            for it in d["items"]:
                r = it[1]
                if clip.contains(r) and r.width > 3 and min(abs(r.y0 - y0px), abs(r.y1 - y0px)) < 0.6:
                    out.append(r)
    out.sort(key=lambda r: r.x0)
    return out


def markers(page, clip, color):
    cs = []
    for d in page.get_drawings():
        if close(d.get("fill"), color):
            r = d["rect"]
            if (clip.contains(r) and 3.0 < r.width < 6.0 and 3.0 < r.height < 6.0
                    and not LEGEND_5D.intersects(r)):
                c = ((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2)
                if not any(abs(c[0] - q[0]) < 0.6 and abs(c[1] - q[1]) < 0.6 for q in cs):
                    cs.append(c)
    cs.sort()
    return cs


# (figure, page index, clip, y-tick pixel centers, y-tick values, zero-line y, categories, unit)
BAR_FIGS = [
    ("Fig. 3 (Fe5C2 surface energies)", 4, (110, 55, 260, 175),
     [170.705, 152.905, 134.72, 116.545, 98.36, 80.56, 62.375], [0, 10, 20, 30, 40, 50, 60], 170.69,
     ["(010)", "(11-1)", "(110)", "(111)", "(110) [second bar so labeled]", "(001)"], "kcal/mol"),
    ("Fig. 4a (H on Fe(100))", 4, (118, 235, 260, 360),
     [352.595, 336.745, 320.88, 305.54, 289.69, 273.825, 257.96, 242.11],
     [-0.6, -0.4, -0.2, 0.0, 0.2, 0.4, 0.6, 0.8], 305.54,
     ["Top 11%", "Bridge 11%", "Hollow 11%", "Top 25%", "Bridge 25%", "Hollow 25%", "Bridge 100%",
      "Hollow 100%"], "eV"),
    ("Fig. 4b (H on Fe(110))", 4, (120, 415, 260, 525),
     [518.99, 508.4, 497.31, 486.735, 475.635, 465.06, 453.96, 442.85, 432.28, 421.18],
     [-0.8, -0.6, -0.4, -0.2, 0.0, 0.2, 0.4, 0.6, 0.8, 1.0], 475.635,
     ["Top 25%", "Short bridge 25%", "Long bridge 25%", "3-fold 25%"], "eV"),
    ("Fig. 5a (H in bulk Fe)", 5, (148, 70, 445, 185),
     [181.155, 166.145, 150.635, 135.63, 120.625, 105.115, 90.12, 75.135],
     [-0.2, 0.0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.2], 166.145,
     ["Fe2H oct fixed", "unlabeled (2nd)", "Fe2H oct opt", "unlabeled (4th)", "Fe16H oct fixed",
      "unlabeled (6th)", "Fe16H oct opt", "unlabeled (8th)", "Fe54H oct fixed", "unlabeled (10th)",
      "Fe128H oct fixed", "unlabeled (12th)", "bcc[100]tetr_sub", "unlabeled (14th)"], "eV"),
]

# (figure, page, clip, x ticks px, x values, y ticks px, y values, x label)
CURVE_FIGS = [
    ("Fig. 5b (H path, (100) hollow to subsurface tetrahedral)", 5, (80, 255, 225, 370),
     [86.375, 119.205, 152.035, 185.45, 218.28], [0, 0.5, 1.0, 1.5, 2.0],
     [362.085, 345.375, 328.665, 311.955, 295.25, 277.955, 261.225], [0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.2],
     "distance from hollow site"),
    ("Fig. 5c (H path, (110) 3-fold to subsurface tetrahedral)", 5, (228, 255, 372, 370),
     [234.385, 279.135, 323.295, 368.05], [0, 1, 2, 3],
     [346.565, 329.855, 312.545, 295.855, 279.125, 261.83], [0.2, 0.4, 0.6, 0.8, 1.0, 1.2],
     "distance from 3-fold site"),
    ("Fig. 5d (H path, tetrahedral to tetrahedral, FeH bulk)", 5, (384, 255, 540, 370),
     [390.13, 414.01, 438.475, 462.945, 486.825, 511.29, 535.755], [0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.2],
     [346.565, 329.27, 312.545, 295.855, 278.54, 261.83], [0.2, 0.4, 0.6, 0.8, 1.0, 1.2],
     "distance from tetrahedral site"),
]


def main(pdf: str) -> None:
    doc = pymupdf.open(pdf)
    w = csv.writer(sys.stdout)
    w.writerow(["figure", "category", "x_angstrom", "qm", "reaxff", "unit"])
    for fig, pg, clip, ypx, yval, y0px, cats, unit in BAR_FIGS:
        page = doc[pg]
        r = pymupdf.Rect(*clip)
        a, b, res = calib(ypx, yval)
        print(f"{fig}: y calibration max residual {res:.4f} {unit}; {len(ypx)} ticks", file=sys.stderr)
        qm, rx = bars(page, r, QM_BAR, y0px), bars(page, r, RX_BAR, y0px)
        if not (len(qm) == len(rx) == len(cats)):
            raise SystemExit(f"{fig}: found {len(qm)} QM and {len(rx)} ReaxFF bars, expected {len(cats)}")

        def val(rr):
            end = rr.y0 if abs(rr.y1 - y0px) < abs(rr.y0 - y0px) else rr.y1
            return a * end + b

        for c, q, x in zip(cats, qm, rx):
            w.writerow([fig, c, "", f"{val(q):.3f}", f"{val(x):.3f}", unit])
    for fig, pg, clip, xpx, xval, ypx, yval, xlabel in CURVE_FIGS:
        page = doc[pg]
        r = pymupdf.Rect(*clip)
        ax, bx, rex = calib(xpx, xval)
        ay, by, rey = calib(ypx, yval)
        print(f"{fig}: x residual {rex:.4f} A, y residual {rey:.4f} eV", file=sys.stderr)
        for series, color in (("qm", QM_MARK), ("reaxff", RX_MARK)):
            for cx, cy in markers(page, r, color):
                x, y = ax * cx + bx, ay * cy + by
                row = [fig, f"{series} point ({xlabel})", f"{x:.3f}", "", "", "eV"]
                row[3 if series == "qm" else 4] = f"{y:.3f}"
                w.writerow(row)


if __name__ == "__main__":
    main(sys.argv[1])
