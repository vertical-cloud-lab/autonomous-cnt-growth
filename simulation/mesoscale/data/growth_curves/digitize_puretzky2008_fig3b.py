#!/usr/bin/env python3
"""Recover the three repeat runs of Puretzky et al. (2008), Fig. 3b, from the published raster.

Source: A. A. Puretzky, D. B. Geohegan, S. Jesse, I. N. Ivanov, G. Eres, Nanotechnology 19, 055605
(2008), doi:10.1088/0957-4484/19/05/055605. Fig. 3b (printed p. 3, PDF page 4): "Three R(t) plots
obtained from different experimental runs (curves 1-3) using the same growth conditions as in (a)"
(730 C, 750 Torr, Ar/H2/C2H2 2000/400/2.4 sccm). Run 1 (dark gray squares) grows to about 835 um and
stops near 55 min (the inset shows it flat to about 95 min, then a step); run 2 (light gray
diamonds) pauses near 640 um; run 3 (black circles) pauses near 510 um from about 30 to 45 min and
then regrows. Same instrument as Fig. 3a (video of the forest edge, about 5 um resolution).

Method: page index 3, image xref 64 (1071 x 492 RGB), right panel. Axes from the inward ticks
(x: 20-80 min, y: 200-800 um) plus the frame lines (0 and 100 min, 0 and 1000 um); residuals printed.
The runs are separated by gray level: run 3 black (< 70), run 2 light gray (150-215), run 1 dark gray
(80-135). Runs 3 and 2 have separate markers: centers are distance-transform peaks (run 3 circles,
radius about 5.5 px, peak >= 4; run 2 diamonds, peak >= 2.6; their connecting lines peak at about
1.5). Run 1's squares overlap into a band (points every 0.5 min, the video sampling interval), so it
is traced: median row of the dark-gray pixels in each column, after removing pixels within 2 px of
black ink (antialiased edges, arrow, leader lines), sampled every 0.5 min. The inset (and its labels)
is masked; the inset itself is not digitized. The PDF (read on a university network) is not committed.

    python digitize_puretzky2008_fig3b.py --pdf PATH --out puretzky2008_fig3b.csv
"""
from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

import numpy as np
import pymupdf
from scipy import ndimage as ndi

PDF_SHA256 = "26605c656ea74f26ffa6e3ecd1544d93f7e141aec4247760dad2f4d9a2321308"
XREF = 64
X_FRAME = (640.0, 1047.0)   # 0 and 100 min
Y_FRAME = (424.0, 60.0)     # 0 and 1000 um
INNER = (644, 1043, 64, 420)            # frame interior x0, x1, y0, y1
INSET = (815, 1030, 240, 422)           # inset box and its labels


def groups(idx):
    out, cur = [], [idx[0]]
    for i in idx[1:]:
        if i == cur[-1] + 1:
            cur.append(i)
        else:
            out.append(cur); cur = [i]
    out.append(cur)
    return out


def centers(prof, lo, thr):
    out = []
    for gidx in groups(list(np.flatnonzero(prof >= thr))):
        w = prof[gidx].astype(float)
        out.append(lo + float(np.dot(gidx, w) / w.sum()))
    return out


def in_zone(x, y):
    x0, x1, y0, y1 = INSET
    return x0 <= x <= x1 and y0 <= y <= y1


