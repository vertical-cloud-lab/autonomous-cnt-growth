"""Perspective check of the Z20-10-U on an oblique rear frame: TDK-Lambda UK's Z+ series video at 0:55.0.

The case is white on a white background there, so its sides give no usable silhouette; the rear face, with
its blue rim, is clear and seen off-axis, which bounds the focal length. Three fits:

A. Camera (f and pose) from the four corners of the rear face. A SAM 2.1 mask of the face gives the corners:
   lines fitted to its four sides away from the rounded corners, then intersected. f comes from a focal scan
   with PnP and, independently, from the corners' homography (Zhang's two constraints). Held out: the 14
   connector points, the six RJ-45 points and the two busbar holes 16 mm behind the panel.
B. Camera from 14 connector points (IEC frame, USB housing, LAN blank, ground screws; focal scan with PnP).
   The six RJ-45 points stay out: they were read on each jack's dark area, which takes in the latch notch
   and stops at the contacts along the inner wall, so they sit off the model's opening by design.
C. Camera from the corners and the 14 points together. Held out: the two busbar holes and the RJ-45 points;
   the IoU of the model's rear end against the SAM mask is reported too (the corners are in this fit).

Pinhole camera: principal point at the frame center, square pixels, no distortion. Points are in
recon/photo_points_rear_oblique.json. Writes recon/fit_rear_oblique.json; overlays (which contain the frame)
go to /tmp.

    /tmp/cadvenv/bin/python cad/library/tdk-lambda/Z20-10-U/recon/check_rear_oblique.py [--video-dir /tmp/r15/video]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
PART = HERE.parent
sys.path.insert(0, str(PART.parents[1]))
sys.path.insert(0, str(PART.parent))
import libcad  # noqa: E402
import recon_tools as R  # noqa: E402


def rear_point(m, u, v, d):
    """Rear face (u from the left edge as seen from behind, v up from the body bottom, d behind the panel)."""
    return (m.W / 2 - u, m.D + d, v + m.Z0)


def face_corners(sam):
    """Corners TL, TR, BR, BL of the face: lines fitted to the mask's four sides (middle 76 % of each side)."""
    cs, _ = cv2.findContours(sam.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cs, key=cv2.contourArea).reshape(-1, 2).astype(float)
    eps, q = 2.0, None
    while q is None or len(q) > 4:
        q = cv2.approxPolyDP(c.astype(np.float32).reshape(-1, 1, 2), eps, True).reshape(-1, 2)
        eps += 1.0
    s = q.sum(1); d = q[:, 0] - q[:, 1]
    quad = np.array([q[np.argmin(s)], q[np.argmax(d)], q[np.argmax(s)], q[np.argmin(d)]], float)   # TL TR BR BL
    lines = []
    for i in range(4):
        a, b = quad[i], quad[(i + 1) % 4]
        ab = b - a; L = np.linalg.norm(ab); t = (c - a) @ ab / L ** 2
        dist = np.abs(ab[0] * (c[:, 1] - a[1]) - ab[1] * (c[:, 0] - a[0])) / L
        sel = c[(t > 0.12) & (t < 0.88) & (dist < 8)]
        vx, vy, x0, y0 = cv2.fitLine(sel.astype(np.float32), cv2.DIST_HUBER, 0, 0.01, 0.01).ravel()
        lines.append((np.array([x0, y0]), np.array([vx, vy])))
    out = []
    for i in range(4):   # corner i is where side i-1 meets side i
        (p1, d1), (p2, d2) = lines[i - 1], lines[i]
        A = np.array([d1, -d2]).T
        t = np.linalg.solve(A, p2 - p1)
        out.append(p1 + t[0] * d1)
    return np.array(out)


def focal_scan(obj, img, w, h, lo=0.4, hi=12.0, n=200):
    """PnP at each focal length; returns the best (by RMS) and the range within 0.5 px RMS of it."""
    rows = []
    for f in np.exp(np.linspace(np.log(lo * w), np.log(hi * w), n)):
        K = R.K_of(f, w, h)
        try:
            rv, tv, err = R.pnp(obj, img, K)
        except cv2.error:
            continue
        if tv[2] <= 0:
            continue
        rows.append((float(np.sqrt(np.mean(err ** 2))), float(f), rv, tv, err))
    best = min(rows, key=lambda r: r[0])
    ok = [r[1] for r in rows if r[0] <= best[0] + 0.5]
    return {"rms": best[0], "f": best[1], "f_range": (min(ok), max(ok)), "rvec": best[2], "tvec": best[3],
            "err": best[4], "K": R.K_of(best[1], w, h)}


