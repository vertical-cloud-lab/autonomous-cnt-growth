#!/usr/bin/env python3
"""Digitize MTI's "OTF-1200X-S Temp. Distribution" image (two curves, temperature vs position).

    python digitize_mti_profile.py /path/to/Temp._Distribution_OTF-1200X-S.jpg out.csv out.png

Axes are calibrated on the nine interior gridlines, 600 to 200 C (found as dark rows) and on the x tick labels
1 and 20 cm (pixel columns of the curve ends, which the chart draws at those ticks). Curves are
picked by color (magenta and navy), one median row per pixel column, sampled every 0.5 cm.
"""
import csv
import sys

import numpy as np
from PIL import Image

src, out_csv, out_png = sys.argv[1], sys.argv[2], sys.argv[3]
im = np.asarray(Image.open(src).convert("RGB")).astype(int)
H, W, _ = im.shape
r, g, b = im[..., 0], im[..., 1], im[..., 2]

# plot area: gray background (about 192,192,192); gridlines are dark rows spanning the plot
gray = (abs(r - 192) < 12) & (abs(g - 192) < 12) & (abs(b - 192) < 12)
cols = np.where(gray.sum(axis=0) > 0.5 * gray.sum(axis=0).max())[0]
x0, x1 = cols.min(), cols.max()
dark = (r < 80) & (g < 80) & (b < 80)
rows = [y for y in range(H) if dark[y, x0 + 5:x1 - 5].mean() > 0.6]
groups = []
for y in rows:
    if groups and y - groups[-1][-1] <= 2:
        groups[-1].append(y)
    else:
        groups.append([y])
grid_y = [float(np.mean(gp)) for gp in groups if 0.1 * H < np.mean(gp) < 0.9 * H]  # drop the image frame
assert len(grid_y) == 9, f"expected 9 interior gridlines (600 to 200 C), found {len(grid_y)}: {grid_y}"
temps = np.linspace(600, 200, 9)
A = np.vstack([grid_y, np.ones(9)]).T
ky, cy = np.linalg.lstsq(A, temps, rcond=None)[0]
resid = temps - (ky * np.array(grid_y) + cy)

mag = (r > 180) & (g < 120) & (b > 180)          # magenta curve (about 600 C)
navy = (r < 70) & (g < 70) & (b > 100)           # navy curve (about 445 C)


def trace(mask):
    xs, ys = [], []
    for x in range(x0, x1 + 1):
        yy = np.where(mask[:, x])[0]
        yy = yy[(yy > min(grid_y) - 30) & (yy < max(grid_y))]
        if len(yy):
            xs.append(x); ys.append(float(np.median(yy)))
    return np.array(xs), np.array(ys)


curves = {"setpoint_about_600C": trace(mag), "setpoint_about_445C": trace(navy)}
# x calibration: the curves start at the 1 cm tick and end at the 20 cm tick
xa = min(c[0].min() for c in curves.values()); xb = max(c[0].max() for c in curves.values())
kx = (20 - 1) / (xb - xa)
rows_out = []
for name, (xs, ys) in curves.items():
    pos = 1 + (xs - xa) * kx
    T = ky * ys + cy
    for p in np.arange(1.0, 20.01, 0.5):
        i = np.argmin(abs(pos - p))
        if abs(pos[i] - p) < 0.15:
            rows_out.append((name, round(float(p), 2), round(float(T[i]), 1)))
with open(out_csv, "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["curve", "position_cm", "temperature_C"]); w.writerows(rows_out)
print(f"gridline fit: {abs(ky):.4f} C/px, max residual {abs(resid).max():.2f} C; x: {kx:.5f} cm/px; {len(rows_out)} points")

import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(7, 3.6))
for name in curves:
    pts = [(p, t) for n, p, t in rows_out if n == name]
    ax.plot(*zip(*pts), ".-", label=name.replace("_", " "))
ax.set_xlabel("position in the heated zone (cm)"); ax.set_ylabel("temperature (C)")
ax.set_title("digitized from MTI, OTF-1200X-S temperature distribution (maker's chart)", fontsize=9)
ax.grid(alpha=0.3); ax.legend(fontsize=8); fig.tight_layout(); fig.savefig(out_png, dpi=130)