def peaks(mask, thr):
    dt = ndi.distance_transform_edt(mask)
    pk = (dt == ndi.maximum_filter(dt, size=5)) & (dt >= thr)
    lab, n = ndi.label(pk)
    cen = ndi.center_of_mass(pk, lab, range(1, n + 1))
    return [(c[1], c[0], float(dt[int(round(c[0])), int(round(c[1]))])) for c in cen]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pdf", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    sha = hashlib.sha256(a.pdf.read_bytes()).hexdigest()
    if sha != PDF_SHA256:
        sys.exit(f"{a.pdf}: sha256 {sha} is not the file this script was written for ({PDF_SHA256})")
    pix = pymupdf.Pixmap(pymupdf.open(a.pdf), XREF)
    if pix.n - pix.alpha != 3:
        pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
    rgb = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, :3]
    g = rgb.astype(float) @ np.array([0.299, 0.587, 0.114])
    if g.shape != (492, 1071):
        sys.exit(f"unexpected image size {g.shape}")
    d = g < 150
    xt = centers(d[63:71, 655:1040].sum(0), 655, 4)      # inward ticks under the top frame
    yt = centers(d[64:400, 643:651].sum(1), 64, 5)       # inward ticks right of the left frame
    if len(xt) != 4 or len(yt) != 4:
        sys.exit(f"tick detection failed: x {xt}, y {yt}")
    xs, xv = xt + list(X_FRAME), [20.0, 40.0, 60.0, 80.0, 0.0, 100.0]
    ys, yv = yt + list(Y_FRAME), [800.0, 600.0, 400.0, 200.0, 0.0, 1000.0]
    fx, fy = np.polyfit(xs, xv, 1), np.polyfit(ys, yv, 1)
    rx = float(np.sqrt(np.mean((np.polyval(fx, xs) - xv) ** 2)))
    ry = float(np.sqrt(np.mean((np.polyval(fy, ys) - yv) ** 2)))
    print(f"source sha256 {sha}")
    print(f"x: ticks {[round(v, 2) for v in xt]} + frame -> rms {rx:.3f} min ({fx[0]:.4f} min/px)")
    print(f"y: ticks {[round(v, 2) for v in yt]} + frame -> rms {ry:.2f} um ({abs(fy[0]):.3f} um/px)")
    x0, x1, y0, y1 = INNER
    sub = g[y0:y1, x0:x1]
    rows = []
    for run, mask, thr, sep in ((3, sub < 70, 4.0, 1.0), (2, (sub >= 150) & (sub < 215), 2.6, 2.0)):
        cand = []
        for px, py, v in peaks(mask, thr):
            X, Y = px + x0, py + y0
            if in_zone(X, Y):
                continue
            cand.append((v, float(np.polyval(fx, X)), float(np.polyval(fy, Y))))
        # where markers meet lines the transform can peak more than once: keep the strongest
        # peak in any window of `sep` minutes (markers are about 4 min apart)
        pts = []
        for v, t, h in sorted(cand, key=lambda c: -c[0]):
            if all(abs(t - q[0]) >= sep for q in pts):
                pts.append((t, h))
        print(f"run {run}: {len(cand)} peaks, {len(cand) - len(pts)} duplicates dropped")
        pts.sort()
        for t, h in pts:
            rows.append((run, "marker", t, h))
        print(f"run {run}: {len(pts)} markers")
    # run 1: column trace of dark gray, clear of black ink
    black = ndi.binary_dilation(sub < 70, iterations=2)
    dg = (sub >= 80) & (sub < 135) & ~black
    n1 = 0
    for k in range(0, 201):
        t = 0.5 * k
        col = int(round(np.polyval(np.polyfit(xv, xs, 1), t))) - x0
        if not (0 <= col < dg.shape[1]):
            continue
        ys_ = [r for c in (col - 1, col, col + 1) if 0 <= c < dg.shape[1] for r in np.flatnonzero(dg[:, c])
               if not in_zone(c + x0, r + y0)]
        if len(ys_) < 3:
            continue
        Y = float(np.median(ys_)) + y0
        rows.append((1, "trace", t, float(np.polyval(fy, Y))))
        n1 += 1
    print(f"run 1: {n1} trace samples (0.5 min grid)")
    rows.sort(key=lambda r: (r[0], r[2]))
    with a.out.open("w") as f:
        f.write("# Puretzky, Geohegan, Jesse, Ivanov, Eres, Nanotechnology 19, 055605 (2008), doi:10.1088/0957-4484/19/05/055605; "
                "Fig. 3b (p. 3): three runs (1-3) at the same conditions as Fig. 3a (730 C, 750 Torr, Ar/H2/C2H2 2000/400/2.4 sccm)\n")
        f.write("# array length from video of the forest edge (about 5 um resolution); run 1 stops near 835 um (inset: flat to about 95 min), "
                "runs 2 and 3 pause and regrow; t = 0 at C2H2 start\n")
        f.write(f"# method: digitize_puretzky2008_fig3b.py; runs separated by gray level; runs 2-3 marker centers (distance-transform peaks), "
                f"run 1 column-median trace every 0.5 min; calibration rms {rx:.3f} min, {ry:.2f} um\n")
        f.write(f"# uncertainty: markers +/- 1 px = +/- {abs(fx[0]):.2f} min, +/- {abs(fy[0]):.1f} um; run 1 trace +/- 4 px "
                f"(half the square band) = +/- {4 * abs(fy[0]):.0f} um; markers hidden under other runs are missing "
                "(run 3 near 0, 15.5, 23.5 and 79.5 min)\n")
        f.write("run,kind,time_min,length_um,u_t_min,u_length_um\n")
        for run, kind, t, h in rows:
            u = abs(fy[0]) * (4 if kind == "trace" else 1)
            f.write(f"{run},{kind},{t:.2f},{h:.1f},{abs(fx[0]):.2f},{u:.1f}\n")
    print(f"{len(rows)} rows written to {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
