#!/usr/bin/env python3
"""Vector-extract Fig. 8 (p. 20) of Zas Terciana's 2025 master's thesis (Universidad de Zaragoza, TAZ-TFM-2025-043).

Thermobalance (CI Electronics MK2) record of carbon deposited per gram of catalyst, mC/mcat, against time
for methane decomposition on Mo0.04Fe0.2Mg1.5 catalysts made from precursor solutions of 0.5, 1, 2 and 4 M,
775 C, CH4/H2/N2 = 200/100/400 mL/min. Each curve is one Bezier path whose nodes are the logged points.

    python -I gravimetric_digitize_zas2025.py <TAZ-TFM-2025-043.pdf> <out.csv> [step]

`step` keeps every n-th node (default 3). Axes are fitted to the major tick marks; residuals are printed.
"""
import re
import sys

import numpy as np
import pymupdf

GRAY = 0.5369
CURVES = {(0.753, 0.0, 0.0): "2M", (0.439, 0.188, 0.627): "1M", (0.0, 0.69, 0.941): "0.5M",
          (0.557, 0.851, 0.451): "4M"}


def close(c, ref):
    return c is not None and all(abs(a - b) < 0.01 for a, b in zip(c, ref))


def main(pdf, out_csv, step="3"):
    step = int(step)
    doc = pymupdf.open(pdf)
    pno = next(i for i, p in enumerate(doc) if "Figura 8-" in p.get_text() and "Tiempo" in p.get_text())
    page = doc[pno]
    words = [w for w in page.get_text("words") if re.fullmatch(r"\d+", w[4]) and 60 < w[1] < 320]
    yt, xt = [], []
    for d in page.get_drawings():
        if d.get("color") and abs(d["color"][0] - GRAY) < 0.01 and len(d["items"]) > 10:
            for it in d["items"]:
                a, b = it[1], it[2]
                if abs(a.y - b.y) < 0.01 and abs(a.x - b.x) > 3:      # major y ticks
                    yt.append(a.y)
                if abs(a.x - b.x) < 0.01 and abs(a.y - b.y) > 3:      # major x ticks
                    xt.append(a.x)
    ylab = [w for w in words if w[0] < 125]
    xlab = [w for w in words if w[1] > 300]

    def pair(ticks, labels, horiz):
        pp, vv = [], []
        for w in labels:
            c = (w[1] + w[3]) / 2 if horiz else (w[0] + w[2]) / 2
            t = min(ticks, key=lambda q: abs(q - c))
            if abs(t - c) < 4:
                pp.append(t)
                vv.append(float(w[4]))
        a, b = np.polyfit(pp, vv, 1)
        return a, b, float(np.max(np.abs(np.array(vv) - (a * np.array(pp) + b)))), len(pp)

    ay, by, ry, ny = pair(sorted(set(yt)), ylab, True)
    ax, bx, rx, nx = pair(sorted(set(xt)), xlab, False)
    print(f"page index {pno}; y axis {ny} ticks, {ay:.5f} per pt, max residual {ry:.1e}; "
          f"x axis {nx} ticks, {ax:.5f} min per pt, max residual {rx:.1e} min")
    rows = []
    for d in page.get_drawings():
        name = next((v for k, v in CURVES.items() if close(d.get("color"), k)), None)
        if name and len(d["items"]) > 1000:
            nodes = [d["items"][0][1]] + [it[4] for it in d["items"] if it[0] == "c"]
            t = np.array([ax * q.x + bx for q in nodes])
            m = np.array([ay * q.y + by for q in nodes])
            print(f"{name}: {len(nodes)} nodes, t {t.min():.2f}-{t.max():.2f} min, median spacing "
                  f"{60*np.median(np.diff(t)):.1f} s, mC/mcat at end {m[-1]:.3f}, max {m.max():.3f}; "
                  f"at 30/60/120 min: {np.interp(30, t, m):.3f}/{np.interp(60, t, m):.3f}/{np.interp(120, t, m):.3f}; "
                  f"initial slope 0-5 min {np.polyfit(t[t <= 5], m[t <= 5], 1)[0]:.4f} per min")
            keep = list(range(0, len(nodes), step))
            if keep[-1] != len(nodes) - 1:
                keep.append(len(nodes) - 1)
            rows += [(name, t[k], m[k]) for k in keep]
    with open(out_csv, "w") as fh:
        fh.write("catalyst,time_min,mC_per_mcat\n")
        for r in rows:
            fh.write(f"{r[0]},{r[1]:.3f},{r[2]:.4f}\n")
    print(f"wrote {len(rows)} rows")


if __name__ == "__main__":
    main(*sys.argv[1:])
