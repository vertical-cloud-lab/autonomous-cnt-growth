#!/usr/bin/env python3
"""Recover forest height and average forest density vs growth time from Li et al. (2016), Fig. 8b,d.

Source: J. Li, M. Bedewy, A. O. White, E. S. Polsen, S. Tawfick, A. J. Hart, "Highly consistent
atmospheric pressure synthesis of carbon nanotube forests by mitigation of moisture transients",
J. Phys. Chem. C 120, 11277-11287 (2016), doi:10.1021/acs.jpcc.6b02878. Open copy: MIT DSpace,
https://hdl.handle.net/1721.1/119379 (ASAP-format PDF). Fig. 8 (p. H of that file): (b) CNT forest
height vs time and (d) average forest density vs time for the same series of growths at four
moisture levels (<15, 40, 120, 450 ppm) with the "decoupled" recipe (Fe/Al2O3, C2H4/H2/He, tube
furnace at atmospheric pressure; each point is a separate growth). Height x density = areal mass.

Method: the figure is a 1381 x 1048 RGB raster. Each panel's axes are calibrated on the axis lines
and the long (major) outward tick marks, matched in order to the printed labels, with residuals
printed. Markers are found per color (black squares, red circles, green up-triangles, blue
down-triangles) as the 4 x 4 morphological opening of the color mask (removes the 1-2 px connecting lines
and text strokes); the bounding-box center of each opened blob is the data point; legend symbols
are excluded by region.

    python digitize_li2016.py [--pdf PATH] --out-dir DIR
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
from scipy import ndimage as ndi

URL = "https://dspace.mit.edu/server/api/core/bitstreams/e2b2fd5d-2f11-4064-965f-b3bbbd53b168/content"
PDF_SHA256 = "c812aa395afde2aa9fd12187daa31f9749c4c4f3e32cc1c527b46ccf10a1e0e2"
DOI = "10.1021/acs.jpcc.6b02878"
SERIES = {"<15": "black", "40": "red", "120": "green", "450": "blue"}
# panel: search window (x0, y0, x1, y1), legend box to exclude, y label values of the major ticks
PANELS = {
    "8b": dict(win=(100, 540, 690, 975), legend=(370, 780, 560, 910), xlab=[5 * k for k in range(1, 10)],
               ylab=[200 * k for k in range(1, 9)], quantity="height_um"),
    "8d": dict(win=(775, 525, 1381, 975), legend=(1020, 580, 1220, 720), xlab=[5 * k for k in range(1, 10)],
               ylab=[10 * k for k in range(1, 9)], quantity="avg_density_ug_per_mm3"),
}


def runs(idx):
    out, cur = [], []
    for i in idx:
        if cur and i - cur[-1] > 1:
            out.append(cur); cur = []
        cur.append(i)
    if cur:
        out.append(cur)
    return [((c[0] + c[-1]) / 2.0, len(c)) for c in out]


def masks(im):
    R, G, B = im[..., 0], im[..., 1], im[..., 2]
    return {"black": (R < 80) & (G < 80) & (B < 80),
            "red": (R > 200) & (G < 90) & (B < 90),
            "green": (G > 180) & (R < 120) & (B < 120),
            "blue": (B > 180) & (R < 110) & (G < 110)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pdf", type=Path, default=None)
    ap.add_argument("--out-dir", type=Path, required=True)
    a = ap.parse_args(argv)
    pdf = a.pdf
    if pdf is None:
        pdf = Path("/tmp/li2016/li2016_mit.pdf"); pdf.parent.mkdir(parents=True, exist_ok=True)
        if not pdf.exists():
            req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
            pdf.write_bytes(urllib.request.urlopen(req, timeout=60).read())
    sha = hashlib.sha256(pdf.read_bytes()).hexdigest()
    if sha != PDF_SHA256:
        sys.exit(f"{pdf}: sha256 {sha} is not the DSpace file this script was written for ({PDF_SHA256})")
    doc = pymupdf.open(pdf)
    page = doc[8]
    xref = max(page.get_images(full=True), key=lambda im: im[2] * im[3])[0]
    pix = pymupdf.Pixmap(doc, xref)
    im = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)[..., :3].astype(int)
    k = (im < 110).all(axis=2)
    M = masks(im)
    data, report = {}, []
    for name, p in PANELS.items():
        x0, y0, x1, y1 = p["win"]
        sub = (im[y0:y1, x0:x1] < 80).all(axis=2)
        xa = [c + x0 for c, n in runs(np.where(sub.mean(axis=0) > 0.6)[0])][0]   # y-axis line (column)
        yb = [c + y0 for c, n in runs(np.where(sub.mean(axis=1) > 0.6)[0])][-1]  # x-axis line (row)
        xa_i, yb_i = int(round(xa)), int(round(yb))
        # major ticks are the long ones: still present 6-7 px outside the axis line
        xt = [c + xa_i + 1 for c, n in runs(np.where(k[yb_i + 6, xa_i + 1:x1])[0])]
        yt = sorted([c + y0 for c, n in runs(np.where(k[y0:yb_i - 3, xa_i - 6])[0])], reverse=True)
        if len(xt) != len(p["xlab"]) or len(yt) != len(p["ylab"]):
            sys.exit(f"panel {name}: ticks x {xt} y {yt}")
        fx = np.polyfit(xt, p["xlab"], 1); fy = np.polyfit(yt, p["ylab"], 1)
        rx = float(np.sqrt(np.mean((np.polyval(fx, xt) - p["xlab"]) ** 2)))
        ry = float(np.sqrt(np.mean((np.polyval(fy, yt) - p["ylab"]) ** 2)))
        report.append(f"panel {name}: axis col {xa:.1f}, row {yb:.1f}; {len(xt)} x ticks rms {rx:.3f} min, "
                      f"{len(yt)} y ticks rms {ry:.3g}; {abs(fx[0]):.4f} min/px, {abs(fy[0]):.4g} per px; "
                      f"origin check t(axis col) = {np.polyval(fx, xa):.2f} min")
        lx0, ly0, lx1, ly1 = p["legend"]
        for series, color in SERIES.items():
            m = M[color].copy()
            m[:y0, :] = False; m[y1:, :] = False; m[:, :x0] = False; m[:, x1:] = False
            m[ly0:ly1, lx0:lx1] = False
            m[:, :xa_i + 3] = False; m[yb_i - 2:, :] = False                      # axis lines and labels
            op = ndi.binary_opening(m, structure=np.ones((4, 4)))
            lab, n = ndi.label(op)
            pts = []
            for i, sl in enumerate(ndi.find_objects(lab)):
                if (lab[sl] == i + 1).sum() < 10:
                    continue
                cx = (sl[1].start + sl[1].stop - 1) / 2.0; cy = (sl[0].start + sl[0].stop - 1) / 2.0
                pts.append((float(np.polyval(fx, cx)), float(np.polyval(fy, cy)), sl[1].stop - sl[1].start,
                            sl[0].stop - sl[0].start))
            pts.sort()
            data[(name, series)] = (pts, 2 * abs(fx[0]), 2 * abs(fy[0]))
            report.append(f"  {series} ppm ({color}): {len(pts)} markers " +
                          ", ".join(f"({t:.2f}, {v:.1f})" for t, v, w, h in pts))
    a.out_dir.mkdir(parents=True, exist_ok=True)
    out = a.out_dir / "li2016_fig8bd.csv"
    with out.open("w", newline="") as f:
        f.write(f"# Li, Bedewy, White, Polsen, Tawfick, Hart, J. Phys. Chem. C 120, 11277 (2016), doi:{DOI}; "
                "open copy MIT DSpace hdl:1721.1/119379; Fig. 8b (height) and Fig. 8d (average density), same growths\n")
        f.write("# atmospheric-pressure tube-furnace CVD, decoupled recipe, moisture in the growth stage <15/40/120/450 ppm; "
                "each time point is a separate growth (ex-situ height and mass/volume density)\n")
        f.write("# method: color segmentation + 4x4 opening of the raster figure, bounding-box centers of the symbols "
                "(digitize_li2016.py); axes calibrated on the major ticks (residuals in README.md)\n")
        f.write("# uncertainty: +/- u_t_min and +/- u_value (2 px); symbols that overlap (t = 3, 5, 15 min) may be "
                "partly hidden, add 1 symbol half-width (about 5 px) there; areal mass = height x density\n")
        w = csv.writer(f)
        w.writerow(["panel", "moisture_ppm", "time_min", "value", "quantity", "u_t_min", "u_value", "time_nominal_min"])
        for (name, series), (pts, ux, uy) in data.items():
            for t, v, wpx, hpx in pts:
                w.writerow([name, series, round(t, 2), round(v, 2), PANELS[name]["quantity"], round(ux, 2),
                            round(uy, 2), int(5 * round(t / 5)) if t > 4 else 3])
    print(f"source sha256 {sha}")
    print("\n".join(report))
    print(f"written {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
