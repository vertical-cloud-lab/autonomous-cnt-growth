"""Smaller features of the head measured in P1 by back-projection onto known planes (final scale).

P1's camera and the head's shape come from joint_fit.py; the scale k from scale_from_hangdowns.py. Each
feature below is a handful of pixel picks (read off LSD segments and 4x grid views of the photo, which is not
committed) intersected with the plane the feature lies on:

* corner holes and clamp-block footprints: the plate's top face, Z = T;
* clamp-block heights: the vertical line through a back-projected bottom corner;
* connector faces: a plane X = -W/2 - L (L, the connectors' stand-off from the left face, estimated);
* NW10 port: its flange's 30 mm OD gives its depth along the ray (ISO 2861).

    python measure_p1.py        # writes results/p1_features.json
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from fitlib import Cam

HERE = Path(__file__).resolve().parent
J = json.loads((HERE / "results" / "joint_disbal.json").read_text())
SC = json.loads((HERE / "results" / "scale.json").read_text())
K = SC["k"]
C = J["P1_camera"]
CAM = Cam(C["f"], C["cx"], C["cy"], C["rvec"], np.array(C["tvec"]) * K)
P = SC["head"]
W, D, T = P["W"], P["D"], P["T"]

PICKS = {  # full-resolution pixels in P1 (x, y)
    "hole_back_left": {"left": (1123.3, 534.2), "right": (1153.3, 534.2), "top": (1138.3, 528.3), "bottom": (1138.3, 540.0)},
    "hole_front_left": {"left": (1246.3, 659.4), "right": (1279.5, 659.4), "top": (1262.9, 652.5), "bottom": (1262.9, 666.3)},
    "block_front_left": {"bottom": [(1338.0, 651.0), (1389.5, 658.0), (1413.0, 632.0)],
                         "top": [(1337.5, 613.0), (1390.5, 620.5), (1416.5, 589.0)]},
    "block_right": {"bottom": [(1769.0, 585.0), (1830.0, 593.0), (1848.0, 592.0)],
                    "top": [(1769.0, 547.0), (1818.0, 534.0), (1850.0, 539.0)]},
    "block_back_left": {"bottom": [(1173.3, 498.3), (1228.0, 500.0)], "top": [(1173.3, 461.7), (1228.0, 464.0)]},
    # face centers from measure_connectors.py (ellipse fits; the first eye picks, (1035.0, 566.0) and (1082.0, 618.0),
    # sat 3 to 5 px toward the barrels); top and bottom are the first column picks, kept for fit_connector_standoff.py
    # (their diameter is superseded: two points on one column of the obliquely seen face plane differ in Y too)
    "connector_back": {"center": (1029.42, 569.15), "top": (1035.0, 532.5), "bottom": (1035.0, 600.0)},
    "connector_front": {"center": (1078.51, 621.85), "top": (1082.0, 582.5), "bottom": (1082.0, 653.8)},
    # the flange's right side is hidden behind the right fitting: width = 2 x (tube axis - left extreme)
    "nw10_flange": {"center": (1568.75, 794.0), "width_px": 129.5, "tube_limbs_x": (1540.0, 1597.5),
                    "flange_front_top_y": 812.0, "flange_front_bottom_y": 825.0, "tube_top_y": 720.0},
}
# mm from the left face to the connectors' front face. The silhouette cannot separate it (fit_connector_standoff.py:
# IoU flat from 6 to 20 mm, the faces slide along their rays); 13 mm bodies must sit inside the 18.93 mm plate
# (9.8 to 14.3 mm with the fitted face centers), centering both on the plate's mid-thickness gives 12.0, and the
# flanges, where each axis meets the plate's face, read 12.1 and 12.9 (measure_connectors.py): 12.0 +- 1.0.
CONNECTOR_STANDOFF = 12.0


def on_plane(uv, n, d0):
    return CAM.backproject_plane(uv, np.asarray(n, float), d0)


def height_above(uv_bottom_3d, uv_top):
    """Height of a vertical edge: intersect the ray through uv_top with the vertical line through a 3D point."""
    c, r = CAM.center(), CAM.ray(uv_top)
    p = uv_bottom_3d
    # closest approach between the ray c + s r and the vertical line p + t z
    z = np.array([0.0, 0.0, 1.0])
    A = np.array([[r @ r, -(r @ z)], [r @ z, -(z @ z)]])
    b = np.array([(p - c) @ r, (p - c) @ z])
    s, t = np.linalg.solve(A, b)
    return t


def main():
    out = {"k": K, "frame": "head frame (origin at the plate's underside center, +Z up)"}
    top = ([0, 0, 1.0], T)
    for name in ("hole_back_left", "hole_front_left"):
        pk = PICKS[name]
        Lp, Rp = on_plane(pk["left"], *top), on_plane(pk["right"], *top)
        Tp, Bp = on_plane(pk["top"], *top), on_plane(pk["bottom"], *top)
        center = (Lp + Rp + Tp + Bp) / 4
        dia = float(np.mean([np.linalg.norm(Rp - Lp), np.linalg.norm(Bp - Tp)]))
        out[name] = {"center": center[:2].round(2).tolist(), "diameter": round(dia, 2),
                     "from_corner": [round(float(W / 2 - abs(center[0])), 2), round(float(D / 2 - abs(center[1])), 2)]}
    for name in ("block_front_left", "block_right", "block_back_left"):
        pk = PICKS[name]
        bots = [on_plane(u, *top) for u in pk["bottom"]]
        hs = [height_above(b, u) for b, u in zip(bots, pk["top"])]
        edges = [float(np.linalg.norm(bots[i + 1] - bots[i])) for i in range(len(bots) - 1)]
        dirs = [float(np.degrees(np.arctan2(*(bots[i + 1] - bots[i])[1::-1]))) for i in range(len(bots) - 1)]
        cen = np.mean(bots, axis=0)
        out[name] = {"bottom_corners": [b[:2].round(2).tolist() for b in bots], "edge_lengths": [round(e, 2) for e in edges],
                     "edge_directions_deg": [round(d, 1) for d in dirs], "height": round(float(np.mean(hs)), 2),
                     "radius_from_cover_axis": round(float(np.hypot(cen[0] - P["xc"], cen[1] - P["yc"])), 2),
                     "azimuth_about_cover_axis_deg": round(float(np.degrees(np.arctan2(cen[1] - P["yc"], cen[0] - P["xc"]))), 1)}
    xface = -W / 2 - CONNECTOR_STANDOFF
    for name in ("connector_back", "connector_front"):
        pk = PICKS[name]
        cpt = on_plane(pk["center"], [1.0, 0, 0], xface)
        tp, bp = on_plane(pk["top"], [1.0, 0, 0], xface), on_plane(pk["bottom"], [1.0, 0, 0], xface)
        out[name] = {"axis_y": round(float(cpt[1]), 2), "axis_z": round(float(cpt[2]), 2),
                     "face_diameter": round(float(np.linalg.norm(tp - bp)), 2), "standoff_assumed": CONNECTOR_STANDOFF}
    pk = PICKS["nw10_flange"]
    depth = CAM.f * 30.0 / pk["width_px"]
    d_cam = np.array([(pk["center"][0] - CAM.cx) / CAM.f, (pk["center"][1] - CAM.cy) / CAM.f, 1.0]) * depth
    V = CAM.R.T @ (d_cam - CAM.tvec)
    out["nw10_flange_top_center"] = V.round(2).tolist()
    s = CAM.f / depth  # px per mm at the flange
    out["nw10_tube_od"] = round(float((pk["tube_limbs_x"][1] - pk["tube_limbs_x"][0]) / s), 2)
    # thickness of the flange's cylindrical rim: vertical image extent at the front over px/mm x cos(elevation)
    elev = np.arcsin(abs(CAM.ray(pk["center"])[2]))
    out["nw10_rim_thickness"] = round(float((pk["flange_front_bottom_y"] - pk["flange_front_top_y"]) / (s * np.cos(elev))), 2)
    for k, v in out.items():
        print(k, v)
    (HERE / "results" / "p1_features.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
