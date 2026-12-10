#!/usr/bin/env python3
"""Where along the top is the DB-9? For each unit in db9_views.json: fit a pinhole camera (focal length and
pose free, principal point at the image center) to the unit's display corners and key centers, then
back-project the two jack-post tops onto the DB-9's mid-plane (y = 13.35) and report their x, height and
spacing (the D-sub standard spacing is 24.99, a check on the fit). Where the DC jack's opening is visible it is
back-projected onto the top face (drawn at x = 41.10, a check on the pose), and a pose-free estimate is added:
the jack and the posts lie on one line along x at nearly the same depth, so the post spacing (24.99) scales the
jack-to-connector distance directly (exact for a frontal view; a few tenths of a mm off at 20 degrees).

  python db9_check.py db9_views.json db9_check.json [--images <folder with the photos>]

With --images, a view that has a "silhouette" entry is also fitted the way _validate.py fits a reference photo
(keypoints plus the housing's silhouette; focal length, pose and principal point free) and the posts and jack
are back-projected with that camera too.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import _mc  # noqa: E402
from _validate import fit_view, keypoints_3d, load_model  # noqa: E402


def back_project(v: dict, K, R, C) -> dict:
    """Post tops onto the connector's mid-plane y = DB9_Y; the jack's opening onto the top face z = H."""
    pts = {}
    for side in ("post_left", "post_right"):
        ray = R.T @ np.linalg.solve(K, [*v[side], 1.0])
        pts[side] = C + (_mc.DB9_Y - C[1]) / ray[1] * ray
    if "jack" in v:
        ray = R.T @ np.linalg.solve(K, [*v["jack"], 1.0])
        pts["jack"] = C + (_mc.H - C[2]) / ray[2] * ray
    return pts


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--images")]
    images = None
    if "--images" in sys.argv:
        i = sys.argv.index("--images")
        images = Path(sys.argv[i + 1])
        args = [a for a in sys.argv[1:] if a not in ("--images", sys.argv[i + 1])]
    M = load_model(Path(__file__).resolve().parents[1] / "_mc.py") if images else None
    views = json.loads(Path(args[0]).read_text())["views"]
    P3 = keypoints_3d(_mc)
    out = []
    for v in views:
        W, H = v["image_px"]
        names = [n for n in v["kp"] if n in P3]
        X = np.array([P3[n] for n in names])
        X[:, 1] = 0.0                       # key centers sit 0.1 in front of the face: treat as one plane
        x = np.array([v["kp"][n] for n in names], float)
        best = None
        for f in np.geomspace(0.5 * W, 30 * W, 200):
            K = np.array([[f, 0, W / 2], [0, f, H / 2], [0, 0, 1]])
            try:                            # the keypoints are near-planar (front face): IPPE
                ok, rv, tv = cv2.solvePnP(X, x, K, None, flags=cv2.SOLVEPNP_IPPE)
            except cv2.error:
                continue
            if not ok:
                continue
            rv, tv = cv2.solvePnPRefineLM(X, x, K, None, rv, tv)
            e = np.sqrt(np.mean(np.sum((cv2.projectPoints(X, rv, tv, K, None)[0].reshape(-1, 2) - x) ** 2, 1)))
            if best is None or e < best[0] - 1e-6:
                best = (e, f, rv, tv)
        e, f, rv, tv = best
        K = np.array([[f, 0, W / 2], [0, f, H / 2], [0, 0, 1]])
        R, _ = cv2.Rodrigues(rv)
        C = (-R.T @ tv).ravel()
        pts = back_project(v, K, R, C)
        xl, xr = pts["post_left"][0], pts["post_right"][0]
        r = {"id": v["id"], "f_px": round(float(f), 0), "kp_rms_px": round(float(e), 2), "n_kp": len(names),
             "post_x": [round(float(xl), 2), round(float(xr), 2)], "db9_center_x": round(float((xl + xr) / 2), 2),
             "post_spacing": round(float(xr - xl), 2), "post_top_z": [round(float(pts["post_left"][2]), 2), round(float(pts["post_right"][2]), 2)],
             "camera_mm": [round(float(c), 1) for c in C]}
        if "jack" in v:
            ul, ur, uj = v["post_left"][0], v["post_right"][0], v["jack"][0]
            r["jack_xy"] = [round(float(pts["jack"][0]), 2), round(float(pts["jack"][1]), 2)]
            r["db9_center_x_from_jack_ratio"] = round(float(_mc.DC_JACK[0] + _mc.DB9_POST_PITCH * ((ul + ur) / 2 - uj) / (ur - ul)), 2)
        if images and "silhouette" in v:
            cfg = dict(v["silhouette"], id=v["id"], kp=v["kp"])
            fr = fit_view(M, cfg, images, None)
            fs, (cx, cy) = fr["f_px"], fr["principal_point_px"]
            Ks = np.array([[fs, 0, cx], [0, fs, cy], [0, 0, 1.0]])
            Rs, _ = cv2.Rodrigues(np.array(fr["camera"]["rvec"]))
            Cs = (-Rs.T @ np.array(fr["camera"]["tvec_mm"])).ravel()
            ps = back_project(v, Ks, Rs, Cs)
            sl, sr = ps["post_left"][0], ps["post_right"][0]
            r["silhouette_fit"] = {"f_px": fs, "principal_point_px": [cx, cy], "kp_rms_px": fr["kp_rms_px"],
                                   "sil_rms_px": fr["sil_rms_px"], "iou_housing": fr["iou"],
                                   "db9_center_x": round(float((sl + sr) / 2), 2), "post_spacing": round(float(sr - sl), 2),
                                   "jack_xy": [round(float(c), 2) for c in ps["jack"][:2]] if "jack" in ps else None}
        out.append(r)
        print(json.dumps(r))
    if len(args) > 1:
        Path(args[1]).write_text(json.dumps({"about": "output of db9_check.py " + " ".join(sys.argv[1:]).replace(str(images), "<photos>")
                                             if images else "output of db9_check.py " + args[0], "results": out}, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
