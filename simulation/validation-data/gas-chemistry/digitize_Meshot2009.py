#!/usr/bin/env python3
"""Digitize Fig. 8 of Meshot et al., ACS Nano 3, 2477-2486 (2009), doi 10.1021/nn900446a.

    python3 -I digitize_Meshot2009.py <path to the article PDF> [outdir]

Fig. 8 (PDF p. 7) is one 300 dpi color raster (1575 x 1291 px) with four panels: (a) average steady
growth rate, (b) terminal forest height, (c) catalyst lifetime, each against the preheater
temperature Tp, one series per substrate temperature Ts; (d) ln(growth rate) against 10^4/Ts for four
Tp. The script extracts the image with poppler's `pdfimages`, finds the axis ticks, masks each
series by its color, removes the dashed connecting lines by a binary opening, and converts each
marker's centroid to data. Tp is snapped to the nearest tested value (the methods list the matrix
Ts = 675-875 C, Tp = 900-1120 C) and the snap distance is reported. Panel (d) re-plots the growth
rates of panel (a) and is used as an internal cross-check.
"""
from __future__ import annotations

import csv
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

COLORS = {675: (43, 56, 141), 725: (16, 15, 13), 775: (28, 110, 53), 825: (225, 39, 36), 875: (79, 196, 190)}
COLORS_D = {1120: (220, 113, 26), 1070: (100, 63, 162), 1020: (217, 38, 36), 980: (78, 144, 50)}
TP = [900, 950, 980, 1000, 1020, 1040, 1070, 1120]
TS = [675, 725, 775, 825, 875]
OPEN_PX = 7   # opening size that removes the dashed lines but keeps partly hidden markers
MIN_AREA = 40
MANUAL = [  # panel, Ts, Tp, x_px, y_px (partly hidden markers in panel c at Tp = 1070 C)
    ("c", 675, 1070, 604.0, 1147.5), ("c", 775, 1070, 601.0, 1152.5), ("c", 825, 1070, 604.0, 1160.0),
    ("c", 875, 1070, 601.0, 1177.5)]
TS_D = {875: 914, 825: 1048, 775: 1198, 725: 1363, 675: 1543}  # x of each Ts column in panel d


def grp(idx):
    out, cur = [], []
    for i in idx:
        if cur and i - cur[-1] > 2:
            out.append(float(np.mean(cur)))
            cur = []
        cur.append(i)
    if cur:
        out.append(float(np.mean(cur)))
    return out


def right_ticks(g, xr, y0, y1, depth=9, minlen=6):
    s = (g[y0:y1, xr - depth:xr] < 250).sum(axis=1)
    return grp([y0 + i for i in range(len(s)) if s[i] >= minlen])


def top_ticks(g, yt, x0, x1, depth=9, minlen=6):
    s = (g[yt + 1:yt + 1 + depth, x0:x1] < 250).sum(axis=0)
    return grp([x0 + j for j in range(len(s)) if s[j] >= minlen])


def markers(rgb, color, box, exclude=None, tol=60, open_px=9, min_area=60):
    x0, y0, x1, y1 = box
    sub = rgb[y0:y1, x0:x1].astype(float)
    d = np.sqrt(((sub - np.array(color, float)) ** 2).sum(axis=2))
    m = d < tol
    if exclude:
        for ex0, ey0, ex1, ey1 in exclude:
            m[max(ey0 - y0, 0):max(ey1 - y0, 0), max(ex0 - x0, 0):max(ex1 - x0, 0)] = False
    core = ndi.binary_opening(m, structure=np.ones((open_px, open_px)))
    lab, n = ndi.label(core)
    out = []
    for k in range(1, n + 1):
        ys, xs = np.nonzero(lab == k)
        if len(ys) < min_area:
            continue
        out.append((x0 + xs.mean(), y0 + ys.mean(), len(ys)))
    return out


