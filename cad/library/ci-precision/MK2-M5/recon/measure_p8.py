"""Inside the head from P8, the cover-off photo taken from P1's tripod (vision env: OpenCV, SciPy).

P8 (CI's 2023 products collage, 432 x 320; the same frame as cielec.com's 2007 microbalance_closup.jpg) shows the
head with its cover and base ring removed. Its plate, connectors, clamp blocks and underside fittings map onto P1's
by one similarity (SIFT matches, RANSAC; about 0.4 P8 px median residual), so the camera never moved between the
two shots and P1's calibrated camera, at the final scale, serves P8 too: P8 pixel -> P1 pixel -> ray.

Measured here:
* the +X back mounting hole, hidden by the cover in P1 (the model mirrors the -X pair): the darkness-weighted center of
  each back hole, back-projected onto Z = T, compared with the -X back hole measured the same way;
* the sample-side hang-down hole in the plate top (where the wire enters), back-projected onto Z = T: an independent
  check of the hang-down axis (X, Y) and so of the scale k (the counter-side hole is hidden by a clamp block);
* two vertical posts beside the movement (not in the model before): bases on Z = T, heights from the vertical line
  through each base (measure_p1.height_above), diameters from the limbs;
* the movement block: X center, front face Y, depth and height fitted to SAM 2.1's P8 mask (sam_masks.py) outside
  the beam's rows and the yellow board showing above it (measure_board.py), with the width fixed at P7's (perspective-corrected, measure_p7.py; the two are run twice to agree).

    python measure_p8.py SRC_ROOT SAM_DIR      # writes results/p8_interior.json"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import cv2
import numpy as np
from scipy.optimize import minimize

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import measure_p1 as M  # noqa: E402

P8_FILE = "live/img/2023_05_products-microbalances-v2.png"
P1_FILE = "live/img/2018_04_RM-kit-pic-1.jpg"
T = M.T
PICKS = {  # P8 pixels (x, y), read on 12x zooms with a 2 px grid
    "hole_sample": {"center": (287.7, 127.6), "left": (281.0, 127.6), "right": (294.5, 127.6)},
    "post_left": {"top": (135.8, 31.0), "base": (135.8, 114.5), "limbs_at_base": (131.5, 140.0)},
    "post_right": {"top": (276.3, 28.3), "base": (276.3, 110.5), "limbs_at_base": (272.0, 280.5)},
    "screw_on_plate": (218.5, 155.8),   # small screw head in front of the movement, also in P7 at (200, 396.5)
}
BASE_SD_PX = 1.5        # where a post meets the polished plate (its reflection continues below)
PICK_SD_PX = 0.5
BEAM_ROWS = (66, 104)   # P8 rows holding the beam and its hooks, left out of the block fit
BLOCK_ROI = (140, 22, 300, 146)
def block_width() -> float:
    """P7's perspective-corrected width (measure_p7.py, which takes this file's depth: run the pair twice to agree)."""
    f = HERE / "results/p7_movement.json"
    if f.exists():
        m = json.loads(f.read_text())
        if "camera_to_face_mm" in m:
            return round(float(m["movement_width"]), 1)        # 0.1 mm, so the pair settles
    return 62.0


def find_p1_file(src: Path, rel: str) -> Path:
    p = src / rel
    if p.exists():
        return p
    hits = list(src.rglob(Path(rel).name))
    if not hits:
        raise FileNotFoundError(rel)
    return hits[0]


def register(src: Path) -> dict:
    a = cv2.imread(str(find_p1_file(src, P8_FILE)), cv2.IMREAD_GRAYSCALE)
    b = cv2.imread(str(find_p1_file(src, P1_FILE)), cv2.IMREAD_GRAYSCALE)
    sift = cv2.SIFT_create(8000)
    ka, da = sift.detectAndCompute(a, None)
    kb, db = sift.detectAndCompute(b, None)
    good = [m[0] for m in cv2.BFMatcher().knnMatch(da, db, k=2) if len(m) == 2 and m[0].distance < 0.8 * m[1].distance]
    pa = np.float32([ka[g.queryIdx].pt for g in good])
    pb = np.float32([kb[g.trainIdx].pt for g in good])
    S, inl = cv2.estimateAffinePartial2D(pa, pb, method=cv2.RANSAC, ransacReprojThreshold=4.0, maxIters=20000,
                                         confidence=0.9999, refineIters=50)
    inl = inl.ravel() == 1
    res = np.linalg.norm(pa[inl] @ S[:, :2].T + S[:, 2] - pb[inl], axis=1)
    scale = float(np.hypot(S[0, 0], S[1, 0]))
    return {"S": S.tolist(), "scale": round(scale, 5), "rotation_deg": round(float(np.degrees(np.arctan2(S[1, 0], S[0, 0]))), 4),
            "matches": len(good), "inliers": int(inl.sum()), "median_residual_p1_px": round(float(np.median(res)), 3),
            "p90_residual_p1_px": round(float(np.percentile(res, 90)), 3),
            "inlier_extent_p8_px": [round(float(v), 1) for v in (pa[inl, 0].min(), pa[inl, 1].min(), pa[inl, 0].max(), pa[inl, 1].max())]}


class P8Cam:
    """P1's camera (final scale) followed by the P1 -> P8 similarity."""

    def __init__(self, S):
        self.S = np.asarray(S, float)
        self.Ai = np.linalg.inv(self.S[:, :2])

    def to_p1(self, uv):
        return self.S[:, :2] @ np.asarray(uv, float) + self.S[:, 2]

    def project(self, X):
        return (M.CAM.project(np.atleast_2d(X)) - self.S[:, 2]) @ self.Ai.T

    def on_top(self, uv):
        return M.on_plane(self.to_p1(uv), [0.0, 0.0, 1.0], T)

    def height(self, base3d, uv_top):
        return float(M.height_above(base3d, self.to_p1(uv_top)))


