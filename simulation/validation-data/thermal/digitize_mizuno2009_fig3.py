"""Digitize Mizuno et al. 2009 (PNAS 106, 6044) Fig. 3A and 3B from the PMC figure image (raster, 412 x 637 px).

    /tmp/vd/bin/python -I digitize_mizuno2009_fig3.py <path to the downloaded Fig. 3 jpg>

The image itself is never committed (it stays in /tmp/dl-forest/). Axis calibration: frame lines and tick marks
are located by their pixel darkness (darkness-weighted centroids), then each colored square marker is located as a
connected blob of saturated or black pixels inside the frame (darkness/saturation-weighted centroid).
Prints one line per marker: panel, color, x value, y value, blob size, and the reading uncertainty.
"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage

img = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(float)
gray = img.mean(axis=2)
dark = 255.0 - gray
sat = img.max(axis=2) - img.min(axis=2)


def centroid_1d(profile, lo, hi):
    hi = min(hi, len(profile) - 1)
    idx = np.arange(lo, hi + 1)
    w = profile[lo:hi + 1]
    w = np.where(w > 0.25 * w.max(), w, 0.0)
    return float((idx * w).sum() / w.sum())


# frame: left x 85-86, right x 410-411; panel A y 9..248/249, panel B y 341/342..581 (found by long dark rows/columns)
LEFT = centroid_1d(dark[150, :], 82, 89)
RIGHT = centroid_1d(dark[150, :], 407, 413)
panels = {
    "A": dict(top=centroid_1d(dark[:, 250], 6, 12), bottom=centroid_1d(dark[:, 250], 245, 252),
              yt={0.985: (105, 112), 0.980: (205, 212)}, xt={0.04: (175, 182), 0.06: (268, 275), 0.08: (361, 367)},
              xname="density_g_cm3"),
    "B": dict(top=centroid_1d(dark[:, 250], 338, 345), bottom=centroid_1d(dark[:, 250], 578, 584),
              yt={0.985: (438, 445), 0.980: (538, 545)},
              xt={1.5: (156, 162), 2.0: (229, 236), 2.5: (303, 310), 3.0: (377, 384)},
              xname="area_mass_density_mg_cm2"),
}
print(f"frame left x = {LEFT:.2f} px, right x = {RIGHT:.2f} px")
for name, p in panels.items():
    # y ticks: short inward marks just right of the left frame (columns LEFT+2..LEFT+5)
    ytick = {v: centroid_1d(dark[:, int(LEFT) + 2:int(LEFT) + 6].mean(axis=1), a, b) for v, (a, b) in p["yt"].items()}
    # x ticks: short inward marks just above the bottom frame (rows bottom-5..bottom-2)
    yb = int(round(p["bottom"]))
    xtick = {v: centroid_1d(dark[yb - 5:yb - 1, :].mean(axis=0), a, b) for v, (a, b) in p["xt"].items()}
    yv = np.array(list(ytick.keys())); yp = np.array(list(ytick.values()))
    xv = np.array(list(xtick.keys())); xp = np.array(list(xtick.values()))
    ay, by = np.polyfit(yp, yv, 1)
    ax, bx = np.polyfit(xp, xv, 1)
    xres = np.abs(np.polyval([ax, bx], xp) - xv).max()
    print(f"panel {name}: top {p['top']:.2f}, bottom {p['bottom']:.2f}; y ticks {ytick}; x ticks {xtick}")
    print(f"   y per px {ay:.3e}; x per px {ax:.4e}; x tick fit residual {xres:.2e}; "
          f"frame top reads y = {np.polyval([ay, by], p['top']):.5f} (label 0.990); left frame reads x = {np.polyval([ax, bx], LEFT):.4f}")
    # markers: saturated or very dark pixels inside the frame, away from the frame lines and ticks
    y0, y1 = int(p["top"]) + 3, int(p["bottom"]) - 6
    x0, x1 = int(LEFT) + 8, int(RIGHT) - 3
    mask = np.zeros(gray.shape, bool)
    sub = (sat[y0:y1, x0:x1] > 60) | (gray[y0:y1, x0:x1] < 90)
    mask[y0:y1, x0:x1] = sub
    lab, n = ndimage.label(mask)
    for i in range(1, n + 1):
        ys, xs = np.nonzero(lab == i)
        if len(ys) < 30:
            continue
        cy, cx = ys.mean(), xs.mean()
        col = img[ys, xs].mean(axis=0)
        xval = np.polyval([ax, bx], cx); yval = np.polyval([ay, by], cy)
        # reading uncertainty: +/-1 px in the centroid plus the tick-fit residual
        print(f"   marker {name}: rgb=({col[0]:.0f},{col[1]:.0f},{col[2]:.0f}) n_px={len(ys)} "
              f"w={xs.max()-xs.min()+1} h={ys.max()-ys.min()+1} px=({cx:.1f},{cy:.1f}) "
              f"{p['xname']}={xval:.4f} (+/-{abs(ax)+xres:.4f}) emissivity={yval:.5f} (+/-{abs(ay):.5f})")
