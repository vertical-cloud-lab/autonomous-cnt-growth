#!/usr/bin/env python3
"""Full calibration of HeatWave's 102746 photo (P1): outline both ways plus interior edges.

Builds on p1_sil.py (outline segmentation, convex-hull outline model) and p1_fit.py (sub-pixel Canny edges, ICP
association). Residuals, all in pixels:
  1. every observed outline point to the model outline (signed),
  2. a fixed number of points spread along the model outline to the observed outline (so a model part with no
     observed outline near it, such as an over-long lead, costs),
  3. interior edges by point-to-tangent ICP: the rim's Ø1.00 in. top circle (its front half is the crease between
     the rim top and the side wall, which pins the view elevation against the button thickness) and the field
     circle at the rim top (radius free),
  4. weak priors from drawing D1 where the photo cannot separate two parameters (the leads' length against their
     y position), each stated in the output.

    python recon/p1_calib.py [--f-profile] [--pp-grid] [--prior-yl]

Writes recon/results/p1_calibration.json; overlays to /tmp/hw102746/p1 (not committed: they contain the photo).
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
from scipy.spatial import cKDTree
from shapely.geometry import LineString, MultiPoint
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).resolve().parent))
from p1_geom import Camera, Shape, R_OD, feature_points, visible_params  # noqa: E402
import p1_sil as S  # noqa: E402
import p1_fit as F  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = Path("/tmp/hw102746/p1")
RES = HERE / "results"

NAMES = ["t", "rs", "ls", "rc", "xl", "yl", "rl", "ll_nx", "ll_px", "rf", "tilt_nx", "tilt_px"]
INIT = dict(t=7.62, rs=3.175, ls=25.4, rc=0.5, xl=9.652, yl=-3.861, rl=0.533, ll_nx=31.75, ll_px=31.75, rf=10.668,
            tilt_nx=0.0, tilt_px=0.0)
BOUNDS = dict(t=(4, 12), rs=(2, 5), ls=(10, 45), rc=(0.0, 2.5), xl=(6, 12.5), yl=(-12, 12), rl=(0.2, 1.2),
              ll_nx=(15, 60), ll_px=(15, 60), rf=(8, 12.3), tilt_nx=(-6, 6), tilt_px=(-6, 6))
INTERIOR = ["rim_top", "field_top"]
N_MODEL = 700  # samples along the model outline


def unpack(x):
    return {n: float(v) for n, v in zip(NAMES, x[7:])}


def cam_of(x, cx, cy):
    return Camera(rvec=x[0:3], tvec=x[3:6], f=x[6], cx=cx, cy=cy)


def shape_of(p):
    return Shape(t=p["t"], rf=p["rf"], d=1.0, rs=p["rs"], ls=p["ls"], xl=p["xl"], yl=p["yl"], rl=p["rl"],
                 ll=0.5 * (p["ll_nx"] + p["ll_px"]))


def solids(p):
    t, rs, ls, rc = p["t"], p["rs"], p["ls"], min(max(p["rc"], 0.0), 0.95 * p["rs"])
    C = S.circle_pts
    out = {"button": [C(0, 0, 0.0, R_OD, 180), C(0, 0, -t, R_OD, 180)]}
    rings = [C(0, 0, -t, rs)]
    for th in np.linspace(0, np.pi / 2, 5):
        rings.append(C(0, 0, -t - ls + rc - rc * np.sin(th), rs - rc + rc * np.cos(th)))
    out["stem"] = rings
    for sx, kl, kt in ((1, "ll_px", "tilt_px"), (-1, "ll_nx", "tilt_nx")):
        x0 = sx * p["xl"]
        out[f"lead{'+' if sx > 0 else '-'}x"] = [C(x0, p["yl"], -t, p["rl"], 24),
                                                  C(x0 + sx * p[kt], p["yl"], -t - p[kl], p["rl"], 24)]
    return out


def model_outline(cam, p):
    polys = {k: MultiPoint(np.vstack([cam.project(r)[0] for r in rings])).convex_hull for k, rings in solids(p).items()}
    return unary_union(list(polys.values())), polys


def outline_residuals(cam, p, pts, obs_line):
    poly, _ = model_outline(cam, p)
    d = shapely.distance(shapely.points(pts), poly.boundary)
    inside = shapely.contains_xy(poly, pts[:, 0], pts[:, 1])
    r1 = np.where(inside, -d, d)
    b = poly.boundary
    if b.geom_type == "MultiLineString":
        b = max(b.geoms, key=lambda g: g.length)
    s = np.linspace(0, 1, N_MODEL, endpoint=False)
    mp = shapely.line_interpolate_point(b, s, normalized=True)
    r2 = shapely.distance(mp, obs_line)
    return r1, r2


def edge_residuals(cam, p, pairs, epts, enrm):
    shp = shape_of(p)
    out = []
    for k, (prm, ie) in pairs.items():
        P, T = feature_points(shp, cam.C, k, prm)
        uv, _ = cam.project(P)
        out.append(np.einsum("ij,ij->i", uv - epts[ie], enrm[ie]))
    return np.concatenate(out) if out else np.zeros(0)


def all_residuals(x, cx, cy, pts, obs_line, pairs, epts, enrm, prior):
    cam, p = cam_of(x, cx, cy), unpack(x)
    r1, r2 = outline_residuals(cam, p, pts, obs_line)
    r3 = edge_residuals(cam, p, pairs, epts, enrm)
    pr = [(p[n] - mu) / sd for n, (mu, sd) in prior.items()]
    return np.r_[r1, r2, r3, np.array(pr, float)]


def interior_pairs(cam, p, epts, enrm, tree, tau):
    shp = shape_of(p)
    C = cam.C
    cands = {}
    for k in INTERIOR:
        prm = visible_params(shp, C, k)
        P, T = feature_points(shp, C, k, prm)
        uv, _ = cam.project(P)
        uv2, _ = cam.project(P + 0.05 * T)
        tt = uv2 - uv
        tt /= np.linalg.norm(tt, axis=1, keepdims=True) + 1e-12
        cands[k] = (prm, uv, np.c_[-tt[:, 1], tt[:, 0]])
    return F.associate(cands, epts, enrm, tree, tau, cos_min=0.8)


def solve(x0, cx, cy, pts, obs_line, epts, enrm, prior, fix_f=None, taus=(4, 3, 2.5, 2, 2), verbose=False):
    tree = cKDTree(epts)
    lo = np.r_[np.full(6, -np.inf), 150, [BOUNDS[n][0] for n in NAMES]]
    hi = np.r_[np.full(6, np.inf), 60000, [BOUNDS[n][1] for n in NAMES]]
    x = np.clip(x0.copy(), lo + 1e-9, hi - 1e-9)
    if fix_f:
        x[6] = fix_f
        lo[6], hi[6] = fix_f * (1 - 1e-9), fix_f * (1 + 1e-9)
    res = pairs = None
    for tau in taus:
        pairs = interior_pairs(cam_of(x, cx, cy), unpack(x), epts, enrm, tree, tau)
        res = least_squares(all_residuals, x, args=(cx, cy, pts, obs_line, pairs, epts, enrm, prior), loss="soft_l1",
                            f_scale=0.5, bounds=(lo, hi), x_scale="jac", max_nfev=600)
        x = res.x
        if verbose:
            print(f"   tau {tau}: pairs {sum(len(v[0]) for v in pairs.values())}, cost {res.cost:.2f}, f {x[6]:.0f}")
    return res, pairs


def summarize(res, cx, cy, pts, obs_line, pairs, epts, enrm, nprior):
    cam, p = cam_of(res.x, cx, cy), unpack(res.x)
    r1, r2 = outline_residuals(cam, p, pts, obs_line)
    er = {}
    shp = shape_of(p)
    for k, (prm, ie) in pairs.items():
        P, _ = feature_points(shp, cam.C, k, prm)
        uv, _ = cam.project(P)
        rr = np.einsum("ij,ij->i", uv - epts[ie], enrm[ie])
        er[k] = dict(n=int(len(rr)), rms_px=round(float(np.sqrt(np.mean(rr ** 2))), 3))
    # covariance of the parameters (Gauss-Newton at the solution, residual variance from the data residuals)
    J = res.jac
    m = len(res.fun) - nprior
    s2 = float(np.sum(res.fun[:m] ** 2) / max(1, m - J.shape[1]))
    cov = np.linalg.pinv(J.T @ J) * s2
    sd = np.sqrt(np.clip(np.diag(cov), 0, None))
    return dict(camera=S.describe(cam), f_sd_px=round(float(sd[6]), 1),
                shape_mm={n: round(p[n], 3) for n in NAMES},
                shape_sd_mm={n: round(float(sd[7 + i]), 3) for i, n in enumerate(NAMES)},
                outline_rms_px=round(float(np.sqrt(np.mean(r1 ** 2))), 3),
                model_to_outline_rms_px=round(float(np.sqrt(np.mean(r2 ** 2))), 3),
                interior_edges=er, cost=round(float(res.cost), 3))


def setup():
    color = S.load()
    H, W = color.shape[:2]
    pts, obj = S.outline(color)
    obs_line = LineString(np.vstack([pts, pts[:1]]))
    gray = cv2.cvtColor(color, cv2.COLOR_BGR2GRAY).astype(np.float32)
    epts, enrm, _ = F.edges(gray)
    return color, obj, pts, obs_line, epts, enrm, (W - 1) / 2, (H - 1) / 2


def overlay(color, cam, p, path):
    U = S.UP
    img = cv2.resize(color, None, fx=U, fy=U, interpolation=cv2.INTER_CUBIC)
    _, polys = model_outline(cam, p)
    for g in polys.values():
        xy = (np.asarray(g.exterior.coords) + 0.5) * U - 0.5
        cv2.polylines(img, [np.round(xy).astype(np.int32)], True, (0, 0, 255), 1)
    for z, r, col in ((0.0, R_OD, (255, 0, 0)), (-p["t"], R_OD, (255, 128, 0)), (0.0, p["rf"], (0, 160, 0))):
        uv = cam.project(S.circle_pts(0, 0, z, r, 360))[0]
        cv2.polylines(img, [np.round((uv + 0.5) * U - 0.5).astype(np.int32)], True, col, 1)
    cv2.imwrite(str(path), img)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--f-profile", action="store_true")
    ap.add_argument("--prior-yl", action="store_true", help="hold the lead y at the drawing's instead of its length")
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    RES.mkdir(parents=True, exist_ok=True)
    color, obj, pts, obs_line, epts, enrm, cx, cy = setup()
    prior = {"rc": (0.5, 1.0)}
    if a.prior_yl:
        prior["yl"] = (-3.861, 0.5)
    else:
        prior.update(ll_nx=(31.75, 2.0), ll_px=(31.75, 2.0))
    best = None
    for f0 in (1450.0, 1650.0, 1850.0):
        for az in (-6.0, 6.0, 174.0, 186.0):
            el = 40.0
            amaj = (pts[:, 0].max() - pts[:, 0].min()) / 2
            u0 = (pts[:, 0].max() + pts[:, 0].min()) / 2
            b = amaj * np.sin(np.radians(el))
            rvec, tvec = S.camera_init(el, az, f0, f0 * R_OD / amaj, (u0, pts[:, 1].min() + b), cx, cy)
            yl0 = -3.861 if abs(az) < 90 else 3.861
            init = dict(INIT, yl=yl0 if not a.prior_yl else -3.861)
            x0 = np.r_[rvec, tvec, f0, [init[n] for n in NAMES]]
            res, pairs = solve(x0, cx, cy, pts, obs_line, epts, enrm, prior, verbose=a.verbose)
            s = summarize(res, cx, cy, pts, obs_line, pairs, epts, enrm, len(prior))
            print(f"f0 {f0:.0f} az0 {az:+.0f}: cost {s['cost']:.2f} f {s['camera']['f_px']:.0f} el {s['camera']['elevation_deg']}"
                  f" az {s['camera']['azimuth_deg']} outline {s['outline_rms_px']}/{s['model_to_outline_rms_px']} "
                  f"edges { {k: v['rms_px'] for k, v in s['interior_edges'].items()} } shape {s['shape_mm']}")
            if best is None or s["cost"] < best[0]:
                best = (s["cost"], res, pairs, s)
    _, res, pairs, s = best
    cam, p = cam_of(res.x, cx, cy), unpack(res.x)
    j, _ = S.iou(cam, p | {"ll_nx": p["ll_nx"], "ll_px": p["ll_px"]}, obj) if False else (None, None)
    overlay(color, cam, p, OUT / "p1_calib_overlay.png")
    np.save(OUT / ("p1_calib_x_prior_yl.npy" if a.prior_yl else "p1_calib_x.npy"), res.x)
    s["priors"] = {k: list(v) for k, v in prior.items()}
    s["principal_point_note"] = "fixed at the crop center; see --pp-grid in p1_measure.py for the sensitivity"
    name = "p1_calibration_prior_yl.json" if a.prior_yl else "p1_calibration.json"
    (RES / name).write_text(json.dumps(s, indent=1))
    print("BEST", json.dumps(s, indent=1))
    if a.f_profile:
        prof = []
        for ff in (1000, 1200, 1400, 1600, 1800, 2000, 2400, 3000, 4000, 6000):
            r2, pr2 = solve(res.x, cx, cy, pts, obs_line, epts, enrm, prior, fix_f=ff, taus=(2.5, 2, 2))
            s2 = summarize(r2, cx, cy, pts, obs_line, pr2, epts, enrm, len(prior))
            prof.append(dict(f_px=ff, cost=s2["cost"], t=s2["shape_mm"]["t"], el=s2["camera"]["elevation_deg"],
                             D=s2["camera"]["distance_mm"]))
            print("profile", prof[-1])
        (RES / "p1_f_profile.json").write_text(json.dumps(prof, indent=1))


if __name__ == "__main__":
    main()
