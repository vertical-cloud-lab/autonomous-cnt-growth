#!/usr/bin/env python3
"""Uncertainty of everything measured on HeatWave's 102746 photo (P1), by refitting under perturbations.

The Gauss-Newton standard errors of p1_calib.py ignore what dominates here: the unknown principal point of a
cropped photo, the edge detector's settings, and the leads' length/y degeneracy. Each sample redraws those, refits
the camera and shape (from the best solution, three ICP rounds), rectifies the face and re-measures the runs, the
center hole and the far wall. The spread over samples is the reported uncertainty (median and 16-84 % range).

    python recon/p1_mc.py [--n 12] [--seed 0]

Writes recon/results/p1_mc.json.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import cv2
import numpy as np
from shapely.geometry import LineString

sys.path.insert(0, str(Path(__file__).resolve().parent))
import p1_calib as K  # noqa: E402
import p1_fit as F  # noqa: E402
import p1_rectify as RX  # noqa: E402
import p1_sil as S  # noqa: E402

HERE = Path(__file__).resolve().parent


def measure_face(gray, cam, rf):
    """Recess depth from the far wall first, then the runs and the center hole on the floor plane at that depth."""
    out = {}
    depth = RX.floor_depth(gray, cam, rf)
    out["far_wall_corner_depth_mm"] = depth
    rect, xs = RX.rectify(gray, cam, -depth)
    pos, w, _, _ = RX.stripes(rect, xs)
    pos = pos[np.abs(pos) < rf - 0.3]
    if len(pos) >= 3:
        i = np.arange(len(pos))
        (pitch, x0), *_ = np.linalg.lstsq(np.c_[i, np.ones_like(i)], pos, rcond=None)
        out.update(n_runs=int(len(pos)), pitch_mm=float(pitch), pattern_center_mm=float(x0 + pitch * (len(pos) - 1) / 2),
                   outer_run_x_mm=[float(pos[0]), float(pos[-1])],
                   stripe_fwhm_mm=float(np.median(w)) if len(w) else np.nan)
    out["run_angle_deg"] = RX.stripe_angle(rect, xs)
    h = RX.hole(rect, xs, rf)
    if h:
        out["hole_x_mm"], out["hole_y_mm"] = h["center_mm"]
        out["hole_eq_diameter_mm"] = h["equivalent_diameter_mm"]
    h3 = RX.hole(rect, xs, rf, frac=0.3)
    if h3:
        out["hole_eq_diameter_frac03_mm"] = h3["equivalent_diameter_mm"]
    return out


G = {}


def _init(start):
    color = S.load()
    G["H"], G["W"] = color.shape[:2]
    G["gray"] = cv2.cvtColor(color, cv2.COLOR_BGR2GRAY).astype(np.float32)
    G["pts_all"], _ = S.outline(color)
    G["x_best"] = np.load(start)
    K.N_MODEL = 350  # half the model-outline samples of the full calibration, for speed


def one(spec):
    k, dcx, dcy, lo, hi, sig, sub, prior_mode = spec
    H, W, gray, pts_all, x_best = G["H"], G["W"], G["gray"], G["pts_all"], G["x_best"]
    t0 = time.time()
    cx, cy = (W - 1) / 2 + dcx, (H - 1) / 2 + dcy
    epts, enrm, _ = F.edges(gray, lo=lo, hi=hi, sigma=sig)
    pts = pts_all[sub::2]
    obs_line = LineString(np.vstack([pts_all, pts_all[:1]]))
    prior = {"rc": (0.5, 1.0)}
    if prior_mode == "ll":
        prior.update(ll_nx=(31.75, 2.0), ll_px=(31.75, 2.0))
    else:
        prior["yl"] = (-3.861, 0.5)
    # re-aim the starting camera at the shifted principal point so the origin stays where the best fit put it
    x0 = x_best.copy()
    cam_old = K.cam_of(x_best, (W - 1) / 2, (H - 1) / 2)
    uv0 = cam_old.project(np.zeros((1, 3)))[0][0]
    D = float(np.linalg.norm(cam_old.C))
    el = np.degrees(np.arcsin(cam_old.C[2] / D))
    az = np.degrees(np.arctan2(cam_old.C[0], -cam_old.C[1]))
    rvec, tvec = S.camera_init(el, az, x_best[6], D, uv0, cx, cy)
    x0[0:3], x0[3:6] = rvec, tvec
    try:
        res, pairs = K.solve(x0, cx, cy, pts, obs_line, epts, enrm, prior, taus=(3, 2, 2))
    except Exception as ex:  # noqa: BLE001
        print("sample", k, "failed:", ex, flush=True)
        return None
    s = K.summarize(res, cx, cy, pts, obs_line, pairs, epts, enrm, len(prior))
    cam = K.cam_of(res.x, cx, cy)
    face = measure_face(gray, cam, s["shape_mm"]["rf"])
    rec = dict(sample=k, dpp_px=[round(float(dcx), 1), round(float(dcy), 1)], canny=[round(lo, 1), round(hi, 1)],
               sigma=round(sig, 2), prior=prior_mode, f_px=s["camera"]["f_px"], elevation_deg=s["camera"]["elevation_deg"],
               azimuth_deg=s["camera"]["azimuth_deg"], distance_mm=s["camera"]["distance_mm"],
               outline_rms_px=s["outline_rms_px"], model_to_outline_rms_px=s["model_to_outline_rms_px"],
               interior=s["interior_edges"], seconds=round(time.time() - t0, 1),
               camera=dict(rvec=[round(float(v), 6) for v in res.x[0:3]], tvec_mm=[round(float(v), 4) for v in res.x[3:6]],
                           principal_point_px=[round(float(cx), 2), round(float(cy), 2)]), **s["shape_mm"],
               **{k2: (round(v, 4) if isinstance(v, float) else v) for k2, v in face.items()})
    print(f"[{k}] {rec['seconds']:5.0f}s f {rec['f_px']:.0f} el {rec['elevation_deg']:.2f} az {rec['azimuth_deg']:.2f} "
          f"t {rec['t']:.3f} rs {rec['rs']:.3f} ls {rec['ls']:.2f} xl {rec['xl']:.3f} yl {rec['yl']:.2f} rf {rec['rf']:.3f} "
          f"runs {rec.get('n_runs')} pitch {rec.get('pitch_mm', float('nan')):.3f} ang {rec['run_angle_deg']:.1f} "
          f"wall {rec['far_wall_corner_depth_mm']:.2f}", flush=True)
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=12)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--procs", type=int, default=4)
    ap.add_argument("--start", default=str(Path("/tmp/hw102746/p1/p1_calib_x.npy")))
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    specs = []
    for k in range(a.n):
        dcx, dcy = rng.uniform(-150, 150, 2)
        lo = rng.uniform(9, 16)
        hi = lo * rng.uniform(2.0, 3.0)
        sig = rng.uniform(1.2, 2.0)
        specs.append((k, float(dcx), float(dcy), float(lo), float(hi), float(sig), int(rng.integers(0, 2)),
                      "ll" if k % 2 == 0 else "yl"))
    import multiprocessing as mp
    with mp.get_context("fork").Pool(a.procs, initializer=_init, initargs=(a.start,)) as pool:
        samples = [r for r in pool.imap_unordered(one, specs) if r is not None]
    samples.sort(key=lambda r: r["sample"])
    keys = ["f_px", "elevation_deg", "azimuth_deg", "distance_mm", "t", "rs", "ls", "rc", "xl", "yl", "rl", "ll_nx", "ll_px",
            "rf", "tilt_nx", "tilt_px", "n_runs", "pitch_mm", "pattern_center_mm", "stripe_fwhm_mm", "run_angle_deg",
            "hole_x_mm", "hole_y_mm", "hole_eq_diameter_mm", "hole_eq_diameter_frac03_mm", "far_wall_corner_depth_mm", "outline_rms_px",
            "model_to_outline_rms_px"]
    stats = {}
    for key in keys:
        v = np.array([r[key] for r in samples if key in r and r[key] is not None], float)
        v = v[np.isfinite(v)]
        if len(v):
            q = np.percentile(v, [16, 50, 84])
            stats[key] = dict(median=round(float(q[1]), 4), p16=round(float(q[0]), 4), p84=round(float(q[2]), 4),
                              min=round(float(v.min()), 4), max=round(float(v.max()), 4), n=int(len(v)))
    by_prior = {}
    for mode in ("ll", "yl"):
        sub = [r for r in samples if r["prior"] == mode]
        if sub:
            by_prior[mode] = {key: round(float(np.median([r[key] for r in sub])), 4) for key in ("yl", "ll_nx", "ll_px", "azimuth_deg", "run_angle_deg")}
    out = dict(n_samples=len(samples), perturbations="principal point uniform +-150 px about the crop center; Canny low 9-16, "
               "high 2-3x low; edge blur sigma 1.2-2.0 (4x map); every other outline point; lead prior alternating between "
               "length 31.75 +- 2 mm (D1) and y -3.861 +- 0.5 mm (D1)", stats=stats, by_prior=by_prior, samples=samples)
    (HERE / "results" / "p1_mc.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(stats, indent=0)[:3000])


if __name__ == "__main__":
    main()
