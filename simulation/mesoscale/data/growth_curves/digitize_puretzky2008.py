#!/usr/bin/env python3
"""Recover the in-situ array length R(t) of Puretzky et al. (2008), Fig. 3a, from the published raster.

Source: A. A. Puretzky, D. B. Geohegan, S. Jesse, I. N. Ivanov, G. Eres, "In situ measurements and
modeling of carbon nanotube array growth kinetics during chemical vapor deposition",
Nanotechnology 19, 055605 (2008), doi:10.1088/0957-4484/19/05/055605. Fig. 3a (printed p. 3,
PDF page 4): one forest at 730 C, 750 Torr, Ar 2000 / H2 400 / C2H2 2.4 sccm, length from
time-lapse video of the forest edge (long-distance microscope, about 5 um resolution, Sec. 2).
The text (p. 3) describes the stages: linear growth to 0.7 mm at 0.5 um/s for 0-20 min, an apparent
stop at 28 min, a slight retraction from 28 to 41 min, then renewed growth.

Method: the figure is a 1071 x 492 RGB raster inside the PDF (page index 3, image xref 64). Axes are
calibrated on the inward tick marks (x: 10-50 min; y: 100-700 um) plus the frame lines (0 and 60 min,
0 and 800 um); residuals are printed. Markers are filled black circles (radius about 5.5 px) joined
by a 2 px line, so each marker center is a peak of the distance transform of the dark pixels
(the line's distance values are about 1.5, the markers' about 5.4). Where neighboring markers
overlap, the transform also peaks between them; the points are evidently taken once per minute
(peak spacing 6.70 +/- 0.1 px = 1.00 min across the plot), so each peak is assigned to the nearest
whole minute and, of several peaks for one minute, the one closest to it is kept. The reported time
is the measured position, not the whole minute. The t = 0 and 1 min markers (in the axis corner) are
not recovered. The PDF (read on a university network) is not committed.

    python digitize_puretzky2008.py --pdf PATH --out puretzky2008_fig3a.csv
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
PAGE, XREF = 3, 64
X_FRAME = (95.5, 498.5)      # frame line centers (0 and 60 min)
Y_FRAME = (423.0, 61.0)      # frame line centers (0 and 800 um)
DARK = 128                   # gray threshold for markers and lines
TICK_DARK = 140


def groups(idx):
    out, cur = [], [idx[0]]
    for i in idx[1:]:
        if i == cur[-1] + 1:
            cur.append(i)
        else:
            out.append(cur); cur = [i]
    out.append(cur)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pdf", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    sha = hashlib.sha256(a.pdf.read_bytes()).hexdigest()
    if sha != PDF_SHA256:
        sys.exit(f"{a.pdf}: sha256 {sha} is not the file this script was written for ({PDF_SHA256})")
    doc = pymupdf.open(a.pdf)
    pix = pymupdf.Pixmap(doc, XREF)
    if pix.n - pix.alpha != 3:
        pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
    rgb = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, :3]
    gray = rgb.astype(float) @ np.array([0.299, 0.587, 0.114])
    if gray.shape != (492, 1071):
        sys.exit(f"unexpected image size {gray.shape}")
    tick = gray < TICK_DARK
    # x ticks: inward, rows 410-421 above the bottom frame; weighted centers of column groups
    # (columns from 115: the first data markers sit on the axis near the origin)
    colsum = tick[410:422, 115:494].sum(0)
    xt = []
    for g in groups(list(np.flatnonzero(colsum >= 5))):
        w = colsum[g].astype(float)
        xt.append(115 + float(np.dot(g, w) / w.sum()))
    xt_v = [10.0 * (i + 1) for i in range(len(xt))]
    # y ticks: inward, columns 97-108 right of the left frame; skip the data near the origin (rows > 390)
    rowsum = tick[64:390, 97:109].sum(1)
    yt = []
    for g in groups(list(np.flatnonzero(rowsum >= 6))):
        w = rowsum[g].astype(float)
        yt.append(64 + float(np.dot(g, w) / w.sum()))
    yt_v = [100.0 * (7 - i) for i in range(len(yt))]
    if len(xt) != 5 or len(yt) != 7:
        sys.exit(f"tick detection failed: x {xt}, y {yt}")
    xs, xv = xt + list(X_FRAME), xt_v + [0.0, 60.0]
    ys, yv = yt + list(Y_FRAME), yt_v + [0.0, 800.0]
    fx, fy = np.polyfit(xs, xv, 1), np.polyfit(ys, yv, 1)
    rx = float(np.sqrt(np.mean((np.polyval(fx, xs) - xv) ** 2)))
    ry = float(np.sqrt(np.mean((np.polyval(fy, ys) - yv) ** 2)))
    print(f"source sha256 {sha}")
    print(f"x: ticks {[round(v, 2) for v in xt]} + frame -> rms {rx:.3f} min ({fx[0]:.4f} min/px)")
    print(f"y: ticks {[round(v, 2) for v in yt]} + frame -> rms {ry:.2f} um ({abs(fy[0]):.3f} um/px)")
    # markers: distance-transform peaks inside the frame (4 px clear of the frame lines)
    y0, y1, x0, x1 = 65, 419, 100, 494
    dark = gray[y0:y1, x0:x1] < DARK
    dt = ndi.distance_transform_edt(dark)
    pk = (dt == ndi.maximum_filter(dt, size=5)) & (dt >= 4.0)
    lab, n = ndi.label(pk)
    cen = ndi.center_of_mass(pk, lab, range(1, n + 1))
    peaks = [(c[1] + x0, c[0] + y0) for c in cen]
    tpk = [(float(np.polyval(fx, px)), float(np.polyval(fy, py)), px, py) for px, py in peaks]
    spacing = np.diff(sorted(p[0] for p in tpk))
    best = {}
    for t, h, px, py in tpk:
        k = int(round(t))
        d = abs(t - k)
        if d <= 0.30 and (k not in best or d < best[k][0]):
            best[k] = (d, t, h)
    dropped = len(tpk) - len(best)
    ks = sorted(best)
    missing = [k for k in range(1, 60) if k not in best]
    off = np.array([best[k][1] - k for k in ks])
    print(f"{n} distance-transform peaks; {len(best)} kept (one per minute), {dropped} between-marker peaks dropped")
    print(f"kept-peak offset from the whole minute: mean {off.mean():+.3f} min, sd {off.std():.3f} min; missing minutes: {missing}")
    with a.out.open("w") as f:
        f.write("# Puretzky, Geohegan, Jesse, Ivanov, Eres, Nanotechnology 19, 055605 (2008), doi:10.1088/0957-4484/19/05/055605; "
                "Fig. 3a (p. 3): array length vs time, 730 C, 750 Torr, Ar/H2/C2H2 2000/400/2.4 sccm, one forest\n")
        f.write("# measured in situ from time-lapse video of the forest edge (about 5 um optical resolution, Sec. 2); "
                "t = 0 at C2H2 start (arrow); text: 0.5 um/s to 0.7 mm in 20 min, stop at 28 min, slight retraction 28-41 min, then regrowth\n")
        f.write("# method: distance-transform peaks of filled markers in the PDF raster (digitize_puretzky2008.py); "
                f"calibration rms {rx:.3f} min and {ry:.2f} um; one point per whole minute (nominal time column)\n")
        f.write(f"# uncertainty: marker center +/- 1 px = +/- {abs(fx[0]):.2f} min and +/- {abs(fy[0]):.1f} um "
                f"(digitization only; the imaging resolution, about 5 um, is the source's own limit); not recovered: t = 0 and minute(s) {missing} "
                "(markers in the axis corner)\n")
        f.write("time_min,length_um,time_nominal_min,u_t_min,u_length_um\n")
        for k in ks:
            _, t, h = best[k]
            f.write(f"{t:.3f},{h:.1f},{k},{abs(fx[0]):.2f},{abs(fy[0]):.1f}\n")
    print(f"{len(ks)} points written to {a.out}; median peak spacing {np.median(spacing):.3f} min")
    return 0


if __name__ == "__main__":
    sys.exit(main())
