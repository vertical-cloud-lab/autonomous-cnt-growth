"""Rear connector heights on a close rear frame, against the inner rear panel's outline instead of the case outline:
TDK-Lambda UK's Z+ series video at 0:50.0 (the end of the dolly toward the rear panel).

The caption banner hides the case's bottom edge in this frame, but the dark gap between the case rim and the inner
rear panel shows on all four sides. Lines are fitted to that gap (the darkest pixel across each side, 40 samples,
sub-pixel, Huber line fit) and intersected; the panel's drawn outline (u 1.5 to 68.5, v 2.1 to 81.6, as in build.py's
rear plate) maps to those corners by a homography. f comes from the homography (Zhang's two constraints, principal
point at the frame center, square pixels, no distortion) and the pose from PnP on the four corners.

The frame is rectified on the panel plane and the features are measured as in check_photos.py. A feature's face
stands proud of the panel, so seen from above it lands lower on the panel plane; that shift is computed from the
pose and removed. Only features this frame's lighting reads cleanly are kept: the two RJ-45 openings and the red
busbar insulator. The IEC socket's dark area merges with its black frame, the USB-B reads only its orange tongue, and
the beige J1 and J3 headers fall outside the color threshold; those are listed, not measured.

Writes recon/fit_rear_close.json; the rectified overlay (it contains the frame) goes to /tmp.

    /tmp/cadvenv/bin/python cad/library/tdk-lambda/Z20-10-U/recon/check_rear_close.py [--video-dir /tmp/r15/video]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check_photos as CP  # noqa: E402

R, libcad = CP.R, CP.libcad
VIDEO, T_S = "iKamWG-IFc4", 50.0
APPROX = [(407, 51), (890, 51), (857, 567), (417, 567)]     # gap corners TL, TR, BR, BL read off zooms (px)
PANEL = (1.5, 68.5, 2.1, 81.6)                             # inner rear panel outline (u0, u1, v0, v1), build.py rear plate
KEEP = ("rj45_out", "rj45_in", "busbar_insulator_plus")
SKIPPED = {"iec_socket": "dark area merges with the black inlet frame", "usb_shell": "only the orange tongue reads orange",
           "j1": "beige header outside the color threshold in this lighting", "j3": "as j1"}


def gap_points(g, p0, p1, vertical, n=40, half=10, margin=0.12):
    pts = []
    for t in np.linspace(margin, 1 - margin, n):
        x, y = np.asarray(p0, float) + t * (np.asarray(p1, float) - np.asarray(p0, float))
        c = np.arange(int(x if vertical else y) - half, int(x if vertical else y) + half + 1)
        prof = g[int(round(y)), c] if vertical else g[c, int(round(x))]
        k = int(np.argmin(prof))
        if 2 <= k <= len(c) - 3:
            a, b, d = prof[k - 1], prof[k], prof[k + 1]
            off = 0.5 * (a - d) / (a - 2 * b + d) if (a - 2 * b + d) != 0 else 0.0
            pts.append((c[k] + off, y) if vertical else (x, c[k] + off))
    return np.array(pts, np.float32)


def intersect(a, b):
    (vx1, vy1, x1, y1), (vx2, vy2, x2, y2) = a, b
    t = np.linalg.solve(np.array([[vx1, -vx2], [vy1, -vy2]]), [x2 - x1, y2 - y1])
    return np.array([x1 + t[0] * vx1, y1 + t[0] * vy1])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video-dir", default="/tmp/r15/video")
    a = ap.parse_args()
    m = libcad.load_module("tdk-lambda/Z20-10-U")
    img = R.frame(Path(a.video_dir) / f"{VIDEO}.mp4", T_S)
    h, w = img.shape[:2]
    g = cv2.GaussianBlur(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(float), (3, 3), 0)
    lines, fit = {}, {}
    for name, (i, j, vertical) in {"top": (0, 1, False), "right": (1, 2, True), "bottom": (3, 2, False), "left": (0, 3, True)}.items():
        P = gap_points(g, APPROX[i], APPROX[j], vertical)
        vx, vy, x0, y0 = cv2.fitLine(P, cv2.DIST_HUBER, 0, 0.01, 0.01).ravel()
        res = np.abs((P[:, 0] - x0) * vy - (P[:, 1] - y0) * vx)
        lines[name] = (vx, vy, x0, y0)
        fit[name] = {"n": int(len(P)), "residual_median_px": round(float(np.median(res)), 2), "residual_max_px": round(float(res.max()), 2)}
    corners = np.array([intersect(lines["top"], lines["left"]), intersect(lines["top"], lines["right"]),
                        intersect(lines["bottom"], lines["right"]), intersect(lines["bottom"], lines["left"])])
    u0, u1, v0, v1 = PANEL
    uv = np.array([(u0, v1), (u1, v1), (u1, v0), (u0, v0)], float)
    H, _ = cv2.findHomography(uv, corners, 0)
    f = R.focal_from_homography(H, w / 2, h / 2)
    K = R.K_of(f, w, h)
    rvec, tvec, err = R.pnp([CP.model_point(m, "rear", u, v, 0.0) for u, v in uv], corners.tolist(), K)
    Rm = cv2.Rodrigues(rvec)[0]
    cam = (-Rm.T @ tvec).ravel()
    elev = float(np.degrees(np.arctan2(cam[2] - (m.Z0 + m.H_BODY / 2), cam[1] - m.D)))
    cv_ = R.Canvas(-3, 73, -3, 86, ppm=10)
    A = np.array([[1 / cv_.ppm, 0, cv_.umin], [0, -1 / cv_.ppm, cv_.vmax], [0, 0, 1.0]])
    rect = cv2.warpPerspective(img, H @ A, (cv_.w, cv_.h), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP)
    Hinv = np.linalg.inv(H)

    def parallax(u, v, d):
        q, _ = cv2.projectPoints(np.array([CP.model_point(m, "rear", u, v, d)], float), rvec, tvec, K, None)
        p = Hinv @ np.array([q[0, 0, 0], q[0, 0, 1], 1.0])
        return p[0] / p[2] - u, p[1] / p[2] - v

    feats = dict(CP.features(m, "rear"))
    feats.update(CP.color_features(m, "rear"))
    out_f, vis = {}, rect.copy()
    for k in KEEP:
        box, kind, depth = feats[k]
        got = CP.measure(rect, cv_, box, kind)
        if got is None:
            out_f[k] = {"note": "not found"}
            continue
        du, dv = parallax((box[0] + box[1]) / 2, (box[2] + box[3]) / 2, depth)
        corr = [got[0] - du, got[1] - du, got[2] - dv, got[3] - dv]
        out_f[k] = {"model_box": [round(x, 2) for x in box], "photo_box_raw": [round(x, 2) for x in got],
                    "face_proud_mm": depth, "parallax_removed_mm": [round(du, 2), round(dv, 2)],
                    "edge_offsets_mm": [round(c - b, 2) for c, b in zip(corr, box)]}
        for bb, col in ((box, (0, 0, 255)), (got, (0, 200, 0))):
            p0 = np.round(cv_.px(bb[0], bb[3])).astype(int)
            p1 = np.round(cv_.px(bb[1], bb[2])).astype(int)
            cv2.rectangle(vis, tuple(p0), tuple(p1), col, 1)
    out_f["busbar_insulator_plus"]["note"] = ("the red area takes in the insulator's top face seen from above (2.0 proud x "
                                              f"tan {elev:.1f} deg = {2.0 * np.tan(np.radians(elev)):.2f} mm), so its top edge reads that much high")
    out = {"frame": {"url": f"https://www.youtube.com/watch?v={VIDEO}&t=50s", "t_s": T_S, "size_px": [w, h], "unit_in_video": "Z+ (Z100-4 body, as at 0:23)"},
           "reference": {"what": "inner rear panel outline (the dark gap inside the case rim), drawn u 1.5 to 68.5, v 2.1 to 81.6",
                         "line_fits": fit, "corners_px": corners.round(2).tolist(),
                         "corner_reprojection_px": [round(float(e), 2) for e in err]},
           "intrinsics": {"f_px": round(f, 1), "method": "homography of the panel outline (Zhang's two constraints)",
                          "cx": w / 2, "cy": h / 2, "model": "pinhole, square pixels, no distortion"},
           "camera_position_mm": [round(float(x), 1) for x in cam], "elevation_above_panel_normal_deg": round(elev, 1),
           "features_mm": out_f, "not_measured": SKIPPED,
           "edge_offsets_order": "photo minus model: u0 (left facing the rear), u1, v0 (bottom), v1 (top)"}
    ov = Path("/tmp/r15/overlays"); ov.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(ov / "z_photo_rear_close_rect.png"), vis)
    (HERE / "fit_rear_close.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "reference"}, indent=1)[:2500])


if __name__ == "__main__":
    main()
