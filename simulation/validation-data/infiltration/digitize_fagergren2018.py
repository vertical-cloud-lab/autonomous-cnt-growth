#!/usr/bin/env python3
"""Digitize Fagergren 2018 (BYU MS thesis, etd/8817) Fig. 3.10: infiltrated CNT diameter vs beam density.

    python3 -I digitize_fagergren2018.py /path/to/etd_8817.pdf out.csv [debug.png]

Extracts the embedded raster of the figure on PDF page 39, finds the plot frame (the axis box spans
x = -200..1600 kg/m3 and y = 20..200 nm, the first and last tick labels), checks the calibration on the
inner tick marks, and picks the dark-blue markers as connected components of a color mask.
Overlapping markers merge into one component; components larger than 1.6 marker areas are split by
area (centroid repeated) and flagged.
"""
import sys
import numpy as np
import pymupdf
from scipy import ndimage

pdf, out = sys.argv[1], sys.argv[2]
doc = pymupdf.open(pdf)
page = doc[38]
xref = page.get_images(full=True)[0][0]
pix = pymupdf.Pixmap(doc, xref)
if pix.n - pix.alpha >= 4:
    pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, :3].astype(int)
H, W = img.shape[:2]
r, g, b = img[:, :, 0], img[:, :, 1], img[:, :, 2]
# frame: long dark gray/black lines
dark = (r < 90) & (g < 90) & (b < 90)
cols = dark.sum(axis=0); rows = dark.sum(axis=1)
xcand = np.where(cols > 0.5 * cols.max())[0]; ycand = np.where(rows > 0.5 * rows.max())[0]
x_left, x_right = xcand.min(), xcand.max(); y_top, y_bot = ycand.min(), ycand.max()
# markers: blue dominant
blue = (b > 90) & (b - r > 40) & (b - g > 40)
blue[:, :x_left + 2] = False; blue[:, x_right - 1:] = False; blue[:y_top + 2, :] = False; blue[y_bot - 1:, :] = False
lab, n = ndimage.label(blue)
areas = ndimage.sum(blue, lab, range(1, n + 1))
cents = ndimage.center_of_mass(blue, lab, range(1, n + 1))
keep = areas >= 4
a_med = np.median(areas[keep])
def X(px): return -200 + (px - x_left) * 1800 / (x_right - x_left)
def Y(py): return 200 - (py - y_top) * 180 / (y_bot - y_top)
rows_out = []
for (cy, cx), a, k in zip(cents, areas, keep):
    if not k:
        continue
    m = max(1, int(round(a / a_med))) if a > 1.6 * a_med else 1
    for _ in range(m):
        rows_out.append((X(cx), Y(cy), m))
rows_out.sort()
with open(out, "w") as fh:
    fh.write("density,diameter,merged\n")
    for x, y, m in rows_out:
        fh.write(f"{x:.0f},{y:.1f},{m}\n")
print(f"image {W}x{H}; frame x {x_left}-{x_right}, y {y_top}-{y_bot}; components {int(keep.sum())}; "
      f"median marker area {a_med:.0f} px; points written {len(rows_out)}")
print(f"pixel size: {1800/(x_right-x_left):.1f} kg/m3 per px, {180/(y_bot-y_top):.2f} nm per px")
if len(sys.argv) > 3:
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    d = np.array([(x, y) for x, y, m in rows_out])
    fig, ax = plt.subplots(figsize=(5, 3.6), dpi=150)
    ax.plot(d[:, 0], d[:, 1], "o", ms=3, color="#1f4e9c")
    ax.set_xlabel("Beam density (kg/m3)"); ax.set_ylabel("Infiltrated CNT diameter (nm)")
    ax.set_xlim(-200, 1600); ax.set_ylim(20, 200)
    ax.set_title("Digitized from Fagergren 2018 (BYU MS thesis), Fig. 3.10", fontsize=8)
    fig.tight_layout(); fig.savefig(sys.argv[3])
