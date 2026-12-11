#!/usr/bin/env python3
"""Silhouette calibration of HeatWave's 102746 photo (P1): camera (focal length, pose) and the part's outer
dimensions fitted to the photo's outline.

The outline is segmented by flood-filling the background on a sub-pixel Canny edge map (the photo's background
is pure white). The model outline is the union of the projected solids, each a convex hull of the projections of
its end circles (exact for a cylinder under perspective): the button (Ø1.00 in., the scale), the stem with a
rounded end, and the two leads. Residual: the signed distance of every outline point from the model outline,
soft-L1 loss. The principal point of the crop is unknown; `--pp-grid` refits over a grid of principal points.

    python recon/p1_sil.py [--pp-grid] [--f FIXED_F]

Writes recon/results/p1_silhouette.json; overlays go to /tmp/hw102746/p1 (they contain the photo: not committed).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import cv2
import numpy as np
import shapely
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
from shapely.geometry import MultiPoint
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).resolve().parent))
from p1_geom import Camera, R_OD, look_at  # noqa: E402

HERE = Path(__file__).resolve().parent
P1 = Path("/tmp/hw102746/src/P1__Image011_(1)trimwhite.jpg")
OUT = Path("/tmp/hw102746/p1")
RES = HERE / "results"
UP = 4

# free shape parameters (mm): button thickness, stem radius, stem length below the button, stem-end round,
# lead |x|, lead y, lead radius, lead lengths below the button (left = -x, right = +x)
NAMES = ["t", "rs", "ls", "rc", "xl", "yl", "rl", "ll_nx", "ll_px"]
DRAWING = dict(t=7.62, rs=3.175, ls=25.4, rc=1.0, xl=9.652, yl=-3.861, rl=0.533, ll_nx=31.75, ll_px=31.75)


def load():
    a = cv2.imread(str(P1))
    if a is None:
        raise SystemExit(f"{P1} missing: run recon/fetch_sources.py --only P1")
    return a


def outline(color):
    """Outer contour of the object (original pixel coordinates, sub-pixel from the 4x map) and its mask."""
    g = cv2.cvtColor(color, cv2.COLOR_BGR2GRAY).astype(np.float32)
    gu = cv2.resize(g, None, fx=UP, fy=UP, interpolation=cv2.INTER_CUBIC)
    gb = cv2.GaussianBlur(gu, (0, 0), 1.6)
    e = cv2.Canny(np.clip(gb, 0, 255).astype(np.uint8), 12, 30, L2gradient=True)
    ed = cv2.dilate(e, np.ones((5, 5), np.uint8))
    ff = ed.copy()
    cv2.floodFill(ff, np.zeros((ff.shape[0] + 2, ff.shape[1] + 2), np.uint8), (0, 0), 128)
    obj = (ff != 128).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(obj)
    obj = (lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])).astype(np.uint8)
    obj = cv2.erode(obj, np.ones((5, 5), np.uint8))
    cs, _ = cv2.findContours(obj, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cs, key=len)[:, 0, :].astype(float)
    pts = (c + 0.5) / UP - 0.5
    mask = cv2.resize(obj, (color.shape[1], color.shape[0]), interpolation=cv2.INTER_AREA)
    return pts, obj


def circle_pts(cx, cy, z, r, n=96):
    ph = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return np.c_[cx + r * np.cos(ph), cy + r * np.sin(ph), np.full_like(ph, z)]


def solids(p):
    """Each solid as a list of 3D point rings whose projected convex hull is its silhouette."""
    t, rs, ls, rc = p["t"], p["rs"], p["ls"], p["rc"]
    rc = min(max(rc, 0.0), rs * 0.95)
    out = {"button": [circle_pts(0, 0, 0.0, R_OD, 180), circle_pts(0, 0, -t, R_OD, 180)]}
    rings = [circle_pts(0, 0, -t, rs)]
    for th in np.linspace(0, np.pi / 2, 5):   # quarter-round at the stem end
        rings.append(circle_pts(0, 0, -t - ls + rc - rc * np.sin(th), rs - rc + rc * np.cos(th)))
    out["stem"] = rings
    for sx, key in ((1, "ll_px"), (-1, "ll_nx")):
        x0 = sx * p["xl"]
        out[f"lead{'+' if sx > 0 else '-'}x"] = [circle_pts(x0, p["yl"], -t, p["rl"], 24),
                                                  circle_pts(x0, p["yl"], -t - p[key], p["rl"], 24)]
    return out


def model_outline(cam: Camera, p):
    polys = {}
    for k, rings in solids(p).items():
        uv = np.vstack([cam.project(r)[0] for r in rings])
        polys[k] = MultiPoint(uv).convex_hull
    return unary_union(list(polys.values())), polys


def make_cam(x, cx, cy):
    return Camera(rvec=x[0:3], tvec=x[3:6], f=x[6], cx=cx, cy=cy)


def unpack(x):
    return {n: float(v) for n, v in zip(NAMES, x[7:])}


def resid(x, cx, cy, pts, w, prior):
    cam = make_cam(x, cx, cy)
    poly, _ = model_outline(cam, unpack(x))
    P = shapely.points(pts)
    d = shapely.distance(P, poly.boundary)
    inside = shapely.contains_xy(poly, pts[:, 0], pts[:, 1])
    d = np.where(inside, -d, d)
    pr = [(x[7 + NAMES.index(n)] - mu) / sd for n, (mu, sd) in prior.items()]
    return np.r_[d * w, np.array(pr, float)]


def camera_init(el_deg, az_deg, f, D, uv0, cx, cy, roll_deg=0.0):
    el, az = np.radians(el_deg), np.radians(az_deg)
    C = D * np.array([np.cos(el) * np.sin(az), -np.cos(el) * np.cos(az), np.sin(el)])
    rvec, _ = look_at(C, (0, 0, 0), (0, 0, 1), roll_deg)
    R0 = Rotation.from_rotvec(rvec).as_matrix()
    d = np.array([(uv0[0] - cx) / f, (uv0[1] - cy) / f, 1.0])
    d /= np.linalg.norm(d)
    ez = np.array([0, 0, 1.0])
    ax = np.cross(ez, d)
    ang = np.arcsin(np.clip(np.linalg.norm(ax), -1, 1))
    Q = Rotation.from_rotvec(ax / (np.linalg.norm(ax) + 1e-15) * ang).as_matrix() if ang > 1e-12 else np.eye(3)
    R1 = Q @ R0
    return Rotation.from_matrix(R1).as_rotvec(), -R1 @ C


def describe(cam: Camera):
    C = cam.C
    D = float(np.linalg.norm(C))
    Rm = cam.R
    # roll: angle of the projected +Z axis from image up
    return dict(f_px=round(float(cam.f), 1), principal_point_px=[round(cam.cx, 1), round(cam.cy, 1)],
                camera_center_mm=[round(float(v), 2) for v in C], distance_mm=round(D, 1),
                elevation_deg=round(float(np.degrees(np.arcsin(C[2] / D))), 2),
                azimuth_deg=round(float(np.degrees(np.arctan2(C[0], -C[1]))), 2),
                rvec=[round(float(v), 6) for v in cam.rvec], tvec_mm=[round(float(v), 4) for v in cam.tvec])


def solve(pts, cx, cy, x0, prior, fix_f=None, loss="soft_l1"):
    lo = np.full_like(x0, -np.inf)
    hi = np.full_like(x0, np.inf)
    lo[6], hi[6] = 150, 60000
    if fix_f:
        x0 = x0.copy()
        x0[6] = fix_f
        lo[6], hi[6] = fix_f * (1 - 1e-9), fix_f * (1 + 1e-9)
    i = 7
    for n in NAMES:
        lo[i], hi[i] = (0.05, 60) if n not in ("yl",) else (-12, 12)
        i += 1
    w = np.ones(len(pts))
    return least_squares(resid, x0, args=(cx, cy, pts, w, prior), loss=loss, f_scale=0.5, bounds=(lo, hi),
                         x_scale="jac", max_nfev=2000)


def iou(cam, p, obj_u4):
    poly, _ = model_outline(cam, p)
    H, W = obj_u4.shape
    m = np.zeros((H, W), np.uint8)
    geoms = poly.geoms if hasattr(poly, "geoms") else [poly]
    for g in geoms:
        xy = (np.asarray(g.exterior.coords) + 0.5) * UP - 0.5
        cv2.fillPoly(m, [np.round(xy).astype(np.int32)], 1)
    inter = np.logical_and(m, obj_u4).sum()
    union = np.logical_or(m, obj_u4).sum()
    return float(inter / union), m


def overlay(color, cam, p, path, pts=None):
    img = cv2.resize(color, None, fx=UP, fy=UP, interpolation=cv2.INTER_CUBIC)
    poly, polys = model_outline(cam, p)
    for k, g in polys.items():
        xy = (np.asarray(g.exterior.coords) + 0.5) * UP - 0.5
        cv2.polylines(img, [np.round(xy).astype(np.int32)], True, (0, 0, 255), 1)
    # rim top and back edge ellipses
    for z in (0.0, -p["t"]):
        uv = cam.project(circle_pts(0, 0, z, R_OD, 360))[0]
        cv2.polylines(img, [np.round((uv + 0.5) * UP - 0.5).astype(np.int32)], True, (255, 0, 0), 1)
    if pts is not None:
        for u, v in pts[::3]:
            cv2.circle(img, (int((u + 0.5) * UP - 0.5), int((v + 0.5) * UP - 0.5)), 1, (0, 200, 0), -1)
    cv2.imwrite(str(path), img)


def run(pts, obj, color, cx, cy, fix_f=None, verbose=True, tag="main"):
    best = None
    # rim-top ellipse from the outline: left/right extremes and the top give a, center x and the top
    a = (pts[:, 0].max() - pts[:, 0].min()) / 2
    u0 = (pts[:, 0].max() + pts[:, 0].min()) / 2
    vtop = pts[:, 1].min()
    prior = {"rc": (1.0, 2.0)}
    for f0 in ([fix_f] if fix_f else [700.0, 1800.0, 4000.0]):
        for az in (-6.0, 6.0, 174.0, 186.0):
            el = 39.0
            b = a * np.sin(np.radians(el))
            D = f0 * R_OD / a
            rvec, tvec = camera_init(el, az, f0, D, (u0, vtop + b), cx, cy)
            x0 = np.r_[rvec, tvec, f0, [DRAWING[n] for n in NAMES]]
            try:
                res = solve(pts, cx, cy, x0, prior, fix_f=fix_f)
            except Exception as ex:  # noqa: BLE001
                print("fail", f0, az, ex)
                continue
            r = res.fun[: len(pts)]
            rms = float(np.sqrt(np.mean(r ** 2)))
            if verbose:
                print(f"[{tag}] f0 {f0:6.0f} az0 {az:+6.1f}: rms {rms:.3f} px, f {res.x[6]:.0f}, "
                      f"{ {k: round(v, 3) for k, v in unpack(res.x).items()} }")
            if best is None or rms < best[0]:
                best = (rms, res)
    return best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pp-grid", action="store_true")
    ap.add_argument("--f", type=float)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    RES.mkdir(parents=True, exist_ok=True)
    color = load()
    H, W = color.shape[:2]
    pts, obj = outline(color)
    cx, cy = (W - 1) / 2, (H - 1) / 2
    rms, res = run(pts, obj, color, cx, cy, fix_f=a.f)
    cam = make_cam(res.x, cx, cy)
    p = unpack(res.x)
    j, _ = iou(cam, p, obj)
    print("best:", describe(cam), "rms", round(rms, 3), "IoU", round(j, 4))
    print({k: round(v, 3) for k, v in p.items()})
    overlay(color, cam, p, OUT / "p1_sil_overlay.png", pts)
    np.save(OUT / "p1_sil_x.npy", res.x)
    out = dict(camera=describe(cam), shape_mm={k: round(v, 3) for k, v in p.items()}, outline_rms_px=round(rms, 3),
               iou=round(j, 4), n_outline_points=int(len(pts)))
    (RES / "p1_silhouette.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
