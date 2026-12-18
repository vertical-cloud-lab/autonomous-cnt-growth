"""Integration-pass check of Mizuno et al. 2009 (PNAS 106, 6044) Supporting Information.

Reads the SI PDF (Internet Archive capture of 2018-04-11 of the pnas.org copy; the PMC copy sits behind a
browser challenge) and prints what the integration pass compared with forest_emissivity_compiled.csv:

- Table S1 as its text layer gives it (incidence angles, references, band-average reflectances);
- SI Fig. S1 (normal spectral emissivity against wavelength for 2, 53, 118, 210 and 460 um forests): the
  2 um and 53 um curves read from the embedded raster, y calibrated on the tick marks (0.70-1.00, every
  0.05) and x on the tick marks (5-12 um), per-column row centroid of pixels within a color distance of 45
  of the legend color;
- the total emissivity that Table S1's band averages give when weighted flat by band with Planck's law at
  500, 750 and 900 C, to set against the CSV's computed rows.

Usage: python -I check_mizuno2009_si.py <SI.pdf>   (the PDF is not committed: third-party content)
"""
import io
import sys

import numpy as np
import pymupdf
from PIL import Image

doc = pymupdf.open(sys.argv[1])
print("Table S1 text layer:", " | ".join(doc[1].get_text().split("\n")[:45]))

# Fig. S1: the largest raster on page 1
xref = max(doc[0].get_images(), key=lambda im: im[2] * im[3])[0]
im = np.asarray(Image.open(io.BytesIO(doc.extract_image(xref)["image"])).convert("RGB")).astype(float)
H, W, _ = im.shape
dark = im.sum(axis=2) < 250


def runs(idx):
    groups = np.split(idx, np.where(np.diff(idx) > 1)[0] + 1)
    return [float(g.mean()) for g in groups if len(g)]


frame_rows = runs(np.where(dark.sum(axis=1) > 0.5 * W)[0])
frame_cols = runs(np.where(dark.sum(axis=0) > 0.4 * H)[0])
top, bottom = frame_rows[0], frame_rows[-1]
left, right = frame_cols[0], frame_cols[-1]
ytick = runs(np.where(dark[:, int(left) + 5:int(left) + 17].sum(axis=1) >= 8)[0])
xtick = [c for c in runs(np.where(dark[int(bottom) - 16:int(bottom) - 4, :].sum(axis=0) >= 8)[0]) if c >= left - 2]
print(f"Fig. S1 raster {W} x {H}; frame rows {top:.1f}/{bottom:.1f}, cols {left:.1f}/{right:.1f}")
print("y tick rows:", ytick, "\nx tick cols:", xtick)
# y ticks every 0.05 from 1.00 (top) to 0.70 (bottom); x ticks every 1 um from 5 to 12
ys = [r for r in ytick if min(abs(r - (top + k * (bottom - top) / 6)) for k in range(7)) < 3]
yv = [1.00 - 0.05 * round((r - top) / ((bottom - top) / 6)) for r in ys]
ay, by = np.polyfit(ys, yv, 1)
xv = [5 + round((c - left) / ((right - left) / 7)) for c in xtick]
ax, bx = np.polyfit(xtick, xv, 1)
print(f"y = {ay:.7f} * row + {by:.5f} (ticks used {len(ys)}); x = {ax:.6f} * col + {bx:.4f} (ticks used {len(xtick)})")

legend = {"2 um": (244, 213, 34), "53 um": (247, 120, 39)}   # median legend-line colors, sampled from the legend
for name, rgb in legend.items():
    m = np.sqrt(((im - np.array(rgb)) ** 2).sum(axis=2)) < 45
    m[int((0.88 - by) / ay):, :] = False                           # keep values above 0.88 (the legend sits lower)
    pts = []
    for c in range(int(left) + 8, int(right) - 6):
        rr = np.where(m[:, c])[0]
        if len(rr) >= 2:
            pts.append((ax * c + bx, ay * rr.mean() + by))
    v = np.array(pts)
    print(f"{name}: {len(v)} columns; min {v[:, 1].min():.4f} at {v[v[:, 1].argmin(), 0]:.2f} um, "
          f"max {v[:, 1].max():.4f}, mean {v[:, 1].mean():.4f}")
    for lo in range(5, 12):
        s = v[(v[:, 0] >= lo) & (v[:, 0] < lo + 1), 1]
        if len(s):
            print(f"   {lo}-{lo + 1} um: n {len(s)}, mean {s.mean():.4f}, min {s.min():.4f}")

h, c0, k = 6.62607015e-34, 2.99792458e8, 1.380649e-23
planck = lambda lam_um, T: 1 / ((lam_um * 1e-6) ** 5 * (np.exp(h * c0 / (lam_um * 1e-6 * k * T)) - 1))
for tc in (500, 750, 900):
    T = tc + 273.15
    l1, l2 = np.linspace(0.2, 2, 20001), np.linspace(2, 20, 200001)
    f1, f2 = np.trapezoid(planck(l1, T), l1), np.trapezoid(planck(l2, T), l2)
    r = (0.0160 * f1 + 0.0097 * f2) / (f1 + f2)
    print(f"{tc} C: Table S1 averages weighted flat by band (0.2-2 um share {f1 / (f1 + f2):.3f}): 1 - R = {1 - r:.4f}")
