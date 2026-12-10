"""Perspective check of the XW1E-BV402M-R reconstruction against a video frame; writes recon/photo.json.

    python recon/photo.py --video /tmp/-z-Z4rhkGzE.mp4 [--t 25.0] [--out recon/photo.json] [--overlays DIR]
                          [--model-dir DIR] [--focals 900,1200,1500,2000,2700,3600]

Frame: Galco TV, "IDEC XW Series E-Stops" (https://www.youtube.com/watch?v=-z-Z4rhkGzE), 0:25, 1280 x 720: three
E-stops standing on a table, the middle one an XW1E with a ø40 push-lock head, seen from slightly above with its
release latch toward the camera. Third-party material: the frame is extracted into memory (and overlays into a /tmp
folder you name); nothing from the video is committed.

Method
1. SAM 2.1 (hiera small) mask of the middle unit from a box prompt.
2. Region of interest: rows above y 478, i.e. the head, bezel, gasket, locking ring, barrel and the top of the
   operator base. The unit in the video carries its contact block without the terminal cover, so the block is not
   compared. The locking ring sits up against the gasket (no panel), so the model is built with PANEL_T = 0.
3. Pose (6 DoF) by maximizing the silhouette IoU inside the region, for each focal length in a list (intrinsics:
   square pixels, principal point at the image center, no distortion). The focal length is the one with the best
   IoU; its uncertainty is the range whose IoU is within 0.002 of the best (a small object far from the camera
   constrains it weakly).
4. Named points, not used in the fit: silhouette extremes of the head, red skirt, bezel and ring (left and right),
   the top of the head, and the color boundaries on the center line (red to yellow, yellow to black, black to
   yellow). Reprojection error = distance from each point to the model's projected silhouette (extremes) or to the
   projected rim circle (center-line boundaries).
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

BOX = [503, 260, 678, 604]        # SAM prompt (frame px)
ROI_Y = 478                       # compare rows above this (the contact block starts at about 482)
WIN = (480, 250, 700, 482)        # crop window for rendering (x0, y0, x1, y1)
# named points (frame px) and the model feature each lies on: (name, kind, u, v, radius, z0, z1)
NAMED = [
    ("head, left extreme", "sil", 511, 310, 20.0, 21.6, 28.7),
    ("head, right extreme", "sil", 669, 310, 20.0, 21.6, 28.7),
    ("red skirt, left extreme", "sil", 522, 360, 17.05, 7.4, 18.9),
    ("red skirt, right extreme", "sil", 657, 360, 17.05, 7.4, 18.9),
    ("bezel, left extreme", "sil", 530, 395, 14.85, 0.5, 6.7),
    ("bezel, right extreme", "sil", 650, 395, 14.85, 0.5, 6.7),
    ("locking ring, left extreme", "sil", 534, 420, 14.3, -5.37, 0.0),
    ("locking ring, right extreme", "sil", 647, 420, 14.3, -5.37, 0.0),
    ("head, top", "sil", 590, 267, 18.25, 30.3, 30.3),
]


def color_points(img):
    """Near-side rim points on the center column: red to yellow, yellow to black, black to yellow (top down)."""
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    x = 590
    col = np.median(hsv[:, x - 2:x + 3], axis=1)
    cls = np.where(col[:, 2] < 70, 2, np.where((col[:, 0] > 15) & (col[:, 0] < 40) & (col[:, 1] > 100), 1,
                                                 np.where(((col[:, 0] < 10) | (col[:, 0] > 165)) & (col[:, 1] > 100), 0, 3)))
    out, y = [], 330
    for c, name, r, z in ((1, "red skirt to yellow bezel (near rim)", 16.9, 7.4),
                          (2, "yellow bezel to black gasket (near rim)", 14.85, 0.5),
                          (1, "black ring to yellow barrel (near rim)", 14.3, -5.37)):
        while y < 480 and cls[y] != c:      # first pixel of the next band going down the center column
            y += 1
        out.append((name, "rim", x, y - 0.5, r, z, z))
    return out


def render(V, T, K, rvec, tvec):
    x0, y0, x1, y1 = WIN
    Kc = K.copy(); Kc[0, 2] -= x0; Kc[1, 2] -= y0
    return R.persp_mask(V, T, Kc, rvec, tvec, x1 - x0, y1 - y0)


def score(V, T, K, p, ref):
    m = render(V, T, K, p[:3].reshape(3, 1), p[3:].reshape(3, 1))
    m[ROI_Y - WIN[1]:] = False
    return R.iou(m, ref)


def init_pose(f, e_deg=18.0):
    e = np.radians(e_deg)
    Rm = np.array([[0.0, -1.0, 0.0], [-np.sin(e), 0.0, -np.cos(e)], [np.cos(e), 0.0, -np.sin(e)]])
    rvec, _ = cv2.Rodrigues(Rm)
    D = f * 40.0 / 158.0
    return np.concatenate([rvec.ravel(), [(590 - 640) * D / f, (412 - 360) * D / f, D]])


def fit(V, T, f, ref, p0=None):
    from scipy.optimize import minimize
    K = R.K_of(f, 1280, 720)
    p0 = init_pose(f) if p0 is None else p0.copy()
    scale = np.array([0.02, 0.02, 0.02, 1.0, 1.0, 0.02 * p0[5]])
    obj = lambda q: 1.0 - score(V, T, K, p0 + q * scale, ref)  # noqa: E731
    best = minimize(obj, np.zeros(6), method="Powell", options={"xtol": 0.02, "ftol": 1e-5, "maxfev": 1500})
    p = p0 + best.x * scale
    return p, 1.0 - best.fun


def sil_distance(Vb, Tb, K, rvec, tvec, u, v, ss=8):
    """Distance (px) from (u, v) to the outline of the projected band (a separate mesh of that feature), rendered
    at ss x the frame resolution so the distance is not quantized to whole pixels."""
    x0, y0, x1, y1 = WIN
    Ks = K.copy(); Ks[:2] *= ss; Ks[0, 2] -= x0 * ss; Ks[1, 2] -= y0 * ss
    m = R.persp_mask(Vb, Tb, Ks, rvec, tvec, (x1 - x0) * ss, (y1 - y0) * ss).astype(np.uint8)
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    pts = np.vstack([c.reshape(-1, 2) for c in cs]).astype(float) / ss + [x0, y0]
    return float(np.min(np.hypot(pts[:, 0] - u, pts[:, 1] - v)))


def rim_distance(K, rvec, tvec, u, v, r, z):
    a = np.linspace(0, 2 * np.pi, 1440, endpoint=False)
    P = np.stack([r * np.cos(a), r * np.sin(a), np.full_like(a, z)], 1)
    q, _ = cv2.projectPoints(P, rvec, tvec, K, None)
    return float(np.min(np.hypot(q[:, 0, 0] - u, q[:, 0, 1] - v)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--t", type=float, default=25.0)
    ap.add_argument("--out", default=str(HERE / "photo.json"))
    ap.add_argument("--overlays", default=None)
    ap.add_argument("--model-dir", default=str(PART))
    ap.add_argument("--focals", default="900,1200,1500,2000,2700,3600")
    a = ap.parse_args()
    this = Path(a.model_dir).resolve() == PART
    img = R.frame(a.video, a.t)
    sam, sam_score = R.sam_mask(cv2.cvtColor(img, cv2.COLOR_BGR2RGB), box=BOX)
    x0, y0, x1, y1 = WIN
    ref = sam[y0:y1, x0:x1].copy()
    ref[ROI_Y - y0:] = False
    m = L.load_module(str(Path(a.model_dir).resolve()))
    try:
        if hasattr(m, "PANEL_T"):
            m.PANEL_T = 0.0                  # ring up against the gasket, as in the video
        wp, _ = m.build("drawing")
    except Exception:                        # an older model that cannot take a zero panel
        m.PANEL_T = 0.05
        wp, _ = m.build("drawing")
    V, T = R.tess(wp, 0.15, 0.5)
    prof = []
    p_prev = None
    for f in [float(s) for s in a.focals.split(",")]:
        p, q = fit(V, T, f, ref, None if p_prev is None else np.concatenate([p_prev[:5], [p_prev[5] * f / prof[-1][0]]]))
        prof.append((f, q, p))
        p_prev = p
        print(f"f {f:.0f}: IoU {q:.4f}", flush=True)
    fb, qb, pb = max(prof, key=lambda r: r[1])
    near = [r[0] for r in prof if r[1] >= qb - 0.002]
    K = R.K_of(fb, 1280, 720)
    rvec, tvec = pb[:3].reshape(3, 1), pb[3:].reshape(3, 1)
    cad = render(V, T, K, rvec, tvec)
    cad[ROI_Y - y0:] = False
    bmean, b95 = R.boundary_dist(ref, cad, 1.0)
    named = []
    for name, kind, u, v, r, z0, z1 in NAMED + color_points(img):
        if kind == "rim":
            d = rim_distance(K, rvec, tvec, u, v, r, z0)
        else:
            band = L.ring(r, 0.0, z0 - 0.01, z1 + 0.01) if z1 > z0 else L.ring(r, 0.0, z0 - 0.3, z0)
            Vb, Tb = R.tess(band, 0.05, 0.2)
            d = sil_distance(Vb, Tb, K, rvec, tvec, u, v)
        named.append({"point": name, "uv_px": [round(float(u), 1), round(float(v), 1)], "model": f"r {r:g} at z {z0:g}"
                      + (f" to {z1:g}" if z1 != z0 else ""), "error_px": round(d, 2)})
    errs = np.array([n["error_px"] for n in named])
    px_per_mm = fb / float(tvec[2, 0])
    res = {"part": "idec/XW1E-BV402M-R", "model_dir": Path(a.model_dir).name,
           "source": {"video": "https://www.youtube.com/watch?v=-z-Z4rhkGzE", "time_s": a.t, "frame_px": [1280, 720],
                      "what": "Galco TV, IDEC XW Series E-Stops: middle unit (XW1E, ø40 head), contact block without terminal cover"},
           "segmentation": {"method": "SAM 2.1 hiera small, box prompt", "box_px": BOX, "score": round(sam_score, 3)},
           "region": f"rows above y {ROI_Y} (head to the top of the operator base)",
           "intrinsics": {"focal_px": fb, "focal_range_px": [min(near), max(near)],
                          "method": "focal profile: 6-DoF pose fitted by silhouette IoU at each focal; principal point at the "
                                    "image center, square pixels, no distortion",
                          "profile": [[r[0], round(r[1], 4)] for r in prof]},
           "pose": {"rvec": [round(float(v), 4) for v in rvec.ravel()], "tvec_mm": [round(float(v), 2) for v in tvec.ravel()],
                    "scale_px_per_mm_at_origin": round(px_per_mm, 3)},
           "iou": round(qb, 4), "boundary_mean_px": round(bmean, 2), "boundary_p95_px": round(b95, 2),
           "boundary_mean_mm": round(bmean / px_per_mm, 3), "boundary_p95_mm": round(b95 / px_per_mm, 3),
           "named_points": named, "reprojection_rms_px": round(float(np.sqrt(np.mean(errs ** 2))), 2),
           "reprojection_max_px": round(float(errs.max()), 2)}
    Path(a.out).write_text(json.dumps(res, indent=1))
    if a.overlays:
        ov = img.copy()
        full = np.zeros(img.shape[:2], bool); full[y0:y1, x0:x1] = cad
        for msk, col in ((sam, (0, 170, 0)), (full, (0, 0, 255))):
            e = cv2.morphologyEx(msk.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0
            ov[e] = col
        for n in named:
            cv2.circle(ov, tuple(int(round(c)) for c in n["uv_px"]), 3, (255, 0, 255), 1)
        cv2.line(ov, (x0, ROI_Y), (x1, ROI_Y), (255, 128, 0), 1)
        Path(a.overlays).mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(Path(a.overlays) / f"xw_photo{'' if this else '_before'}.png"), ov[240:620, 470:710])
    print(json.dumps({k: res[k] for k in ("iou", "boundary_mean_px", "boundary_p95_px", "reprojection_rms_px",
                                          "reprojection_max_px")}), res["intrinsics"]["focal_px"], res["intrinsics"]["focal_range_px"])


if __name__ == "__main__":
    main()
