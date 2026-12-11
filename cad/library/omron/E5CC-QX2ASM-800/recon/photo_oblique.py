"""Oblique video-frame check of the E5CC reconstruction (bezel depth, body and adapter seen at an angle); writes
recon/photo_oblique.json. Reproduces that file from its defaults.

    /tmp/cadvenv/bin/python -I recon/photo_oblique.py --video 4DD5BkDlc2Q.mp4 [--frame 450] [--out ...] [--overlays DIR]

Frame: EPSTEC, "E5CC RX2ASM 800 Omron digital temperature controller" (https://www.youtube.com/watch?v=4DD5BkDlc2Q),
frame 450 at 60 fps (0:07.50), 1920 x 1080: a loose E5CC-RX2ASM-800 lying on a carpet with its mounting adapter
fitted and no panel, seen from above the front-left corner, so the bezel's 4 mm depth, the adapter, the body's top
(vent slots) and the terminal block are all in view. The E5CC-800 family shares the 48 x 48 bezel, the 60 mm body,
the terminal block and the adapter, so the output type (relay here, voltage/SSR on the -QX2ASM) does not matter.
Third-party material: the frame is read into memory (overlays go to a /tmp folder you name); nothing from the
video is committed.

Method (as the idec photo.py checks)
1. SAM 2.1 (hiera small) mask of the whole unit from a box prompt.
2. Model: drawing(panel_t, cover=False), i.e. bezel, packing, body and adapter. With no panel the adapter is pushed
   up to the packing, so panel_t = 0 (the adapter's front at z = 0); panel_t = -1 (no packing, adapter on the
   bezel's back face) is scored too and the better one is kept.
3. Pose: a deterministic global search over orientations with the front face toward the camera and on the
   frame's left, where the display is (quarter resolution, fixed seed), then Powell on the
   silhouette IoU at full resolution for each focal of a profile (pinhole: square pixels, principal point at the
   image center, no distortion), each focal warm-started from the previous one in list order.
4. The video's adapter differs from the model's (its visible screw is on the other diagonal, its bars are
   shorter), so it is clipped: its outline in the frame (a hand-traced polygon, grown 8 px) is left out of both
   masks and the model is the bezel, packing and body, refitted at each focal. The pose found with the full model
   is the start.
5. Held-out points, not used in the fit, read by hand off the frame at 2x zoom (about +/-4 px): the centers of
   the five keys, which stand out along the bezel's lower edge in this view. The adapter screw in view is
   back-projected and reported instead. The display window is too dark against the black bezel to read reliably.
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
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402
import recon_tools as R  # noqa: E402

URL = "https://www.youtube.com/watch?v=4DD5BkDlc2Q"
FPS = 60.0
W_IMG, H_IMG = 1920, 1080
BOX = [530, 120, 1320, 900]              # SAM prompt (frame px): the whole unit
WIN = (500, 90, 1350, 930)               # crop window for rendering (x0, y0, x1, y1)
F0 = 1800.0                              # focal for the global orientation search
FOCALS = "1200,1500,1800,2200,2700,3300,4000"
PANELS = "0,-1"
KEYS_UV = [(601, 583), (633, 637), (667, 692), (702, 752), (738, 808)]   # key centers, frame px (x = -17 ... +17)
SCREW_UV = (1028, 527)                   # adapter screw head (pan head) center, frame px
FACE_U_MAX = 800.0
# the adapter's outline in the frame (px, traced by hand; its left side is the bezel's back edge), grown by CLIP_GROW
ADAPTER_POLY = [(590, 290), (735, 228), (800, 335), (890, 335), (955, 430), (1010, 480), (1045, 505), (1045, 560),
                (1015, 610), (945, 800), (865, 875), (825, 870), (605, 335)]
CLIP_GROW = 8                       # the display (front face) is left of this column in the frame


def render(V, T, K, rvec, tvec, s=1.0):
    x0, y0, x1, y1 = WIN
    Kc = K.copy(); Kc[0, 2] -= x0; Kc[1, 2] -= y0; Kc[:2] *= s
    return R.persp_mask(V, T, Kc, rvec, tvec, int(round((x1 - x0) * s)), int(round((y1 - y0) * s)))


def score(V, T, K, p, ref, s=1.0, keep=None):
    m = render(V, T, K, p[:3].reshape(3, 1), p[3:].reshape(3, 1), s)
    return R.iou(m if keep is None else m & keep, ref)


def global_search(V, T, ref4, f, n=4000, seed=0):
    """Random rotations (fixed seed); translation from the mask's centroid and size. Returns the best few poses."""
    rng = np.random.default_rng(seed)
    K = R.K_of(f, W_IMG, H_IMG)
    ys, xs = np.nonzero(ref4)
    cu, cv = xs.mean() / 0.25 + WIN[0], ys.mean() / 0.25 + WIN[1]
    size_px = np.sqrt(ref4.sum()) / 0.25
    c = V.mean(0)
    D = f * 62.0 / size_px                   # the unit's projected size is roughly 60 mm across
    out = []
    for _ in range(n):
        q = rng.normal(size=4); q /= np.linalg.norm(q)
        w, x, y, z = q
        Rm = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                       [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                       [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
        if Rm[2, 2] > -0.2:                  # the front face (+Z) is in view, so it must face the camera
            continue
        rvec = cv2.Rodrigues(Rm)[0]
        t = np.array([(cu - W_IMG / 2) * D / f, (cv - H_IMG / 2) * D / f, D]) - Rm @ c
        uf = (K @ (Rm @ np.array([0.0, 0.0, 5.0]) + t))
        if uf[0] / uf[2] > FACE_U_MAX:       # and the face lies on the frame's left, where the display is
            continue
        p = np.concatenate([rvec.ravel(), t])
        out.append((score(V, T, K, p, ref4, 0.25), p))
    out.sort(key=lambda r: -r[0])
    return out[:8]


def fit(V, T, f, ref, p0, s=1.0, passes=2, keep=None):
    from scipy.optimize import minimize
    K = R.K_of(f, W_IMG, H_IMG)
    p = p0.copy()
    q = 0.0
    for k in range(passes):
        scale = np.array([0.02, 0.02, 0.02, 0.5, 0.5, 0.02 * p[5]]) / (k + 1)
        pk = p.copy()
        obj = lambda d: 1.0 - score(V, T, K, pk + d * scale, ref, s, keep)  # noqa: E731
        best = minimize(obj, np.zeros(6), method="Powell", options={"xtol": 0.02, "ftol": 1e-6, "maxfev": 3000})
        p, q = pk + best.x * scale, 1.0 - best.fun
    return p, q


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--frame", type=int, default=450)
    ap.add_argument("--out", default=str(HERE / "photo_oblique.json"))
    ap.add_argument("--overlays", default=None)
    ap.add_argument("--model-dir", default=str(PART))
    ap.add_argument("--focals", default=FOCALS)
    ap.add_argument("--panels", default=PANELS)
    a = ap.parse_args()
    cap = cv2.VideoCapture(a.video)
    cap.set(cv2.CAP_PROP_POS_FRAMES, a.frame)
    ok, img = cap.read()
    cap.release()
    assert ok and img.shape[:2] == (H_IMG, W_IMG), "frame not read"
    sam, sam_score = R.sam_mask(cv2.cvtColor(img, cv2.COLOR_BGR2RGB), box=BOX)
    x0, y0, x1, y1 = WIN
    ref = sam[y0:y1, x0:x1].copy()
    ref4 = cv2.resize(ref.astype(np.uint8), None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA) > 0
    m = L.load_module(str(Path(a.model_dir).resolve()))
    results = {}
    for pt in [float(s) for s in a.panels.split(",")]:
        V, T = R.tess(m.drawing(panel_t=pt, cover=False), 0.1, 0.3)
        cands = global_search(V, T, ref4, F0)
        best = None
        for q4, p in cands:
            p1, q1 = fit(V, T, F0, ref4, p, 0.25, passes=1)
            if best is None or q1 > best[1]:
                best = (p1, q1)
        p, q = fit(V, T, F0, ref, best[0], 1.0)
        print(f"panel_t {pt}: search {cands[0][0]:.3f}, f {F0:.0f} IoU {q:.4f}", flush=True)
        results[pt] = (q, p, V, T)
    pt = max(results, key=lambda k: results[k][0])
    q0, p0, Vf, Tf = results[pt]
    # The video's adapter does not match the model's (its visible screw sits where the model has none, and its bars
    # are shorter), so the adapter is clipped: its outline in the frame (traced by hand, grown by CLIP_GROW px) is
    # left out of both masks, and the model is the bezel, packing and body only.
    clip = np.zeros(ref.shape, np.uint8)
    cv2.fillPoly(clip, [np.array([(u - x0, v - y0) for u, v in ADAPTER_POLY], np.int32)], 1)
    keep = ~(cv2.dilate(clip, np.ones((2 * CLIP_GROW + 1, 2 * CLIP_GROW + 1), np.uint8)) > 0)
    refc = ref & keep
    # the bezel, packing and body do not depend on panel_t (only the adapter does); at panel_t 0 the adapter's front
    # is at z 0, so keeping solids that reach above z 0.5 drops it
    solids = [sd for sd in m.drawing(panel_t=0.0, cover=False).val().Solids() if sd.BoundingBox().zmax > 0.5]
    V, T = R.tess(cq.Workplane("XY").newObject([cq.Compound.makeCompound(solids)]), 0.1, 0.3)
    focals = [float(s) for s in a.focals.split(",")]
    prof, p_prev, f_prev = [], p0, F0
    order = sorted(focals, key=lambda f: abs(f - F0))       # warm-start outward from F0, deterministic
    for f in order:
        pinit = np.concatenate([p_prev[:5], [p_prev[5] * f / f_prev]])
        p, q = fit(V, T, f, refc, pinit, keep=keep)
        prof.append((f, q, p))
        p_prev, f_prev = p, f
        print(f"f {f:.0f}: IoU {q:.4f}", flush=True)
    prof.sort(key=lambda r: r[0])
    fb, qb, pb = max(prof, key=lambda r: r[1])
    near = [r[0] for r in prof if r[1] >= qb - 0.002]
    K = R.K_of(fb, W_IMG, H_IMG)
    rvec, tvec = pb[:3].reshape(3, 1), pb[3:].reshape(3, 1)
    cad = render(V, T, K, rvec, tvec) & keep
    bmean, b95 = R.boundary_dist(refc, cad, 1.0)
    iou_full = {f"{k:g}": round(score(*R.tess(m.drawing(panel_t=k, cover=False), 0.1, 0.3), K, pb, ref), 4) for k in results}
    za = -pt
    key_z = m.BEZEL_T + m.PACKING_T - m.FACE_RECESS + (m.KEY_PROUD - 0.3) / 2       # mid-height of a key
    P = [(x, m.KEY_Y, key_z) for x in m.KEY_X]
    names = [f"key {i + 1} center (x {x:+g})" for i, x in enumerate(m.KEY_X)]
    hd, ht = m.SCREW_HEAD
    zh = -m.ADAPTER_D - m.SCREW_PROUD + ht / 2            # screw head center, adapter on the packing (panel_t 0)
    Rm = cv2.Rodrigues(rvec)[0]
    ray = np.linalg.inv(K) @ np.array([SCREW_UV[0], SCREW_UV[1], 1.0])
    o = -Rm.T @ tvec.ravel(); d = Rm.T @ ray                 # camera center and ray in model coordinates
    hit = o + d * (zh - o[2]) / d[2]
    sc = m.ADAPTER_SCREWS
    cand = ([((-x, y), "mirrored in x") for x, y in sc] + [((x, y), "as modeled") for x, y in sc]
            + [((-y, x), "quarter turn") for x, y in sc] + [((y, -x), "quarter turn the other way") for x, y in sc])
    mir = [(x, y, zh) for (x, y), _ in cand]
    qm, _ = cv2.projectPoints(np.array(mir, float), rvec, tvec, K, None)
    dm = np.hypot(qm[:, 0, 0] - SCREW_UV[0], qm[:, 0, 1] - SCREW_UV[1])
    screw = {"uv_px": list(SCREW_UV), "back_projected_mm": [round(float(c), 1) for c in hit],
             "model_screws_xy_mm": [list(xy) for xy in sc],
             "reprojection_px": {f"({x:g}, {y:g}) {lab}": round(float(dm[k]), 1) for k, ((x, y), lab) in enumerate(cand)},
             "note": "the screw's head is at the rear (backed out on this loose unit), so the adapter is not on back to "
                     "front; half a turn about the unit's axis keeps the drawing's diagonal and a quarter turn puts the "
                     "screws beside the bezel (see the distances). The screw in view sits where the model's upper screw "
                     "would be with the adapter mirrored in x: this unit's screws are on the other diagonal from the "
                     "drawing. The drawing's front and rear views agree with each other, so build.py keeps them; the "
                     "adapter is clipped from the comparison"}
    obs = KEYS_UV
    q, _ = cv2.projectPoints(np.array(P, float), rvec, tvec, K, None)
    named = []
    for name, pm, (u, v), (qu, qv) in zip(names, P, obs, q[:, 0]):
        named.append({"point": name, "model_mm": [round(c, 2) for c in pm], "uv_px": [u, v],
                      "model_px": [round(float(qu), 1), round(float(qv), 1)], "error_px": round(float(np.hypot(qu - u, qv - v)), 2)})
    errs = np.array([n["error_px"] for n in named])
    zc = float((Rm @ np.array([0.0, 0.0, 5.0]) + tvec.ravel())[2])     # camera depth of the bezel front
    px_per_mm = fb / zc
    tilt = float(np.degrees(np.arccos(abs(Rm[2, 2]))))                  # angle between the view axis and the bezel normal
    res = {"part": "omron/E5CC-QX2ASM-800", "check": "oblique video frame (photo_oblique.py)",
           "source": {"video": URL, "frame_index": a.frame, "time_s": round(a.frame / FPS, 3), "frame_px": [W_IMG, H_IMG],
                      "what": "EPSTEC product clip: a loose E5CC-RX2ASM-800 on a carpet with its mounting adapter, no panel, "
                              "seen from above the front-left corner"},
           "segmentation": {"method": "SAM 2.1 hiera small, box prompt", "box_px": BOX, "score": round(sam_score, 3)},
           "model": {"call": f"drawing(panel_t={pt:g}, cover=False) for the search; its bezel, packing and body "
                             "(which do not depend on panel_t) for the comparison",
                     "panel_t_note": "no panel in the video, so the adapter sits up against the unit; panel_t 0 (adapter on the "
                                     "packing) and -1 (no packing, adapter on the bezel's back face) were both fitted",
                     "panel_t_iou_at_f0": {f"{k:g}": round(v[0], 4) for k, v in results.items()},
                     "compared": "bezel, packing and body (with the terminal block); the adapter is clipped: its outline in "
                                 "the frame (hand-traced polygon, grown 8 px) is left out of both masks and the model omits it",
                     "adapter_polygon_px": [list(v) for v in ADAPTER_POLY],
                     "iou_with_adapter_at_final_pose": iou_full},
           "adapter_screw": screw,
           "view": {"angle_to_bezel_normal_deg": round(tilt, 1), "camera_distance_mm": round(zc, 1)},
           "intrinsics": {"focal_px": fb, "focal_range_px": [min(near), max(near)],
                          "method": "focal profile: 6-DoF pose fitted by silhouette IoU at each focal (warm starts outward "
                                    "from 1800 px); principal point at the image center, square pixels, no distortion",
                          "profile": [[r[0], round(r[1], 4)] for r in prof]},
           "pose": {"rvec": [round(float(v), 4) for v in rvec.ravel()], "tvec_mm": [round(float(v), 2) for v in tvec.ravel()],
                    "scale_px_per_mm_at_bezel_front": round(px_per_mm, 3)},
           "iou": round(qb, 4), "boundary_mean_px": round(bmean, 2), "boundary_p95_px": round(b95, 2),
           "boundary_mean_mm": round(bmean / px_per_mm, 3), "boundary_p95_mm": round(b95 / px_per_mm, 3),
           "compared_px": int(refc.sum()), "clipped_px": int((ref & ~keep).sum()),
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
            cv2.circle(ov, tuple(int(c) for c in n["uv_px"]), 5, (255, 0, 255), 1)
            cv2.drawMarker(ov, tuple(int(round(c)) for c in n["model_px"]), (255, 0, 0), cv2.MARKER_CROSS, 10, 1)
        Path(a.overlays).mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(Path(a.overlays) / "e5cc_oblique.png"), ov[y0:y1, x0:x1])
    print(json.dumps({k: res[k] for k in ("iou", "boundary_mean_px", "boundary_p95_px", "reprojection_rms_px",
                                          "reprojection_max_px")}), fb, [min(near), max(near)], "panel_t", pt)


if __name__ == "__main__":
    main()
