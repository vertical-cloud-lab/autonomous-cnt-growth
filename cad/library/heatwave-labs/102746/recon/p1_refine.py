#!/usr/bin/env python3
"""Settle which of P1's two calibrations is the reference: the multi-start best (azimuth -7.9 deg, leads at y -8.4 mm
and 27 mm long) or the one every Monte Carlo refit moved to (azimuth -12 deg, leads at y -4.9 mm and 31-32 mm long).

The Monte Carlo restarts its camera with zero roll about the optical axis, and from there it lands in the second
minimum. Both are refined here with identical full settings (every outline point, 700 model-outline samples, the D1
lead-length prior, the crop-center principal point and the default edge map) and compared. A solution only counts if
it is physical: each lead's hole, lead radius included, must lie inside the Ø1.00 in. button with at least 0.25 mm of
wall (the leads leave through the button's back face). The lowest-cost physical solution becomes
recon/results/p1_calibration.json; the other is kept in it under `alternative`, with its cost and why it lost.

    python recon/p1_refine.py
"""
from __future__ import annotations

import json
import multiprocessing as mp
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import LineString

sys.path.insert(0, str(Path(__file__).resolve().parent))
import p1_calib as K  # noqa: E402
import p1_sil as S  # noqa: E402

HERE = Path(__file__).resolve().parent
START = Path("/tmp/hw102746/p1/p1_calib_x.npy")
PRIOR = {"rc": (0.5, 1.0), "ll_nx": (31.75, 2.0), "ll_px": (31.75, 2.0)}


WALL_MIN = 0.25  # mm of alumina outside a lead hole


def physical(shape):
    r = float(np.hypot(shape["xl"], shape["yl"]) + shape["rl"])
    return r <= K.R_OD - WALL_MIN, round(r, 3)


def zero_roll(x, cx, cy):
    """The Monte Carlo's restart: same center, distance, view direction and focal length, roll about the axis zeroed."""
    cam = K.cam_of(x, cx, cy)
    uv0 = cam.project(np.zeros((1, 3)))[0][0]
    D = float(np.linalg.norm(cam.C))
    el = np.degrees(np.arcsin(cam.C[2] / D))
    az = np.degrees(np.arctan2(cam.C[0], -cam.C[1]))
    rvec, tvec = S.camera_init(el, az, x[6], D, uv0, cx, cy)
    x0 = x.copy()
    x0[0:3], x0[3:6] = rvec, tvec
    return x0


def refine(args):
    tag, x0, half = args
    color, obj, pts, obs_line, epts, enrm, cx, cy = K.setup()
    if tag.startswith("C"):
        x0 = zero_roll(x0, cx, cy)
    if half:  # the Monte Carlo's settings, to find where it goes from this start
        K.N_MODEL = 350
        pts = pts[::2]
    res, pairs = K.solve(x0, cx, cy, pts, obs_line, epts, enrm, PRIOR, taus=(3, 2, 2))
    s = K.summarize(res, cx, cy, pts, obs_line, pairs, epts, enrm, len(PRIOR))
    s["priors"] = {k: list(v) for k, v in PRIOR.items()}
    return tag, res.x, s


def main():
    xa = np.load(START)
    ctx = mp.get_context("fork")
    with ctx.Pool(1) as pool:
        _, xc, sc = pool.map(refine, [("C-start", xa, True)])[0]
    print("zero-roll restart, Monte Carlo settings: az", sc["camera"]["azimuth_deg"], "yl", sc["shape_mm"]["yl"])
    with ctx.Pool(2) as pool:
        out = pool.map(refine, [("A", xa, False), ("B", xc, False)])
    sols = {tag: (x, s) for tag, x, s in out}
    for tag, (x, s) in sols.items():
        ok, r = physical(s["shape_mm"])
        s["lead_hole_outer_radius_mm"], s["physical"] = r, ok
        print(tag, "cost", s["cost"], "physical", ok, r, "az", s["camera"]["azimuth_deg"], "el", s["camera"]["elevation_deg"],
              "f", s["camera"]["f_px"], "outline", s["outline_rms_px"], s["model_to_outline_rms_px"],
              {k: v["rms_px"] for k, v in s["interior_edges"].items()}, s["shape_mm"])
    order = sorted(sols, key=lambda t: (not sols[t][1]["physical"], sols[t][1]["cost"]))
    best, other = order[0], order[1]
    xs, s = sols[best]
    so = sols[other][1]
    s["principal_point_note"] = ("fixed at the crop center; recon/p1_mc.py refits with it moved +-150 px and reports the "
                                 "spread")
    why = ("non-physical: its lead holes would reach %.2f mm from the axis, outside the %.2f mm button radius less %.2f mm of "
           "wall" % (so["lead_hole_outer_radius_mm"], K.R_OD, WALL_MIN)) if not so["physical"] else "higher cost"
    s["alternative"] = dict(cost=so["cost"], physical=so["physical"], lead_hole_outer_radius_mm=so["lead_hole_outer_radius_mm"],
                            camera=so["camera"], shape_mm=so["shape_mm"], outline_rms_px=so["outline_rms_px"],
                            model_to_outline_rms_px=so["model_to_outline_rms_px"], interior_edges=so["interior_edges"],
                            note="the other local minimum, refined with identical settings; rejected as " + why)
    (HERE / "results" / "p1_calibration.json").write_text(json.dumps(s, indent=1))
    np.save(START.with_name("p1_ref_x.npy"), xs)
    print("reference:", best, "cost", s["cost"], "| alternative", other, so["cost"], why)


if __name__ == "__main__":
    main()
