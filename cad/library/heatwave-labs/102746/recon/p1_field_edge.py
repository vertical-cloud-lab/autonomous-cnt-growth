#!/usr/bin/env python3
"""Where is the field's rim edge in the photo (P1), side by side? A test of the near-rim residual.

The calibrated camera (p1_calib.py) puts the field circle at the rim top (z = 0) at r = rf. The near-side run ends,
though, reach 0.27-0.51 mm (median 0.36) farther onto the floor than a sharp rim edge on that circle would let them
be seen (section 4 below, from p1_face.json), so the near rim's occluding edge sits farther out than rf. Two
explanations fit that: a chamfer or round on the field's top edge, or a field that is off center toward the camera.
This script measures the rim edge by sector to see which the photo supports, and the run ends run by run.

For a circle of radius r at z = 0, centered on the axis, each of 720 points is projected into the photo and
counts as supported when a Canny edge pixel lies within 1 px along the circle's image normal, with its gradient
within 37 deg of that normal (the same edges and test as p1_fit.py). Support against r, per 50 deg sector
(near = toward the camera, -Y; far = +Y; +X and -X), shows where each side's edge is. A free-center circle fit
(soft-L1, edges within 3 px, unmatched points held at 3 px) gives the center shift that best explains all of them.

    python recon/p1_field_edge.py [--calib recon/results/p1_calibration.json]

Writes recon/results/p1_field_edge.json (numbers only; the photo stays in /tmp, see p1_rectify.py).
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

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p1_fit as F  # noqa: E402
import p1_rectify as RX  # noqa: E402

TH = np.linspace(0, 2 * np.pi, 720, endpoint=False)
SECTORS = {"near (-Y, toward the camera)": (270, 25), "far (+Y)": (90, 25), "+X": (0, 25), "-X": (180, 25)}


class Edges:
    def __init__(self, gray, cam):
        self.pts, self.nrm, _ = F.edges(gray)
        self.tree = cKDTree(self.pts)
        self.cam = cam

    def match(self, x0, y0, r, z=0.0, tau=1.0):
        """Signed distance (px, along the image normal) from each circle point to its nearest matching edge; NaN if none."""
        P = np.c_[x0 + r * np.cos(TH), y0 + r * np.sin(TH), np.full_like(TH, z)]
        uv, _ = self.cam.project(P)
        uv2, _ = self.cam.project(P + 0.05 * np.c_[-np.sin(TH), np.cos(TH), np.zeros_like(TH)])
        t = uv2 - uv
        t /= np.linalg.norm(t, axis=1, keepdims=True)
        n = np.c_[-t[:, 1], t[:, 0]]
        out = np.full(len(TH), np.nan)
        for k in range(len(TH)):
            best = None
            for i in self.tree.query_ball_point(uv[k], tau):
                if abs(np.dot(self.nrm[i], n[k])) < 0.8:
                    continue
                d = float(np.dot(self.pts[i] - uv[k], n[k]))
                if best is None or abs(d) < abs(best):
                    best = d
            if best is not None:
                out[k] = best
        return out


def in_sector(center_deg, half_deg):
    d = (np.degrees(TH) - center_deg + 180) % 360 - 180
    return np.abs(d) <= half_deg


def rms(a):
    a = a[np.isfinite(a)]
    return float(np.sqrt(np.mean(a ** 2))) if len(a) else float("nan")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--calib", default=str(HERE / "results" / "p1_calibration.json"))
    a = ap.parse_args()
    cam, s = RX.load_cam(a.calib)
    rf = float(s["shape_mm"]["rf"])
    gray = cv2.cvtColor(cv2.imread(str(RX.P1)), cv2.COLOR_BGR2GRAY).astype(np.float32)
    E = Edges(gray, cam)
    res = dict(calibration=Path(a.calib).name, rf_mm=round(rf, 3))

    # 1. the calibrated circle: residuals on the near and far halves
    d = E.match(0, 0, rf, tau=3.0)
    near = np.sin(TH) < 0
    res["centered_circle"] = dict(
        n_matched=int(np.isfinite(d).sum()), rms_px=round(rms(d), 3),
        near_mean_px=round(float(np.nanmean(d[near])), 3), far_mean_px=round(float(np.nanmean(d[~near])), 3),
        note="signed along the image normal pointing out of the circle; edges within 3 px")

    # 2. free-center fit
    def f(q):
        r = E.match(*q, tau=3.0)
        return np.where(np.isfinite(r), r, 3.0)
    sol = least_squares(f, np.array([0.0, 0.0, rf]), loss="soft_l1", f_scale=1.0, diff_step=1e-3)
    d2 = E.match(*sol.x, tau=3.0)
    res["free_center_fit"] = dict(center_mm=[round(float(v), 3) for v in sol.x[:2]], r_mm=round(float(sol.x[2]), 3),
                                  n_matched=int(np.isfinite(d2).sum()), rms_px=round(rms(d2), 3))

    # 3. edge support against r, by sector (centered circle, z = 0, edges within 1 px)
    rs = np.round(np.arange(7.80, 9.90, 0.04), 2)
    prof = {k: [] for k in SECTORS}
    for r in rs:
        m = np.isfinite(E.match(0, 0, float(r), tau=1.0))
        for k, (c, h) in SECTORS.items():
            prof[k].append(int((m & in_sector(c, h)).sum()))
    sect = {}
    for k, (c, h) in SECTORS.items():
        p = np.array(prof[k])
        i = int(p.argmax())
        band = rs[p >= 0.5 * p.max()] if p.max() > 0 else []
        sect[k] = dict(points_in_sector=int(in_sector(c, h).sum()), peak_r_mm=float(rs[i]), peak_support=int(p[i]),
                       half_peak_band_mm=[float(band[0]), float(band[-1])] if len(band) else None,
                       support_by_r={f"{r:.2f}": int(n) for r, n in zip(rs, p)})
    res["sectors_z0"] = sect
    face = json.loads((HERE / "results" / "p1_face.json").read_text())
    fw = face["far_wall_profile"]
    res["far_wall_gray"] = dict(rim_top=fw["gray"][0], min=min(fw["gray"]),
                                note="p1_face.json far_wall_profile: the far wall, which faces the camera, darkens "
                                     "smoothly from the rim top to the floor corner, with no step at the top edge")
    res["runs_at_z0_mm"] = dict(outermost=[face["z+0.0"]["positions_mm"][0], face["z+0.0"]["positions_mm"][-1]],
                                stripe_fwhm_mm=face["z+0.0"]["stripe_fwhm_mm"])
    # 4. per run: where a sharp rim edge on the fitted circle would cut the run off on the floor (the line of sight
    #    from the camera over the near rim, down to the floor plane), against where the run is seen to end
    dz = face["floor_depth_mm"]
    C = cam.C
    sc = (C[2] + dz) / C[2]                  # floor point = C + sc * (rim point - C), for a rim point at z = 0
    per_run = []
    for i, run in enumerate(face["floor"]["runs"]):
        x = run["x_mm"]
        c = ((x - C[0]) / sc + C[0]) / rf
        if abs(c) > 1:
            continue
        th = -np.arccos(c)                   # the near side (y < 0)
        yf = C[1] + sc * (rf * np.sin(th) - C[1])
        chord = float(np.sqrt(rf ** 2 - x ** 2))
        sharp = chord - abs(float(yf))
        seen = chord - abs(run["y_bottom_mm"])
        per_run.append(dict(run=i, x_mm=x, sharp_edge_cut_mm=round(sharp, 3), seen_end_inset_mm=round(seen, 3),
                            farther_out_mm=round(sharp - seen, 3)))
    mid = [r for r in per_run if 2 <= r["run"] <= 9]
    fo = np.array([r["farther_out_mm"] for r in mid])
    res["near_run_ends"] = dict(
        floor_depth_mm=dz, per_run=per_run,
        middle_eight=dict(sharp_edge_cut_mm=[min(r["sharp_edge_cut_mm"] for r in mid), max(r["sharp_edge_cut_mm"] for r in mid)],
                          seen_end_inset_median_mm=round(float(np.median([r["seen_end_inset_mm"] for r in mid])), 3),
                          farther_out_median_mm=round(float(np.median(fo)), 3), farther_out_range_mm=[round(float(fo.min()), 3), round(float(fo.max()), 3)]),
        note="the middle eight of 12 runs (index 2-9), the set the docs quote; the outer four are in per_run but not summarized")
    print("near run ends:", res["near_run_ends"]["middle_eight"])
    out = HERE / "results" / "p1_field_edge.json"
    out.write_text(json.dumps(res, indent=1) + "\n")
    for k, v in sect.items():
        print(f"{k:30s} peak r {v['peak_r_mm']:.2f} ({v['peak_support']}/{v['points_in_sector']}), half-peak band {v['half_peak_band_mm']}")
    print("centered:", res["centered_circle"])
    print("free center:", res["free_center_fit"])
    print("wrote", out)


if __name__ == "__main__":
    main()
