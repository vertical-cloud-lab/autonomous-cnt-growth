"""Video-frame checks of the Z20-10-U reconstruction (TDK-Lambda UK's Z+ product videos).

Frames are never committed. Fetch the two videos (YouTube blocks the runner: yt-dlp through the lab Pi's SOCKS
tunnel, see the blocked-site-search skill) into --video-dir as <id>.mp4; recon/photo_points.json has what was read
off each frame by hand. For every view this script

1. fits a pinhole camera (principal point at the frame center, square pixels, no distortion). Straight-on views:
   a focal-length scan with PnP at each value (the focal length is barely constrained there, which the reported
   range shows). The 3/4 view: focal length and pose fitted jointly to the hand-read points and the SAM 2 outline
   of the case and knobs, profiled over a focal-length grid; the range is where both the point RMS and the outline
   distance stay within 0.5 px of the best;
2. projects the full CAD at that pose and compares its silhouette with a SAM 2 mask of the unit inside the prompt
   box (IoU and boundary distance in px);
3. for straight-on views, rectifies the face with the corner homography and measures each dark or colored feature
   against the model (offsets of the feature's box in mm). The measured centers also go into the PnP.

Writes recon/fit_photos.json; overlays go to /tmp/r15/overlays.

    /tmp/cadvenv/bin/python cad/library/tdk-lambda/Z20-10-U/recon/check_photos.py [--video-dir /tmp/r15/video]
"""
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


def features(m, face):
    """Model features measurable in a rectified straight-on frame: name -> ((u0, u1, v0, v1), kind, depth)."""
    if face == "front":
        f = {"v_window": (m.V_WIN, "dark", -0.4), "i_window": (m.I_WIN, "dark", -0.4)}
        for k, b in zip(("vent_band", "vent_mid", "vent_low"), m.VENTS):
            f[k] = (b, "dark", 0.0)
        return f
    o, n = m.J4_OPEN
    return {"iec_socket": (m.IEC[4], "dark", 2.5),
            "rj45_out": ((o[2], o[1], *m.J4_V), "dark", 1.4), "rj45_in": ((n[0], n[2], *m.J4_V), "dark", 1.4),
            "usb_shell": (m.USB_SHELL[:4], "orange", 1.4), "j1": (m.J1[:4], "beige", 1.4), "j3": (m.J3[:4], "beige", 1.4)}


def color_features(m, face):
    """Measured for the record only, never used in the pose: the red (+) busbar insulator in its window."""
    if face != "rear":
        return {}
    (u0, u1), _, v0, v1 = m.BUSBAR_WIN
    return {"busbar_insulator_plus": ((u0, u1, v0, v1), "red", m.INSULATOR_PROUD)}


def model_point(m, face, u, v, d):
    """Face (u, v) and depth d out of the face -> model (X, Y, Z)."""
    if face == "rear":
        return (m.W / 2 - u, m.D + d, v + m.Z0)
    return (u - m.W / 2, -d, v + m.Z0)


