"""Perspective check of the FB1W-111Y reconstruction against a video frame; writes recon/photo.json.

    python recon/photo.py --video vUJhnj1kBBk.mp4 [--frame 60959] [--out recon/photo.json] [--overlays DIR]
                          [--model-dir DIR] [--focals 900,1200,1500,1900,2500,3500,5000,8000]

Frame: FA Laboratory, "[IDEC] E-stop pushbuttons, all 29 types" (https://www.youtube.com/watch?v=vUJhnj1kBBk),
frame 60959 at 59.94 fps (16:57.0), 1920 x 1080: a display cube with three yellow FB boxes on its front face. The
upper-left one, captioned FB1W-XW1E-BV4 ("FB box with XW series, non-illuminated"), is the yellow one-hole FB1W
box (the video's FB card: "the E-stop cover type is the 76 mm type only") with an XW E-stop, seen almost face on
from about a meter away. Third-party material: the frame is read into memory (overlays go to a /tmp folder you
name); nothing from the video is committed.

Method (as idec/XW1E-BV402M-R/recon/photo.py)
1. SAM 2.1 (hiera small) mask of the box from a box prompt; holes (the E-stop) filled.
2. Pose (6 DoF) by maximizing the silhouette IoU, for each focal length of a profile (pinhole: square pixels,
   principal point at the image center, no distortion). Start pose: PnP (from a cover-facing guess) of the mask's corners against the box's
   widest section (76 x 76 at the split line). The E-stop stays inside the box's outline from this view, so the
   model is the box alone. The focal length is weakly constrained (nearly face on, far away): its range is the set
   of focals within 0.002 IoU of the best.
3. Held-out points, not used in the fit: the centers of the four cover-screw heads (the model's cover_screws
   datum, ±29.5, head top 0.2 below the cover face), found as the gray blobs on the yellow cover.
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
from scipy import ndimage  # noqa: E402
import libcad as L  # noqa: E402
import recon_tools as R  # noqa: E402

URL = "https://www.youtube.com/watch?v=vUJhnj1kBBk"
FPS = 60000.0 / 1001.0
W_IMG, H_IMG = 1920, 1080
BOX = [300, 225, 625, 540]             # SAM prompt (frame px): the upper-left FB box
WIN = (270, 195, 660, 575)             # crop window for rendering (x0, y0, x1, y1)
SCREWS_GUESS = [(338, 267), (572, 267), (338, 495), (572, 497)]   # rough frame px of the four screw heads
SCREWS_MODEL = [(-29.5, 29.5), (29.5, 29.5), (-29.5, -29.5), (29.5, -29.5)]   # same order: image up = model +Y


def render(V, T, K, rvec, tvec):
    x0, y0, x1, y1 = WIN
    Kc = K.copy(); Kc[0, 2] -= x0; Kc[1, 2] -= y0
    return R.persp_mask(V, T, Kc, rvec, tvec, x1 - x0, y1 - y0)


def score(V, T, K, p, ref):
    if cv2.Rodrigues(p[:3])[0][2, 2] > 0.0:   # the cover (+Z) must face the camera: the box's silhouette alone cannot
        return 0.0                            # tell front from back, and the frame shows the cover and its screws
    return R.iou(render(V, T, K, p[:3].reshape(3, 1), p[3:].reshape(3, 1)), ref)


def init_pose(f, ref):
    x0, y0 = WIN[:2]
    ys, xs = np.nonzero(ref)
    u0, u1, v0, v1 = xs.min() + x0, xs.max() + x0, ys.min() + y0, ys.max() + y0
    P = np.array([[-38, 38, 37.4], [38, 38, 37.4], [38, -38, 37.4], [-38, -38, 37.4]], float)
    q = np.array([[u0, v0], [u1, v0], [u1, v1], [u0, v1]], float)
    r0 = np.array([[np.pi], [0.0], [0.0]])                           # cover toward the camera, model +Y up
    t0 = np.array([[0.0], [0.0], [f * 76.0 / max(u1 - u0, 1)]])
    ok, rvec, tvec = cv2.solvePnP(P, q, R.K_of(f, W_IMG, H_IMG), None, r0, t0, True, cv2.SOLVEPNP_ITERATIVE)
    return np.concatenate([rvec.ravel(), tvec.ravel()])


def fit(V, T, f, ref, p0):
    from scipy.optimize import minimize
    K = R.K_of(f, W_IMG, H_IMG)
    scale = np.array([0.01, 0.01, 0.01, 1.0, 1.0, 0.02 * p0[5]])
    obj = lambda q: 1.0 - score(V, T, K, p0 + q * scale, ref)  # noqa: E731
    best = minimize(obj, np.zeros(6), method="Powell", options={"xtol": 0.02, "ftol": 1e-5, "maxfev": 2000})
    p1 = p0 + best.x * scale                                          # second pass from the first pass's result
    obj = lambda q: 1.0 - score(V, T, K, p1 + q * scale, ref)  # noqa: E731
    best = minimize(obj, np.zeros(6), method="Powell", options={"xtol": 0.01, "ftol": 1e-6, "maxfev": 2000})
    return p1 + best.x * scale, 1.0 - best.fun


def screw_centers(img):
    """Centroid of the low-saturation (gray metal) pixels in a 44 px window round each rough position."""
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    out = []
    for u, v in SCREWS_GUESS:
        w = hsv[v - 22:v + 22, u - 22:u + 22]
        gray = (w[..., 1] < 90) & (w[..., 2] > 60)
        lab, n = ndimage.label(gray)
        k = 1 + int(np.argmax(ndimage.sum(gray, lab, range(1, n + 1))))
        cy, cx = ndimage.center_of_mass(lab == k)
        out.append((u - 22 + cx, v - 22 + cy))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--frame", type=int, default=60959)
    ap.add_argument("--out", default=str(HERE / "photo.json"))
    ap.add_argument("--overlays", default=None)
    ap.add_argument("--model-dir", default=str(PART))
    ap.add_argument("--focals", default="900,1200,1500,1900,2500,3500,5000,8000")
    ap.add_argument("--part", default="idec/FB1W-111Y")
    a = ap.parse_args()
    this = Path(a.model_dir).resolve() == PART
    cap = cv2.VideoCapture(a.video)
    cap.set(cv2.CAP_PROP_POS_FRAMES, a.frame)
    ok, img = cap.read()
    cap.release()
    assert ok and img.shape[:2] == (H_IMG, W_IMG), "frame not read"
    sam, sam_score = R.sam_mask(cv2.cvtColor(img, cv2.COLOR_BGR2RGB), box=BOX)
    x0, y0, x1, y1 = WIN
    ref = ndimage.binary_fill_holes(sam[y0:y1, x0:x1])
    m = L.load_module(str(Path(a.model_dir).resolve()))
    wp = m.drawing()
    V, T = R.tess(wp, 0.1, 0.3)
    prof, p_prev, f_prev = [], None, None
    for f in [float(s) for s in a.focals.split(",")]:
        p, q = fit(V, T, f, ref, init_pose(f, ref))
        if p_prev is not None:
            p2, q2 = fit(V, T, f, ref, np.concatenate([p_prev[:5], [p_prev[5] * f / f_prev]]))
            if q2 > q:
                p, q = p2, q2
        prof.append((f, q, p))
        p_prev, f_prev = p, f
        print(f"f {f:.0f}: IoU {q:.4f}", flush=True)
    fb, qb, pb = max(prof, key=lambda r: r[1])
    near = [r[0] for r in prof if r[1] >= qb - 0.002]
    K = R.K_of(fb, W_IMG, H_IMG)
    rvec, tvec = pb[:3].reshape(3, 1), pb[3:].reshape(3, 1)
    cad = render(V, T, K, rvec, tvec)
    bmean, b95 = R.boundary_dist(ref, cad, 1.0)
    obs = screw_centers(img)
    D = getattr(m, "D", 59.5)
    P = np.array([[x, y, D - 0.2] for x, y in SCREWS_MODEL], float)
    proj, _ = cv2.projectPoints(P, rvec, tvec, K, None)
    named = []
    for (x, y), (u, v), q in zip(SCREWS_MODEL, obs, proj[:, 0]):
        named.append({"point": f"cover screw head center ({x:+g}, {y:+g})", "uv_px": [round(u, 1), round(v, 1)],
                      "model_px": [round(float(q[0]), 1), round(float(q[1]), 1)],
                      "error_px": round(float(np.hypot(q[0] - u, q[1] - v)), 2)})
    errs = np.array([n["error_px"] for n in named])
    px_per_mm = fb / float((cv2.Rodrigues(rvec)[0] @ np.array([0.0, 0.0, D]) + tvec.ravel())[2])   # at the cover face
    res = {"part": a.part, "model_dir": Path(a.model_dir).name,
           "source": {"video": URL, "frame_index": a.frame, "time_s": round(a.frame / FPS, 3), "frame_px": [W_IMG, H_IMG],
                      "what": "FA Laboratory, IDEC E-stop review: display cube, upper-left box captioned FB1W-XW1E-BV4 "
                              "(yellow one-hole FB1W box, 76 type, with an XW E-stop), seen almost face on"},
           "segmentation": {"method": "SAM 2.1 hiera small, box prompt, holes filled", "box_px": BOX, "score": round(sam_score, 3)},
           "region": "the whole box outline (the E-stop lies inside it from this view)",
           "intrinsics": {"focal_px": fb, "focal_range_px": [min(near), max(near)],
                          "method": "focal profile: 6-DoF pose fitted by silhouette IoU at each focal; principal point at the "
                                    "image center, square pixels, no distortion",
                          "profile": [[r[0], round(r[1], 4)] for r in prof]},
           "pose": {"rvec": [round(float(v), 4) for v in rvec.ravel()], "tvec_mm": [round(float(v), 2) for v in tvec.ravel()],
                    "scale_px_per_mm_at_cover_face": round(px_per_mm, 3)},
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
        for n in named:
            cv2.circle(ov, tuple(int(round(c)) for c in n["uv_px"]), 4, (255, 0, 255), 1)
            cv2.drawMarker(ov, tuple(int(round(c)) for c in n["model_px"]), (255, 0, 0), cv2.MARKER_CROSS, 8, 1)
        Path(a.overlays).mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(Path(a.overlays) / f"fb_photo{'' if this else '_before'}.png"), ov[y0:y1, x0:x1])
    print(json.dumps({k: res[k] for k in ("iou", "boundary_mean_px", "boundary_p95_px", "reprojection_rms_px",
                                          "reprojection_max_px")}), res["intrinsics"]["focal_px"], res["intrinsics"]["focal_range_px"])


if __name__ == "__main__":
    main()
