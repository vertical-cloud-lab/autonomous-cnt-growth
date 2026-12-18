#!/usr/bin/env python3
"""Recover the in-situ growth curves of Puretzky et al. (2005), Fig. 12a,b, from the raster figure.

Source: A. A. Puretzky, D. B. Geohegan, S. Jesse, I. N. Ivanov, G. Eres, "In situ measurements and
modeling of carbon nanotube array growth kinetics during chemical vapor deposition", Appl. Phys. A
81, 223-240 (2005), doi:10.1007/s00339-005-3256-7. Fig. 12 (p. 231) plots VANTA length against
growth time, derived from Fabry-Perot fringes in the time-resolved reflectivity (TRR) at 633 nm
(Fe/Mo on Al, Ar 2000 / H2 400 / C2H2 6 sccm, 760 Torr). Panel (a): 575-700 C over 0-500 s; panel
(b): 700-850 C over 0-120 s.

The article is closed access (read on a university network); the PDF is not in this repo. Its Fig. 12
is a 3044 x 2395 gray-scale raster embedded on page 9. The script reads that image, calibrates each
panel's axes from the frame lines and the inward tick marks it detects (and prints the calibration
residuals), and finds the data markers by shape, not by tracing lines:
  * open markers (circles, squares, diamonds) = enclosed white interiors of the dark mask
    (binary_fill_holes(dark) & ~dark), classified by area and bounding-box fill ratio
    (square ~0.95, circle ~0.75, diamond ~0.55);
  * filled markers = what survives a 13 x 13 px binary erosion of the dark mask (lines and text
    strokes are thinner), classified the same way.
Each curve is then the markers of its symbol inside a region of the (t, L) plane that excludes the
other curves (the steep 650-750 C curves are not extracted; they show no termination in the window).
Symbol-to-temperature mapping follows the panel labels and leader lines and Fig. 12c,d (open squares
= 800 C, filled squares = 850 C in panel b).

    python digitize_puretzky2005.py --pdf PATH --out-dir DIR [--check-plot PNG]
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import sys
from pathlib import Path

import numpy as np
import pymupdf
from scipy import ndimage as ndi

PDF_SHA256 = "57bb3182f362cc699cc6d528a20edb87c927952e2d310a26c06c0981e943c2b6"  # publisher PDF, 18 pages
DOI = "10.1007/s00339-005-3256-7"

# panel geometry in image pixels (search windows); tick values are the printed labels
PANELS = {
    "a": dict(win=(250, 30, 1480, 1030), xt=[0, 100, 200, 300, 400, 500], yt=[0, 2, 4, 6, 8, 10],
              xband=(1000, 1013), yband=(266, 280)),
    "b": dict(win=(1770, 38, 3000, 1030), xt=[0, 20, 40, 60, 80, 100, 120], yt=[0, 2, 4, 6, 8, 10],
              xband=(1003, 1016), yband=(1788, 1800)),
}
# curve definitions: panel, temperature, symbol, region predicate on (t s, L um)
CURVES = [
    ("a", 575, "filled_circle", lambda t, L: L < 0.02 * t + 0.25),
    ("a", 600, "open_circle", lambda t, L: L < 0.05 * t + 0.4),
    ("b", 775, "open_diamond", lambda t, L: L < 0.09 * t + 0.1),
    ("b", 800, "open_square", lambda t, L: L < 0.035 * t + 0.4),
    ("b", 850, "filled_square", lambda t, L: L < 0.03 * t + 0.5),
]


def runs(idx, gap=2):
    out, cur = [], []
    for i in idx:
        if cur and i - cur[-1] > gap:
            out.append(cur); cur = []
        cur.append(i)
    if cur:
        out.append(cur)
    return [((c[0] + c[-1]) / 2.0, len(c)) for c in out]


def frame_lines(dark, win):
    """Centers of the panel's left/right frame columns and top/bottom frame rows."""
    x0, y0, x1, y1 = win
    sub = dark[y0:y1, x0:x1]
    cols = runs(np.where(sub.mean(axis=0) > 0.9)[0] + x0)
    rows = runs(np.where(sub.mean(axis=1) > 0.9)[0] + y0)
    return cols[0][0], cols[-1][0], rows[0][0], rows[-1][0]


