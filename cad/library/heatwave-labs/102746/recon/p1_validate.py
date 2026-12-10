#!/usr/bin/env python3
"""Validate the finished CAD (build.py) against HeatWave's product photo P1, at the camera fitted in recon/.

For the photo-2000 variant (and, for contrast, the -01 as drawn): the CAD is meshed, projected through the reference
camera (recon/results/p1_calibration.json) and rasterized at 4x, then compared with
  - the photo's outline mask (classical, p1_sil.outline) and SAM 2.1's mask (p1_segment.py): IoU overall and per part,
    and the signed distance of every observed outline point to the CAD's silhouette (RMS, 95th percentile);
  - the photo's edges (sub-pixel Canny): the rim's top circle and the field circle, point-to-edge along the normal;
  - the runs: each run's projected wire top against the darkest point across it in the photo (sub-pixel);
  - the center hole: the CAD's bore against the blob measured on the rectified floor.
Side-by-sides (photo | our render at the same camera | outline overlay) go to /tmp/hw102746/p1 only.

    python recon/p1_validate.py

Writes recon/results/p1_validation.json.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
PART = HERE.parent
sys.path.insert(0, str(HERE))
import p1_fit as F  # noqa: E402
import p1_rectify as RX  # noqa: E402
import p1_sil as S  # noqa: E402

OUT = Path("/tmp/hw102746/p1")
UP = S.UP


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, PART / file)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


B = _load("hw102746", "build.py")


def project_mesh_mask(cam, parts, shape4, tol=0.02):
    """Rasterize the projected triangles of every part at 4x; returns the union and the per-part masks."""
    out = {}
    for n, d in parts.items():
        m = np.zeros(shape4, np.uint8)
        ang = 0.45 if n == "heater_leads" else 0.15
        for v in d["shape"].vals():
            for sol in (v.Solids() if hasattr(v, "Solids") and v.Solids() else [v]):
                vs, ts = sol.tessellate(tol, ang)
                P = np.array([(q.x, q.y, q.z) for q in vs])
                uv, _ = cam.project(P)
                q = np.round(((uv + 0.5) * UP - 0.5) * 16).astype(np.int32)
                for tri in q[np.array(ts, int)]:   # one at a time: fillPoly on many overlapping polygons is even-odd
                    cv2.fillConvexPoly(m, tri, 1, lineType=cv2.LINE_8, shift=4)
        out[n] = m.astype(bool)
    union = np.zeros(shape4, bool)
    for v in out.values():
        union |= v
    return union, out


def iou(a, b):
    return float((a & b).sum() / max(1, (a | b).sum()))


def signed_outline(pts, model4):
    """Signed distance (px, original scale) from each observed outline point to the model silhouette's boundary:
    positive outside the model."""
    cs, _ = cv2.findContours(model4.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    bp = (np.vstack([c.reshape(-1, 2) for c in cs]).astype(float) + 0.5) / UP - 0.5
    d = cKDTree(bp).query(pts)[0]
    q = np.round((pts + 0.5) * UP - 0.5).astype(int)
    q[:, 0] = np.clip(q[:, 0], 0, model4.shape[1] - 1)
    q[:, 1] = np.clip(q[:, 1], 0, model4.shape[0] - 1)
    inside = model4[q[:, 1], q[:, 0]]
    return np.where(inside, -d, d)


def stats(r):
    r = np.asarray(r, float)
    if len(r) == 0:
        return dict(n=0)
    return dict(n=int(len(r)), rms_px=round(float(np.sqrt(np.mean(r ** 2))), 3), mean_px=round(float(np.mean(r)), 3),
                p95_abs_px=round(float(np.percentile(np.abs(r), 95)), 3), max_abs_px=round(float(np.max(np.abs(r))), 3))


def circle_edge_residuals(cam, z, radius, epts, enrm, tree, front_only=False, tau=3.0):
    """Point-to-edge distances (along the edge normal) of a projected circle's samples, normal-compatible edges only."""
    th = np.linspace(0, 2 * np.pi, 720, endpoint=False)
    P = np.c_[radius * np.cos(th), radius * np.sin(th), np.full_like(th, z)]
    uv, _ = cam.project(P)
    uv2, _ = cam.project(P + 0.05 * np.c_[-np.sin(th), np.cos(th), np.zeros_like(th)])
    t = uv2 - uv
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    nrm = np.c_[-t[:, 1], t[:, 0]]
    if front_only:   # the near half (toward the camera): the crease between the rim top and the side
        keep = P[:, 1] < 0
        uv, nrm = uv[keep], nrm[keep]
    res = []
    for p, n in zip(uv, nrm):
        idx = tree.query_ball_point(p, tau)
        best = None
        for i in idx:
            if abs(np.dot(enrm[i], n)) < 0.8:
                continue
            dist = np.dot(epts[i] - p, n)
            if best is None or abs(dist) < abs(best):
                best = dist
        if best is not None:
            res.append(best)
    return np.array(res)


