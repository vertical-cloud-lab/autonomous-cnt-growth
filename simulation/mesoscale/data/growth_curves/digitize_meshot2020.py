#!/usr/bin/env python3
"""Recover the forest height curves of Meshot et al. (2020), Fig. 6b, from the raster figure.

Source: E. R. Meshot, S. J. Park, S. F. Buchsbaum, M. L. Jue, T. R. Kuykendall, E. Schaible,
L. B. B. Aji, S. O. Kucheyev, K. J. J. Wu, F. Fornasiero, "High-yield growth kinetics and spatial
mapping of single-walled carbon nanotube forests at wafer scale", Carbon 159, 236-246 (2020),
doi:10.1016/j.carbon.2019.12.023. Accepted manuscript LLNL-JRNL-778865, open at OSTI
(https://www.osti.gov/servlets/purl/1642502); Fig. 6 is on p. 22 of that file. Fig. 6b plots SWCNT
forest height against growth time at the center of a 4 in. wafer, Fe and Fe/Mo catalysts, grown to
full self-termination, "measured by cross-sectional SEM of witness marks created by cyclically
switching C2H2 flow on for 10 min and off for 1 min" (caption). The curves are drawn as colored
lines through those witness-mark heights, so the trace below is the plotted line; its vertices are
the measurements.

Method: the figure is a 1032 x 1084 RGB raster with a separate soft mask; the script composites it on
white, finds the panel's frame (axis limits 0-250 min, 0-2000 um), checks the tick marks against
the frame, and takes, in each pixel column, the median row of the blue (Fe) or orange (Fe/Mo)
pixels, excluding the inset (rate curves) and the legend. The trace is then resampled at 2 min.

    python digitize_meshot2020.py [--pdf PATH] --out PATH.csv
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

URL = "https://www.osti.gov/servlets/purl/1642502"
PDF_SHA256 = "414357a3b135f9b25fa36e204929043775263a190a6afcfac1c63b440e6da32b"
DOI = "10.1016/j.carbon.2019.12.023"
CROP = (0, 120, 520, 600)  # panel (b) region of the page-22 image, pixels (x0, y0, x1, y1)


def runs(idx, gap=1):
    out, cur = [], []
    for i in idx:
        if cur and i - cur[-1] > gap:
            out.append(cur); cur = []
        cur.append(i)
    if cur:
        out.append(cur)
    return [((c[0] + c[-1]) / 2.0, len(c)) for c in out]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pdf", type=Path, default=None)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    pdf = a.pdf
    if pdf is None:
        pdf = Path("/tmp/meshot2020/osti_1642502.pdf"); pdf.parent.mkdir(parents=True, exist_ok=True)
        if not pdf.exists():
            req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
            pdf.write_bytes(urllib.request.urlopen(req, timeout=60).read())
    sha = hashlib.sha256(pdf.read_bytes()).hexdigest()
    if sha != PDF_SHA256:
        sys.exit(f"{pdf}: sha256 {sha} is not the OSTI file this script was written for ({PDF_SHA256})")
    doc = pymupdf.open(pdf)
    im = doc[21].get_images(full=True)[0]
    pix, mask = pymupdf.Pixmap(doc, im[0]), pymupdf.Pixmap(doc, im[1])
    rgb = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)[..., :3].astype(float)
    al = np.frombuffer(mask.samples, dtype=np.uint8).reshape(mask.height, mask.width).astype(float)[..., None] / 255
    img = (rgb * al + 255 * (1 - al))[CROP[1]:CROP[3], CROP[0]:CROP[2]]
    R, G, B = img[..., 0], img[..., 1], img[..., 2]
    dark = img.mean(axis=2) < 100
    cols = [c for c, n in runs(np.where(dark.mean(axis=0) > 0.35)[0])]
    rows = [c for c, n in runs(np.where(dark.mean(axis=1) > 0.35)[0])]
    xl, xr, yt, yb = cols[0], cols[-1], rows[0], rows[-1]
    # tick marks point inward (Excel style): 2 px runs just inside the bottom and left frame lines,
    # present in all of 3 neighboring rows/columns; then checked against the frame-only calibration
    yb_i, xl_i = int(round(yb)), int(round(xl))
    dk = img.mean(axis=2) < 140
    xt = [c for c, n in runs(np.where(dk[yb_i - 5:yb_i - 2, :].mean(axis=0) > 0.99)[0]) if xl + 30 < c < xr - 5 and n <= 3]
    yt_ = [c for c, n in runs(np.where(dk[:, xl_i + 1:xl_i + 4].mean(axis=1) > 0.99)[0]) if yt + 5 < c < yb - 30 and n <= 3]
    fx = np.polyfit([xl, xr], [0.0, 250.0], 1); fy = np.polyfit([yb, yt], [0.0, 2000.0], 1)
    tick_t = np.polyval(fx, xt); tick_h = np.polyval(fy, yt_)
    rx = float(np.sqrt(np.mean((tick_t - 50 * np.round(tick_t / 50)) ** 2))) if len(xt) else float("nan")
    ry = float(np.sqrt(np.mean((tick_h - 250 * np.round(tick_h / 250)) ** 2))) if len(yt_) else float("nan")
    if len(xt) < 3 or len(yt_) < 5:
        sys.exit(f"tick detection failed: x {xt}, y {yt_}")
    # refit on frame + ticks
    X = [xl, xr] + list(xt); Xv = [0.0, 250.0] + list(50 * np.round(tick_t / 50))
    Y = [yb, yt] + list(yt_); Yv = [0.0, 2000.0] + list(250 * np.round(tick_h / 250))
    fx = np.polyfit(X, Xv, 1); fy = np.polyfit(Y, Yv, 1)
    res_x = float(np.sqrt(np.mean((np.polyval(fx, X) - Xv) ** 2)))
    res_y = float(np.sqrt(np.mean((np.polyval(fy, Y) - Yv) ** 2)))
    masks = {"Fe": (R < 140) & (B > 160) & (B - R > 60),
             "Fe/Mo": (R > 200) & (B < 120) & (R - B > 100)}
    out_rows, report = [], []
    for cat, m in masks.items():
        tt, hh = [], []
        for x in range(int(xl) + 2, int(xr) - 1):
            ys = np.where(m[:, x])[0]
            if not len(ys):
                continue
            t = float(np.polyval(fx, x)); h = np.polyval(fy, ys)
            keep = (h > -5) & ~((t < 140) & (h > 1250))            # inset (rate curves)
            keep &= ~((t > 155) & (t < 205) & (h > 90) & (h < 360))  # legend swatches
            ys = ys[keep]
            if len(ys):
                tt.append(t); hh.append(float(np.polyval(fy, np.median(ys))))
        tt, hh = np.array(tt), np.array(hh)
        grid = np.arange(0, 250.1, 2.0)
        grid = grid[(grid >= tt.min()) & (grid <= tt.max())]
        hg = np.interp(grid, tt, hh)
        for t, h in zip(grid, hg):
            out_rows.append((cat, round(float(t), 1), round(float(h), 1)))
        report.append(f"{cat}: {len(tt)} columns traced, t {tt.min():.1f}-{tt.max():.1f} min, final h {hh[-5:].mean():.0f} um")
    ux, uy = 2 * abs(fx[0]), 2 * abs(fy[0])
    a.out.parent.mkdir(parents=True, exist_ok=True)
    with a.out.open("w", newline="") as f:
        f.write(f"# Meshot et al., Carbon 159, 236 (2020), doi:{DOI}; accepted manuscript OSTI 1642502, Fig. 6b (p. 22)\n")
        f.write("# SWCNT forest height at the center of a 4 in. wafer vs growth time to full self-termination; Fe and Fe/Mo catalysts; "
                "heights from cross-sectional SEM of witness marks (C2H2 on 10 min / off 1 min); low-pressure cold-wall C2H2 CVD\n")
        f.write("# method: color trace of the plotted lines (digitize_meshot2020.py), median row per pixel column, resampled every 2 min; "
                "the plotted line interpolates between witness marks (vertices about every 10 min)\n")
        f.write(f"# uncertainty: +/- {ux:.1f} min and +/- {uy:.0f} um (2 px); axis calibration rms {res_x:.2f} min, {res_y:.1f} um; "
                "mass for these two forests is not given (Fig. 6c gives rate correlations for other runs)\n")
        w = csv.writer(f)
        w.writerow(["catalyst", "time_min", "height_um"])
        w.writerows(out_rows)
    print(f"source sha256 {sha}")
    print(f"frame x {xl:.1f}-{xr:.1f} px, y {yb:.1f}-{yt:.1f} px; ticks x {[round(v, 1) for v in xt]} y {[round(v, 1) for v in yt_]}")
    print(f"tick check vs frame-only calibration: rms {rx:.2f} min, {ry:.1f} um; final fit rms {res_x:.2f} min, {res_y:.1f} um; "
          f"{abs(fx[0]):.3f} min/px, {abs(fy[0]):.2f} um/px")
    print("\n".join(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
