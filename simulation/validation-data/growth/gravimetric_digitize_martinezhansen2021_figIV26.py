#!/usr/bin/env python3
"""Vector-extract Fig. IV-26 (printed p. 144) of Martinez Hansen's 2021 thesis (Universidad de Zaragoza).

Thermobalance carbon concentration CC (g carbon / g monolith, upper panel) and formation rate rC
(g carbon / (g monolith min), lower panel) against reaction time on AISI 316L mesh at 800 C for four
reaction flows (Table IV-8): Q1 210, Q2 600, Q3 450 and Q4 450 N mL/min.
Legend (line keys next to the labels): black = Q1, red = Q3, green = Q4, blue = Q2.

    python -I gravimetric_digitize_martinezhansen2021_figIV26.py <thesis.pdf> <out.csv> [step]

The PDF is not in the repo (Zaguan record 106238, TESIS-2021-177.pdf). Axes are calibrated by a
least-squares fit of the major tick positions to the tick labels (residuals printed). Vertices outside
the plotted axes (clipped in the published figure) are dropped and counted. `step` keeps every n-th
vertex (default 1, all vertices, as in the committed CSV).
"""
import re
import sys

import numpy as np
import pymupdf

PAGE_KEY = "Figura IV-26:"
# color -> (case, total flow N mL/min, C2H6 vol %, H2 vol %), from the legend keys and Table IV-8
CASES = {
    (0.0, 0.0, 0.0): ("Q1", 210, 47.62, 4.76),
    (1.0, 0.0, 0.0): ("Q3", 450, 47.62, 4.76),
    (0.0, 1.0, 0.0): ("Q4", 450, 16.67, 1.67),
    (0.0, 0.0, 1.0): ("Q2", 600, 16.67, 1.67),
}


def num(s):
    return float(s.replace(",", "."))


def fit(pix, val):
    a, b = np.polyfit(pix, val, 1)
    res = np.array(val) - (a * np.array(pix) + b)
    return a, b, float(np.max(np.abs(res)))


def path_points(d):
    pts = []
    for it in d["items"]:
        if it[0] == "l":
            pts += [(it[1].x, it[1].y), (it[2].x, it[2].y)]
        elif it[0] == "c":
            pts += [(it[1].x, it[1].y), (it[4].x, it[4].y)]
    out = [pts[0]]
    for q in pts[1:]:
        if abs(q[0] - out[-1][0]) > 1e-6 or abs(q[1] - out[-1][1]) > 1e-6:
            out.append(q)
    return out