def box_corners(xc, yf, d, h, w=62.0):
    xs, ys, zs = (xc - w / 2, xc + w / 2), (yf, yf + d), (T, T + h)
    return np.array([(x, y, z) for x in xs for y in ys for z in zs])


def yellow_strip(src: Path) -> np.ndarray:
    """The yellow board's sliver above the block's back-top edge (it stands 15.9 mm behind the block, measure_board.py), rows < 60."""
    hsv = cv2.cvtColor(cv2.imread(str(find_p1_file(src, P8_FILE))), cv2.COLOR_BGR2HSV)
    m = ((hsv[..., 0] >= 18) & (hsv[..., 0] <= 40) & (hsv[..., 1] > 70) & (hsv[..., 2] > 110)).astype(np.uint8)
    m[60:, :] = 0
    return cv2.dilate(m, np.ones((3, 3), np.uint8))


MOUNT_HOLE_BOXES = {"minus_x_back": (58, 120, 80, 132), "plus_x_back": (296, 88, 318, 100)}   # P8 px (x0, y0, x1, y1)
MODEL_MINUS_X_BACK = (-74.95, 30.56)    # build.py HOLES, measured in P1


def mount_holes(cam: P8Cam, src: Path) -> dict:
    """Darkness-weighted centers of the two back mounting holes, back-projected onto the plate top. The estimator is
    biased (the dark part of a hole seen from above is its far wall), so the +X hole is also placed relative to the -X
    one, measured the same way: the two readings bracket it."""
    g = cv2.cvtColor(cv2.imread(str(find_p1_file(src, P8_FILE))), cv2.COLOR_BGR2GRAY).astype(float)
    res = {}
    for name, (x0, y0, x1, y1) in MOUNT_HOLE_BOXES.items():
        p = g[y0:y1, x0:x1]
        bg = float(np.median(g[y0 - 4:y1 + 4, x0 - 6:x1 + 6]))
        thr = 0.5 * (p.min() + bg)
        ys, xs = np.nonzero(p < thr)
        w = thr - p[ys, xs]
        uv = (x0 + float((xs * w).sum() / w.sum()), y0 + float((ys * w).sum() / w.sum()))
        res[name] = {"p8_px": [round(uv[0], 2), round(uv[1], 2)], "xy": [round(float(v), 2) for v in cam.on_top(uv)[:2]]}
    d = np.subtract(res["plus_x_back"]["xy"], res["minus_x_back"]["xy"])
    res["plus_x_back_relative_to_minus_x"] = [round(MODEL_MINUS_X_BACK[0] + float(d[0]), 2), round(MODEL_MINUS_X_BACK[1] + float(d[1]), 2)]
    res["note"] = ("the +X front hole falls in the collage's next photo; 0.5 P8 px moves a center by up to 0.4 mm in X and "
                   "0.8 mm in Y")
    return res