def project(pts, cam):
    p, _ = cv2.projectPoints(np.asarray(pts, float), cam["rvec"], cam["tvec"], cam["K"], None)
    return p.reshape(-1, 2)


def report(names, obs, pred):
    e = np.linalg.norm(np.asarray(obs, float) - pred, axis=1)
    return {"rms_px": round(float(np.sqrt(np.mean(e ** 2))), 2), "max_px": round(float(e.max()), 2), "n": len(names),
            "per_point_px": {n: round(float(x), 2) for n, x in zip(names, e)},
            "per_point_dxdy_px": {n: [round(float(a), 1), round(float(b), 1)] for n, (a, b) in zip(names, np.asarray(obs) - pred)}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video-dir", default="/tmp/r15/video")
    a = ap.parse_args()
    m = libcad.load_module("tdk-lambda/Z20-10-U")
    P = json.loads((HERE / "photo_points_rear_oblique.json").read_text())
    img = R.frame(Path(a.video_dir) / f"{P['video']}.mp4", P["t_s"])
    h, w = img.shape[:2]
    sam, score = R.sam_mask(cv2.cvtColor(img, cv2.COLOR_BGR2RGB), box=P["sam_box"])
    corners_px = face_corners(sam)
    corners_uv = [(0.0, m.H_BODY), (m.W, m.H_BODY), (m.W, 0.0), (0.0, 0.0)]        # TL TR BR BL as seen
    corners_obj = [rear_point(m, u, v, 0.0) for u, v in corners_uv]
    names = [p[0] for p in P["points"]]
    pts_obj = [rear_point(m, *p[1]) for p in P["points"]]
    pts_px = [p[2] for p in P["points"]]
    ho_names = [p[0] for p in P["held_out"]]
    ho_obj = [rear_point(m, *p[1]) for p in P["held_out"]]
    ho_px = [p[2] for p in P["held_out"]]
    # the RJ-45 jacks' contacts line their inner walls, so their dark openings read about 1.5 mm narrow on that
    # side: their six points are reported apart and never fitted
    ok = [i for i, n in enumerate(names) if not n.startswith("rj45")]
    rj = [i for i, n in enumerate(names) if n.startswith("rj45")]
    b_names = [names[i] for i in ok]; b_obj = [pts_obj[i] for i in ok]; b_px = [pts_px[i] for i in ok]
    rj_names = [names[i] for i in rj]; rj_obj = [pts_obj[i] for i in rj]; rj_px = [pts_px[i] for i in rj]
    out = {"frame": {"url": P["url"], "t_s": P["t_s"], "size_px": [w, h], "unit_in_video": P["unit"]},
           "segmentation": {"method": "SAM 2.1 hiera small, box prompt", "box_px": P["sam_box"], "score": round(score, 3)},
           "face_corners_px": [[round(float(x), 1), round(float(y), 1)] for x, y in corners_px]}

    # A: camera from the four face corners
    Hc, _ = cv2.findHomography(np.array(corners_uv, float), corners_px, 0)
    f_h = R.focal_from_homography(Hc, w / 2, h / 2)
    camA = focal_scan(corners_obj, corners_px, w, h)
    Rm, _ = cv2.Rodrigues(camA["rvec"])
    out["A_corners"] = {
        "intrinsics": {"f_px": round(camA["f"], 1), "f_px_range": [round(x, 1) for x in camA["f_range"]],
                       "f_from_homography_px": round(f_h, 1), "cx": w / 2, "cy": h / 2,
                       "model": "pinhole, square pixels, no distortion"},
        "fit": {"rms_px": round(camA["rms"], 2), "n": 4, "note": "4 points, 6 pose + 1 focal unknowns: almost exact"},
        "camera_position_mm": [round(float(x), 1) for x in (-Rm.T @ camA["tvec"]).ravel()],
        "held_out_connectors": report(b_names, b_px, project(b_obj, camA)),
        "held_out_busbar_holes": report(ho_names, ho_px, project(ho_obj, camA)),
        "held_out_rj45": report(rj_names, rj_px, project(rj_obj, camA)),
    }
    # the busbar holes if the ring seen were 4.2 higher (a screw head's top) or the busbars 1 mm longer or shorter
    def busbar_alternatives(cam):
        alt = {}
        for k, dv, dd in (("hole_4.2_higher", 4.2, 0.0), ("axis_1.0_farther", 0.0, 1.0), ("axis_1.0_nearer", 0.0, -1.0)):
            ob = [rear_point(m, p[1][0], p[1][1] + dv, p[1][2] + dd) for p in P["held_out"]]
            alt[k] = report(ho_names, ho_px, project(ob, cam))["rms_px"]
        return alt
    out["A_corners"]["busbar_alternatives_rms_px"] = busbar_alternatives(camA)

    # B: camera from the 14 connector points away from the RJ-45 jacks
    camB = focal_scan(b_obj, b_px, w, h)
    out["B_connectors"] = {
        "intrinsics": {"f_px": round(camB["f"], 1), "f_px_range": [round(x, 1) for x in camB["f_range"]],
                       "note": "not constrained: the 14 points are nearly coplanar and span 57 x 32 mm"},
        "fit": report(b_names, b_px, project(b_obj, camB)),
        "held_out_rj45": report(rj_names, rj_px, project(rj_obj, camB)),
    }
    # C: camera from the corners and the 14 connector points together; held out: busbar holes and RJ-45 points
    camC = focal_scan(corners_obj + b_obj, list(corners_px) + b_px, w, h)
    V, T = R.tess(m.drawing(), tol=0.1, ang=0.3)
    keep = np.where((V[T][:, :, 1] >= m.D - 1.0).all(axis=1))[0]          # the rear end: face, connectors, busbars
    cad = R.persp_mask(V, T[keep], camC["K"], camC["rvec"], camC["tvec"], w, h)
    x0, y0, x1, y1 = P["sam_box"]
    clip = np.zeros((h, w), bool); clip[y0:y1, x0:x1] = True
    q = R.iou(sam & clip, cad & clip)
    bmean, b95 = R.boundary_dist(sam & clip, cad & clip, 1.0)
    Rm, _ = cv2.Rodrigues(camC["rvec"])
    out["C_corners_and_connectors"] = {
        "intrinsics": {"f_px": round(camC["f"], 1), "f_px_range": [round(x, 1) for x in camC["f_range"]],
                       "cx": w / 2, "cy": h / 2, "model": "pinhole, square pixels, no distortion"},
        "fit": report(["TL", "TR", "BR", "BL"] + b_names, list(corners_px) + b_px, project(corners_obj + b_obj, camC)),
        "camera_position_mm": [round(float(x), 1) for x in (-Rm.T @ camC["tvec"]).ravel()],
        "face_outline": {"iou": round(q, 4), "boundary_mean_px": round(bmean, 2), "boundary_p95_px": round(b95, 2),
                         "note": "the model's rear end (face, connectors, busbars) against the SAM mask; the corners are in the fit"},
        "held_out_busbar_holes": report(ho_names, ho_px, project(ho_obj, camC)),
        "held_out_rj45": report(rj_names, rj_px, project(rj_obj, camC)),
        "busbar_alternatives_rms_px": busbar_alternatives(camC),
    }
    s = float(np.linalg.norm(project([rear_point(m, 0, 41.5, 0), rear_point(m, 70, 41.5, 0)], camC)[1]
                             - project([rear_point(m, 0, 41.5, 0)], camC)[0])) / m.W
    out["scale_px_per_mm_at_panel"] = round(s, 2)

    ov = Path("/tmp/r15/overlays"); ov.mkdir(parents=True, exist_ok=True)
    o = img.copy()
    R.overlay(img, cad & clip, sam & clip, ov / "z_photo_rear_oblique.png")
    for (x, y) in corners_px:
        cv2.circle(o, (int(round(x)), int(round(y))), 4, (0, 255, 0), -1)
    for p_obs, p_pred in zip(pts_px + ho_px, np.r_[project(pts_obj, camC), project(ho_obj, camC)]):
        cv2.circle(o, (int(round(p_obs[0])), int(round(p_obs[1]))), 3, (0, 200, 0), -1)
        cv2.drawMarker(o, (int(round(p_pred[0])), int(round(p_pred[1]))), (0, 0, 255), cv2.MARKER_CROSS, 8, 1)
    cv2.imwrite(str(ov / "z_photo_rear_oblique_points.png"), o)
    (HERE / "fit_rear_oblique.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k not in ("face_corners_px",)}, indent=1)[:3000])


if __name__ == "__main__":
    main()