def main() -> int:
    pdf, outdir = sys.argv[1], Path(sys.argv[2] if len(sys.argv) > 2 else ".")
    outdir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(["pdfimages", "-f", "7", "-l", "7", "-png", pdf, f"{td}/p7"], check=True)
        rgb = np.asarray(Image.open(sorted(Path(td).glob("p7-*.png"))[0]).convert("RGB")).astype(int)
    g = rgb.sum(axis=2)

    # --- calibrations -------------------------------------------------------------------------
    # x (Tp): panel (b) top-axis ticks at 950, 980, 1000, 1020, 1040, 1070; frames give 900 and 1120.
    tb = top_ticks(g, 13, 873, 1552)
    xb = np.polyfit(tb, [950, 980, 1000, 1020, 1040, 1070], 1)
    resb = np.abs(np.polyval(xb, tb) - np.array([950, 980, 1000, 1020, 1040, 1070])).max()
    # panels (a) and (c) have no top ticks in the raster; use their frames (900 and 1120 C):
    # (a) x 95.5-749, (c) x 95-753 (frame columns found by dark-pixel counts)
    xa = np.polyfit([95.5, 749.0], [900, 1120], 1)
    xc = np.polyfit([95.0, 753.0], [900, 1120], 1)
    ta = right_ticks(g, 749, 14, 517)[:3]          # 15, 10, 5 um/s
    ya = np.polyfit(ta + [517.0], [15, 10, 5, 0], 1)
    tbb = right_ticks(g, 1553, 14, 517)[:3]        # 3, 2, 1 mm
    yb = np.polyfit(tbb + [517.0], [3, 2, 1, 0], 1)
    tc = right_ticks(g, 753, 689, 1198)[:4]        # 40, 30, 20, 10 min
    yc = np.polyfit(tc + [1199.0], [40, 30, 20, 10, 0], 1)
    td_ = right_ticks(g, 1552, 689, 1198)          # every 0.5 in ln units, from -11 at the first tick
    lnv = [-11 - 0.5 * i for i in range(len(td_))]
    yd = np.polyfit(td_, lnv, 1)
    cal = {
        "x(b) residual C": resb,
        "y(a) residual um/s": np.abs(np.polyval(ya, ta + [517.0]) - np.array([15, 10, 5, 0])).max(),
        "y(b) residual mm": np.abs(np.polyval(yb, tbb + [517.0]) - np.array([3, 2, 1, 0])).max(),
        "y(c) residual min": np.abs(np.polyval(yc, tc + [1199.0]) - np.array([40, 30, 20, 10, 0])).max(),
        "y(d) residual ln": np.abs(np.polyval(yd, td_) - np.array(lnv)).max(),
    }
    print("ticks:", {"b_top": tb, "a_right": ta, "b_right": tbb, "c_right": tc, "d_right": td_})
    print("calibration residuals:", {k: round(float(v), 4) for k, v in cal.items()})
    print("px per C: (a) %.3f (b) %.3f (c) %.3f" % (1 / xa[0], 1 / xb[0], 1 / xc[0]))

    rows = []
    # boxes extend about 20 px past the frames so that markers drawn on a frame are kept whole; the
    # 1-2 px frame lines and the dashed connecting lines are removed by the binary opening
    panels = {"a": ((76, 2, 770, 537), xa, ya, "growth_rate_um_s", [(110, 22, 400, 278)]),
              "b": ((852, 2, 1572, 537), xb, yb, "terminal_height_mm", None),
              "c": ((76, 676, 772, 1218), xc, yc, "catalyst_lifetime_min", None)}
    for pan, (box, cx, cy, qty, excl) in panels.items():
        for ts, col in COLORS.items():
            found = {}
            for x, y, area in markers(rgb, col, box, excl, open_px=OPEN_PX, min_area=MIN_AREA):
                tp_raw = float(np.polyval(cx, x))
                tp = min(TP, key=lambda t: abs(t - tp_raw))
                # keep blobs centered on a tested Tp (dash fragments fall between) and big enough
                if abs(tp_raw - tp) > 4 or area < (150 if pan == "c" else 200):
                    continue
                found.setdefault(tp, []).append((x, y, area, tp_raw))
            for tp, blobs in found.items():
                wsum = sum(b[2] for b in blobs)
                x = sum(b[0] * b[2] for b in blobs) / wsum
                y = sum(b[1] * b[2] for b in blobs) / wsum
                rows.append((pan, qty, ts, tp, round(float(np.polyval(cx, x)), 1), round(float(np.polyval(cy, y)), 3),
                             round(x, 1), round(y, 1), wsum, "auto"))
    # markers hidden behind others: centers picked by hand on 2x zoomed crops (+/-3 px)
    for pan, ts, tp, x, y in MANUAL:
        box, cx, cy, qty, excl = panels[pan]
        rows.append((pan, qty, ts, tp, round(float(np.polyval(cx, x)), 1), round(float(np.polyval(cy, y)), 3), x, y, 0, "manual"))
    # panel (d): cross-check
    xd_s = {}
    drows = []
    for tp, col in COLORS_D.items():
        for x, y, area in markers(rgb, col, (906, 690, 1551, 1197), [(1300, 700, 1551, 965)], open_px=7, min_area=40):
            ts = min(TS_D, key=lambda t: abs(TS_D[t] - x))
            if abs(TS_D[ts] - x) < 15:
                lnr = float(np.polyval(yd, y))
                drows.append((tp, ts, round(x, 1), round(lnr, 3), round(np.exp(lnr) * 1e6, 3)))
    rows.sort(key=lambda r: (r[0], r[2], r[3]))
    with open(outdir / "Meshot2009_fig8_digitized.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["panel", "quantity", "Ts_C", "Tp_C", "Tp_raw_C", "value", "x_px", "y_px", "area_px", "how"])
        w.writerows(rows)
    with open(outdir / "Meshot2009_fig8d_digitized.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["Tp_C", "Ts_C", "x_px", "ln_rate_m_s", "rate_um_s"])
        w.writerows(sorted(drows))
    for r in rows:
        print(r)
    print("panel d:")
    for r in sorted(drows):
        print(r)
    return 0


if __name__ == "__main__":
    sys.exit(main())