def measure(rect, canvas, box, kind, pad=2.0):
    u0, u1, v0, v1 = box
    c0, c1 = int((u0 - pad - canvas.umin) * canvas.ppm), int((u1 + pad - canvas.umin) * canvas.ppm)
    r0, r1 = int((canvas.vmax - v1 - pad) * canvas.ppm), int((canvas.vmax - v0 + pad) * canvas.ppm)
    sub = rect[r0:r1, c0:c1]
    hsv = cv2.cvtColor(sub, cv2.COLOR_BGR2HSV)
    if kind == "dark":
        mk = cv2.cvtColor(sub, cv2.COLOR_BGR2GRAY) < 60
    elif kind == "red":
        mk = ((hsv[..., 0] < 10) | (hsv[..., 0] > 170)) & (hsv[..., 1] > 120) & (hsv[..., 2] > 100)
    elif kind == "orange":
        mk = (hsv[..., 0] < 25) & (hsv[..., 1] > 120) & (hsv[..., 2] > 120)
    else:  # beige connector bodies
        mk = (hsv[..., 0] > 8) & (hsv[..., 0] < 30) & (hsv[..., 1] > 40) & (hsv[..., 1] < 160) & (hsv[..., 2] > 130)
    mk = cv2.morphologyEx(mk.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    mk = cv2.morphologyEx(mk, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(mk)
    if n < 2:
        return None
    i = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    x, y, w, h = st[i, :4]
    return [canvas.umin + (c0 + x) / canvas.ppm, canvas.umin + (c0 + x + w) / canvas.ppm,
            canvas.vmax - (r0 + y + h) / canvas.ppm, canvas.vmax - (r0 + y) / canvas.ppm]


def fit_camera(obj, img, w, h):
    """Focal-length scan with PnP at each value; returns the best fit and the 0.5 px RMS range."""
    obj, img = np.asarray(obj, float), np.asarray(img, float)
    fs = np.exp(np.linspace(np.log(0.4 * w), np.log(12 * w), 160))
    rows = []
    for f in fs:
        K = R.K_of(f, w, h)
        try:
            rv, tv, err = R.pnp(obj, img, K)
        except cv2.error:
            continue
        if tv[2] <= 0:
            continue
        rows.append((float(np.sqrt(np.mean(err ** 2))), f, rv, tv, err))
    best = min(rows, key=lambda r: r[0])
    ok = [r[1] for r in rows if r[0] <= best[0] + 0.5]
    return {"rms": best[0], "f": best[1], "f_range": (min(ok), max(ok)), "rvec": best[2], "tvec": best[3],
            "err": best[4], "K": R.K_of(best[1], w, h)}


def outline_parts(m):
    """Convex pieces of the outline for the joint fit: the case box and the two knobs."""
    W, D, Z0, H = m.W, m.D, m.Z0, m.H_BODY
    parts = [np.array([[x, y, z] for x in (-W / 2, W / 2) for y in (0.0, D) for z in (Z0, Z0 + H)], float)]
    a = np.linspace(0, 2 * np.pi, 24, endpoint=False)
    for u, v in m.KNOBS:
        x, zc = u - W / 2, v + Z0
        ring = [np.c_[x + m.KNOB_D / 2 * np.cos(a), np.full(24, y), zc + m.KNOB_D / 2 * np.sin(a)] for y in (-m.KNOB_PROUD, 0.0)]
        parts.append(np.r_[ring[0], ring[1]])
    return parts


def fit_joint(m, obj, ipx, sam, w, h, grid=(1000, 1100, 1200, 1250, 1300, 1350, 1400, 1500, 1600, 1800)):
    obj, ipx = np.asarray(obj, float), np.asarray(ipx, float)
    parts = outline_parts(m)
    _, rv, tv = cv2.solvePnP(obj, ipx, R.K_of(grid[0], w, h), None, flags=cv2.SOLVEPNP_SQPNP)
    rows, fprev = [], grid[0]
    for f in grid:
        q = R.fit_points_silhouette(obj, ipx, parts, sam, w, h, f, rv, tv * f / fprev, fixed_f=f)
        q["rms"] = float(np.sqrt(np.mean(q["err"] ** 2)))
        q["sil"] = 0.5 * (q["sil_sam_to_cad"] + q["sil_cad_to_sam"])
        rows.append(q); rv, tv, fprev = q["rvec"], q["tvec"], f
    best = min(rows, key=lambda q: q["cost"])
    ok = [q["f"] for q in rows if q["rms"] <= best["rms"] + 0.5 and q["sil"] <= best["sil"] + 0.5]
    return {"rms": best["rms"], "f": best["f"], "f_range": (min(ok), max(ok)), "rvec": best["rvec"], "tvec": best["tvec"],
            "err": best["err"], "K": best["K"],
            "profile": [{"f": q["f"], "point_rms_px": round(q["rms"], 2), "outline_mean_px": round(q["sil"], 2)} for q in rows]}


def silhouette(V, T, cam, sam, box, w, h, path=None):
    cad = R.persp_mask(V, T, cam["K"], cam["rvec"], cam["tvec"], w, h)
    x0, y0, x1, y1 = box
    clip = np.zeros((h, w), bool); clip[y0:y1, x0:x1] = True
    q = R.iou(sam & clip, cad & clip)
    bmean, b95 = R.boundary_dist(sam & clip, cad & clip, 1.0)
    return q, bmean, b95, cad & clip


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video-dir", default="/tmp/r15/video")
    a = ap.parse_args()
    m = libcad.load_module("tdk-lambda/Z20-10-U")
    pts = json.loads((HERE / "photo_points.json").read_text())["views"]
    V, T = R.tess(m.drawing(), tol=0.1, ang=0.3)
    ov = Path("/tmp/r15/overlays"); ov.mkdir(parents=True, exist_ok=True)
    out = {}
    for name, p in pts.items():
        img = R.frame(Path(a.video_dir) / f"{p['video']}.mp4", p["t_s"])
        h, w = img.shape[:2]
        obj, ipx, names, feat = [], [], [], {}
        if p["face"]:
            Hm, _ = cv2.findHomography(np.array(p["corners_uv"], float), np.array(p["corners_xy"], float), 0)
            for (u, v), xy in zip(p["corners_uv"], p["corners_xy"]):
                obj.append(model_point(m, p["face"], u, v, 0.0)); ipx.append(xy); names.append(f"corner_{u}_{v}")
            cv_ = R.Canvas(-3, 73, -3, 86, ppm=10)
            A = np.array([[1 / cv_.ppm, 0, cv_.umin], [0, -1 / cv_.ppm, cv_.vmax], [0, 0, 1.0]])
            rect = cv2.warpPerspective(img, Hm @ A, (cv_.w, cv_.h), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP)
            vis = rect.copy()
            for k, (box, kind, depth) in features(m, p["face"]).items():
                got = measure(rect, cv_, box, kind)
                if got is None:
                    continue
                d = [round(g - b, 2) for g, b in zip(got, box)]
                feat[k] = {"model_box": [round(x, 2) for x in box], "photo_box": [round(x, 2) for x in got],
                           "edge_offsets_mm": d}
                cu, cv0 = (got[0] + got[1]) / 2, (got[2] + got[3]) / 2
                q = Hm @ np.array([cu, cv0, 1.0]); ipx.append((q[0] / q[2], q[1] / q[2]))
                obj.append(model_point(m, p["face"], (box[0] + box[1]) / 2, (box[2] + box[3]) / 2, depth)); names.append(k)
                for bb, col in ((box, (0, 0, 255)), (got, (0, 200, 0))):
                    p0 = np.round(cv_.px(bb[0], bb[3])).astype(int); p1 = np.round(cv_.px(bb[1], bb[2])).astype(int)
                    cv2.rectangle(vis, tuple(p0), tuple(p1), col, 1)
            for k, (box, kind, depth) in color_features(m, p["face"]).items():
                got = measure(rect, cv_, box, kind)
                if got is None:
                    continue
                feat[k] = {"model_box": [round(x, 2) for x in box], "photo_box": [round(x, 2) for x in got],
                           "edge_offsets_mm": [round(g - b, 2) for g, b in zip(got, box)], "in_pose_fit": False}
                for bb, col in ((box, (255, 0, 255)), (got, (0, 200, 0))):
                    p0 = np.round(cv_.px(bb[0], bb[3])).astype(int); p1 = np.round(cv_.px(bb[1], bb[2])).astype(int)
                    cv2.rectangle(vis, tuple(p0), tuple(p1), col, 1)
            cv2.imwrite(str(ov / f"z_photo_{name}_rect.png"), vis)
        else:
            z = p["zoom"]
            for nm, (u, v, d), (zx, zy) in p["points_zoomed"]:
                obj.append(model_point(m, "front", u, v, -d)); ipx.append((z["x0"] + zx / z["scale"], z["y0"] + zy / z["scale"]))
                names.append(nm)
        sam, score = R.sam_mask(cv2.cvtColor(img, cv2.COLOR_BGR2RGB), box=p["sam_box"])
        x0, y0, x1, y1 = p["sam_box"]
        clip = np.zeros((h, w), bool); clip[y0:y1, x0:x1] = True
        cam = fit_camera(obj, ipx, w, h) if p["face"] else fit_joint(m, obj, ipx, sam & clip, w, h)
        q, bmean, b95, cad = silhouette(V, T, cam, sam, p["sam_box"], w, h)
        R.overlay(img, cad, sam & clip, ov / f"z_photo_{name}.png")
        Rm, _ = cv2.Rodrigues(cam["rvec"])
        cam_pos = (-Rm.T @ cam["tvec"]).ravel()
        out[name] = {
            "frame": {"url": p["url"], "t_s": p["t_s"], "size_px": [w, h], "unit_in_video": p["unit"]},
            "intrinsics": {"f_px": round(cam["f"], 1), "f_px_range": [round(x, 1) for x in cam["f_range"]],
                           "cx": w / 2, "cy": h / 2, "model": "pinhole, square pixels, no distortion",
                           "note": ("straight-on view: focal length not constrained (point RMS within 0.5 px of the best "
                                    "over the range)") if p["face"] else
                                   "fitted jointly to the points and the case outline; range: point RMS and outline distance within 0.5 px of the best"},
            "camera_position_mm": [round(float(x), 1) for x in cam_pos],
            "reprojection_px": {"rms": round(cam["rms"], 2), "max": round(float(cam["err"].max()), 2), "n_points": len(names),
                                "per_point": {n: round(float(e), 2) for n, e in zip(names, cam["err"])}},
            "silhouette": {"iou": round(q, 4), "boundary_mean_px": round(bmean, 2), "boundary_p95_px": round(b95, 2),
                           "sam_score": round(score, 3), "compared_inside_px": p["sam_box"]},
        }
        if p["face"]:   # the same view at the short end of the focal-length range
            K2 = R.K_of(cam["f_range"][0], w, h)
            rv2, tv2, err2 = R.pnp(obj, ipx, K2)
            q2, _, _, _ = silhouette(V, T, {"K": K2, "rvec": rv2, "tvec": tv2}, sam, p["sam_box"], w, h)
            out[name]["silhouette"]["iou_at_short_f"] = round(q2, 4)
        else:
            out[name]["intrinsics"]["profile"] = cam["profile"]
        if feat:
            out[name]["face_features_mm"] = feat
        print(name, json.dumps({k: v for k, v in out[name].items() if k != "face_features_mm"})[:600], flush=True)
    (HERE / "fit_photos.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
