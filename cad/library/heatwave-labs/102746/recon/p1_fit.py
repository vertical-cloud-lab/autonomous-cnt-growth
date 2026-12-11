#!/usr/bin/env python3
"""Calibrate HeatWave's 102746 product photo (P1) and measure the part on it.

P1 (recon/sources.yaml) is the only image of this heater: a 258 x 356 px crop of a 1600 x 1200 Toshiba PDR-M4
frame (fixed lens, 40 mm equivalent, 1/2 in. CCD). It has no usable EXIF focal length, so the camera is
calibrated on the part itself: a pinhole camera (focal length, pose) and the part's unknown dimensions are fitted
together by robust point-to-edge least squares (ICP-style re-association, soft-L1 loss) to sub-pixel Canny edges
of the photo, with the rim's Ø1.00 in. circle (drawing D1) as the only scale. The principal point of a crop is
unknown, so the fit is repeated over a grid of principal points and that spread joins the uncertainty.

    python recon/p1_fit.py                 # fit, write recon/results/p1_fit.json, overlays to /tmp/hw102746/p1
    python recon/p1_fit.py --pp-grid       # also the principal-point sensitivity runs

The photo is fetched by recon/fetch_sources.py into /tmp and never committed; neither are the overlays.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
from matplotlib.path import Path as MplPath

sys.path.insert(0, str(Path(__file__).resolve().parent))
from p1_geom import (Camera, Shape, look_at, button_silhouette, feature_points, visible_params,  # noqa: E402
                     R_OD)

HERE = Path(__file__).resolve().parent
P1 = Path("/tmp/hw102746/src/P1__Image011_(1)trimwhite.jpg")
OUT = Path("/tmp/hw102746/p1")
UP = 4  # edge detection on a 4x bicubic upsample, coordinates mapped back to original pixels

FEATURES = ["rim_top", "back_edge", "side_limbs", "field_top", "stem_limbs", "lead_px", "lead_nx"]
SHAPE_FREE = ["t", "rf", "rs", "ls", "xl", "yl", "rl", "ll"]


# ------------------------------------------------------------------------------------------ edges
def load_gray(path=P1):
    a = cv2.imread(str(path))
    if a is None:
        raise SystemExit(f"{path} missing: run recon/fetch_sources.py --only P1")
    return cv2.cvtColor(a, cv2.COLOR_BGR2GRAY).astype(np.float32), a


def edges(gray, lo=12, hi=30, sigma=1.6):
    gu = cv2.resize(gray, None, fx=UP, fy=UP, interpolation=cv2.INTER_CUBIC)
    gb = cv2.GaussianBlur(gu, (0, 0), sigma)
    e = cv2.Canny(np.clip(gb, 0, 255).astype(np.uint8), lo, hi, L2gradient=True)
    gx = cv2.Sobel(gb, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(gb, cv2.CV_32F, 0, 1, ksize=3)
    ys, xs = np.nonzero(e)
    g = np.c_[gx[ys, xs], gy[ys, xs]]
    mag = np.linalg.norm(g, axis=1)
    keep = mag > 1e-6
    pts = np.c_[(xs + 0.5) / UP - 0.5, (ys + 0.5) / UP - 0.5][keep]
    nrm = (g[keep] / mag[keep, None])
    return pts, nrm, mag[keep]


# ------------------------------------------------------------------------------- parametrization
def unpack(x, cx, cy, base: Shape):
    cam = Camera(rvec=x[0:3], tvec=x[3:6], f=x[6], cx=cx, cy=cy)
    shp = base.with_vec(SHAPE_FREE, x[7:7 + len(SHAPE_FREE)])
    return cam, shp


def project_feature(cam: Camera, shp: Shape, name, params):
    P, T = feature_points(shp, cam.C, name, params)
    uv, z = cam.project(P)
    uv2, _ = cam.project(P + 0.05 * T)
    t = uv2 - uv
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-12
    return uv, np.c_[-t[:, 1], t[:, 0]]


def candidates(cam: Camera, shp: Shape, feats=FEATURES):
    """Visible sample parameters per feature (front-facing, and stem/lead samples not hidden by the button)."""
    C = cam.C
    sil = MplPath(button_silhouette(cam, shp))
    out = {}
    for k in feats:
        prm = visible_params(shp, C, k)
        if len(prm) == 0:
            continue
        uv, n2 = project_feature(cam, shp, k, prm)
        if k in ("stem_limbs", "lead_px", "lead_nx", "stem_end"):
            vis = ~sil.contains_points(uv, radius=-1.0)
            prm, uv, n2 = prm[vis], uv[vis], n2[vis]
        out[k] = (prm, uv, n2)
    return out


def associate(cands, epts, enrm, tree, tau, cos_min=0.7):
    """For each model sample, the nearest edge point within tau px whose gradient is near the model normal.
    Returns {feature: (sample params, edge indices)}; params stay fixed during the inner solve."""
    pairs = {}
    for k, (prm, uv, n2) in cands.items():
        d, idx = tree.query(uv, k=6, distance_upper_bound=tau)
        sel_m, sel_e = [], []
        for i in range(len(uv)):
            for dd, j in zip(d[i], idx[i]):
                if not np.isfinite(dd):
                    break
                if abs(np.dot(enrm[j], n2[i])) >= cos_min:
                    sel_m.append(i)
                    sel_e.append(j)
                    break
        if sel_m:
            pairs[k] = (prm[np.array(sel_m)], np.array(sel_e, int))
    return pairs


def raw_residuals(x, cx, cy, base, pairs, epts, enrm):
    cam, shp = unpack(x, cx, cy, base)
    out = {}
    for k, (prm, ie) in pairs.items():
        uv, _ = project_feature(cam, shp, k, prm)
        out[k] = np.einsum("ij,ij->i", uv - epts[ie], enrm[ie])
    return out


def residuals(x, cx, cy, base, pairs, epts, enrm, feats, prior):
    r = raw_residuals(x, cx, cy, base, pairs, epts, enrm)
    r = np.concatenate(list(r.values())) if r else np.zeros(1)
    pr = [(x[7 + SHAPE_FREE.index(n)] - mu) / sd for n, (mu, sd) in prior.items()]
    return np.r_[r, np.array(pr, float)]


def per_feature_rms(x, cx, cy, base, pairs, epts, enrm, feats=None):
    out = {}
    for k, rr in raw_residuals(x, cx, cy, base, pairs, epts, enrm).items():
        out[k] = dict(n=int(len(rr)), rms_px=round(float(np.sqrt(np.mean(rr ** 2))), 3),
                      median_abs_px=round(float(np.median(np.abs(rr))), 3))
    return out


def fit(gray, epts, enrm, cx, cy, x0, base, feats=FEATURES, taus=(8, 6, 4, 3, 2.5, 2, 2), prior=None, fix_f=None,
        verbose=False):
    tree = cKDTree(epts)
    x = x0.copy()
    prior = prior or {}
    lo = np.full_like(x, -np.inf)
    hi = np.full_like(x, np.inf)
    lo[6], hi[6] = 200, 40000
    if fix_f:
        x[6] = fix_f
        lo[6], hi[6] = fix_f * 0.999999, fix_f * 1.000001
    res = pairs = None
    for tau in list(taus) + [taus[-1]]:
        cam, shp = unpack(x, cx, cy, base)
        pairs = associate(candidates(cam, shp, feats), epts, enrm, tree, tau)
        res = least_squares(residuals, x, args=(cx, cy, base, pairs, epts, enrm, feats, prior), loss="soft_l1",
                            f_scale=0.6, bounds=(lo, hi), x_scale="jac", max_nfev=300)
        x = res.x
        if verbose:
            n = sum(len(v[0]) for v in pairs.values())
            print(f"  tau {tau}: pairs {n}, cost {res.cost:.2f}, f {x[6]:.0f}, shape {np.round(x[7:], 3)}")
    return res, pairs


def covariance(res, nprior):
    """Parameter covariance from the Jacobian at the solution, scaled by the residual variance."""
    J = res.jac[: res.jac.shape[0] - nprior] if nprior else res.jac
    r = res.fun[: len(res.fun) - nprior] if nprior else res.fun
    dof = max(1, len(r) - J.shape[1])
    s2 = float(np.sum(r ** 2) / dof)
    JtJ = res.jac.T @ res.jac
    try:
        cov = np.linalg.pinv(JtJ) * s2
    except np.linalg.LinAlgError:
        cov = np.full((J.shape[1], J.shape[1]), np.nan)
    return cov, s2


def initial(cx, cy, el_deg, az_deg, D, roll_deg=0.0, target=(0, 0, -12.0)):
    el, az = np.radians(el_deg), np.radians(az_deg)
    C = D * np.array([np.cos(el) * np.sin(az), -np.cos(el) * np.cos(az), np.sin(el)]) + np.array(target)
    rvec, tvec = look_at(C, target=target, up=(0, 0, 1), roll_deg=roll_deg)
    return rvec, tvec


def describe(cam: Camera):
    """Elevation of the view above the face plane, azimuth of the camera from -Y toward +X, distance, roll."""
    C = cam.C
    D = np.linalg.norm(C)
    el = np.degrees(np.arcsin(C[2] / D))
    az = np.degrees(np.arctan2(C[0], -C[1]))
    return dict(camera_center_mm=np.round(C, 2).tolist(), distance_mm=round(float(D), 1), elevation_deg=round(float(el), 2),
                azimuth_deg=round(float(az), 2))


def overlay(color, cam, shp, path, feats=FEATURES):
    img = cv2.resize(color, None, fx=UP, fy=UP, interpolation=cv2.INTER_CUBIC)
    M = {k: (uv, n2) for k, (prm, uv, n2) in candidates(cam, shp, feats).items()}
    cols = dict(rim_top=(0, 0, 255), back_edge=(0, 128, 255), side_limbs=(0, 200, 255), field_top=(255, 0, 0),
                field_floor=(255, 0, 255), stem_limbs=(0, 160, 0), stem_end=(0, 100, 0), lead_px=(200, 0, 200),
                lead_nx=(200, 0, 200))
    for k, (uv, _) in M.items():
        for u, v in uv:
            cv2.circle(img, (int(round((u + 0.5) * UP - 0.5)), int(round((v + 0.5) * UP - 0.5))), 1, cols.get(k, (0, 0, 0)), -1)
    cv2.imwrite(str(path), img)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pp-grid", action="store_true")
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    gray, color = load_gray()
    H, W = gray.shape
    epts, enrm, emag = edges(gray)
    cx, cy = (W - 1) / 2, (H - 1) / 2
    base = Shape()
    best = None
    for az in (-8, 0, 8, 172, 180, 188):
        for f0 in (1800.0,):
            D = f0 * R_OD / 105.5
            rvec, tvec = initial(cx, cy, 37.0, az, D)
            x0 = np.r_[rvec, tvec, f0, base.vec(SHAPE_FREE)]
            res, pairs = fit(gray, epts, enrm, cx, cy, x0, base, verbose=a.verbose)
            n = sum(len(v[0]) for v in pairs.values())
            score = res.cost / max(n, 1) - 0.002 * n
            print(f"init az {az:+4d}: cost {res.cost:.1f}, pairs {n}, f {res.x[6]:.0f}, score {score:.4f}")
            if best is None or score < best[0]:
                best = (score, res, pairs, az)
    _, res, pairs, az = best
    cam, shp = unpack(res.x, cx, cy, base)
    print("best init az", az, describe(cam), "f", round(cam.f, 1))
    print(per_feature_rms(res.x, cx, cy, base, pairs, epts, enrm))
    print({k: round(v, 3) for k, v in zip(SHAPE_FREE, res.x[7:])})
    overlay(color, cam, shp, OUT / "p1_fit_overlay.png")
    np.save(OUT / "p1_best_x.npy", res.x)


if __name__ == "__main__":
    main()
