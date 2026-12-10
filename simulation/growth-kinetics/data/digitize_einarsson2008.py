#!/usr/bin/env python3
"""Recover the measured growth curves of Einarsson et al. (2008), Fig. 3, from the vector figure.

Source: E. Einarsson, Y. Murakami, M. Kadowaki, S. Maruyama, "Growth dynamics of vertically aligned
single-walled carbon nanotubes from in situ measurements", Carbon 46, 923-930 (2008),
doi:10.1016/j.carbon.2008.02.021; preprint arXiv:0708.1682v2. Fig. 3 (p. 7 of the v2 preprint) plots
VA-SWCNT film thickness against CVD time, measured in situ by optical absorbance, for alcohol CVD at
750, 775, 800 and 825 C and a range of ethanol pressures (25 curves, one point every 15 s).

The preprint's figure is vector graphics, so the marker centers are read exactly from the PDF
(no image tracing): each open circle is one Bezier path. Axes are calibrated from the tick marks
nearest the tick labels; markers are linked into curves by tracking in time (linear prediction plus
optimal assignment), and each curve is named by the ethanol-pressure label at its right end (rank
order of end heights equals rank order of the labels, which the figure places beside the curve
ends). The PDF itself is not committed (public repo): the script downloads it from arXiv.

    python digitize_einarsson2008.py [--pdf PATH] --out einarsson2008_fig3.csv [--check-plot PNG]

Output columns: panel, temperature_C, pressure_Pa, time_s, thickness_um.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import sys
import urllib.request
from pathlib import Path

import numpy as np
import pymupdf
from scipy.optimize import linear_sum_assignment

ARXIV_URL = "https://arxiv.org/pdf/0708.1682v2"
PDF_SHA256 = "ba3bf68dc00ecc973e89844e6a11f3c9e5a6cbbd51ad179c55b128dc7b693e74"  # v2, 2008-01-06, 14 pages
PANELS = {  # label text -> temperature (C); the panel's box is found from its tick labels
    "(a)": 750, "(b)": 775, "(c)": 800, "(d)": 825}


def words(page):
    return [(w[0], w[1], w[2], w[3], w[4]) for w in page.get_text("words")]


def panel_boxes(page):
    """Each panel's region, from the positions of its '(a)'..'(d)' label and the '[Pa]' header."""
    ws = words(page)
    labels = {w[4]: w for w in ws if w[4] in PANELS and w[1] < 300}
    boxes = {}
    for lab, w in labels.items():
        x0, y0 = w[0] - 40, w[1] - 25           # panel label sits in the upper-left corner
        boxes[lab] = (x0, y0, x0 + 200, y0 + 160)
    return boxes, ws


def in_box(x, y, b):
    return b[0] <= x <= b[2] and b[1] <= y <= b[3]


def calibrate(ws, box, segs):
    """Linear maps from page points to data, fitted on tick marks matched to their labels.

    x: the bottom row of numeric labels (0, 120, ..., 600) under the panel; y: the numeric labels left
    of the axis. Each label is matched to the nearest tick mark (a short segment) within 4 pt."""
    region = (box[0] - 10, box[1], box[2] + 10, box[3] + 30)
    nums = [w for w in ws if w[4].isdigit() and in_box((w[0] + w[2]) / 2, (w[1] + w[3]) / 2, region)]
    rows = {}
    for w in nums:
        rows.setdefault(round((w[1] + w[3]) / 2), []).append(w)
    xlab = max((r for r in rows.values() if len(r) >= 5), key=lambda r: r[0][1])
    x0c = min((w[0] + w[2]) / 2 for w in xlab)
    ylab = [w for w in nums if w not in xlab and x0c - 12 < (w[0] + w[2]) / 2 < x0c]  # just left of the axis
    vt = [s for s in segs if abs(s[0] - s[2]) < 0.05 and 0.5 < abs(s[1] - s[3]) < 4 and in_box(s[0], s[1], region)]
    ht = [s for s in segs if abs(s[1] - s[3]) < 0.05 and 0.5 < abs(s[0] - s[2]) < 4 and in_box(s[0], s[1], region)]

    def fit(labels, ticks, axis):
        P, D = [], []
        for w in labels:
            c = (w[0] + w[2]) / 2 if axis == 0 else (w[1] + w[3]) / 2
            pos = [s[axis] for s in ticks]
            j = int(np.argmin([abs(q - c) for q in pos]))
            if abs(pos[j] - c) < 4:
                P.append(pos[j]); D.append(float(w[4]))
        P, D = np.array(P), np.array(D)
        A = np.vstack([P, np.ones_like(P)]).T
        coef, *_ = np.linalg.lstsq(A, D, rcond=None)
        rms = float(np.sqrt(np.mean((A @ coef - D) ** 2)))
        return coef, rms, len(P)

    return fit(xlab, vt, 0), fit(ylab, ht, 1), ylab


