#!/usr/bin/env python3
"""The stem in HeatWave's photo (P1): its diameter along its length, and its front shading where a groove would be.

Diameter: for each height on the stem, this script projects the stem's two silhouette lines with the reference
camera (p1_calib.py), samples the photo across them, puts each edge at the strongest gradient within 4 px of its
prediction (sub-pixel, by a parabola), and turns the measured width into a diameter with the camera's own
d(width)/d(radius) at that height. Seen from about 43 deg above the face, the button hides the stem's sides for
about the first 13 mm below it; heights from 13.3 mm (a 0.3 mm margin) down are used.

Clip groove: the outline cannot show one from this view. The -01's groove (D1: 0.03 in. wide, 0.02 in. deep,
'B' = 0.46 in. above the stem end, so about 13.3-14.0 mm below this unit's button) is 0.76 mm tall, but a line
of sight grazing its bottom at the silhouette crosses 3.5 mm of the full-radius stem while it drops about 3.6 mm,
so the groove's upper lip hides it (an independent render of the -01 groove through this camera changed the
measured width by under 0.1 mm). The stem's front, which faces the camera, does show a groove's band if there is
one, so the script also samples the gray along the front generator and compares it with its own 2 mm running
median: the face's run grooves show as dark stripes 60-80 gray levels deep in this photo.

    python recon/p1_stem_profile.py [--calib recon/results/p1_calibration.json]

Writes recon/results/p1_stem_profile.json (numbers only; the photo stays in /tmp, see p1_rectify.py).
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import cv2
import numpy as np
from scipy.ndimage import gaussian_filter1d, map_coordinates

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p1_rectify as RX  # noqa: E402

GROOVE_W, B_01 = 0.03 * 25.4, 0.46 * 25.4


def silhouette(cam, z, r):
    """Image points of a vertical cylinder's two silhouette lines (radius r about the z axis) at height z."""
    C = cam.C
    rho, phi = math.hypot(C[0], C[1]), math.atan2(C[1], C[0])
    a = math.acos(r / rho)
    P = np.array([[r * math.cos(phi + s * a), r * math.sin(phi + s * a), z] for s in (1, -1)])
    return cam.project(P)[0]


def visible(cam, z, r, t, R_OD=12.7, margin=0.3):
    """Both silhouette lines at height z are seen past the button: each line of sight crosses the button's back
    face (z = -t) at least `margin` mm outside its OD."""
    C = cam.C
    rho, phi = math.hypot(C[0], C[1]), math.atan2(C[1], C[0])
    a = math.acos(r / rho)
    for s in (1, -1):
        P = np.array([r * math.cos(phi + s * a), r * math.sin(phi + s * a), z])
        k = (-t - z) / (C[2] - z)
        Q = P + k * (C - P)
        if math.hypot(Q[0], Q[1]) < R_OD + margin:
            return False
    return True


