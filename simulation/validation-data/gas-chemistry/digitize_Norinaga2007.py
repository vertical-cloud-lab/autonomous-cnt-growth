#!/usr/bin/env python3
"""Digitize Norinaga & Deutschmann, Ind. Eng. Chem. Res. 46, 3547-3557 (2007), Fig. 8: ethylene
pyrolysis at 900 C (1173 K) and 2, 4, 8, 15 kPa, mole fractions of H2, CH4, C2H2, C2H4,
1,3-C4H6 and C6H6 vs effective residence time (experimental symbols only).

    python3 -I digitize_Norinaga2007.py /path/to/norinaga2007_iecr.pdf out.csv

The PDF stays outside the repo. Fig. 8 is the only image on PDF page 8 (875 x 576 px).
Each panel: x frame = 0 and 1.0 s, y frame = the panel's top and bottom decades (log axis),
checked on the dashed gridlines. Filled markers (2 kPa black squares, 8 kPa green circles) by
morphological opening of a color mask; open markers (4 kPa pink diamonds, 15 kPa red
triangles) by the holes inside their outlines (two holes when a line crosses: joint extent).
"""
import sys, csv
import numpy as np
import pymupdf
from scipy import ndimage as ndi

doc = pymupdf.open(sys.argv[1])
p = doc[7]
xref = p.get_images(full=True)[0][0]
pix = pymupdf.Pixmap(doc, xref)
if pix.n - pix.alpha > 3:
    pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
a = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)[..., :3].astype(float)
r, g, b = a[..., 0] / 255, a[..., 1] / 255, a[..., 2] / 255
mx = np.max(a / 255, axis=2); mn = np.min(a / 255, axis=2); dd = mx - mn + 1e-9
H = np.where(mx == r, ((g - b) / dd) % 6, np.where(mx == g, (b - r) / dd + 2, (r - g) / dd + 4)) * 60
S = np.where(mx > 0, (mx - mn) / (mx + 1e-9), 0.0); V = mx
# panel frames (px) and log10 y range (bottom, top)
panels = {"H2": (70, 293.5, 4, 253, -2, 0), "CH4": (353, 579, 4, 253, -3, -1), "C2H2": (642, 867.5, 4, 253, -3, -1),
          "C2H4": (70, 293.5, 269.5, 519, -1, 0), "1,3-C4H6": (353, 579, 269.5, 519, -4, -1), "C6H6": (642, 867.5, 269.5, 519, -4, -1)}
masks = {"2": ("filled", V < 0.3),   # black: darkness only (near-black pixels have unstable saturation)
         "8": ("filled", (H >= 110) & (H < 175) & (S > 0.3) & (V > 0.25)),
         "4": ("open", (H >= 300) & (H < 345) & (S > 0.2) & (V > 0.5)),
         "15": ("open", ((H >= 345) | (H < 20)) & (S > 0.3) & (V > 0.45))}
rows = []
for sp, (x0, x1, y0, y1, lb, lt) in panels.items():
    inside = np.zeros(V.shape, bool)
    inside[int(y0) + 3:int(y1) - 2, int(x0) + 3:int(x1) - 2] = True
    if sp == "C2H4":
        inside[400:519, 70:245] = False      # legend block (markers and line samples) in the C2H4 panel
    for P, (kind, m) in masks.items():
        m = m & inside
        found = []
        if kind == "filled":
            if P == "2":
                # black squares: keep pixels whose 5x5 neighborhood is mostly black (removes the
                # solid black model line and text strokes), then grow back by one pixel
                dens = ndi.uniform_filter(m.astype(float), size=5)
                o = ndi.binary_dilation(m & (dens >= 0.68), structure=np.ones((3, 3))) & m
            else:
                o = ndi.binary_opening(m, structure=np.ones((5, 5)))
            lab, n = ndi.label(o)
            for i in range(1, n + 1):
                ys, xs = np.nonzero(lab == i)
                if len(ys) >= (9 if P == "2" else 20):
                    hgt, wid = ys.max() - ys.min() + 1, xs.max() - xs.min() + 1
                    if P == "2" and (hgt > 12 or wid > 12):
                        continue                  # text or merged clutter, not a marker
                    how = "filled marker, bounding-box center"
                    if P == "2" and min(hgt, wid) < 7:
                        how = "filled marker partly hidden by another marker, center of the visible part (+/-2 px)"
                    found.append(((xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2, how))
        else:
            cl = ndi.binary_closing(m, structure=np.ones((2, 2)))
            holes = ndi.binary_fill_holes(cl) & ~cl
            lab, n = ndi.label(holes)
            hl = []
            for i in range(1, n + 1):
                ys, xs = np.nonzero(lab == i)
                if len(ys) >= 6:
                    hl.append([(xs.min() + xs.max()) / 2, ys.min(), ys.max()])
            hl.sort()
            used = set()
            for j, h1 in enumerate(hl):
                if j in used:
                    continue
                grp = [h1]
                for k in range(j + 1, len(hl)):
                    if k not in used and abs(hl[k][0] - h1[0]) <= 4 and (min(hl[k][2], h1[2]) - max(hl[k][1], h1[1])) > -8:
                        grp.append(hl[k]); used.add(k)
                yc = (min(t[1] for t in grp) + max(t[2] for t in grp)) / 2
                found.append((np.mean([t[0] for t in grp]), yc,
                              "open marker, hole(s) joint extent" + (" (two holes)" if len(grp) > 1 else "")))
        for xc, yc, how in found:
            t = (xc - x0) / (x1 - x0) * 1.0
            lx = lt - (yc - y0) / (y1 - y0) * (lt - lb)
            rows.append([sp, int(P), round(t, 3), float("%.3g" % 10 ** lx), how])
# markers hidden behind others: centers read by eye on 6x crops with a pixel grid (+/-2 px)
manual = [("1,3-C4H6", 4, 410.0, 319.5), ("1,3-C4H6", 8, 461.5, 319.5), ("1,3-C4H6", 4, 464.0, 324.5),
          ("1,3-C4H6", 8, 512.5, 325.0), ("1,3-C4H6", 4, 509.5, 320.5), ("C2H2", 4, 752.0, 63.0),
          ("C2H4", 4, 123.0, 285.0), ("C6H6", 4, 696.0, 407.5), ("H2", 2, 180.0, 117.5)]
for sp, P, xc, yc in manual:
    x0, x1, y0, y1, lb, lt = panels[sp]
    t = (xc - x0) / (x1 - x0)
    lx = lt - (yc - y0) / (y1 - y0) * (lt - lb)
    rows.append([sp, P, round(t, 3), float("%.3g" % 10 ** lx), "partly hidden marker, center read by eye on a 6x crop (+/-2 px)"])
rows.sort(key=lambda q: (q[0], q[1], q[2]))
with open(sys.argv[2], "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["species", "pressure_kPa", "time_s", "mole_fraction", "how"])
    w.writerows(rows)
for q in rows:
    print(q[:4])
print(len(rows), "points")