def block_fit(cam: P8Cam, sam_dir: Path, src: Path) -> dict:
    sam = np.load(sam_dir / "P8_movement_mask.npy").astype(np.uint8)
    x0, y0, x1, y1 = BLOCK_ROI
    up = 4
    tgt = cv2.resize(sam[y0:y1, x0:x1], None, fx=up, fy=up, interpolation=cv2.INTER_NEAREST)
    keep = np.ones_like(tgt)
    keep[(BEAM_ROWS[0] - y0) * up:(BEAM_ROWS[1] - y0) * up, :] = 0
    ys = yellow_strip(src)
    keep[cv2.resize(ys[y0:y1, x0:x1], None, fx=up, fy=up, interpolation=cv2.INTER_NEAREST) > 0] = 0

    w = block_width()

    def iou(p, width=None):
        xc, yf, d, h = p
        uv = (cam.project(box_corners(xc, yf, d, h, width or w)) - (x0, y0)) * up
        hull = cv2.convexHull(np.round(uv * 8).astype(np.int32))
        m = np.zeros_like(tgt)
        cv2.fillConvexPoly(m, hull, 1, shift=3)
        a, b = m & keep, tgt & keep
        return float((a & b).sum() / max(1, (a | b).sum()))

    best = None
    for xc in np.arange(-3.0, 3.01, 1.0):
        for yf in np.arange(-20.0, -5.9, 1.0):
            for d in np.arange(16.0, 40.1, 2.0):
                for h in (46.0, 48.5, 51.0):
                    v = iou((xc, yf, d, h))
                    if best is None or v > best[0]:
                        best = (v, (xc, yf, d, h))
    r = minimize(lambda p: -iou(p), np.array(best[1]), method="Nelder-Mead",
                 options={"xatol": 0.02, "fatol": 1e-5, "maxiter": 600, "initial_simplex": np.array(best[1]) + np.vstack(
                     [np.zeros(4), np.diag([0.6, 0.8, 1.5, 0.8])])})
    p = r.x
    out = {"x_center": round(float(p[0]), 2), "front_y": round(float(p[1]), 2), "depth": round(float(p[2]), 2),
           "height": round(float(p[3]), 2), "iou_outside_beam_rows": round(-float(r.fun), 4), "width_fixed": round(w, 2),
           "left_out": "the beam's rows and the yellow board showing above the block's back-top edge",
           "yellow_strip_px": int(ys.sum())}
    # 1 sigma per parameter: the change that costs 0.005 IoU (about one pixel of edge along the block's outline)
    sd = {}
    for i, k in enumerate(("x_center", "front_y", "depth", "height")):
        for step in np.arange(0.1, 12.0, 0.1):
            q1, q2 = p.copy(), p.copy()
            q1[i] += step
            q2[i] -= step
            if min(iou(q1), iou(q2)) < -r.fun - 0.005:
                sd[k] = round(float(step), 1)
                break
    out["sd"] = sd
    # what the model had before (centered on the cover axis, front face 1.5 mm behind the hang-down line)
    out["iou_previous_model"] = round(iou((-0.40, -16.79, 34.4, 48.5), 62.0), 4)
    out["iou_at_p7_height"] = round(iou((p[0], p[1], p[2], 48.5)), 4)
    return out


def main(src_root: str, sam_dir: str) -> None:
    src = Path(src_root)
    reg = register(src)
    cam = P8Cam(reg["S"])
    out = {"registration_p8_to_p1": reg}
    print("registration", {k: v for k, v in reg.items() if k != "S"})
    h = PICKS["hole_sample"]
    c = cam.on_top(h["center"])
    jit = [cam.on_top(np.add(h["center"], d)) for d in ((PICK_SD_PX, 0), (0, PICK_SD_PX))]
    out["hole_sample"] = {"xyz": [round(float(v), 2) for v in c],
                          "sd_xy": [round(float(abs(jit[0][0] - c[0]) + abs(jit[1][0] - c[0])), 2),
                                    round(float(abs(jit[0][1] - c[1]) + abs(jit[1][1] - c[1])), 2)],
                          "width_mm": round(float(np.linalg.norm(cam.on_top(h["left"]) - cam.on_top(h["right"]))), 2)}
    for name in ("post_left", "post_right"):
        p = PICKS[name]
        b = cam.on_top(p["base"])
        hgt = cam.height(b, p["top"])
        lo, hi = cam.on_top((p["base"][0], p["base"][1] - BASE_SD_PX)), cam.on_top((p["base"][0], p["base"][1] + BASE_SD_PX))
        dia = float(np.linalg.norm(cam.on_top((p["limbs_at_base"][0], p["base"][1])) - cam.on_top((p["limbs_at_base"][1], p["base"][1]))))
        out[name] = {"base_xy": [round(float(b[0]), 2), round(float(b[1]), 2)],
                     "base_sd_xy": [round(float(abs(hi[0] - lo[0]) / 2), 2), round(float(abs(hi[1] - lo[1]) / 2), 2)],
                     "height_above_plate": round(hgt, 2),
                     "height_sd": round(abs(cam.height(hi, p["top"]) - cam.height(lo, p["top"])) / 2, 2),
                     "diameter": round(dia, 2)}
    sc = cam.on_top(PICKS["screw_on_plate"])
    out["screw_on_plate"] = {"xyz": [round(float(v), 2) for v in sc], "note": "seen in P7 too; measure_p7.py takes P7's camera "
                             "height from its drop below the block"}
    out["mount_holes"] = mount_holes(cam, src)
    out["block"] = block_fit(cam, Path(sam_dir), src)
    (HERE / "results/p8_interior.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k != "registration_p8_to_p1"}, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