def track(points, max_jump=12.0):
    """Link markers into curves: columns of near-equal x, linear prediction, optimal assignment."""
    pts = points[np.argsort(-points[:, 0])]   # backwards in time: curves are apart at the end, merge at t = 0
    cols, cur = [], [pts[0]]
    for p in pts[1:]:
        if cur[-1][0] - p[0] < 0.8:
            cur.append(p)
        else:
            cols.append(np.array(cur)); cur = [p]
    cols.append(np.array(cur))
    # two interleaved sampling grids (curves started at slightly different times): merge each pair
    tracks = [[c] for c in cols[0]] if len(cols[0]) else []
    for col in cols[1:]:
        live = tracks
        pred = []
        for tr in live:
            if len(tr) >= 2:
                (x1, y1), (x2, y2) = tr[-2][:2], tr[-1][:2]
                slope = (y2 - y1) / (x2 - x1) if x2 != x1 else 0.0
                pred.append((tr[-1][0], y2 + slope * (col[0][0] - x2)))
            else:
                pred.append((tr[-1][0], tr[-1][1]))
        C = np.array([[abs(pr[1] - c[1]) + 0.2 * abs(pr[0] - c[0]) for c in col] for pr in pred])
        r, k = linear_sum_assignment(C)
        used = set()
        for i, j in zip(r, k):
            if C[i, j] < max_jump:
                live[i].append(col[j]); used.add(j)
        for j in range(len(col)):
            if j not in used:
                tracks.append([col[j]])
    return [np.array(t[::-1]) for t in tracks]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pdf", type=Path, default=None, help="local copy of arXiv:0708.1682v2 (else downloaded to /tmp)")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--check-plot", type=Path, default=None)
    a = ap.parse_args(argv)
    pdf = a.pdf
    if pdf is None:
        pdf = Path("/tmp/einarsson2008/0708.1682v2.pdf")
        pdf.parent.mkdir(parents=True, exist_ok=True)
        if not pdf.exists():
            urllib.request.urlretrieve(ARXIV_URL, pdf)
    sha = hashlib.sha256(pdf.read_bytes()).hexdigest()
    if sha != PDF_SHA256:
        sys.exit(f"{pdf}: sha256 {sha} is not the arXiv v2 file this script was written for ({PDF_SHA256})")
    page = pymupdf.open(pdf)[6]
    dr = page.get_drawings()
    markers, segs = [], []
    for g in dr:
        sig = "".join(it[0] for it in g["items"])
        r = g["rect"]
        if sig == "cccc" and r.width < 5 and r.height < 5:
            markers.append(((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2))
        if sig == "l":
            p1, p2 = g["items"][0][1], g["items"][0][2]
            segs.append((p1.x, p1.y, p2.x, p2.y))
    markers = np.array(markers)
    boxes, ws = panel_boxes(page)
    rows, report = [], []
    for lab, box in sorted(boxes.items()):
        T = PANELS[lab]
        (cx, rx, nx), (cy, ry, ny), _ = calibrate(ws, box, segs)
        sel = np.array([m for m in markers if in_box(m[0], m[1], (box[0], box[1], box[2] + 5, box[3] + 10))])
        # The curves were sampled on two time grids (t = 15k s and t = 15k + 1 s); track each grid
        # separately so that a curve can never pick up points from a curve on the other grid.
        t_all = cx[0] * sel[:, 0] + cx[1]
        phase = t_all - 15.0 * np.round(t_all / 15.0)
        trs = []
        for grid in (np.abs(phase) < 0.5, np.abs(phase) >= 0.5):
            if grid.sum() >= 10:
                trs += [t for t in track(sel[grid]) if len(t) >= 10]
        # pressure labels: numbers right of the plotting area, below the '[Pa]' header
        pa = [w for w in ws if w[4] == "[Pa]" and in_box(w[0], w[1], (box[0], box[1] - 20, box[2] + 40, box[3]))]
        xr = pa[0][0] - 1
        plabs = sorted([w for w in ws if w[4].isdigit() and abs(w[0] - xr) < 4 and w[1] > pa[0][3]
                        and w[1] < box[3] + 10], key=lambda w: w[1])
        # rank by height at the last common time (585 s), top of the page first = tallest
        x585 = (585.0 - cx[1]) / cx[0]
        trs.sort(key=lambda t: float(np.interp(x585, t[:, 0], t[:, 1])))
        if len(plabs) != len(trs):
            sys.exit(f"panel {lab}: {len(trs)} tracked curves but {len(plabs)} pressure labels")
        for tr, pw in zip(trs, plabs):
            t_s = cx[0] * tr[:, 0] + cx[1]
            h_um = cy[0] * tr[:, 1] + cy[1]
            for ti, hi in zip(t_s, h_um):
                rows.append((lab.strip("()"), T, int(pw[4]), round(float(ti), 2), round(float(hi), 4)))
        report.append(f"panel {lab} {T} C: {len(sel)} markers -> {len(trs)} curves "
                      f"{[len(t) for t in trs]}; x-cal rms {rx:.3g} s on {nx} ticks, "
                      f"y-cal rms {ry:.3g} um on {ny} ticks; pressures {[int(w[4]) for w in plabs]}")
    a.out.parent.mkdir(parents=True, exist_ok=True)
    with a.out.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["panel", "temperature_C", "pressure_Pa", "time_s", "thickness_um"])
        w.writerows(sorted(rows, key=lambda r: (r[1], r[2], r[3])))
    print(f"source sha256 {sha}")
    print("\n".join(report))
    print(f"{len(rows)} points written to {a.out}")
    if a.check_plot:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, axs = plt.subplots(2, 2, figsize=(9, 7), dpi=110)
        data = np.array([(r[1], r[2], r[3], r[4]) for r in rows])
        for ax, T in zip(axs.flat, [750, 775, 800, 825]):
            for P in sorted(set(data[data[:, 0] == T][:, 1])):
                m = (data[:, 0] == T) & (data[:, 1] == P)
                ax.plot(data[m, 2], data[m, 3], "o-", ms=2.5, lw=0.8, label=f"{int(P)} Pa")
            ax.set_title(f"{T} C (recovered from the vector figure)", fontsize=9)
            ax.set_xlabel("CVD time (s)"); ax.set_ylabel("thickness (um)")
            ax.legend(fontsize=6, frameon=False)
        fig.tight_layout(); fig.savefig(a.check_plot)
    return 0


if __name__ == "__main__":
    sys.exit(main())
