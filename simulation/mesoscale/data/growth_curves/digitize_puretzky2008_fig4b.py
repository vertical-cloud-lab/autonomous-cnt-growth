#!/usr/bin/env python3
"""Recover the long diffusion-limited run of Puretzky et al. (2008), Fig. 4b, from the published raster.

Source: A. A. Puretzky, D. B. Geohegan, S. Jesse, I. N. Ivanov, G. Eres, Nanotechnology 19, 055605
(2008), doi:10.1088/0957-4484/19/05/055605. Fig. 4b (printed p. 4, PDF page 5): array length R(t)
at one cross-section (dots), 730 C, 750 Torr, C2H2 1.2 sccm (otherwise as Fig. 3), with the eq. (1)
fit over 5-150 min drawn as a gray line: A = 0.14 cm, B = 5.5e-6 cm^2/s, t0 = 328.3 s (caption).
After about 155 min the length stops at about 1.65 mm and then falls (retraction).

Method: the figure is a 1392 x 345 raster (PDF page index 4, image xref 88, CMYK converted to RGB).
Axes are calibrated on the inward ticks (x: 50, 100, 150 min; y: 0.5, 1.0, 1.5 mm) plus the frame
(0 and 200 min, 0 and 2 mm); residuals are printed. The data dots (about 3 px, cores darker than
gray 60) are separated from the gray fit line (core about 120) by darkness: each dot is a local
minimum of the gray image below 60. Excluded: dots within 8 px of the frame (t < 5.5 min,
R < 50 um), the inset box and its labels. Check: the drawn fit line is located column by column and
compared with eq. (1) evaluated with the caption's A, B, t0; the median offset is printed. The PDF
(read on a university network) is not committed.

    python digitize_puretzky2008_fig4b.py --pdf PATH --out puretzky2008_fig4b.csv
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
XREF = 88
X_FRAME = (1084.0, 1371.5)   # frame line centers: 0 and 200 min
Y_FRAME = (293.5, 18.0)      # frame line centers: 0 and 2 mm
DOT = 60                     # dot cores are darker than this; the fit line core is about 115-125
EXCLUDE = [(1226, 1360, 135, 262),   # inset box (x0, x1, y0, y1), px
           (1194, 1228, 166, 262),   # inset axis title and tick labels
           (1208, 1228, 152, 166),   # inset "0.4" label
           (1220, 1360, 258, 290)]   # inset x labels
A_CM, B_CM2S, T0_S = 0.14, 5.5e-6, 328.3


def eq1_mm(t_min):
    t = np.asarray(t_min) * 60.0
    return 10.0 * 0.5 * A_CM * (np.sqrt(1.0 + 4.0 * B_CM2S * (t - T0_S) / A_CM ** 2) - 1.0)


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
    if g.shape != (345, 1392):
        sys.exit(f"unexpected image size {g.shape}")
    d = g < 150
    xt = centers(d[20:27, 1100:1360].sum(0), 1100, 4)        # inward ticks under the top frame
    yt = centers(d[25:285, 1362:1370].sum(1), 25, 4)         # inward ticks left of the right frame
    if len(xt) != 3 or len(yt) != 3:
        sys.exit(f"tick detection failed: x {xt}, y {yt}")
    xs, xv = xt + list(X_FRAME), [50.0, 100.0, 150.0, 0.0, 200.0]
    ys, yv = yt + list(Y_FRAME), [1.5, 1.0, 0.5, 0.0, 2.0]
    fx, fy = np.polyfit(xs, xv, 1), np.polyfit(ys, yv, 1)
    rx = float(np.sqrt(np.mean((np.polyval(fx, xs) - xv) ** 2)))
    ry = float(np.sqrt(np.mean((np.polyval(fy, ys) - yv) ** 2)))
    print(f"source sha256 {sha}")
    print(f"x: ticks {[round(v, 2) for v in xt]} + frame -> rms {rx:.3f} min ({fx[0]:.4f} min/px)")
    print(f"y: ticks {[round(v, 2) for v in yt]} + frame -> rms {1000 * ry:.2f} um ({1000 * abs(fy[0]):.2f} um/px)")
    # dots: local minima darker than DOT
    pk = (g == ndi.minimum_filter(g, size=3)) & (g < DOT)
    lab, n = ndi.label(pk)
    cen = ndi.center_of_mass(pk, lab, range(1, n + 1))
    pts = []
    for cy, cx in cen:
        if not (X_FRAME[0] + 8 <= cx <= X_FRAME[1] - 8 and Y_FRAME[1] + 8 <= cy <= Y_FRAME[0] - 7):
            continue
        if any(x0 <= cx <= x1 and y0 <= cy <= y1 for x0, x1, y0, y1 in EXCLUDE):
            continue
        pts.append((float(np.polyval(fx, cx)), 1000.0 * float(np.polyval(fy, cy))))
    pts.sort()
    # merge minima closer than 1.5 px (one dot can give two minima)
    merged = []
    for t, r in pts:
        if merged and abs(t - merged[-1][0]) < 1.5 * abs(fx[0]) and abs(r - merged[-1][1]) < 1.5 * 1000 * abs(fy[0]):
            merged[-1] = ((merged[-1][0] + t) / 2, (merged[-1][1] + r) / 2)
        else:
            merged.append((t, r))
    # check: drawn fit line vs eq. (1) with the caption's parameters, 10-150 min
    offs = []
    for col in range(int(np.polyval(np.polyfit(xv, xs, 1), 10)), int(np.polyval(np.polyfit(xv, xs, 1), 150))):
        t = float(np.polyval(fx, col))
        row_pred = float(np.polyval(np.polyfit(yv, ys, 1), eq1_mm(t)))
        r0 = int(round(row_pred))
        win = g[r0 - 6:r0 + 7, col]
        line = (win > 90) & (win < 160)
        if line.sum() == 0 or (win < DOT).any():
            continue
        w = np.where(line, 255.0 - win, 0.0)
        offs.append(float(np.dot(np.arange(r0 - 6, r0 + 7), w) / w.sum()) - row_pred)
    offs = np.array(offs)
    print(f"{n} dark minima; {len(merged)} dots kept")
    print(f"fit line vs eq. (1) with caption A, B, t0: median offset {np.median(offs):+.2f} px "
          f"({1000 * abs(fy[0]) * np.median(offs):+.1f} um), IQR {np.subtract(*np.percentile(offs, [75, 25])):.2f} px, {len(offs)} columns")
    resid = np.array([r - 1000 * eq1_mm(t) for t, r in merged if 5.5 <= t <= 150])
    print(f"dots 5.5-150 min vs eq. (1): mean {resid.mean():+.1f} um, sd {resid.std():.1f} um (n = {len(resid)})")
    with a.out.open("w") as f:
        f.write("# Puretzky, Geohegan, Jesse, Ivanov, Eres, Nanotechnology 19, 055605 (2008), doi:10.1088/0957-4484/19/05/055605; "
                "Fig. 4b (p. 4): array length at one cross-section, 730 C, 750 Torr, C2H2 1.2 sccm; stops near 1.65 mm after about 155 min, then retracts\n")
        f.write("# caption fit, eq. (1) over 5-150 min: R = 0.5A{[1 + 4B(t - t0)/A^2]^0.5 - 1}, A = 0.14 cm, B = 5.5e-6 cm^2/s, t0 = 328.3 s\n")
        f.write(f"# method: local gray minima (dot cores) in the PDF raster (digitize_puretzky2008_fig4b.py); calibration rms {rx:.3f} min, "
                f"{1000 * ry:.1f} um; drawn fit line sits {1000 * abs(fy[0]) * np.median(offs):+.1f} um from eq. (1) (median)\n")
        f.write(f"# uncertainty: +/- 1 px = +/- {abs(fx[0]):.2f} min and +/- {1000 * abs(fy[0]):.0f} um; touching dots may merge or split; "
                "points before 5.5 min (in the axis corner, shown in the inset) not recovered; inset not digitized\n")
        f.write("time_min,length_um,u_t_min,u_length_um\n")
        for t, r in merged:
            f.write(f"{t:.2f},{r:.0f},{abs(fx[0]):.2f},{1000 * abs(fy[0]):.0f}\n")
    print(f"{len(merged)} points written to {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
