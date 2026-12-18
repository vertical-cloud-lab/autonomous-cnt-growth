#!/usr/bin/env python3
"""Vector-extract Fig. II-13 (p. 52) of Martinez Hansen's 2021 thesis (Universidad de Zaragoza).

Thermobalance (CI Electronics MK2-M5) record of one complete run on AISI 316L stainless-steel mesh:
oxidation 800 C, reduction 700 C, ethane decomposition 800 C at 600 N mL/min.
The blue path is the sample weight (left axis, mg), the red path the temperature (right axis, C).

    python -I gravimetric_digitize_martinezhansen2021.py <thesis.pdf> <out.csv> [<summary.txt>]

The PDF is not in the repo (Zaguan record 106238, TESIS-2021-177.pdf). Axes are calibrated by a
least-squares fit of the tick-mark positions to the tick labels; the residuals are printed.
"""
import re
import sys

import numpy as np
import pymupdf

PAGE_KEY = "Figura II-13"


def seg_points(d):
    pts = []
    for it in d["items"]:
        if it[0] == "l":
            pts += [(it[1].x, it[1].y), (it[2].x, it[2].y)]
    # drop the duplicated joint vertices
    out = [pts[0]]
    for q in pts[1:]:
        if abs(q[0] - out[-1][0]) > 1e-6 or abs(q[1] - out[-1][1]) > 1e-6:
            out.append(q)
    return out


def fit(pix, val):
    a, b = np.polyfit(pix, val, 1)
    res = np.array(val) - (a * np.array(pix) + b)
    return a, b, float(np.max(np.abs(res)))


