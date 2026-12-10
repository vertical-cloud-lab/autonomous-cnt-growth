"""Perspective check of the HW1B-M1F10-S reconstruction's bezel and button against a video frame; writes
recon/photo.json.

    python recon/photo.py --video FVfrPDwLAFQ.mp4 [--frame 6005] [--out recon/photo.json] [--overlays DIR]
                          [--model-dir DIR] [--focals 1100,1250,1400,1550,1700,1900]

Frame: FA Laboratory, "[IDEC Products] AP22M-2Q4, HW1B-M1P10G, HW1Z-P1F2PQ4R"
(https://www.youtube.com/watch?v=FVfrPDwLAFQ), frame 6005 at 29.97 fps (3:20.37), 1920 x 1080: an HW1B-M1P10G
(HW flush momentary pushbutton, green, push-in contact blocks) lying on a table, seen from the front left at close
range. The bezel and button are the same parts as on the HW1B-M1F10-S (IDEC's catalog: only the color and the
contact block's terminals differ), so only they are compared. Third-party material: the frame is read into memory
(and overlays go to a /tmp folder you name); nothing from the video is committed.

Method (as idec/XW1E-BV402M-R/recon/photo.py)
1. SAM 2.1 (hiera small) mask of the head from a box prompt.
2. Region of interest: the image side of a line that crosses the bezel's side wall just in front of its rear edge,
   so the locking ring (it sits wherever it was screwed, with no panel), the lever lock, the housing and the
   push-in contact blocks are not compared. The model is the bezel and button only (z 0 to 13).
3. Pose (6 DoF) by maximizing the silhouette IoU inside the region, for each focal length of a profile (pinhole:
   square pixels, principal point at the image center, no distortion). The start pose comes from a PnP of the green
   face's rim. The focal length is the one with the best IoU; its range is the set within 0.002 of the best.
4. Held-out points, not used in the fit: points on the near (left) arc of the green face's edge, which is the
   button's rim (r 11.8 at z 12.75). Reprojection error = distance from each point to that projected circle.
   The far arc is not used: there the edge is the bezel's inner lip (r 12.4 at z 13), which hides the rim.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PART = HERE.parent
sys.path.insert(0, str(PART.parents[1]))
sys.path.insert(0, str(PART.parent))
import cv2  # noqa: E402
import numpy as np  # noqa: E402
import libcad as L  # noqa: E402
import recon_tools as R  # noqa: E402

URL = "https://www.youtube.com/watch?v=FVfrPDwLAFQ"
FPS = 30000.0 / 1001.0
W_IMG, H_IMG = 1920, 1080
BOX = [575, 420, 1000, 925]          # SAM prompt (frame px): the head
WIN = (540, 380, 1010, 960)          # crop window for rendering (x0, y0, x1, y1)
CUT = ((860.0, 380.0), (930.0, 960.0))   # ROI boundary: keep the side of this line that holds the button face
RIM_R, RIM_Z = 11.8, 12.75           # button rim (BUTTON_RZ): r 11.8 from z 10 to 12.7, 11.7 at 12.8


def roi_mask(shape, x0=0, y0=0):
    (ax, ay), (bx, by) = CUT
    yy, xx = np.mgrid[y0:y0 + shape[0], x0:x0 + shape[1]]
    return ((bx - ax) * (yy - ay) - (by - ay) * (xx - ax)) > 0      # left of the line (the face side)


def green_mask(img):
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    g = ((hsv[..., 0] > 45) & (hsv[..., 0] < 90) & (hsv[..., 1] > 110) & (hsv[..., 2] > 60)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(g)
    k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    m = (lab == k).astype(np.uint8)
    return cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)) > 0


def rim_points(gm, angles=(140, 155, 170, 185, 200, 215, 230)):
    """Edge points of the green face on its near (left) arc: along rays from the face's centroid at the given image
    angles (degrees, counterclockwise from +u with v up), the last green pixel, refined to a half-pixel edge."""
    ys, xs = np.nonzero(gm)
    cx, cy = xs.mean(), ys.mean()
    out = []
    for a in angles:
        d = np.array([np.cos(np.radians(a)), -np.sin(np.radians(a))])
        s = 0.0
        while gm[int(round(cy + (s + 0.5) * d[1])), int(round(cx + (s + 0.5) * d[0]))]:
            s += 0.5
        out.append((f"green face edge, near arc at {a} deg", float(cx + (s + 0.25) * d[0]), float(cy + (s + 0.25) * d[1])))
    return out, (cx, cy)


def render(V, T, K, rvec, tvec):
    x0, y0, x1, y1 = WIN
    Kc = K.copy(); Kc[0, 2] -= x0; Kc[1, 2] -= y0
    return R.persp_mask(V, T, Kc, rvec, tvec, x1 - x0, y1 - y0)


def score(V, T, K, p, ref, roi):
    m = render(V, T, K, p[:3].reshape(3, 1), p[3:].reshape(3, 1)) & roi
    return R.iou(m, ref)


def init_pose(f, gm):
    """PnP of the green face's rim: right, top, left and bottom extremes = +X, +Y, -X, -Y on the rim circle."""
    ys, xs = np.nonzero(gm)
    pts = [(xs.max(), ys[xs == xs.max()].mean()), (xs[ys == ys.min()].mean(), ys.min()),
           (xs.min(), ys[xs == xs.min()].mean()), (xs[ys == ys.max()].mean(), ys.max())]
    P = np.array([[RIM_R, 0, RIM_Z], [0, RIM_R, RIM_Z], [-RIM_R, 0, RIM_Z], [0, -RIM_R, RIM_Z]], float)
    ok, rvec, tvec = cv2.solvePnP(P, np.array(pts, float), R.K_of(f, W_IMG, H_IMG), None, flags=cv2.SOLVEPNP_IPPE)
    return np.concatenate([rvec.ravel(), tvec.ravel()])


