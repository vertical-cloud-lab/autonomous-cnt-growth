#!/usr/bin/env python3
"""Digitize two scanned figures of G. D. Nessim's MIT PhD thesis (2009, hdl 1721.1/53249).

    python3 -I digitize_Nessim2009thesis.py /tmp/run10/dl/gas-chemistry/B/nessim_thesis.pdf [outdir]

The thesis PDF is a 200 dpi grayscale scan (one 1600 x 2148 px image per page), so there are no
vector paths: points are read from the raster. The script extracts the page images with poppler's
`pdfimages`, finds the axis tick marks itself, fits the axis calibrations (reporting the residual),
and converts marker centers to data values. The marker centers were picked by hand from connected
components and pixel-row profiles of each data column (the picks are listed below, with how each
species was identified), because many markers overlap and the legend distinguishes species only by
gray level in the scan.

  Fig. 8.2 (PDF p. 191): forest height vs gas preheat temperature, error-bar caps (linear axes).
  Fig. 9.4 (PDF p. 205): partial pressure (atm, log axis) of effluent species vs preheat temperature.

Writes <outdir>/Nessim2009thesis_fig9-4_digitized.csv and _fig8-2_errorbars.csv (intermediate
tables; the curated datasets in this folder were written from them) and a re-plot PNG.
"""
from __future__ import annotations

import csv
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image


def page_image(pdf: str, page: int, tmp: Path) -> np.ndarray:
    subprocess.run(["pdfimages", "-f", str(page), "-l", str(page), "-png", pdf, str(tmp / f"p{page}")],
                   check=True)
    png = sorted(tmp.glob(f"p{page}-*.png"))[0]
    return np.asarray(Image.open(png).convert("L")).astype(int)


def tick_rows(a, x0, x1, y0, y1, thr=140, minlen=5):
    s = (a[y0:y1, x0:x1] < thr).sum(axis=1)
    rows = [y0 + i for i in range(len(s)) if s[i] >= minlen]
    return group(rows)


def tick_cols(a, y0, y1, x0, x1, thr=140, minlen=6):
    s = (a[y0:y1, x0:x1] < thr).sum(axis=0)
    cols = [x0 + i for i in range(len(s)) if s[i] >= minlen]
    return group(cols)


def group(idx):
    out, cur = [], []
    for i in idx:
        if cur and i - cur[-1] > 2:
            out.append(float(np.mean(cur)))
            cur = []
        cur.append(i)
    if cur:
        out.append(float(np.mean(cur)))
    return out