def main(pdf, out_csv, summary=None):
    doc = pymupdf.open(pdf)
    pno = next(i for i, p in enumerate(doc) if PAGE_KEY in p.get_text() and len(p.get_drawings()) > 100)
    page = doc[pno]
    words = [w for w in page.get_text("words") if re.fullmatch(r"\d+", w[4]) and 380 < w[1] < 660]
    ticks = []
    for d in page.get_drawings():
        if d.get("color") == (0.0, 0.0, 0.0) and len(d["items"]) == 1 and d["items"][0][0] == "l":
            a, b = d["items"][0][1], d["items"][0][2]
            if 2.0 < abs(a.x - b.x) + abs(a.y - b.y) < 6:
                ticks.append((a.x, a.y, b.x, b.y))
    # left axis: horizontal ticks at x < 142 (major, length 4.5); right axis: horizontal ticks at x > 440
    left = sorted({round(t[1], 2) for t in ticks if t[0] < 142.5 and abs(t[1] - t[3]) < 0.01 and abs(t[0] - t[2]) > 4})
    right = sorted({round(t[1], 2) for t in ticks if t[0] > 438 and abs(t[1] - t[3]) < 0.01 and abs(t[0] - t[2]) > 4})
    bottom = sorted({round(t[0], 2) for t in ticks if t[1] > 630 and abs(t[0] - t[2]) < 0.01 and abs(t[1] - t[3]) > 4})
    lw = sorted([w for w in words if w[0] < 140], key=lambda w: w[1])        # 114 ... 98, top to bottom
    rw = sorted([w for w in words if w[0] > 445], key=lambda w: w[1])        # 900 ... 0
    bw = sorted([w for w in words if w[1] > 636], key=lambda w: w[0])        # 0 ... 240

    def pair(tick_pos, labels, horiz):
        pp, vv = [], []
        for w in labels:
            c = (w[1] + w[3]) / 2 if horiz else (w[0] + w[2]) / 2
            t = min(tick_pos, key=lambda q: abs(q - c))
            if abs(t - c) < 6:
                pp.append(t)
                vv.append(float(w[4]))
        return pp, vv

    ly, lv = pair(left, lw, True)
    ry, rv = pair(right, rw, True)
    bx, bv = pair(bottom, bw, False)
    aw, bw_, rw_res = fit(ly, lv)
    at, bt, rt_res = fit(ry, rv)
    ax, bx_, rx_res = fit(bx, bv)
    report = [f"page index {pno}",
              f"left axis (mg): {len(ly)} ticks, slope {aw:.6f} mg/pt, max residual {rw_res:.2e} mg",
              f"right axis (C): {len(ry)} ticks, slope {at:.5f} C/pt, max residual {rt_res:.2e} C",
              f"bottom axis (min): {len(bx)} ticks, slope {ax:.6f} min/pt, max residual {rx_res:.2e} min"]

    blue, red = [], []
    for d in page.get_drawings():
        if d.get("type") == "s" and len(d["items"]) > 100:
            if d.get("color") == (0.0, 0.0, 1.0):
                blue += seg_points(d)
            elif d.get("color") == (1.0, 0.0, 0.0):
                red += seg_points(d)
    blue = sorted(set(blue), key=lambda q: q[0])
    red = sorted(set(red), key=lambda q: q[0])
    tb = np.array([ax * q[0] + bx_ for q in blue])
    wb = np.array([aw * q[1] + bw_ for q in blue])
    tr = np.array([ax * q[0] + bx_ for q in red])
    Tr = np.array([at * q[1] + bt for q in red])
    with open(out_csv, "w") as fh:
        fh.write("curve,time_min,weight_mg,temperature_C\n")
        for t, w in zip(tb, wb):
            fh.write(f"weight,{t:.3f},{w:.4f},\n")
        for t, T in list(zip(tr, Tr))[::5]:                       # every 5th vertex of the temperature path
            fh.write(f"temperature,{t:.3f},,{T:.1f}\n")
    report.append(f"weight path: {len(tb)} vertices, t {tb.min():.2f}-{tb.max():.2f} min, "
                  f"median vertex spacing {np.median(np.diff(tb)):.4f} min")
    report.append(f"temperature path: {len(tr)} vertices")
    # stage values: medians in windows (min) chosen from the stage boundaries drawn in the figure
    def med(t0, t1):
        m = (tb >= t0) & (tb <= t1)
        w = wb[m]
        if m.sum() < 20:
            return float(np.median(w)), float("nan"), int(m.sum())
        smooth = np.convolve(w, np.ones(9) / 9, "valid")          # 9-point running mean, no edge effects
        return float(np.median(w)), float(np.std(w[4:-4] - smooth)), int(m.sum())
    for name, (t0, t1) in {"oxidation hold 800 C (200 NmL/min)": (100, 138), "reduction hold 700 C (200 NmL/min)": (165, 212),
                           "inert N2, 700 to 800 C (600 NmL/min)": (219, 229)}.items():
        v, s, n = med(t0, t1)
        report.append(f"{name}: median {v:.4f} mg over {n} vertices; scatter about a 9-point running mean (sd) {1000*s:.2f} ug")
    # the step at the end of reduction (switch to N2 at the reaction flow)
    i = int(np.argmax(np.abs(np.diff(wb)) * ((tb[1:] > 212) & (tb[1:] < 220))))
    report.append(f"largest jump between 212 and 220 min: {1000*(wb[i+1]-wb[i]):.0f} ug at t = {tb[i]:.2f}-{tb[i+1]:.2f} min")
    # quantization of the plotted trace: smallest nonzero vertical step between vertices
    dy = np.abs(np.diff([q[1] for q in blue]))
    qstep = float(np.min(dy[dy > 1e-4]))
    report.append(f"plot quantization: {qstep:.4f} pt = {1000*abs(aw)*qstep:.1f} ug per level")
    for name, (t0, t1) in {"oxidation hold 800 C": (100, 138), "reduction hold 700 C": (165, 212),
                           "N2 at 600 NmL/min": (219, 229)}.items():
        m = (tb >= t0) & (tb <= t1)
        lin = np.polyval(np.polyfit(tb[m], wb[m], 1), tb[m])
        r = wb[m] - lin
        report.append(f"{name} ({t0}-{t1} min): trend {1000*np.polyfit(tb[m], wb[m], 1)[0]:.2f} ug/min; "
                      f"peak-to-peak about the trend {1000*(r.max()-r.min()):.1f} ug; sd {1000*r.std():.1f} ug; "
                      f"distinct levels {len(np.unique(np.round(wb[m], 4)))}")
    # gas-switch steps: list every jump larger than 0.1 mg between consecutive vertices
    for k in np.where(np.abs(np.diff(wb)) > 0.1)[0]:
        report.append(f"jump {1000*(wb[k+1]-wb[k]):+.0f} ug between t = {tb[k]:.2f} and {tb[k+1]:.2f} min")
    # reaction stage: weight gain relative to the last vertex before the reaction start marker (231.8 min)
    m = tb >= 225
    for t_q in (231.0, 232.0, 233.0, 235.0, 240.0, 245.0, 250.0, 255.0, 260.0):
        report.append(f"weight at {t_q:.0f} min: {np.interp(t_q, tb, wb):.3f} mg")
    text = "\n".join(report)
    print(text)
    if summary:
        open(summary, "w").write(text + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