def run_residuals(gray, cam, dash):
    """For each run: sample its projected wire top; across it (image normal) find the darkest point within +-4 px
    (sub-pixel parabola); residual = offset along the normal. Samples kept off the near wall's shadow and the bore."""
    d, p = B.spec(dash)
    z = B.levels(dash, p)
    ztop = z["wire"] + B.mm(p.wire_d) / 2
    out, allr = [], []
    for r in B.run_ends(dash, p):
        x, ch = r["x"], r["chord"]
        ys = np.linspace(-ch + 2.2, ch - 0.6, 40)
        ys = ys[(np.hypot(x, ys) > 2.2)]
        if len(ys) < 3:
            continue
        P = np.c_[np.full_like(ys, x), ys, np.full_like(ys, ztop)]
        uv, _ = cam.project(P)
        uv2, _ = cam.project(P + np.array([0, 0.05, 0]))
        t = uv2 - uv
        t /= np.linalg.norm(t, axis=1, keepdims=True)
        n = np.c_[-t[:, 1], t[:, 0]]
        rr = []
        for pt, nn in zip(uv, n):
            s = np.linspace(-4, 4, 81)
            q = pt + s[:, None] * nn
            g = map_coordinates(gray, [q[:, 1], q[:, 0]], order=3)
            k = int(np.argmin(g))
            if 0 < k < len(s) - 1:
                a, b_, c = g[k - 1], g[k], g[k + 1]
                den = a - 2 * b_ + c
                off = 0.5 * (a - c) / den if den > 0 else 0.0
                rr.append(s[k] + off * (s[1] - s[0]))
        rr = np.array(rr)
        out.append(dict(x_mm=round(x, 3), **stats(rr)))
        allr += list(rr)
    return stats(allr), out