# ---- Fig. 9.4: hand-picked marker centers (x_px, y_px) on the 1600 x 2148 page-205 image ----------
# Columns: x = 456 (plotted at 0 C), 550.7 (plotted at about 22 C; preheat off), 656.8 (710 C),
# 796.6 (730 C), 936.2 (750 C), 1075.9 (770 C).
# id: how the species was identified in the grayscale scan (legend gray levels measured on the legend
# markers: black circles methane/ethylene, medium-gray circles ethane/propyne, very light circles
# propylene, dark-gray circles propane/1,3-butadiene, light diamonds benzene, open thin circle H2,
# open bold circle Ar).
MARKERS_94 = [
    # x_px, y_px, species, confidence, how identified
    (456.0, 633.5, "H2", "high", "open thin circle, top"),
    (456.0, 675.0, "Ar", "medium", "open bold circle, overlaps the ethylene marker; center from its top edge"),
    (456.0, 681.0, "C2H4", "medium", "black circle, overlaps Ar; center from its bottom edge"),
    (456.0, 1193.6, "CH4", "high", "black circle, isolated"),
    (550.7, 637.0, "H2", "high", "open thin circle"),
    (550.7, 664.5, "Ar", "high", "open bold circle"),
    (550.7, 683.5, "C2H4", "high", "black circle"),
    (550.7, 1017.6, "C6H6", "medium", "very light diamond, isolated"),
    (656.8, 638.3, "H2", "high", "open thin circle"),
    (656.8, 663.0, "Ar", "high", "open bold circle"),
    (656.8, 692.8, "C2H4", "high", "black circle"),
    (656.8, 758.0, "C2H6", "medium", "medium-gray circle at percent level (ethane and propyne share a gray level; propyne assigned to the medium-gray circles near 1e-4 atm)"),
    (656.8, 901.5, "CH4", "high", "black circle on the methane line; overlaps a dark-gray circle; center from its top edge"),
    (656.8, 913.0, "1,3-C4H6", "medium", "dark-gray circle below methane; center from its bottom edge (propane is a darker gray)"),
    (656.8, 941.4, "C3H6", "medium", "very light circle, isolated"),
    (656.8, 996.5, "C4H4_or_1,2-C4H6", "low", "black square: vinylacetylene and 1,2-butadiene share the black square"),
    (656.8, 1029.5, "C6H6", "high", "very light diamond on the dashed benzene line"),
    (796.6, 638.8, "H2", "high", "open thin circle"),
    (796.6, 661.3, "Ar", "high", "open bold circle"),
    (796.6, 695.3, "C2H4", "high", "black circle"),
    (796.6, 746.1, "C2H6", "medium", "medium-gray circle at percent level"),
    (796.6, 870.5, "CH4", "high", "black circle on the methane line"),
    (796.6, 898.0, "1,3-C4H6", "medium", "dark-gray circle"),
    (796.6, 925.0, "C3H6", "medium", "very light circle"),
    (796.6, 983.0, "C6H6", "high", "very light diamond on the dashed benzene line"),
    (936.2, 638.0, "H2", "high", "open thin circle"),
    (936.2, 666.0, "Ar", "high", "open bold circle with error bar"),
    (936.2, 697.0, "C2H4", "high", "black circle"),
    (936.2, 732.2, "C2H6", "medium", "medium-gray circle at percent level"),
    (936.2, 828.0, "CH4", "high", "black circle on the methane line"),
    (936.2, 895.0, "1,3-C4H6", "medium", "dark-gray circle"),
    (936.2, 915.0, "C3H6", "low", "very light circle overlapping the benzene diamond; center from its top edge"),
    (936.2, 928.0, "C6H6", "medium", "very light diamond overlapping the propylene circle; center from its bottom edge"),
    (936.2, 981.6, "C4H4_or_1,2-C4H6", "low", "black square: vinylacetylene and 1,2-butadiene share the black square"),
    (1075.9, 642.5, "H2", "high", "open thin circle"),
    (1075.9, 664.3, "Ar", "high", "open bold circle"),
    (1075.9, 696.1, "C2H4", "high", "black circle"),
    (1075.9, 735.1, "C2H6", "medium", "medium-gray circle at percent level"),
    (1075.9, 810.0, "CH4", "high", "black circle on the methane line"),
    (1075.9, 901.0, "C6H6", "low", "very light diamond under the legend arrowhead; overlaps other markers"),
    (1075.9, 915.0, "C3H6", "low", "very light circle below the benzene diamond; overlapping"),
    (1075.9, 1054.6, "C3H4_propyne", "low", "medium-gray circle near 1e-4 atm"),
]

# ---- Fig. 8.2: error-bar caps (y_px) at each preheat column (x_px) on the page-191 image ----------
CAPS_82 = [  # T_preheat_C, x_px, y_low_cap_px, y_high_cap_px
    (710, 920.6, 1403.0, 1333.5),
    (730, 936.9, 1300.0, 1232.5),
    (750, 953.2, 1238.0, 1097.0),
    (770, 969.5, 1332.0, 1123.0),
]


