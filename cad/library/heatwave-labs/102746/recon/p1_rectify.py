#!/usr/bin/env python3
"""Rectify the face of HeatWave's 102746 photo (P1) with the calibrated camera and measure the element field.

Given the camera from p1_calib.py (recon/results/p1_calibration*.json), every point (X, Y) of a plane z = z0 in
the part frame maps to one photo pixel, so the face can be resampled into a metric top view (`PX_MM` px/mm).
On that view: the runs (dark stripes: wire in its shadowed groove) give count, pitch, phase and width; the dark
blob near the center gives the hole; the radial brightness gives the field edge. The far inner wall of the rim,
which faces the camera, gives the recess depth from its projected height in the photo.

    python recon/p1_rectify.py [--calib recon/results/p1_calibration.json]

Writes recon/results/p1_face.json; the rectified images go to /tmp/hw102746/p1 (they are resampled photo
pixels: not committed).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from scipy.ndimage import map_coordinates
from scipy.signal import find_peaks

sys.path.insert(0, str(Path(__file__).resolve().parent))
from p1_geom import Camera, R_OD  # noqa: E402

HERE = Path(__file__).resolve().parent
P1 = Path("/tmp/hw102746/src/P1__Image011_(1)trimwhite.jpg")
OUT = Path("/tmp/hw102746/p1")
PX_MM = 20.0
HALF = 13.5  # mm


def load_cam(path):
    s = json.loads(Path(path).read_text())
    c = s["camera"]
    cam = Camera(rvec=np.array(c["rvec"]), tvec=np.array(c["tvec_mm"]), f=c["f_px"], cx=c["principal_point_px"][0],
                 cy=c["principal_point_px"][1])
    return cam, s


def rectify(gray, cam, z0, half=HALF, px_mm=PX_MM):
    n = int(2 * half * px_mm) + 1
    xs = np.linspace(-half, half, n)
    X, Y = np.meshgrid(xs, -xs)          # image row 0 = +Y (far side up when the camera is on -Y)
    P = np.c_[X.ravel(), Y.ravel(), np.full(X.size, z0)]
    uv, _ = cam.project(P)
    vals = map_coordinates(gray, [uv[:, 1], uv[:, 0]], order=3, mode="constant", cval=255.0)
    return vals.reshape(X.shape), xs


def stripes(rect, xs, band_mm=(-3.5, 3.5), exclude_mm=(-1.8, 1.8), px_mm=PX_MM):
    """Column profile across the runs (runs are along Y) averaged over a Y band, the center excluded."""
    ys = -xs
    rows = np.where((ys > band_mm[0]) & (ys < band_mm[1]) & ~((ys > exclude_mm[0]) & (ys < exclude_mm[1])))[0]
    prof = rect[rows].mean(0)
    sm = cv2.GaussianBlur(prof.reshape(1, -1).astype(np.float32), (0, 0), 1.2).ravel()
    pk, pr = find_peaks(-sm, prominence=4, distance=int(0.9 * px_mm))
    # sub-pixel minima by parabola
    pos = []
    for k in pk:
        if 1 <= k < len(sm) - 1:
            a, b, c = sm[k - 1], sm[k], sm[k + 1]
            den = a - 2 * b + c
            off = 0.5 * (a - c) / den if den != 0 else 0.0
            pos.append(xs[k] + off / px_mm)
    pos = np.array(pos)
    # widths: full width at half depth between neighboring maxima
    widths = []
    for k in pk:
        lo, hi = max(0, k - int(0.7 * px_mm)), min(len(sm), k + int(0.7 * px_mm))
        seg = sm[lo:hi]
        base = np.percentile(seg, 90)
        half_level = (base + sm[k]) / 2
        below = np.where(seg < half_level)[0]
        if len(below):
            widths.append((below[-1] - below[0] + 1) / px_mm)
    return pos, np.array(widths), prof, sm


def hole(rect, xs, px_mm=PX_MM, r_search=3.5):
    X, Y = np.meshgrid(xs, -xs)
    m = (X ** 2 + Y ** 2) < r_search ** 2
    sm = cv2.GaussianBlur(rect.astype(np.float32), (0, 0), 1.0)
    thr = np.percentile(sm[m], 8)
    blob = (sm < thr) & m
    n, lab, st, cen = cv2.connectedComponentsWithStats(blob.astype(np.uint8))
    if n < 2:
        return None
    k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])
    area = st[k, cv2.CC_STAT_AREA] / px_mm ** 2
    cx_px, cy_px = cen[k]
    return dict(center_mm=[round(float(np.interp(cx_px, np.arange(len(xs)), xs)), 3),
                           round(float(np.interp(cy_px, np.arange(len(xs)), -xs)), 3)],
                equivalent_diameter_mm=round(float(2 * np.sqrt(area / np.pi)), 3), threshold=float(thr))


def far_wall_depth(gray, cam, rf, az_sign=1, d_max=3.0):
    """Recess depth from the far inner wall: brightness profile along the projected wall (top edge at z=0 to
    floor at z=-d) at the far side; the wall is the darker band between the bright rim top and the floor."""
    yfar = az_sign * rf
    out = []
    for x in np.linspace(-2.0, 2.0, 9):
        top, _ = cam.project(np.array([[x, yfar, 0.0]]))
        zs = -np.linspace(0, d_max, 241)
        P = np.c_[np.full_like(zs, x), np.full_like(zs, yfar), zs]
        uv, _ = cam.project(P)
        vals = map_coordinates(gray, [uv[:, 1], uv[:, 0]], order=3)
        out.append(vals)
    prof = np.mean(out, 0)
    return zs, prof


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--calib", default=str(HERE / "results" / "p1_calibration.json"))
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    gray = cv2.cvtColor(cv2.imread(str(P1)), cv2.COLOR_BGR2GRAY).astype(np.float32)
    cam, s = load_cam(a.calib)
    rf = s["shape_mm"]["rf"]
    res = {}
    for z0 in (0.0, -0.5, -1.0, -1.5):
        rect, xs = rectify(gray, cam, z0)
        cv2.imwrite(str(OUT / f"face_rect_z{z0:+.1f}.png"), np.clip(rect, 0, 255).astype(np.uint8))
        pos, w, prof, sm = stripes(rect, xs)
        if len(pos) >= 3:
            i = np.arange(len(pos))
            A = np.c_[i, np.ones_like(i)]
            (pitch, x0), *_ = np.linalg.lstsq(A, pos, rcond=None)
            fitres = pos - (pitch * i + x0)
            center = x0 + pitch * (len(pos) - 1) / 2
        else:
            pitch = center = np.nan
            fitres = np.array([np.nan])
        h = hole(rect, xs)
        res[f"z{z0:+.1f}"] = dict(n_stripes=int(len(pos)), positions_mm=[round(float(v), 3) for v in pos],
                                  pitch_mm=round(float(pitch), 4), pattern_center_x_mm=round(float(center), 3),
                                  pitch_fit_rms_mm=round(float(np.sqrt(np.nanmean(fitres ** 2))), 4),
                                  stripe_fwhm_mm=round(float(np.median(w)), 3) if len(w) else None, hole=h)
    zs, prof = far_wall_depth(gray, cam, rf, az_sign=1 if s["camera"]["azimuth_deg"] > -90 and s["camera"]["azimuth_deg"] < 90 else -1)
    res["far_wall_profile"] = dict(z_mm=[round(float(v), 3) for v in zs[::6]], gray=[round(float(v), 1) for v in prof[::6]])
    (HERE / "results" / "p1_face.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({k: (v if k != "far_wall_profile" else "...") for k, v in res.items()}, indent=1))


if __name__ == "__main__":
    main()