def calibrate(dark, p):
    xl, xr, yt, yb = frame_lines(dark, p["win"])
    x0, y0, x1, y1 = p["win"]
    # inward ticks: short dark runs just inside the bottom (x) and left (y) frame lines
    fx = dark[p["xband"][0]:p["xband"][1], x0:x1].mean(axis=0)
    xt_pix = [c for c, n in runs(np.where(fx > 0.95)[0] + x0) if 3 <= n <= 10 and xl + 30 < c < xr - 30]
    fy = dark[y0:y1, p["yband"][0]:p["yband"][1]].mean(axis=1)
    yt_pix = [c for c, n in runs(np.where(fy > 0.95)[0] + y0) if 5 <= n <= 10 and yt + 30 < c < yb - 30]
    # keep, for each interior label, the detected tick nearest its position predicted from the frame
    # (uniform spacing); curve markers lying on the axis are rejected this way
    def pick(cands, lo, hi, n):
        out = []
        for k in range(1, n - 1):
            want = lo + (hi - lo) * k / (n - 1)
            best = min(cands, key=lambda c: abs(c - want), default=None)
            if best is None or abs(best - want) > 8:
                sys.exit(f"no tick near {want:.1f} px (candidates {cands})")
            out.append(best)
        return out
    xs = [xl] + pick(xt_pix, xl, xr, len(p["xt"])) + [xr]
    ys = [yb] + pick(yt_pix, yb, yt, len(p["yt"])) + [yt]
    cx = np.polyfit(xs, p["xt"], 1); cy = np.polyfit(ys, p["yt"], 1)
    rx = float(np.sqrt(np.mean((np.polyval(cx, xs) - p["xt"]) ** 2)))
    ry = float(np.sqrt(np.mean((np.polyval(cy, ys) - p["yt"]) ** 2)))
    return cx, cy, rx, ry, xs, ys