def main() -> int:
    pdf = sys.argv[1]
    outdir = Path(sys.argv[2] if len(sys.argv) > 2 else ".")
    outdir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        a = page_image(pdf, 205, tmp)
        b = page_image(pdf, 191, tmp)

    # Fig 9.4 y calibration: decade ticks inside the left (x 437-445) and right (x 1130-1144) frame
    left = tick_rows(a, 437, 445, 600, 1262)
    right = tick_rows(a, 1130, 1144, 600, 1262)
    dec = np.arange(0, -7, -1)  # 10^0 at the top ... 10^-6 at the bottom
    if len(left) != 7 or len(right) != 7:
        raise SystemExit(f"tick detection failed: {left} {right}")
    xl, xr = 435.0, 1146.0
    fits = {}
    for name, ys in (("left", left), ("right", right)):
        p = np.polyfit(ys, dec, 1)
        res = dec - np.polyval(p, ys)
        fits[name] = p
        print(f"Fig 9.4 y-axis {name}: ticks {['%.1f' % y for y in ys]}, "
              f"{-1/p[0]:.2f} px/decade, max residual {np.abs(res).max():.4f} decade")
    # x calibration of the right segment (700-780 C) from the top-axis ticks every 10 C
    top = tick_cols(a, 610, 621, 580, 1150)
    top = [c for c in top if c > 580]
    tvals = 700 + 10 * np.arange(len(top))
    px = np.polyfit(top, tvals, 1)
    print(f"Fig 9.4 x-axis (700-780 C): ticks {['%.1f' % c for c in top]}, {1/px[0]:.3f} px/C, "
          f"max residual {np.abs(tvals - np.polyval(px, top)).max():.3f} C")

    def log10p(x, y):
        w = (x - xl) / (xr - xl)
        return (1 - w) * np.polyval(fits["left"], y) + w * np.polyval(fits["right"], y)

    def temp(x):
        if x > 580:
            return round(float(np.polyval(px, x)), 1)
        return round((x - 455.5) / 4.32, 1)  # left segment: ticks every 5 C at 455.5, 477, 499, 521, 542 px

    rows = []
    for x, y, sp, conf, how in MARKERS_94:
        lp = float(log10p(x, y))
        rows.append((temp(x), sp, 10 ** lp, lp, conf, how, x, y))
    with open(outdir / "Nessim2009thesis_fig9-4_digitized.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["plotted_T_C", "species", "p_atm", "log10_p", "confidence", "how_identified", "x_px", "y_px"])
        for r in rows:
            w.writerow([r[0], r[1], f"{r[2]:.3g}", f"{r[3]:.3f}", r[4], r[5], r[6], r[7]])
    for r in rows:
        print(f"  {r[0]:6.1f} C  {r[1]:18s} {r[2]:.3g} atm  ({r[4]})")

    # Fig 8.2 calibration: y ticks every 100 nm (left, outside), x ticks every 100 C (top, inside)
    yt = tick_rows(b, 328, 340, 1045, 1520)
    xt = tick_cols(b, 1052, 1064, 338, 1040)
    xt = [c for c in xt if 330 < c < 1000]
    hv = 800 - 100 * np.arange(len(yt))
    py = np.polyfit(yt, hv, 1)
    tv = 100 * np.arange(len(xt))
    pxx = np.polyfit(xt, tv, 1)
    print(f"Fig 8.2 y-axis: {len(yt)} ticks, {100/abs(py[0]):.2f} px/100 nm, max residual "
          f"{np.abs(hv - np.polyval(py, yt)).max():.2f} nm; x-axis: {len(xt)} ticks, max residual "
          f"{np.abs(tv - np.polyval(pxx, xt)).max():.2f} C")
    with open(outdir / "Nessim2009thesis_fig8-2_errorbars.csv", "w") as fh:
        fh.write("T_preheat_C,x_px_as_T_C,bar_low_nm,bar_high_nm\n")
        for T, x, ylo, yhi in CAPS_82:
            fh.write(f"{T},{np.polyval(pxx, x):.1f},{np.polyval(py, ylo):.0f},{np.polyval(py, yhi):.0f}\n")
            print(f"  Fig 8.2 {T} C (x reads {np.polyval(pxx, x):.1f} C): bar {np.polyval(py, ylo):.0f}"
                  f" to {np.polyval(py, yhi):.0f} nm")

    # re-plot of the digitized Fig. 9.4 points (our own plot, not the published figure)
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(6.4, 4.4))
        for sp in ["H2", "Ar", "C2H4", "C2H6", "CH4", "1,3-C4H6", "C3H6", "C6H6"]:
            pts = sorted((r[0], r[2]) for r in rows if r[1] == sp and r[0] > 600)
            if pts:
                ax.plot(*zip(*pts), "o-", ms=4, lw=1, label=sp)
        ax.set_yscale("log")
        ax.set_xlabel("gas preheat temperature (C, furnace zones 1-2 setpoint)")
        ax.set_ylabel("partial pressure in the effluent (atm)")
        ax.set_title("digitized from Nessim 2009 MIT PhD thesis, Fig. 9.4 (p. 205)", fontsize=9)
        ax.legend(fontsize=7, ncol=2)
        fig.tight_layout()
        fig.savefig(outdir / "Nessim2009thesis_fig9-4_replot.png", dpi=150)
    except ImportError:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
