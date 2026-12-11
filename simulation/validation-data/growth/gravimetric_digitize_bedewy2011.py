#!/usr/bin/env python3
"""Raster-digitize Fig. 6 of Bedewy et al., ACS Nano 5, 8974-8989 (2011): cumulative areal mass density
of a CNT forest (mg/cm2, right axis) against growth time (s), with the authors' Gompertz fit.

    python -I gravimetric_digitize_bedewy2011.py <062_bedewy_11_popdyn.pdf> <out.csv> [step_px]

The PDF is the authors' copy (Hart group website, read from the Internet Archive). The figure is the
embedded 1042 x 759 px image on PDF page 9. Calibration (found by scanning the image for the axis frame
and the dotted grid lines): bottom axis row 654 = 0 mg/cm2 and grid rows 547, 440, 333, 226, 119 =
0.4 ... 2.0 mg/cm2 (107.0 px per 0.4 mg/cm2); left frame column 282.5 = 0 s, right frame 926 = 500 s,
grid columns 669 and 797 = 300 and 400 s (128.7 px per 100 s). Orange pixels are the Gompertz fit (median
row per column); navy pixels are the dense 'x' markers of the measured areal density, which form a band
around the fit: the marker point per column is the midpoint of the contiguous navy-or-orange run through
the fit line (n_px = band height in pixels, i.e. about one marker size). The image itself is not saved.
"""
import sys

import numpy as np
import pymupdf

Y0, PX_PER_04 = 654.0, 107.0       # row of 0 mg/cm2; pixels per 0.4 mg/cm2
X0, PX_PER_100S = 282.5, 128.7     # column of t = 0; pixels per 100 s


def main(pdf, out_csv, step="6"):
    step = int(step)
    doc = pymupdf.open(pdf)
    page = doc[8]
    xref = page.get_images(full=True)[0][0]
    pix = pymupdf.Pixmap(doc, xref)
    if pix.n - pix.alpha >= 4:
        pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
    a = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, :3].astype(int)
    assert a.shape[:2] == (759, 1042), a.shape
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    navy = (b > 80) & (b - r > 40) & (r < 90) & (g < 90)
    orange = (r > 200) & (g > 90) & (g < 180) & (b < 90)
    navy[:106, :] = False          # legend box (rows above 106) holds a navy 'x' and an orange line
    orange[:106, :] = False
    rows = []
    band = navy | orange
    for x in range(284, 925, step):
        yo = np.where(orange[106:652, x])[0] + 106
        if len(yo) < 2:
            continue
        yc = float(np.median(yo))                       # Gompertz line: median orange row
        t = (x - X0) / PX_PER_100S * 100.0
        rows.append(("gompertz_fit", t, (Y0 - yc) / PX_PER_04 * 0.4, len(yo)))
        # marker band: contiguous navy-or-orange run through the orange line; its midpoint is the band center
        col = band[:, x]
        lo = hi = int(round(yc))
        while lo > 106 and col[lo - 1]:
            lo -= 1
        while hi < 652 and col[hi + 1]:
            hi += 1
        if hi - lo >= 4:
            rows.append(("areal_density_markers", t, (Y0 - (lo + hi) / 2) / PX_PER_04 * 0.4, hi - lo + 1))
    with open(out_csv, "w") as fh:
        fh.write("curve,time_s,areal_density_mg_per_cm2,n_px\n")
        for row in rows:
            fh.write(f"{row[0]},{row[1]:.1f},{row[2]:.4f},{row[3]}\n")
    for name in ("areal_density_markers", "gompertz_fit"):
        sel = [x for x in rows if x[0] == name]
        t = np.array([x[1] for x in sel]); m = np.array([x[2] for x in sel])
        dm = np.gradient(m, t)
        print(f"{name}: {len(sel)} points, t {t.min():.0f}-{t.max():.0f} s; m at 100/200/300/400 s = "
              + "/".join(f"{np.interp(q, t, m):.3f}" for q in (100, 200, 300, 400))
              + f" mg/cm2; max slope {1000*dm.max():.1f} ug cm-2 s-1 at {t[np.argmax(dm)]:.0f} s")


if __name__ == "__main__":
    main(*sys.argv[1:])
