#!/usr/bin/env python3
"""Vector-extract the fluoroelastomer (FKM) curve of Parker ORD 5700 Fig. 2-28 ("Seal Life at Temperature", p. 2-27).

    python3 -I digitize_parker_fig2_28.py /tmp/run10/dl/thermal/parent/parker_ord5700.pdf [out.csv]

The figure plots temperature (linear axis, gridlines every 100 F, labeled in C and F) against exposure time
(log axis, 0.1 to 1000 h). All five curves are one vector path of cubic Beziers on PDF page 39; the FKM curve
is the second from the top (the one labeled "Fluoroelastomer"). Axes are calibrated on the gridlines found in
the same page: 11 horizontal lines (100 to 1100 F) and the 0.1-1000 h frame plus 6 vertical lines.
Needs PyMuPDF (pymupdf) and numpy.
"""
import csv
import math
import sys

import numpy as np
import pymupdf

pdf = sys.argv[1]
out = sys.argv[2] if len(sys.argv) > 2 else None
page = pymupdf.open(pdf)[38]  # PDF page 39 = printed page 2-27

# --- gridlines ---
hl, vl, path = set(), set(), None
for d in page.get_drawings():
    r = d["rect"]
    if not (100 < r.x0 < 560 and 380 < r.y0 < 720):
        continue
    ncurve = sum(1 for it in d["items"] if it[0] == "c")
    if r.width > 100 and ncurve >= 8:
        path = [it for it in d["items"] if it[0] in ("c", "l")]  # the five curves (Beziers and lines)
    for it in d["items"]:
        if it[0] == "l":
            a, b = it[1], it[2]
            if abs(a.y - b.y) < 0.1 and abs(a.x - b.x) > 300:
                hl.add(round(a.y, 3))
            if abs(a.x - b.x) < 0.1 and abs(a.y - b.y) > 250:
                vl.add(round(a.x, 3))
hl = sorted(hl)
assert len(hl) == 11, hl
yF = np.array([1100 - 100 * i for i in range(11)], float)  # top line is 1100 F, bottom 100 F
ay, by = np.polyfit(np.array(hl), yF, 1)
res_y = yF - (ay * np.array(hl) + by)
vl = sorted(vl)
hours_v = [0.5, 1.0, 5.0, 10.0, 50.0, 100.0]
assert len(vl) == 6, vl
ax, bx = np.polyfit(np.array(vl), np.log10(hours_v), 1)
res_x = np.log10(hours_v) - (ax * np.array(vl) + bx)

# --- split the combined path into curves ---
curves, cur, prev = [], [], None
for it in path:
    pts = [(q.x, q.y) for q in it[1:]]
    if prev is not None and (abs(prev[0] - pts[0][0]) > 0.05 or abs(prev[1] - pts[0][1]) > 0.05):
        curves.append(cur)
        cur = []
    cur.append((it[0], pts))
    prev = pts[-1]
curves.append(cur)
assert len(curves) == 5
curves.sort(key=lambda c: c[0][1][0][1])  # by starting y: smallest y = highest temperature
fkm = curves[1]                            # second from the top


def sample(segs, n=400):
    xs, ys = [], []
    for kind, p in segs:
        t = np.linspace(0, 1, n)
        if kind == "c":
            (x0, y0), (x1, y1), (x2, y2), (x3, y3) = p
            x = (1 - t) ** 3 * x0 + 3 * (1 - t) ** 2 * t * x1 + 3 * (1 - t) * t ** 2 * x2 + t ** 3 * x3
            y = (1 - t) ** 3 * y0 + 3 * (1 - t) ** 2 * t * y1 + 3 * (1 - t) * t ** 2 * y2 + t ** 3 * y3
        else:
            (x0, y0), (x1, y1) = p
            x, y = x0 + t * (x1 - x0), y0 + t * (y1 - y0)
        xs.append(x)
        ys.append(y)
    x, y = np.concatenate(xs), np.concatenate(ys)
    o = np.argsort(x)
    return x[o], y[o]


x, y = sample(fkm)
logh = ax * x + bx
TF = ay * y + by
TC = (TF - 32) * 5 / 9
rows = []
for h in [0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50, 100, 200, 500, 1000]:
    t_c = float(np.interp(math.log10(h), logh, TC))
    rows.append((h, round(t_c, 1), round(t_c * 9 / 5 + 32, 1)))
print(f"y calibration: {ay:.4f} F/pt, max residual {abs(res_y).max():.2f} F; "
      f"x calibration: {ax:.5f} decades/pt, max residual {abs(res_x).max():.4f} decades")
for r in rows:
    print(r)
if out:
    with open(out, "a", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        for h, c, f in rows:
            w.writerow(["fluoroelastomer", h, c, f])
