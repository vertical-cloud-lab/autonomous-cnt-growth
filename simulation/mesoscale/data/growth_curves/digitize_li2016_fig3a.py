#!/usr/bin/env python3
"""Recover forest height vs growth time from Li et al. (2016), Fig. 3a and its inset.

Source: J. Li, M. Bedewy, A. O. White, E. S. Polsen, S. Tawfick, A. J. Hart, J. Phys. Chem. C 120,
11277-11287 (2016), doi:10.1021/acs.jpcc.6b02878; open copy MIT DSpace hdl:1721.1/119379 (same file as
digitize_li2016.py). Fig. 3a (p. D, page index 4 of that file): forest height vs time for the "decoupled"
recipe, "quasi-linear kinetics and abrupt termination at 20-30 min"; inset: the first minute
(10-60 s), "nonlinear kinetics within the first minute of hydrocarbon exposure" (caption). Each point
is a separate growth (SEM height); t = 0 is when the sample reaches the growth position (text).
The text gives 1.93 mm after 30 min.

Method: 1385 x 1055 RGB raster. Main axes calibrated on the long outward ticks (x: 0-30 min by 5;
y: 0-2000 um by 500), the inset on its own ticks (x: 10-60 s by 10; y: 0-30 um by 5); residuals
printed. Markers are black squares: the 4 x 4 morphological opening of the black mask removes the
connecting lines; each blob's bounding-box center is the data point. The inset region is excluded
from the main-panel search.

    python digitize_li2016_fig3a.py [--pdf PATH] --out li2016_fig3a.csv
"""
from __future__ import annotations

import argparse
import hashlib
import sys
import urllib.request
from pathlib import Path

import numpy as np
import pymupdf
from scipy import ndimage as ndi

URL = "https://dspace.mit.edu/server/api/core/bitstreams/e2b2fd5d-2f11-4064-965f-b3bbbd53b168/content"
PDF_SHA256 = "c812aa395afde2aa9fd12187daa31f9749c4c4f3e32cc1c527b46ccf10a1e0e2"
MAIN = dict(win=(128, 0, 690, 405), excl=(372, 168, 690, 405), xlab=[0, 5, 10, 15, 20, 25, 30],
            ylab=[2000, 1500, 1000, 500, 0], xrow=415, xcol0=126, ycol=118, yrows=(0, 405))
INSET = dict(win=(441, 176, 680, 346), xlab=[10, 20, 30, 40, 50, 60], ylab=[30, 25, 20, 15, 10, 5, 0],
             xrow=350, xcol0=439, ycol=436, yrows=(170, 347))


def runs(v):
    idx = np.flatnonzero(v)
    out = []
    if not len(idx):
        return out
    s = p = idx[0]
    for i in idx[1:]:
        if i != p + 1:
            out.append((s + p) / 2); s = i
        p = i
    out.append((s + p) / 2)
    return out


def calibrate(k, p, name):
    xt = [c + p["xcol0"] for c in runs(k[p["xrow"], p["xcol0"]:690])]
    yt = [c + p["yrows"][0] for c in runs(k[p["yrows"][0]:p["yrows"][1], p["ycol"]])]
    if len(xt) != len(p["xlab"]) or len(yt) != len(p["ylab"]):
        sys.exit(f"{name}: ticks x {xt} y {yt}")
    fx, fy = np.polyfit(xt, p["xlab"], 1), np.polyfit(yt, p["ylab"], 1)
    rx = float(np.sqrt(np.mean((np.polyval(fx, xt) - p["xlab"]) ** 2)))
    ry = float(np.sqrt(np.mean((np.polyval(fy, yt) - p["ylab"]) ** 2)))
    return fx, fy, rx, ry


def squares(black, win, excl=None):
    x0, y0, x1, y1 = win
    op = ndi.binary_opening(black[y0:y1, x0:x1], structure=np.ones((4, 4)))
    lab, n = ndi.label(op)
    out = []
    for sl in ndi.find_objects(lab):
        cy = (sl[0].start + sl[0].stop - 1) / 2 + y0
        cx = (sl[1].start + sl[1].stop - 1) / 2 + x0
        if excl and excl[0] <= cx <= excl[2] and excl[1] <= cy <= excl[3]:
            continue
        out.append((cx, cy, sl[1].stop - sl[1].start, sl[0].stop - sl[0].start))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pdf", type=Path)
    ap.add_argument("--out", type=Path, required=True)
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
    page = doc[4]
    xref = max(page.get_images(full=True), key=lambda im: im[2] * im[3])[0]
    pix = pymupdf.Pixmap(doc, xref)
    im = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)[..., :3].astype(int)
    if im.shape[:2] != (1055, 1385):
        sys.exit(f"unexpected image size {im.shape}")
    print(f"source sha256 {sha}")
    rows = []
    for name, p, kthr, unit_t in (("main", MAIN, 110, "min"), ("inset", INSET, 170, "s")):
        k = (im < kthr).all(axis=2)
        fx, fy, rx, ry = calibrate(k, p, name)
        print(f"{name}: x rms {rx:.3f} {unit_t} ({fx[0]:.4f} {unit_t}/px), y rms {ry:.3f} um ({abs(fy[0]):.3f} um/px)")
        black = (im < 110).all(axis=2)
        pts = squares(black, p["win"], p.get("excl"))
        for cx, cy, w, h in sorted(pts):
            t = float(np.polyval(fx, cx)); H = float(np.polyval(fy, cy))
            t_min = t if unit_t == "min" else t / 60.0
            rows.append((name, t_min, H, abs(fx[0]) * (1 if unit_t == "min" else 1 / 60.0), abs(fy[0]), w, h))
        print(f"{name}: {len(pts)} squares, sizes {sorted({(r[5], r[6]) for r in rows if r[0] == name})}")
    with a.out.open("w") as f:
        f.write("# Li, Bedewy, White, Polsen, Tawfick, Hart, J. Phys. Chem. C 120, 11277 (2016), doi:10.1021/acs.jpcc.6b02878 "
                "(MIT DSpace hdl:1721.1/119379); Fig. 3a and inset: forest height vs time, decoupled recipe, each point a separate growth (SEM)\n")
        f.write("# caption: quasi-linear kinetics and abrupt termination at 20-30 min; inset: nonlinear kinetics within the first minute; "
                "t = 0 when the sample reaches the growth position; text: 1.93 mm after 30 min\n")
        f.write("# method: black squares by 4 x 4 opening, bounding-box centers, axes from major ticks (digitize_li2016_fig3a.py)\n")
        f.write("# uncertainty: +/- 1 px (u columns); the inset times are in the source's seconds, converted to minutes here\n")
        f.write("panel,time_min,height_um,u_t_min,u_height_um\n")
        for name, t, H, ut, uh, _, _ in rows:
            f.write(f"{name},{t:.4f},{H:.2f},{ut:.4f},{uh:.2f}\n")
    print(f"{len(rows)} rows written to {a.out}")
    for r in rows:
        print(f"  {r[0]:5s} t = {r[1]:.3f} min ({60 * r[1]:.1f} s), H = {r[2]:.1f} um")
    return 0


if __name__ == "__main__":
    sys.exit(main())