def main(pdf, out_csv, step="1"):
    step = int(step)
    doc = pymupdf.open(pdf)
    pno = next(i for i, p in enumerate(doc) if PAGE_KEY in p.get_text() and len(p.get_drawings()) > 100)
    page = doc[pno]
    drw = page.get_drawings()
    lines = []
    for d in drw:
        if d.get("color") == (0.0, 0.0, 0.0) and len(d["items"]) == 1 and d["items"][0][0] == "l":
            a, b = d["items"][0][1], d["items"][0][2]
            lines.append((a.x, a.y, b.x, b.y))
    # frame: the two long horizontal lines at the bottom of each panel and the top of the upper panel
    hz = sorted({round(l[1], 2) for l in lines if abs(l[1] - l[3]) < 0.01 and abs(l[0] - l[2]) > 200})
    top, mid, bot = hz[0], hz[len(hz) // 2], hz[-1]
    vz = sorted({round(l[0], 2) for l in lines if abs(l[0] - l[2]) < 0.01 and abs(l[1] - l[3]) > 100})
    left, right = vz[0], vz[-1]
    # major ticks: length about 4.4 pt (minor 2.2 pt)
    ymaj = sorted({round(l[1], 2) for l in lines if abs(l[1] - l[3]) < 0.01 and 4.0 < abs(l[0] - l[2]) < 5.0
                   and max(l[0], l[2]) <= left + 0.1})
    xmaj = sorted({round(l[0], 2) for l in lines if abs(l[0] - l[2]) < 0.01 and 4.0 < abs(l[1] - l[3]) < 5.0
                   and min(l[1], l[3]) >= bot - 0.1})
    words = page.get_text("words")
    numw = [w for w in words if re.fullmatch(r"-?\d+(,\d+)?", w[4])]
    xl = sorted([w for w in numw if w[1] > bot and w[1] < bot + 12], key=lambda w: w[0])
    yl = [w for w in numw if w[2] < left and top - 10 < w[1] < bot + 5]
    up_l = sorted([w for w in yl if (w[1] + w[3]) / 2 < mid], key=lambda w: (w[1] + w[3]) / 2)
    lo_l = sorted([w for w in yl if (w[1] + w[3]) / 2 > mid], key=lambda w: (w[1] + w[3]) / 2)
    up_t = [y for y in ymaj if y < mid - 1]
    lo_t = [y for y in ymaj if y > mid + 1]
    assert len(xl) == len(xmaj) and len(up_l) == len(up_t) and len(lo_l) == len(lo_t), (len(xl), len(xmaj), len(up_l), len(up_t), len(lo_l), len(lo_t))
    ax, bx, rx = fit(xmaj, [num(w[4]) for w in xl])
    au, bu, ru = fit(up_t, [num(w[4]) for w in up_l])
    al, bl, rl = fit(lo_t, [num(w[4]) for w in lo_l])
    print(f"page index {pno}; frame top {top} mid {mid} bottom {bot}, left {left} right {right}")
    print(f"x fit residual {rx:.4f} min ({len(xmaj)} ticks); CC fit residual {ru:.6f} ({len(up_t)} ticks); "
          f"rC fit residual {rl:.6f} ({len(lo_t)} ticks)")
    rows, dropped, summ = [], {}, []
    for d in drw:
        col = d.get("color")
        if col not in CASES or len(d["items"]) < 50:
            continue
        case, q, c2, h2 = CASES[col]
        pts = path_points(d)
        upper = d["rect"].y0 < mid - 5
        y0, y1 = (top, mid) if upper else (mid, bot)
        a, b = (au, bu) if upper else (al, bl)
        qty = "CC" if upper else "rC"
        keep = [(ax * x + bx, a * y + b) for x, y in pts if y0 - 0.2 <= y <= y1 + 0.2 and left - 0.2 <= x <= right + 0.2]
        dropped[(case, qty)] = len(pts) - len(keep)
        t = np.array([k[0] for k in keep]); v = np.array([k[1] for k in keep])
        summ.append((case, q, qty, len(pts), len(keep), float(t.max()), float(v.max()), float(t[v.argmax()]),
                     float(v.min()), float(t[v.argmin()]), float(v[-1])))
        for i, (tt, vv) in enumerate(keep):
            if i % step == 0 or i == len(keep) - 1:
                rows.append((case, q, c2, h2, qty, tt, vv))
    rows.sort(key=lambda r: (r[0], r[4] != "CC", r[5]))
    with open(out_csv, "w") as f:
        f.write("flow_case,total_flow_NmL_min,C2H6_vol_pct,H2_vol_pct,quantity,time_min,value\n")
        for r in rows:
            f.write(f"{r[0]},{r[1]},{r[2]},{r[3]},{r[4]},{r[5]:.3f},{r[6]:.6f}\n")
    print("case,flow,qty,vertices,kept,t_end,max,t_at_max,min,t_at_min,last")
    for s in sorted(summ):
        print(f"{s[0]},{s[1]},{s[2]},{s[3]},{s[4]},{s[5]:.2f},{s[6]:.5f},{s[7]:.2f},{s[8]:.5f},{s[9]:.2f},{s[10]:.5f}")
    print("dropped outside axes:", dropped)
    print("rows written:", len(rows))


if __name__ == "__main__":
    main(*sys.argv[1:])