def edge(prof, s, s0, win=4.0):
    """Sub-pixel position of the strongest gradient within win px of s0 on a sampled profile."""
    g = np.abs(np.gradient(gaussian_filter1d(prof, 0.8), s))
    m = np.abs(s - s0) <= win
    idx = np.flatnonzero(m)
    i = idx[np.argmax(g[idx])]
    if 0 < i < len(s) - 1:
        y0, y1, y2 = g[i - 1], g[i], g[i + 1]
        den = y0 - 2 * y1 + y2
        off = 0.5 * (y0 - y2) / den if den != 0 else 0.0
        return float(s[i] + off * (s[1] - s[0])), float(g[i])
    return float(s[i]), float(g[i])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--calib", default=str(HERE / "results" / "p1_calibration.json"))
    a = ap.parse_args()
    cam, s = RX.load_cam(a.calib)
    sh = s["shape_mm"]
    t, ls, rs = sh["t"], sh["ls"], sh["rs"]
    gray = cv2.cvtColor(cv2.imread(str(RX.P1)), cv2.COLOR_BGR2GRAY).astype(np.float32)
    rows = []
    for depth in np.arange(0.5, ls - 0.5 + 1e-9, 0.1):          # mm below the button's back face
        z = -t - depth
        p1, p2 = silhouette(cam, z, rs)
        w0 = float(np.linalg.norm(p2 - p1))
        q1, q2 = silhouette(cam, z, rs + 0.05)
        dwdr = (float(np.linalg.norm(q2 - q1)) - w0) / 0.05
        u = (p2 - p1) / w0
        mid = (p1 + p2) / 2
        ss = np.arange(-w0 / 2 - 8, w0 / 2 + 8 + 1e-9, 0.25)
        pts = mid[None, :] + ss[:, None] * u[None, :]
        prof = map_coordinates(gray, [pts[:, 1], pts[:, 0]], order=1, mode="nearest")
        e1, g1 = edge(prof, ss, -w0 / 2)
        e2, g2 = edge(prof, ss, w0 / 2)
        d = 2 * (rs + ((e2 - e1) - w0) / dwdr)
        rows.append(dict(below_button_mm=round(float(depth), 2), visible=visible(cam, z, rs, t), diameter_mm=round(d, 4), width_px=round(e2 - e1, 3),
                         px_per_mm=round(dwdr / 2, 3), edge_gradients=[round(g1, 1), round(g2, 1)]))
    vis = [r for r in rows if r["visible"]]
    D = np.array([r["diameter_mm"] for r in vis])
    dep = np.array([r["below_button_mm"] for r in vis])
    first_seen = next(float(d) for d in np.arange(0.5, ls, 0.1) if visible(cam, -t - d, rs, t, margin=0.0))
    # front shading: the generator that faces the camera, averaged over +-2 px across it
    C = cam.C
    phi = math.atan2(C[1], C[0])
    fr = []
    for depth in np.arange(0.5, ls - 0.5 + 1e-9, 0.1):
        z = -t - depth
        P = np.array([[rs * math.cos(phi), rs * math.sin(phi), z], [rs * math.cos(phi + 0.3), rs * math.sin(phi + 0.3), z]])
        uv = cam.project(P)[0]
        across = (uv[1] - uv[0]) / np.linalg.norm(uv[1] - uv[0])
        pts = uv[0][None, :] + np.arange(-2, 2.01, 0.5)[:, None] * across[None, :]
        g = float(np.mean(map_coordinates(gray, [pts[:, 1], pts[:, 0]], order=1, mode="nearest")))
        Q = P[0] + (-t - z) / (C[2] - z) * (C - P[0])
        fr.append((round(float(depth), 2), math.hypot(Q[0], Q[1]) >= 12.7 + 0.3, g))
    fd = np.array([d for d, v, _ in fr if v])
    fg = np.array([g for _, v, g in fr if v])
    med = np.array([np.median(fg[max(0, i - 10):i + 11]) for i in range(len(fg))])
    dev = fg - med
    groove_lo, groove_hi = ls - B_01 - GROOVE_W, ls - B_01             # where the -01's groove would be, below the button
    gz = (fd >= groove_lo) & (fd <= groove_hi)
    out = dict(
        calibration=Path(a.calib).name,
        reference_stem_mm=dict(diameter=round(2 * rs, 3), length=round(ls, 3)),
        sides_visible_below_button_mm=[float(dep.min()), float(dep.max())],
        note=f"the button hides the stem's sides for its first {first_seen:.1f} mm below the back face; heights from "
             f"{dep.min():.1f} mm (0.3 mm margin) to {dep.max():.1f} mm are used",
        diameter_mm=dict(median=round(float(np.median(D)), 3), p5=round(float(np.percentile(D, 5)), 3),
                         p95=round(float(np.percentile(D, 95)), 3), rms_about_median=round(float(np.sqrt(np.mean((D - np.median(D)) ** 2))), 3),
                         min=round(float(D.min()), 3), max=round(float(D.max()), 3)),
        clip_groove=dict(
            outline="cannot show it: the groove's upper lip hides it from the silhouette at this camera's elevation",
            where_the_01_groove_would_be_below_button_mm=[round(groove_lo, 2), round(groove_hi, 2)],
            front_visible_below_button_mm=[float(fd.min()), float(fd.max())],
            front_gray_there=[round(float(fg[gz].min()), 1), round(float(fg[gz].max()), 1)],
            front_max_abs_dev_from_2mm_median_there=round(float(np.abs(dev[gz]).max()), 1),
            front_max_abs_dev_from_2mm_median_anywhere=round(float(np.abs(dev).max()), 1),
            front_dev_rms_anywhere=round(float(np.sqrt(np.mean(dev ** 2))), 2),
            reading="no band where the groove would be; the face's run grooves show as dark stripes 60-80 gray levels "
                    "deep in the same photo, but the stem's lighting differs, so this is low-confidence evidence"),
        px_per_mm_at_the_stem=round(float(np.median([r["px_per_mm"] for r in rows])), 3),
        profile=rows,
        front_profile=[dict(below_button_mm=d, visible=bool(v), gray=round(g, 1)) for d, v, g in fr],
    )
    f = HERE / "results" / "p1_stem_profile.json"
    f.write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "profile"}, indent=1))
    print("wrote", f)


if __name__ == "__main__":
    main()