def fit(V, T, f, ref, roi, p0):
    from scipy.optimize import minimize
    K = R.K_of(f, W_IMG, H_IMG)
    scale = np.array([0.02, 0.02, 0.02, 0.5, 0.5, 0.02 * p0[5]])
    obj = lambda q: 1.0 - score(V, T, K, p0 + q * scale, ref, roi)  # noqa: E731
    best = minimize(obj, np.zeros(6), method="Powell", options={"xtol": 0.02, "ftol": 1e-5, "maxfev": 2000})
    return p0 + best.x * scale, 1.0 - best.fun


def rim_distance(K, rvec, tvec, u, v, r, z):
    a = np.linspace(0, 2 * np.pi, 2880, endpoint=False)
    P = np.stack([r * np.cos(a), r * np.sin(a), np.full_like(a, z)], 1)
    q, _ = cv2.projectPoints(P, rvec, tvec, K, None)
    return float(np.min(np.hypot(q[:, 0, 0] - u, q[:, 0, 1] - v)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--frame", type=int, default=6005)
    ap.add_argument("--out", default=str(HERE / "photo.json"))
    ap.add_argument("--overlays", default=None)
    ap.add_argument("--model-dir", default=str(PART))
    ap.add_argument("--focals", default="1100,1250,1400,1550,1700,1900")
    a = ap.parse_args()
    this = Path(a.model_dir).resolve() == PART
    cap = cv2.VideoCapture(a.video)
    cap.set(cv2.CAP_PROP_POS_FRAMES, a.frame)
    ok, img = cap.read()
    cap.release()
    assert ok and img.shape[:2] == (H_IMG, W_IMG), "frame not read"
    sam, sam_score = R.sam_mask(cv2.cvtColor(img, cv2.COLOR_BGR2RGB), box=BOX)
    x0, y0, x1, y1 = WIN
    roi = roi_mask((y1 - y0, x1 - x0), x0, y0)
    ref = sam[y0:y1, x0:x1] & roi
    gm = green_mask(img)
    m = L.load_module(str(Path(a.model_dir).resolve()))
    head = m._bezel_button() if hasattr(m, "_bezel_button") else m.drawing().intersect(L.cyl(16.0, -0.01, 20.0))
    V, T = R.tess(head, 0.05, 0.3)
    prof, p_prev, f_prev = [], None, None
    for f in [float(s) for s in a.focals.split(",")]:
        p0 = init_pose(f, gm) if p_prev is None else np.concatenate([p_prev[:5], [p_prev[5] * f / f_prev]])
        p, q = fit(V, T, f, ref, roi, p0)
        p2, q2 = fit(V, T, f, ref, roi, init_pose(f, gm))     # also from a fresh PnP start; keep the better
        if q2 > q:
            p, q = p2, q2
        prof.append((f, q, p))
        p_prev, f_prev = p, f
        print(f"f {f:.0f}: IoU {q:.4f}", flush=True)
    fb, qb, pb = max(prof, key=lambda r: r[1])
    near = [r[0] for r in prof if r[1] >= qb - 0.002]
    K = R.K_of(fb, W_IMG, H_IMG)
    rvec, tvec = pb[:3].reshape(3, 1), pb[3:].reshape(3, 1)
    cad = render(V, T, K, rvec, tvec) & roi
    bmean, b95 = R.boundary_dist(ref, cad, 1.0)
    pts, _ = rim_points(gm)
    named = []
    for name, u, v in pts:
        d = rim_distance(K, rvec, tvec, u, v, RIM_R, RIM_Z)
        named.append({"point": name, "uv_px": [round(u, 1), round(v, 1)], "model": f"button rim, r {RIM_R:g} at z {RIM_Z:g}",
                      "error_px": round(d, 2)})
    errs = np.array([n["error_px"] for n in named])
    px_per_mm = fb / float(tvec[2, 0])
    res = {"part": "idec/HW1B-M1F10-S", "model_dir": Path(a.model_dir).name,
           "source": {"video": URL, "frame_index": a.frame, "time_s": round(a.frame / FPS, 3), "frame_px": [W_IMG, H_IMG],
                      "what": "FA Laboratory, IDEC products review: HW1B-M1P10G (HW flush momentary pushbutton, green, "
                              "push-in contact blocks) lying on a table; same bezel and button as the HW1B-M1F10-S"},
           "segmentation": {"method": "SAM 2.1 hiera small, box prompt", "box_px": BOX, "score": round(sam_score, 3)},
           "region": f"face side of the line {CUT[0]} to {CUT[1]} (bezel and button; the ring, lever lock, housing and "
                     "push-in blocks are not compared)",
           "intrinsics": {"focal_px": fb, "focal_range_px": [min(near), max(near)],
                          "method": "focal profile: 6-DoF pose fitted by silhouette IoU at each focal; principal point at the "
                                    "image center, square pixels, no distortion",
                          "profile": [[r[0], round(r[1], 4)] for r in prof]},
           "pose": {"rvec": [round(float(v), 4) for v in rvec.ravel()], "tvec_mm": [round(float(v), 2) for v in tvec.ravel()],
                    "scale_px_per_mm_at_origin": round(px_per_mm, 3)},
           "iou": round(qb, 4), "boundary_mean_px": round(bmean, 2), "boundary_p95_px": round(b95, 2),
           "boundary_mean_mm": round(bmean / px_per_mm, 3), "boundary_p95_mm": round(b95 / px_per_mm, 3),
           "named_points": named, "reprojection_rms_px": round(float(np.sqrt(np.mean(errs ** 2))), 2),
           "reprojection_max_px": round(float(errs.max()), 2),
           "reprojection_rms_mm": round(float(np.sqrt(np.mean(errs ** 2))) / px_per_mm, 3)}
    Path(a.out).write_text(json.dumps(res, indent=1))
    if a.overlays:
        ov = img.copy()
        full = np.zeros(img.shape[:2], bool); full[y0:y1, x0:x1] = cad
        sm = np.zeros(img.shape[:2], bool); sm[y0:y1, x0:x1] = ref
        for msk, col in ((sm, (0, 170, 0)), (full, (0, 0, 255))):
            e = cv2.morphologyEx(msk.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0
            ov[e] = col
        q, _ = cv2.projectPoints(np.stack([RIM_R * np.cos(np.linspace(0, 6.283, 360)), RIM_R * np.sin(np.linspace(0, 6.283, 360)),
                                           np.full(360, RIM_Z)], 1), rvec, tvec, K, None)
        cv2.polylines(ov, [q.reshape(-1, 1, 2).astype(np.int32)], True, (255, 0, 0), 1)
        for n in named:
            cv2.circle(ov, tuple(int(round(c)) for c in n["uv_px"]), 4, (255, 0, 255), 1)
        cv2.line(ov, tuple(int(c) for c in CUT[0]), tuple(int(c) for c in CUT[1]), (255, 128, 0), 1)
        Path(a.overlays).mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(Path(a.overlays) / f"hw_photo{'' if this else '_before'}.png"), ov[y0:y1, x0:x1])
    print(json.dumps({k: res[k] for k in ("iou", "boundary_mean_px", "boundary_p95_px", "reprojection_rms_px",
                                          "reprojection_max_px")}), res["intrinsics"]["focal_px"], res["intrinsics"]["focal_range_px"])


if __name__ == "__main__":
    main()