def markers(dark):
    out = []
    interior = ndi.binary_fill_holes(dark) & ~dark
    lab, _ = ndi.label(interior)
    for i, sl in enumerate(ndi.find_objects(lab)):
        m = lab[sl] == i + 1
        a = int(m.sum()); h = sl[0].stop - sl[0].start; w = sl[1].stop - sl[1].start
        if not (150 < a < 420 and 0.6 < h / w < 1.6):
            continue
        f = a / (w * h)
        # area >= 270 px: only the squares are that large (one 800 C square is partly hidden by an
        # overlapping 850 C marker, which lowers its fill ratio)
        kind = "open_square" if (f > 0.88 or a >= 270) else "open_circle" if f > 0.63 else "open_diamond" if f > 0.45 else None
        if kind:
            cy, cx = ndi.center_of_mass(m)
            out.append((kind, sl[1].start + cx, sl[0].start + cy))
    er = ndi.binary_erosion(dark, structure=np.ones((13, 13)))
    lab, _ = ndi.label(er)
    for i, sl in enumerate(ndi.find_objects(lab)):
        m = lab[sl] == i + 1
        a = int(m.sum()); h = sl[0].stop - sl[0].start; w = sl[1].stop - sl[1].start
        if not (0.45 < h / w < 1.6):
            continue
        f = a / (w * h)
        if (120 < a < 220 and f > 0.9) or (220 <= a < 260 and f > 0.55):  # 2nd: square fused with its line
            kind = "filled_square"
        elif 50 < a < 170 and 0.5 < f < 0.85:
            kind = "filled_circle"
        else:
            continue
        cy, cx = ndi.center_of_mass(m)
        out.append((kind, sl[1].start + cx, sl[0].start + cy))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pdf", type=Path, required=True, help="publisher PDF of doi:" + DOI)
    ap.add_argument("--out-dir", type=Path, required=True)
    ap.add_argument("--check-plot", type=Path, default=None, help="overlay of found markers (keep out of the repo)")
    a = ap.parse_args(argv)
    sha = hashlib.sha256(a.pdf.read_bytes()).hexdigest()
    if sha != PDF_SHA256:
        sys.exit(f"{a.pdf}: sha256 {sha} is not the file this script was written for ({PDF_SHA256})")
    doc = pymupdf.open(a.pdf)
    page = doc[8]
    xref = max(page.get_images(full=True), key=lambda im: im[2] * im[3])[0]
    pix = pymupdf.Pixmap(doc, xref)
    img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)[..., 0].astype(float)
    dark = img < 128
    found = markers(dark)
    cal = {k: calibrate(dark, p) for k, p in PANELS.items()}
    rows, report = [], []
    for k, (cx, cy, rx, ry, xs, ys) in cal.items():
        report.append(f"panel {k}: x ticks at px {[round(v, 1) for v in xs]} -> rms {rx:.3g} s; "
                      f"y ticks at px {[round(v, 1) for v in ys]} -> rms {ry:.3g} um; "
                      f"{abs(cx[0]):.4f} s/px, {abs(cy[0]):.5f} um/px")
    for panel, T, kind, pred in CURVES:
        x0, y0, x1, y1 = PANELS[panel]["win"]
        cx, cy = cal[panel][0], cal[panel][1]
        pts = []
        for kd, px, py in found:
            if kd != kind or not (x0 + 5 < px < x1 - 5 and y0 + 5 < py < y1 - 5):
                continue
            t, L = float(np.polyval(cx, px)), float(np.polyval(cy, py))
            if -2 <= t and -0.2 <= L and pred(t, L):
                pts.append((t, L, px, py))
        pts.sort()
        # reject label glyphs that pass the shape test: iterative cubic fit, drop |residual| > 0.3 um
        for _ in range(3):
            if len(pts) < 6:
                break
            P = np.array(pts)
            res = P[:, 1] - np.polyval(np.polyfit(P[:, 0], P[:, 1], 3), P[:, 0])
            if np.abs(res).max() <= 0.3:
                break
            pts = [q for q, r in zip(pts, res) if abs(r) <= 0.3 or abs(r) < np.abs(res).max()]
        report.append(f"  {T} C ({kind}): {len(pts)} markers, t {pts[0][0]:.1f}-{pts[-1][0]:.1f} s, "
                      f"L {pts[0][1]:.2f}-{pts[-1][1]:.2f} um")
        ux, uy = 2 * abs(cx[0]), 2 * abs(cy[0])
        for t, L, px, py in pts:
            rows.append((panel, T, kind, round(t, 2), round(L, 4), round(ux, 2), round(uy, 3)))
    a.out_dir.mkdir(parents=True, exist_ok=True)
    for panel in ("a", "b"):
        out = a.out_dir / f"puretzky2005_fig12{panel}.csv"
        with out.open("w", newline="") as f:
            f.write(f"# Puretzky, Geohegan, Jesse, Ivanov, Eres, Appl. Phys. A 81, 223 (2005), doi:{DOI}\n")
            f.write(f"# Fig. 12{panel} (p. 231): VANTA length from Fabry-Perot fringes of in-situ 633 nm reflectivity; "
                    "Fe(1 nm)/Mo(0.2 nm) on Al(10 nm), Ar/H2/C2H2 2000/400/6 sccm, 760 Torr\n")
            f.write("# method: marker centroids from the 3044x2395 raster figure (digitize_puretzky2005.py); axes "
                    "calibrated on frame lines + detected ticks (residuals in README.md)\n")
            f.write("# each marker is one reflectivity minimum: first at 150 +/- 20 nm, then every 300 +/- 30 nm "
                    "(arrested-growth SEM calibration, pp. 228-229); t = 0 when growth starts (C2H2 admitted at -22 s)\n")
            f.write("# uncertainty: digitization +/- u_t_s, u_L_um (2 px of the raster); length calibration +/- 10 % "
                    "(fringe increment); height only, no mass or density for these forests\n")
            w = csv.writer(f)
            w.writerow(["panel", "temperature_C", "marker", "time_s", "length_um", "u_t_s", "u_L_um"])
            w.writerows([r for r in rows if r[0] == panel])
    print(f"source sha256 {sha}")
    print("\n".join(report))
    print(f"{len(rows)} points written to {a.out_dir}")
    if a.check_plot:
        from PIL import Image, ImageDraw
        im = Image.fromarray(img.astype(np.uint8)).convert("RGB")
        dr = ImageDraw.Draw(im)
        colors = {575: "red", 600: "blue", 775: "green", 800: "magenta", 850: "orange"}
        for panel, T, kind, pred in CURVES:
            cx, cy = cal[panel][0], cal[panel][1]
            for r in rows:
                if r[0] == panel and r[1] == T:
                    px = (r[3] - cx[1]) / cx[0]; py = (r[4] - cy[1]) / cy[0]
                    dr.ellipse((px - 9, py - 9, px + 9, py + 9), outline=colors[T], width=4)
        im.save(a.check_plot)
    return 0


if __name__ == "__main__":
    sys.exit(main())
