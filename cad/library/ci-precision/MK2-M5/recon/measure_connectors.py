"""The two connector faces in P1, fitted as ellipses whose shape the calibrated camera predicts (vision env).

The first reading (measure_p1.py) took each face's center by eye, and its diameter from a top and a bottom pick on
one image column. Both were biased. The face is seen 74 deg off its normal, so its image is a narrow tilted ellipse
(about 21 x 66 px). The eye picks sat 3 to 5 px toward the barrel, where the face's dark insert merges with the
barrel's shadowed side. Two points on one image column of that obliquely seen plane also differ in Y, which
inflated the diameter.

Here the dark insert's left boundary is fitted with the projection of a circle on the face plane X = -W/2 - L, with
its center and radius free and its shape from the camera. That boundary is clean against the coupling ring's bright
rim. The outer rim's diameter is its top-to-bottom image extent, read on 10x zooms, over the extent the camera
predicts per mm. The standoff L then follows from the mounting: both 13 mm bodies must sit inside the 18.93 mm
plate (L 10.0 to 13.5), and centering both on its mid-thickness gives the value. The flanges check it: each axis
meets the plate's face where the photo shows the flange, for L about 12 +- 1.

    python measure_connectors.py SRC_ROOT      # writes results/connectors.json"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import cv2
import numpy as np
from scipy.optimize import brentq, least_squares

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import measure_p1 as M  # noqa: E402

W, T = 169.67, 18.93
BODY_R = 6.5                     # the bodies behind the faces (build.py), which must sit inside the plate
BOXES = {"connector_back": (1012, 525, 1052, 610), "connector_front": (1060, 575, 1100, 662)}   # P1 px
START = {"connector_back": (43.07, 9.71), "connector_front": (9.61, 9.22)}                      # first reading
# the first eye picks of the face centers (P1 px); measure_p1.py now holds this script's fit
FIRST_READING_PX = {"connector_back": (1035.0, 566.0), "connector_front": (1082.0, 618.0)}
INSERT_Y_EXTENT_PX = {"connector_back": (537.5, 599.5), "connector_front": (589.5, 653.0)}   # 10x zooms, +-1 px
RIM_Y_EXTENT_PX = {"connector_back": (533.0, 602.0), "connector_front": (584.5, 656.5)}        # 10x zooms, +-1 px
FLANGE_X_PX = {"connector_back": 1080.8, "connector_front": 1134.2}   # where each barrel meets its flange, +-4 px
THRESHOLDS = (60, 80, 100)


def face_points(g, box, thr):
    x0, y0, x1, y1 = box
    pts = []
    for y in range(y0, y1):
        row = g[y, x0:x1]
        idx = np.nonzero(row < thr)[0]
        if len(idx) == 0 or idx[0] == 0:
            continue
        i = idx[0]
        pts.append((x0 + i - 1 + (row[i - 1] - thr) / (row[i - 1] - row[i]), y))
    return np.array(pts)


def circle_uv(center3, r, n=360):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return M.CAM.project(np.array([center3 + [0.0, r * np.cos(a), r * np.sin(a)] for a in t]))


def fit_faces(g, L0):
    """Each face's center, its insert radius fixed by the insert's top-to-bottom extent (read on 10x zooms) over the
    extent the camera predicts per mm; only rows inside the insert are used (the left boundary there is clean)."""
    out = {}
    for n in BOXES:
        y, z = START[n]
        c3 = np.array([-W / 2 - L0, y, z])
        per_mm = float(np.ptp(circle_uv(c3, 1.0)[:, 1])) / 2.0
        t0, t1 = INSERT_Y_EXTENT_PX[n]
        r = (t1 - t0) / per_mm / 2.0
        fits = []
        for thr in THRESHOLDS:
            pts = face_points(g, BOXES[n], thr)
            pts = pts[(pts[:, 1] > t0 + 3) & (pts[:, 1] < t1 - 3)]

            def res(q):
                c = M.on_plane(q, [1.0, 0, 0], -W / 2 - L0)
                uv = circle_uv(c, r)
                left = uv[uv[:, 0] < M.CAM.project(c[None])[0][0]]
                return np.sqrt(((pts[:, None, :] - left[None, :, :]) ** 2).sum(-1)).min(1)
            sol = least_squares(res, M.CAM.project(c3[None])[0], loss="soft_l1", f_scale=1.0)
            fits.append({"threshold": thr, "center_px": [round(float(v), 2) for v in sol.x],
                         "rms_px": round(float(np.sqrt(np.mean(sol.fun ** 2))), 2), "n": int(len(pts))})
        cs = np.array([f["center_px"] for f in fits])
        out[n] = {"center_px": [round(float(v), 2) for v in np.median(cs, axis=0)],
                  "center_sd_px": [round(float(v), 2) for v in cs.std(axis=0)], "insert_radius": round(r, 3), "fits": fits}
    return out


def main(argv):
    src = Path(argv[0])
    g = cv2.cvtColor(cv2.imread(str(src / "live/img/2018_04_RM-kit-pic-1.jpg")), cv2.COLOR_BGR2GRAY).astype(float)
    res = {}
    L0 = 11.6
    for _ in range(2):                      # the shape depends weakly on L: refit once at the found L
        fit = fit_faces(g, L0)
        for name in BOXES:
            res[name] = {"fit": fit[name], "center_sd_px": fit[name]["center_sd_px"]}

        def axis(name, L):
            return M.on_plane(res[name]["fit"]["center_px"], [1.0, 0, 0], -W / 2 - L)
        L0 = brentq(lambda L: np.mean([axis(n, L)[2] for n in BOXES]) - T / 2, 0.0, 30.0)
    inside = [L for L in np.arange(5.0, 20.0, 0.05) if all(BODY_R <= axis(n, L)[2] <= T - BODY_R for n in BOXES)]
    out = {"standoff": round(float(L0), 2), "standoff_range_bodies_inside_plate": [round(min(inside), 2), round(max(inside), 2)],
           "standoff_sd": round((max(inside) - min(inside)) / 2, 2)}
    for name in BOXES:
        a = axis(name, L0)
        c3 = np.array([-W / 2 - L0, a[1], a[2]])
        uv = circle_uv(c3, 1.0)
        per_mm = float(np.ptp(uv[:, 1])) / 2.0            # image y extent per mm of diameter
        y0, y1 = RIM_Y_EXTENT_PX[name]
        flange_uv = M.CAM.project(np.array([[-W / 2, a[1], a[2]]]))[0]
        dLdx = float(np.linalg.norm(M.CAM.project(np.array([[-W / 2 - 1.0, a[1], a[2]]]))[0] - flange_uv))
        out[name] = {"axis_y": round(float(a[1]), 2), "axis_z": round(float(a[2]), 2),
                     "face_center_px": res[name]["fit"]["center_px"], "face_center_sd_px": res[name]["center_sd_px"],
                     "first_reading_center_px": list(FIRST_READING_PX[name]),
                     "insert_diameter": round(2 * res[name]["fit"]["insert_radius"], 2),
                     "outer_diameter": round((y1 - y0) / per_mm, 2),
                     "flange_x_px_predicted": round(float(flange_uv[0]), 1), "flange_x_px_seen": FLANGE_X_PX[name],
                     "standoff_from_flange": round(float(L0 + (FLANGE_X_PX[name] - flange_uv[0]) / dLdx), 2),
}
    out["fits_by_threshold"] = {n: res[n]["fit"]["fits"] for n in BOXES}
    out["axis_spacing"] = round(float(np.hypot(out["connector_back"]["axis_y"] - out["connector_front"]["axis_y"],
                                               out["connector_back"]["axis_z"] - out["connector_front"]["axis_z"])), 2)
    out["outer_diameter_mean"] = round((out["connector_back"]["outer_diameter"] + out["connector_front"]["outer_diameter"]) / 2, 2)
    (HERE / "results/connectors.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