def side_by_side(color, render, model4, path):
    """Photo | our render at the same camera | the photo with the CAD's silhouette outline (red). /tmp only."""
    H, W = color.shape[:2]
    big = cv2.resize(color, (W * UP, H * UP), interpolation=cv2.INTER_CUBIC)
    rnd = cv2.cvtColor(np.asarray(render), cv2.COLOR_RGB2BGR)
    rnd = cv2.resize(rnd, (W * UP, H * UP), interpolation=cv2.INTER_AREA)
    ov = big.copy()
    cs, _ = cv2.findContours(model4.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(ov, cs, -1, (0, 0, 255), 1)
    cv2.imwrite(str(path), np.hstack([big, rnd, ov]))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    color = S.load()
    H, W = color.shape[:2]
    gray = cv2.cvtColor(color, cv2.COLOR_BGR2GRAY).astype(np.float32)
    pts, obs4 = S.outline(color)
    obs4 = obs4.astype(bool)
    sam_f = OUT / "sam2_mask.npy"
    sam = np.load(sam_f) if sam_f.exists() else None
    sam4 = cv2.resize(sam.astype(np.uint8), (W * UP, H * UP), interpolation=cv2.INTER_NEAREST).astype(bool) if sam is not None else None
    cam, calib = RX.load_cam(HERE / "results" / "p1_calibration.json")
    epts, enrm, _ = F.edges(gray)
    tree = cKDTree(epts)
    render_mod = _load("hw102746_render", "render.py")
    res = dict(camera=dict(source="recon/results/p1_calibration.json (reference solution)", f_px=calib["camera"]["f_px"],
                           principal_point_px=calib["camera"]["principal_point_px"],
                           elevation_deg=calib["camera"]["elevation_deg"], azimuth_deg=calib["camera"]["azimuth_deg"],
                           distance_mm=calib["camera"]["distance_mm"], image_px=[W, H]),
               note=("The photo is the only view of the part (no second view exists), so each number here is for this one "
                     "reference view. Pixels are the photo's own (258 x 356)."))
    for dash in ("photo-2000", "-01"):
        parts = B.heater(dash, detail="full")
        model4, pm = project_mesh_mask(cam, parts, obs4.shape)
        r = dict(iou_vs_outline_mask=round(iou(model4, obs4), 4))
        if sam4 is not None:
            r["iou_vs_sam2_mask"] = round(iou(model4, sam4), 4)
        so = signed_outline(pts, model4)
        r["outline_signed_distance"] = stats(so)
        # per part: IoU inside each part's own box (stem and leads with the button's area removed)
        per = {}
        body4 = pm["heater_body"]
        ys_, xs_ = np.nonzero(body4)
        # the stem: body pixels below the button's lowest projected back-edge point
        d_, p_ = B.spec(dash)
        t = B.mm(d_.body_t)
        th = np.linspace(0, 2 * np.pi, 360)
        back = cam.project(np.c_[B.mm(p_.od) / 2 * np.cos(th), B.mm(p_.od) / 2 * np.sin(th), np.full_like(th, -t)])[0]
        v_cut = int(np.ceil((back[:, 1].max() + 0.5) * UP - 0.5))
        regions = {"button": (slice(0, v_cut), slice(None)), "stem_below_button": (slice(v_cut, None), slice(None))}
        lead_zone = cv2.dilate(pm["heater_leads"].astype(np.uint8), np.ones((4 * UP + 1, 4 * UP + 1), np.uint8)).astype(bool)
        for name, (sv, sh) in regions.items():
            # leave the leads and 4 px around them out of both masks (the leads are scored on their own)
            keep = ~(lead_zone[sv, sh] & ~body4[sv, sh])
            a, b = model4[sv, sh] & keep, obs4[sv, sh] & keep
            if name == "stem_below_button":
                # drop the leads' columns from the stem region
                lead_cols = np.where(pm["heater_leads"].any(0))[0]
                m = np.ones(a.shape[1], bool)
                m[lead_cols] = False
                a, b = a[:, m], b[:, m]
            per[name] = round(iou(a, b), 4)
        lm = pm["heater_leads"]
        lab_n, lab = cv2.connectedComponents((lm & ~body4).astype(np.uint8))
        for k in range(1, lab_n):
            comp = lab == k
            ys2, xs2 = np.nonzero(comp)
            box = np.zeros_like(comp)
            box[max(0, ys2.min() - 8):ys2.max() + 9, max(0, xs2.min() - 8):xs2.max() + 9] = True
            box &= ~body4
            side = "lead_+x" if xs2.mean() > obs4.shape[1] / 2 else "lead_-x"
            per[side] = round(iou(comp & box, obs4 & box), 4)
        r["iou_per_part"] = per
        # interior features
        rf = B.mm(p_.rim_id) / 2
        r["rim_top_crease_edges"] = stats(circle_edge_residuals(cam, 0.0, B.mm(p_.od) / 2, epts, enrm, tree, front_only=True))
        r["field_circle_edges"] = stats(circle_edge_residuals(cam, 0.0, rf, epts, enrm, tree))
        allr, per_run = run_residuals(gray, cam, dash)
        r["runs"] = dict(all=allr, per_run=per_run, note="projected wire top vs the darkest point across it, within +-4 px")
        # center hole: the bore (photo-2000 opens into the field) against the rectified blob
        face = json.loads((HERE / "results" / "p1_face.json").read_text())
        r["model"] = dict(field_diameter_mm=round(2 * rf, 3), n_runs=p_.n_runs, run_pitch_mm=round(B.mm(p_.run_pitch), 4),
                          thickness_mm=round(t, 3), stem_diameter_mm=round(B.mm(p_.stem_d), 3),
                          stem_length_mm=round(B.mm(d_.stem_len), 3), recess_depth_mm=round(B.mm(p_.recess_depth), 3),
                          bore_open=p_.tc_bore_top is None)
        if dash == "photo-2000":
            pos = np.array(face["floor"]["positions_mm"])
            model_x = np.array(B.run_x(p_))
            r["run_positions_rectified_mm"] = dict(measured=[round(v, 3) for v in pos], model=[round(v, 3) for v in model_x],
                                                   residual_rms_mm=round(float(np.sqrt(np.mean((pos - model_x) ** 2))), 4),
                                                   residual_mean_mm=round(float(np.mean(pos - model_x)), 4))
        render = render_mod.render_at_p1(parts, UP)
        side_by_side(color, render, model4, OUT / f"side_by_side_{dash.strip('-')}.png")
        res[dash] = r
        print(dash, json.dumps({k: v for k, v in r.items() if k not in ("runs", "run_positions_rectified_mm")}, indent=0))
        print(" runs", r["runs"]["all"])
    (HERE / "results" / "p1_validation.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
