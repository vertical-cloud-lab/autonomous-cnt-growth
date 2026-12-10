#!/usr/bin/env python3
"""Gantry frame dimensions from KLA's open render (S1) by back-projection through the fitted S1 camera.

Pixel measurements (S1, 3000 x 2400 px; pixel coordinates only): the frame base's lower edge where it sits on the
isolator platform (white-to-dark transition per column), the frame's left and right silhouettes at the base, the
arch's top edge and its left front edge (white front face to shaded inner wall). The base edge is traced onto the
plane of the isolator top (z = zc + iso_h) and fitted with a circle (the frame's front is an arc in plan); the arch
points are intersected with that arc's vertical cylinder. Two error terms: the half-spread over the cameras given
(leave-one-out refits), and the change when the platform plane moves by its own 1-sigma (zc and iso_h of the first
result), which the cameras do not sample: the base edge is seen at a grazing angle, so the arc's radius is sensitive
to that plane.

    python measure_frame.py fit_result.yaml [more fit results with an S1 camera ...]
"""
import sys
from pathlib import Path

import numpy as np
import yaml
from scipy.optimize import least_squares

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fit_views as fv  # noqa: E402
import model_points as mp  # noqa: E402

BASE = {1360: 1364.5, 1390: 1373.5, 1420: 1379.5, 1470: 1388.5, 1480: 1390.5, 1500: 1392.5, 1530: 1395.5,
        1560: 1398.5, 1570: 1399.5, 1600: 1401.5, 1630: 1402.5, 1660: 1403.5}   # u: v of the base's lower edge
SIL_L, SIL_R = (1341.0, 1362.0), (1824.5, 1405.0)       # silhouettes at the base
ARCH_TOP = [(1470, 1174.0), (1500, 1177.5), (1530, 1180.0)]
ARCH_LEFT = [(1354.5, 1220.0), (1354.5, 1260.0), (1354.5, 1300.0)]


def camera(res):
    rv = res["views"]["S1"]
    return dict(f=rv["f_px"][0], r=np.array(rv["r"]), t=np.array(rv["t"]), cx=rv["cx"], cy=rv["cy"], k1=rv["k1"],
                asp=(rv.get("asp") or [1.0])[0])


def ray(cam, u, v):
    x = (u - cam["cx"]) / cam["f"]; y = (v - cam["cy"]) / (cam["f"] * cam["asp"])
    R = fv.rodrigues(cam["r"]); C = -R.T @ cam["t"]; w = R.T @ np.array([x, y, 1.0])
    return C, w / np.linalg.norm(w)


def on_plane(cam, u, v, n, d):
    C, w = ray(cam, u, v); n = np.asarray(n, float)
    return C + (d - n @ C) / (n @ w) * w


def measure(res, dz=0.0):
    p = dict(mp.START); p.update({k: v[0] for k, v in res["params"].items()})
    cam = camera(res); ztop = p["zc"] + p["iso_h"] + dz
    P = np.array([on_plane(cam, u, v, [0, 0, 1], ztop)[:2] for u, v in BASE.items()])
    sol = least_squares(lambda q: np.hypot(P[:, 0] - q[0], P[:, 1] - q[1]) - q[2], [0, 900, 600])
    xc, yc, R = sol.x

    def cyl(u, v):
        C, w = ray(cam, u, v); d = C[:2] - [xc, yc]; a = w[:2] @ w[:2]; b = 2 * d @ w[:2]; c = d @ d - R * R
        return C + (-b - np.sqrt(b * b - 4 * a * c)) / (2 * a) * w
    xl = on_plane(cam, *SIL_L, [0, 0, 1], ztop); xr = on_plane(cam, *SIL_R, [0, 0, 1], ztop)
    at = np.array([cyl(u, v) for u, v in ARCH_TOP]); al = np.array([cyl(u, v) for u, v in ARCH_LEFT])
    xmid = 0.5 * (xl[0] + xr[0])
    return {"front_arc_center_x": xc, "front_arc_center_y": yc, "front_arc_radius": R,
            "front_y_at_center": yc - np.sqrt(R * R - (xmid - xc) ** 2),
            "base_width": xr[0] - xl[0], "center_x": xmid, "side_y_at_base": 0.5 * (xl[1] + xr[1]),
            "arch_top_z": at[:, 2].mean(), "arch_top_above_platform": at[:, 2].mean() - ztop,
            "arch_width": 2 * (xmid - al[:, 0].mean()), "platform_top_z": ztop}


if __name__ == "__main__":
    res = [yaml.safe_load(open(f)) for f in sys.argv[1:]]
    rows = [measure(r) for r in res]
    sz = float(np.hypot(res[0]["params"]["zc"][1], res[0]["params"]["iso_h"][1]))
    up, dn = measure(res[0], sz), measure(res[0], -sz)
    out = {}
    for k in rows[0]:
        vals = np.array([r[k] for r in rows])
        out[k] = [round(float(vals[0]), 1), round(float(0.5 * np.ptp(vals)), 1), round(float(0.5 * abs(up[k] - dn[k])), 1)]
    print(yaml.safe_dump({"frame_from_S1": out, "note": "[value, half-spread over the cameras given, half the change for the "
                          f"platform plane at +- its 1-sigma ({sz:.1f} mm)]"}, sort_keys=False))
