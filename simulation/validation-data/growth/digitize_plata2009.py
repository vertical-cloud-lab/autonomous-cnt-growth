#!/usr/bin/env python3
"""Digitize Fig. 4 of Chapter 4 of D. L. Plata's 2009 MIT/WHOI PhD thesis (hdl 1721.1/53118),
thesis p. 137: VA-MWCNT height vs time for five pre-heater currents (panel a), terminal
thickness (b) and average growth rate (c) vs pre-heater current. The PDF page is a 400 dpi
color scan, so this is raster digitization:

  - axes calibrated on the plot frames (detected dark lines) whose values are the end ticks
    (a: 0-12 min, 0-2.0 mm; b: 1.5-2.3 A, 0-4.0 mm; c: 1.5-2.3 A, 0-0.6 mm/min); checked against
    interior ticks and against the known currents of the markers;
  - markers (b, c): centroids of the filled navy diamonds;
  - curves (a): hue masks (red, green, black) and, for the two navy curves (same color), tracking
    right to left from each curve's end.

    python digitize_plata2009.py /path/to/plata2009_thesis.pdf --outdir <growth folder>
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

import numpy as np
import pymupdf as fitz
from scipy import ndimage

PAGE = 136  # 0-based page index of thesis p. 137
# frames (pixel col left, col right, row top, row bottom) and their data values
FRAMES = {
    # panel a: the y axis runs from about -0.1 mm (frame bottom, row 1343) to 2.0 mm; the 0 tick
    # is at row 1310 (right-axis ticks at rows 1310, 1145.5, 981.5, 819, 656.5 = 0-2.0 mm by 0.5;
    # x ticks at cols 1400, 1556, 1712.5, 1868.5, 2025.5 = 2-10 min)
    "a": dict(px=(1243.6, 2181.6, 656.5, 1310), val=(0, 12, 2.0, 0)),
    "b": dict(px=(1245, 2182, 1505, 2185.5), val=(1.5, 2.3, 4.0, 0)),
    "c": dict(px=(1248, 2185, 2353, 3032.5), val=(1.5, 2.3, 0.6, 0)),
}
# pre-heater current -> temperature (C): Fig. 4 caption (1.75, 1.86, 2.0, 2.25 A = 860, 920, 1040,
# 1200 C) and Fig. 6 caption (1.93 A = 970 C), thesis pp. 137 and 145
I_TO_T = {1.75: 860, 1.86: 920, 1.93: 970, 2.00: 1040, 2.25: 1200}


def page_image(pdf: str) -> np.ndarray:
    doc = fitz.open(pdf)
    p = doc[PAGE]
    pix = fitz.Pixmap(doc, p.get_images()[0][0])
    if pix.n - pix.alpha != 3:
        pix = fitz.Pixmap(fitz.csRGB, pix)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, pix.n)[..., :3].astype(float)


def cal(panel):
    (cl, cr, rt, rb), (vl, vr, vt, vb) = FRAMES[panel]["px"], FRAMES[panel]["val"]
    fx = lambda c: vl + (c - cl) * (vr - vl) / (cr - cl)
    fy = lambda r: vb + (rb - r) * (vt - vb) / (rb - rt)
    return fx, fy


def markers(img, panel):
    cl, cr, rt, rb = FRAMES[panel]["px"]
    x0, x1, y0, y1 = int(cl) + 4, int(cr) - 3, int(rt) + 4, int(rb) - 3
    sub = img[y0:y1, x0:x1]
    r, g, b = sub[..., 0], sub[..., 1], sub[..., 2]
    m = (b > r + 25) & (b > g + 25) & (sub.max(2) < 200)
    lab, n = ndimage.label(m)
    fx, fy = cal(panel)
    out = []
    for i in range(1, n + 1):
        if (lab == i).sum() > 300:
            cy, cx = ndimage.center_of_mass(lab == i)
            out.append((fx(cx + x0), fy(cy + y0)))
    return sorted(out)


def curve_mask(sub, name):
    r, g, b = sub[..., 0], sub[..., 1], sub[..., 2]
    v = sub.max(2)
    if name == "red":
        return (r > 150) & (g < 110) & (b < 110)
    if name == "green":
        return (g > r + 25) & (g > b + 50) & (v < 220)
    if name == "black":
        return (v < 70) & ((v - sub.min(2)) < 25)
    if name == "navy":
        return (b > r + 25) & (b > g + 25) & (v < 170) & (v > 60)
    raise ValueError(name)


def track(mk, start_col, start_row, step, max_jump=25, max_gap=30):
    pts, last, gap = [], float(start_row), 0
    j = start_col
    while 0 <= j < mk.shape[1]:
        rr = np.where(mk[:, j])[0]
        if rr.size:
            runs, cur = [], [rr[0]]
            for q in rr[1:]:
                if q - cur[-1] <= 3:
                    cur.append(q)
                else:
                    runs.append(cur)
                    cur = [q]
            runs.append(cur)
            best = min(runs, key=lambda q: abs(np.mean(q) - last))
            if abs(np.mean(best) - last) <= max_jump + gap:
                last = float(np.mean(best))
                pts.append((j, last))
                gap = 0
            else:
                gap += 1
        else:
            gap += 1
        if pts and gap > max_gap:
            break
        j += step
    return pts


def curves(img, dt=0.1):
    cl, cr, rt, rb = FRAMES["a"]["px"]
    x0, x1, y0, y1 = int(cl) + 3, int(cr) - 2, int(rt) + 3, 1340  # down to just above the frame bottom
    sub = img[y0:y1, x0:x1].copy()
    # blank the legend and panel label (top-left corner, thesis-scan pixels)
    sub[: 940 - y0, : 1520 - x0] = 255
    fx, fy = cal("a")
    inv_x = lambda t: (t - 0) * (cr - cl) / 12 + cl - x0
    inv_y = lambda h: rb - h * (rb - rt) / 2.0 - y0
    spec = [  # current, mask, start (t, h) at the right end of the curve, direction
        (1.75, "navy", (10.05, 0.95), -1),
        (1.86, "red", (0.2, 0.0), +1),
        (1.93, "navy", (7.65, 1.48), -1),
        (2.00, "black", (1.74, 0.55), -1),
        (2.25, "green", None, -1),
    ]
    out = {}
    for cur, name, start, step in spec:
        t0, h0 = start if start else (None, None)
        mk = curve_mask(sub, name)
        if (t0, h0) == (None, None):
            pass
        if t0 is None:  # start at the rightmost column (t < 2.5 min) holding >= 4 pixels of this color
            cols = np.where(mk[:, : int(inv_x(2.5))].sum(0) >= 4)[0]
            c0 = int(cols.max())
            pts = track(mk, c0, float(np.median(np.where(mk[:, c0])[0])), step)
        else:
            pts = track(mk, int(inv_x(t0)), inv_y(h0), step)
        xy = np.array([(fx(c + x0), fy(r + y0)) for c, r in pts])
        xy = xy[np.argsort(xy[:, 0])]
        grid = np.arange(np.ceil(xy[0, 0] / dt) * dt, xy[-1, 0] + 1e-9, dt)
        res = []
        for t in grid:
            sel = np.abs(xy[:, 0] - t) <= dt / 2
            if sel.sum():
                res.append((t, float(np.median(xy[sel, 1]))))
        res = np.array(res)
        if name == "navy":  # drop early points that jumped to the other navy curve (h above any later value)
            later_min = np.minimum.accumulate(res[::-1, 1])[::-1]
            res = res[~((res[:, 0] < 1.5) & (res[:, 1] > later_min + 0.02))]
        out[cur] = res
    return out


HEAD_COMMON = """# source: D. L. Plata, "Carbon nanotube synthesis and detection: limiting the environmental impact of novel technologies", PhD thesis, MIT/WHOI Joint Program (2009), Chapter 4 (published as Plata, Hart, Reddy, Gschwend, Environ. Sci. Technol. 43, 8367-8373 (2009)); hdl 1721.1/53118, doi 10.1575/1912/2970
# doi: 10.1575/1912/2970
# access: oa (MIT DSpace thesis PDF, 400 dpi color scan of p. 137)
# conditions: decoupled CVD: C2H4/H2 70/330 sccm through a quartz pre-heater tube (4 mm ID x 300 mm, 75 mm heated zone, about 130 ms transit, about 30 ms to reach temperature; pre-heater tube pre-combusted and replaced every run) into a quartz reactor tube (4.8 cm x 22.9 cm) with the catalyst on a resistively heated Si platform; catalyst Fe 1.2 nm on Al2O3 10 nm on Si; height by laser displacement sensor above the chamber, platform temperature by IR sensor below (thesis p. 152); sequence He 2000 sccm 8 min (pre-heater on after 5 min), He/H2 70/330 sccm 4 min (substrate on after 2 min), then C2H4/H2 70/330 sccm until the height stops increasing (p. 153); platform (substrate) temperature not stated in the chapter; pressure about 1 atm (not restated in the chapter)
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pdf")
    ap.add_argument("--outdir", required=True)
    a = ap.parse_args()
    img = page_image(a.pdf)
    out = Path(a.outdir)
    mb, mc = markers(img, "b"), markers(img, "c")
    print("panel b", [(round(x, 4), round(y, 4)) for x, y in mb], file=sys.stderr)
    print("panel c", [(round(x, 4), round(y, 4)) for x, y in mc], file=sys.stderr)
    with open(out / "plata2009_preheat_summary.csv", "w", newline="") as fh:
        fh.write("# dataset: plata2009_preheat_summary\n"
                 "# title: Terminal VA-MWCNT forest thickness and average growth rate vs gas pre-heater current (temperature), decoupled C2H4/H2 CVD on Fe/Al2O3\n"
                 "# serves: Run 3 and Run 2 (gas preheating effect on growth); Run 9 (rate and lifetime vs precursor activation)\n")
        fh.write(HEAD_COMMON)
        fh.write("# location: Ch. 4 Fig. 4b and 4c, thesis p. 137; current-to-temperature map from the Fig. 4 caption (p. 137) and Fig. 6 caption (1.93 A = 970 C, p. 145)\n"
                 "# extraction: digitized-raster (marker centroids of filled diamonds on the 400 dpi scan; axes calibrated on the plot frames 1.5-2.3 A, 0-4.0 mm and 0-0.6 mm/min; script digitize_plata2009.py)\n"
                 "# uncertainty: calibration checked on interior ticks (panel c: 0.2, 0.3, 0.5 mm/min ticks within 1 px) and on the marker currents (digitized currents within 0.003 A of 1.75, 1.86, 1.93, 2.00, 2.25 A); one pixel = 0.006 mm (b) and 0.0009 mm/min (c); markers are single runs with no error bars; the pre-heater temperature is a thermocouple on the outside of the heating coil (p. 152), and the captions give the current-temperature map only approximately\n"
                 "# verified: Run 10 growth helper, 2026-12-11: Ch. 4 text read (pp. 129-153); digitized 3.60 mm at 1.86 A and 0.52 mm at 2.00 A match the text (3.6 and 0.52 mm at 920 and 1040 C, p. 138)\n"
                 "# units: preheater_current_A=A; preheater_T_C=C; terminal_thickness_mm=mm; avg_growth_rate_mm_per_min=mm/min; implied_growth_time_min=min\n"
                 "# notes: implied_growth_time_min = terminal thickness / average rate (agent-derived). Panel (a) shows the 1.75 A run at about 0.95 mm at 10 min, above its panel (b) terminal thickness of 0.81 mm (source inconsistency, perhaps an ex situ height or a different run).\n"
                 "# use: the non-monotonic effect of preheat: terminal height peaks at 920 C (1.86 A) while the average rate rises and plateaus above 1040 C (2.0 A), i.e. faster growth with a much shorter catalyst lifetime at heavy preheat. Run 3 and Run 2 should reproduce the trend, not the exact numbers (single runs).\n")
        w = csv.writer(fh)
        w.writerow(["preheater_current_A", "preheater_T_C", "terminal_thickness_mm", "avg_growth_rate_mm_per_min", "implied_growth_time_min"])
        for (ib, hb), (ic, rc) in zip(mb, mc):
            cur = min(I_TO_T, key=lambda k: abs(k - ib))
            w.writerow([f"{cur:.2f}", I_TO_T[cur], f"{hb:.3f}", f"{rc:.4f}", f"{hb / rc:.1f}"])
    cv = curves(img)
    with open(out / "plata2009_preheat_kinetics.csv", "w", newline="") as fh:
        fh.write("# dataset: plata2009_preheat_kinetics\n"
                 "# title: In-situ VA-MWCNT forest height vs time at five gas pre-heater currents (860-1200 C), decoupled C2H4/H2 CVD on Fe/Al2O3 (laser displacement)\n"
                 "# serves: Run 9 (growth-termination model fits); Run 3 and Run 2 (gas preheating effect on rate and lifetime)\n")
        fh.write(HEAD_COMMON)
        fh.write("# location: Ch. 4 Fig. 4a, thesis p. 137\n"
                 "# extraction: digitized-raster (400 dpi scan; hue masks for the red, green and black curves; the 1.75 A and 1.93 A curves share one navy color and were separated by tracking right to left from each curve's end; axes calibrated on the tick marks; the plotted y axis starts at about -0.1 mm, below the 0 tick; script digitize_plata2009.py)\n"
                 "# uncertainty: axes calibrated on the tick marks (x: 2-10 min ticks, residual < 1 px; y: 0-2.0 mm ticks, spacing 162.5-164.5 px per 0.5 mm, so up to +/-0.005 mm); one pixel = 0.013 min x 3.1 um; line width about 8 px, so +/-3 px (about +/-0.01 mm); below about 0.05 mm and before about 1 min the curves overlap each other and the axis, so early points are unreliable; the 1.86 A curve leaves the plot at 2.0 mm (12 min) while still growing (terminal 3.6 mm, Fig. 4b)\n"
                 "# verified: Run 10 growth helper, 2026-12-11: Ch. 4 text read; 1.93 A plateau (about 1.5 mm) matches Fig. 4b (1.50 mm); 2.00 and 2.25 A plateaus (about 0.5 mm) match Fig. 4b (0.52 mm) and the text (0.52 mm at 1040 C, p. 138)\n"
                 "# units: preheater_current_A=A; preheater_T_C=C; time_min=min; height_mm=mm\n"
                 "# notes: time zero as plotted (C2H4 switched in, p. 153); each current is one run; the pre-heater temperature map is approximate (captions pp. 137, 145).\n"
                 "# use: abrupt self-termination at heavy preheat (2.00 and 2.25 A stop within about 1-2 min at about 0.5 mm) versus long growth at moderate preheat; fit h(t) models with a preheat-dependent rate and lifetime.\n")
        w = csv.writer(fh)
        w.writerow(["preheater_current_A", "preheater_T_C", "time_min", "height_mm"])
        for cur, xy in cv.items():
            for t, h in xy:
                w.writerow([f"{cur:.2f}", I_TO_T[cur], f"{t:.2f}", f"{h:.4f}"])
            print(cur, len(xy), "pts", "t", round(xy[0, 0], 2), "-", round(xy[-1, 0], 2), "h_end", round(xy[-1, 1], 3), "h_max", round(xy[:, 1].max(), 3), file=sys.stderr)


if __name__ == "__main__":
    main()
