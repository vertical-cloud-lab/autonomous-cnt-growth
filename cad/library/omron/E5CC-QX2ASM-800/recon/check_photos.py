"""Video-frame check of the E5CC reconstruction (Omron's E5CC getting-started video, straight-on, 480p).

The frame is never committed. Fetch the video (YouTube blocks the runner: yt-dlp through the lab Pi's SOCKS tunnel,
see the blocked-site-search skill) into --video-dir as <id>.mp4; recon/photo_points.json has the bezel corners read
off the frame by hand. The script

1. rectifies the front face with the corner homography and measures the five keys (their lit upper part: the frame
   is lit from above, so the measured centers sit high) and the face-inset line against the model (offsets in mm;
   at 4 px/mm one frame pixel is 0.25 mm);
2. fits a pinhole camera (principal point at the frame center, square pixels, no distortion) to the corners and the
   key centers with a focal-length scan (the unit is panel-mounted and seen straight on, so the focal length is
   barely constrained, which the reported range shows);
3. projects the CAD in front of the panel (z >= 0) at that pose and compares its silhouette with a SAM 2 mask of
   the bezel inside the prompt box.

Writes recon/fit_photos.json; overlays go to /tmp/r15/overlays.

    /tmp/cadvenv/bin/python cad/library/omron/E5CC-QX2ASM-800/recon/check_photos.py [--video-dir /tmp/r15/video]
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


def blob_box(rect, canvas, box, lo, hi, pad=1.5, largest=True):
    u0, u1, v0, v1 = box
    c0, c1 = int((u0 - pad - canvas.umin) * canvas.ppm), int((u1 + pad - canvas.umin) * canvas.ppm)
    r0, r1 = int((canvas.vmax - v1 - pad) * canvas.ppm), int((canvas.vmax - v0 + pad) * canvas.ppm)
    g = cv2.cvtColor(rect[r0:r1, c0:c1], cv2.COLOR_BGR2GRAY)
    mk = ((g >= lo) & (g <= hi)).astype(np.uint8)
    mk = cv2.morphologyEx(mk, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(mk)
    if n < 2:
        return None
    i = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    x, y, w, h = st[i, :4]
    return [canvas.umin + (c0 + x) / canvas.ppm, canvas.umin + (c0 + x + w) / canvas.ppm,
            canvas.vmax - (r0 + y + h) / canvas.ppm, canvas.vmax - (r0 + y) / canvas.ppm]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video-dir", default="/tmp/r15/video")
    a = ap.parse_args()
    m = libcad.load_module("omron/E5CC-QX2ASM-800")
    p = json.loads((HERE / "photo_points.json").read_text())["views"]["front_straight"]
    img = R.frame(Path(a.video_dir) / f"{p['video']}.mp4", p["t_s"])
    h, w = img.shape[:2]
    zf = m.PACKING_T + m.BEZEL_T                      # bezel front face, model z
    Hm, _ = cv2.findHomography(np.array(p["corners_uv"], float), np.array(p["corners_xy"], float), 0)
    cv_ = R.Canvas(-27, 27, -27, 27, ppm=12)
    A = np.array([[1 / cv_.ppm, 0, cv_.umin], [0, -1 / cv_.ppm, cv_.vmax], [0, 0, 1.0]])
    rect = cv2.warpPerspective(img, Hm @ A, (cv_.w, cv_.h), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP)
    obj = [(u, v, zf) for u, v in p["corners_uv"]]
    ipx = [tuple(xy) for xy in p["corners_xy"]]
    names = [f"corner_{u}_{v}" for u, v in p["corners_uv"]]
    feat = {}
    for i, kx in enumerate(m.KEY_X):
        box = (kx - m.KEY_W / 2, kx + m.KEY_W / 2, m.KEY_Y - m.KEY_H / 2, m.KEY_Y + m.KEY_H / 2)
        got = blob_box(rect, cv_, box, 45, 140)
        if got is None:
            continue
        feat[f"key_{i + 1}"] = {"model_box": [round(x, 2) for x in box], "photo_box": [round(x, 2) for x in got],
                                "center_offset_mm": [round((got[0] + got[1] - box[0] - box[1]) / 2, 2),
                                                     round((got[2] + got[3] - box[2] - box[3]) / 2, 2)]}
        q = Hm @ np.array([(got[0] + got[1]) / 2, (got[2] + got[3]) / 2, 1.0])
        ipx.append((q[0] / q[2], q[1] / q[2])); obj.append((kx, m.KEY_Y, zf + m.KEY_PROUD)); names.append(f"key_{i + 1}")
    # face-inset line (thin light line): brightest pixel along rows and columns near the center, within 1.2 mm of the
    # model (a wider window reaches the lit bezel edge)
    fl, fr, ft, fb = m.FACE_INSET
    g = cv2.cvtColor(rect, cv2.COLOR_BGR2GRAY).astype(float)
    def peak(line, coords, target):
        k = np.abs(coords - target) <= 1.2
        return float(coords[k][np.argmax(line[k])])
    us = cv_.umin + (np.arange(cv_.w) + 0.5) / cv_.ppm; vs = cv_.vmax - (np.arange(cv_.h) + 0.5) / cv_.ppm
    rows = [int((cv_.vmax - v) * cv_.ppm) for v in (-5.0, 0.0, 5.0)]
    cols = [int((u - cv_.umin) * cv_.ppm) for u in (-5.0, 0.0, 5.0)]
    line = [np.median([peak(g[r], us, -fl) for r in rows]), np.median([peak(g[r], us, fr) for r in rows]),
            np.median([peak(g[:, c], vs, -fb) for c in cols]), np.median([peak(g[:, c], vs, ft) for c in cols])]
    feat["face_inset_line"] = {"model": [-fl, fr, -fb, ft], "photo": [round(x, 2) for x in line],
                               "edge_offsets_mm": [round(a - b, 2) for a, b in zip(line, (-fl, fr, -fb, ft))]}
    vis = rect.copy()
    for k, f in feat.items():
        if "model_box" not in f:
            continue
        for bb, col in ((f["model_box"], (0, 0, 255)), (f["photo_box"], (0, 200, 0))):
            p0 = np.round(cv_.px(bb[0], bb[3])).astype(int); p1 = np.round(cv_.px(bb[1], bb[2])).astype(int)
            cv2.rectangle(vis, tuple(p0), tuple(p1), col, 1)
    ov = Path("/tmp/r15/overlays"); ov.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(ov / "e5_photo_rect.png"), vis)
    obj, ipx = np.asarray(obj, float), np.asarray(ipx, float)
    rows = []
    for f in np.exp(np.linspace(np.log(0.4 * w), np.log(12 * w), 160)):
        K = R.K_of(f, w, h)
        rv, tv, err = R.pnp(obj, ipx, K)
        if tv[2] > 0:
            rows.append((float(np.sqrt(np.mean(err ** 2))), f, rv, tv, err, K))
    best = min(rows, key=lambda r: r[0])
    frange = [r[1] for r in rows if r[0] <= best[0] + 0.5]
    V, T = R.tess(m.drawing(), tol=0.05, ang=0.2)
    T = T[(V[T][:, :, 2] >= -1e-3).all(axis=1)]       # only what is in front of the panel shows in a mounted unit
    sam, score = R.sam_mask(cv2.cvtColor(img, cv2.COLOR_BGR2RGB), box=p["sam_box"])
    x0, y0, x1, y1 = p["sam_box"]
    clip = np.zeros((h, w), bool); clip[y0:y1, x0:x1] = True
    res = {}
    for tag, r in (("best_f", best), ("short_f", min((r for r in rows if r[1] == min(frange)), key=lambda r: r[0]))):
        cad = R.persp_mask(V, T, r[5], r[2], r[3], w, h) & clip
        res[tag] = (R.iou(sam & clip, cad), *R.boundary_dist(sam & clip, cad, 1.0), cad)
    R.overlay(img, res["best_f"][3], sam & clip, ov / "e5_photo.png")
    out = {"front_straight": {
        "frame": {"url": p["url"], "t_s": p["t_s"], "size_px": [w, h], "unit_in_video": p["unit"]},
        "intrinsics": {"f_px": round(best[1], 1), "f_px_range": [round(min(frange), 1), round(max(frange), 1)],
                       "cx": w / 2, "cy": h / 2, "model": "pinhole, square pixels, no distortion",
                       "note": "straight-on view of a panel-mounted unit: focal length not constrained (point RMS within 0.5 px of the best over the range)"},
        "reprojection_px": {"rms": round(best[0], 2), "max": round(float(best[4].max()), 2), "n_points": len(names),
                            "per_point": {n: round(float(e), 2) for n, e in zip(names, best[4])}},
        "silhouette": {"iou": round(res["best_f"][0], 4), "boundary_mean_px": round(res["best_f"][1], 2),
                       "boundary_p95_px": round(res["best_f"][2], 2), "iou_at_short_f": round(res["short_f"][0], 4),
                       "sam_score": round(score, 3), "compared_inside_px": p["sam_box"]},
        "face_features_mm": feat}}
    (HERE / "fit_photos.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
