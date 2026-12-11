"""Shared reconstruction checks for the panel-device parts (IDEC, Omron, TDK-Lambda).

Two kinds of reference view:
  * the maker's drawing views (orthographic, scale read from the drawing's own arrow tips): the drawing's
    silhouette is rasterized from the PDF vector paths inside the part's envelope box and hole-filled; the
    CAD is projected with the same scale and origin; IoU and the boundary distance are reported.
  * photos and video frames (perspective): intrinsics from the plane homography of a face of known size
    (principal point at the image center, square pixels, no skew; distortion neglected), pose by PnP on
    named 3D points, CAD silhouette projected through that camera, compared with a SAM 2 mask; IoU and the
    reprojection error of the named points are reported.
Third-party images stay in /tmp: overlays that contain the maker's drawing or a photo are never committed.
Units: mm. Untrusted inputs (PDFs, frames) are read as data only.
"""
from __future__ import annotations

import math
from pathlib import Path

import cv2
import numpy as np


# ------------------------------------------------------------------ CAD tessellation and projection
def tess(shape, tol=0.05, ang=0.2):
    """(V (n,3) float, T (m,3) int) for a cadquery Shape or Workplane."""
    import cadquery as cq
    if isinstance(shape, cq.Workplane):
        shape = cq.Compound.makeCompound([v for v in shape.vals() if isinstance(v, cq.Shape)])
    vs, ts = shape.tessellate(tol, ang)
    V = np.array([[v.x, v.y, v.z] for v in vs], float)
    T = np.array(ts, int)
    return V, T


class Canvas:
    """A 2D view window in mm, rasterized at ppm pixels per mm; v up."""

    def __init__(self, umin, umax, vmin, vmax, ppm=20.0):
        self.umin, self.umax, self.vmin, self.vmax, self.ppm = umin, umax, vmin, vmax, ppm
        self.w = int(round((umax - umin) * ppm))
        self.h = int(round((vmax - vmin) * ppm))

    def px(self, u, v):
        return np.stack([(np.asarray(u) - self.umin) * self.ppm, (self.vmax - np.asarray(v)) * self.ppm], -1)

    def blank(self):
        return np.zeros((self.h, self.w), np.uint8)


def ortho_mask(V, T, proj, canvas: Canvas):
    """Silhouette of a mesh under an orthographic projection proj(V)->(u, v) in mm."""
    uv = proj(V)
    P = canvas.px(uv[:, 0], uv[:, 1])
    m = canvas.blank()
    tri = np.round(P[T] * 16).astype(np.int32)  # 4 fractional bits
    for t in tri:
        cv2.fillConvexPoly(m, t, 255, lineType=cv2.LINE_8, shift=4)
    return m > 0


# ------------------------------------------------------------------ maker's drawing silhouettes
def drawing_raster(pdf, page, x0_pt, y0_pt, s_pt_per_mm, canvas: Canvas, flip_u=False):
    """Grayscale raster of the drawing in the canvas frame: u = (x - x0)/s (or -(x - x0)/s if flip_u), v = (y0 - y)/s."""
    import pymupdf
    d = pymupdf.open(pdf)
    p = d[page - 1]
    if not flip_u:
        xa, xb = x0_pt + canvas.umin * s_pt_per_mm, x0_pt + canvas.umax * s_pt_per_mm
    else:
        xa, xb = x0_pt - canvas.umax * s_pt_per_mm, x0_pt - canvas.umin * s_pt_per_mm
    ya, yb = y0_pt - canvas.vmax * s_pt_per_mm, y0_pt - canvas.vmin * s_pt_per_mm
    z = canvas.ppm / s_pt_per_mm
    pix = p.get_pixmap(matrix=pymupdf.Matrix(z, z), clip=pymupdf.Rect(xa, ya, xb, yb), colorspace=pymupdf.csGRAY)
    img = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width)
    img = cv2.resize(img, (canvas.w, canvas.h), interpolation=cv2.INTER_AREA)
    if flip_u:
        img = img[:, ::-1].copy()
    return img


def drawing_mask(img, canvas: Canvas, box_mm, open_mm=0.35, thresh=170, erase_mm=()):
    """Filled silhouette from drawn outlines inside box_mm=(umin, umax, vmin, vmax); erase_mm: boxes to blank first."""
    from scipy import ndimage as ndi
    lines = img < thresh
    keep = np.zeros_like(lines)
    a = canvas.px([box_mm[0], box_mm[1]], [box_mm[3], box_mm[2]])
    (c0, r0), (c1, r1) = np.floor(a[0]).astype(int), np.ceil(a[1]).astype(int)
    keep[max(r0, 0):r1, max(c0, 0):c1] = True
    lines &= keep
    for e in erase_mm:
        b = canvas.px([e[0], e[1]], [e[3], e[2]])
        (q0, s0), (q1, s1) = np.floor(b[0]).astype(int), np.ceil(b[1]).astype(int)
        lines[max(s0, 0):s1, max(q0, 0):q1] = False
    filled = ndi.binary_fill_holes(lines)
    k = max(1, int(round(open_mm * canvas.ppm)))
    se = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k + 1, 2 * k + 1))
    return cv2.morphologyEx(filled.astype(np.uint8), cv2.MORPH_OPEN, se) > 0


def iou(a, b):
    a, b = a.astype(bool), b.astype(bool)
    u = np.logical_or(a, b).sum()
    return float(np.logical_and(a, b).sum() / u) if u else float("nan")


def boundary_dist(a, b, ppm):
    """Mean and 95th percentile distance (mm) from a's boundary to b's boundary (symmetric average)."""
    def edge(m):
        m = m.astype(np.uint8)
        return cv2.morphologyEx(m, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0
    ea, eb = edge(a), edge(b)
    da = cv2.distanceTransform((~eb).astype(np.uint8), cv2.DIST_L2, 5)
    db = cv2.distanceTransform((~ea).astype(np.uint8), cv2.DIST_L2, 5)
    d = np.concatenate([da[ea], db[eb]]) / ppm
    return float(d.mean()), float(np.percentile(d, 95))


def overlay(img_gray, cad_mask, ref_mask, path):
    """Check-by-eye image (kept in /tmp): drawing or photo in gray, CAD silhouette edge in red, reference edge in green."""
    base = cv2.cvtColor(img_gray, cv2.COLOR_GRAY2BGR) if img_gray.ndim == 2 else img_gray.copy()
    for m, col in ((ref_mask, (0, 170, 0)), (cad_mask, (0, 0, 255))):
        e = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0
        base[e] = col
    cv2.imwrite(str(path), base)


# ------------------------------------------------------------------ cameras for photos and video frames
def focal_from_homography(H, cx, cy):
    """Focal length (px) from a plane-to-image homography, principal point (cx, cy), zero skew, unit aspect.

    Uses both of Zhang's constraints (h1.w.h2 = 0, h1.w.h1 = h2.w.h2) in least squares for 1/f^2."""
    Tc = np.array([[1, 0, -cx], [0, 1, -cy], [0, 0, 1.0]])
    Hn = Tc @ H
    h1, h2 = Hn[:, 0], Hn[:, 1]
    # w = diag(1/f^2, 1/f^2, 1): constraints a*(1/f^2) + b = 0
    a1, b1 = h1[0] * h2[0] + h1[1] * h2[1], h1[2] * h2[2]
    a2, b2 = (h1[0] ** 2 + h1[1] ** 2) - (h2[0] ** 2 + h2[1] ** 2), h1[2] ** 2 - h2[2] ** 2
    A = np.array([a1, a2]); B = -np.array([b1, b2])
    x = float(A @ B / (A @ A))  # 1/f^2
    return math.sqrt(1.0 / x) if x > 0 else float("nan")


def K_of(f, w, h):
    return np.array([[f, 0, w / 2.0], [0, f, h / 2.0], [0, 0, 1.0]])


def pnp(obj_pts, img_pts, K):
    obj = np.asarray(obj_pts, float).reshape(-1, 3)
    img = np.asarray(img_pts, float).reshape(-1, 2)
    ok, rvec, tvec = cv2.solvePnP(obj, img, K, None, flags=cv2.SOLVEPNP_SQPNP)   # global, then refined
    rvec, tvec = cv2.solvePnPRefineLM(obj, img, K, None, rvec, tvec)
    proj, _ = cv2.projectPoints(obj, rvec, tvec, K, None)
    err = np.linalg.norm(proj.reshape(-1, 2) - img, axis=1)
    return rvec, tvec, err


def persp_mask(V, T, K, rvec, tvec, w, h):
    P, _ = cv2.projectPoints(V, rvec, tvec, K, None)
    P = P.reshape(-1, 2)
    m = np.zeros((h, w), np.uint8)
    tri = np.round(P[T] * 16).astype(np.int32)
    for t in tri:
        cv2.fillConvexPoly(m, t, 255, shift=4)
    return m > 0


_SAM = None


def sam_mask(img_rgb, box=None, points=None, labels=None,
             ckpt="/tmp/r15/models/sam2.1_hiera_small.pt", cfg="configs/sam2.1/sam2.1_hiera_s.yaml"):
    """Best SAM 2 mask for a box (x0, y0, x1, y1) and/or points; CPU."""
    global _SAM
    import torch
    from sam2.build_sam import build_sam2
    from sam2.sam2_image_predictor import SAM2ImagePredictor
    if _SAM is None:
        _SAM = SAM2ImagePredictor(build_sam2(cfg, ckpt, device="cpu"))
    with torch.inference_mode():
        _SAM.set_image(img_rgb)
        masks, scores, _ = _SAM.predict(point_coords=None if points is None else np.asarray(points, float),
                                        point_labels=None if labels is None else np.asarray(labels),
                                        box=None if box is None else np.asarray(box, float), multimask_output=True)
    i = int(np.argmax(scores))
    return masks[i] > 0, float(scores[i])


def frame(video, t_s, out=None):
    """One frame (BGR) of a local video at t seconds."""
    cap = cv2.VideoCapture(str(video))
    cap.set(cv2.CAP_PROP_POS_MSEC, t_s * 1000.0)
    ok, img = cap.read()
    cap.release()
    if not ok:
        raise RuntimeError(f"no frame at {t_s} s in {video}")
    if out:
        cv2.imwrite(str(out), img)
    return img


def sharpness(img):
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if img.ndim == 3 else img
    return float(cv2.Laplacian(g, cv2.CV_64F).var())


def shift_mask(m, di, dj):
    """m moved by di columns (right) and dj rows (down), zero fill."""
    out = np.zeros_like(m)
    h, w = m.shape
    out[max(dj, 0):h + min(dj, 0), max(di, 0):w + min(di, 0)] = m[max(-dj, 0):h + min(-dj, 0), max(-di, 0):w + min(-di, 0)]
    return out


def register_iou(ref, cad0, canvas: Canvas, search=1.0):
    """Best IoU of cad0 moved by whole pixels within +/-search mm; returns (iou, du_mm, dv_mm, moved mask)."""
    k = int(round(search * canvas.ppm))
    best = None
    for di in range(-k, k + 1):
        for dj in range(-k, k + 1):
            cad = shift_mask(cad0, di, dj)
            q = iou(ref, cad)
            if best is None or q > best[0]:
                best = (q, di / canvas.ppm, -dj / canvas.ppm, cad)
    return best


def _check(img, ref, V, T, proj, canvas, search, overlay_path):
    cad0 = ortho_mask(V, T, proj, canvas)
    q, du, dv, cad = register_iou(ref, cad0, canvas, search)
    bmean, b95 = boundary_dist(ref, cad, canvas.ppm)
    if overlay_path:
        overlay(img, cad, ref, overlay_path)
    return {"iou": round(q, 4), "shift_mm": [round(float(du), 2), round(float(dv), 2)],
            "boundary_mean_mm": round(bmean, 3), "boundary_p95_mm": round(b95, 3),
            "ref_area_mm2": round(float(ref.sum()) / canvas.ppm ** 2, 1), "cad_area_mm2": round(float(cad.sum()) / canvas.ppm ** 2, 1)}


def drawing_check(V, T, proj, pdf, page, x0, y0, s, canvas, box_mm, erase_mm=(), flip_u=False, search=1.0,
                  step=None, overlay_path=None, open_mm=0.35):
    """IoU of the CAD silhouette against a maker's drawing view, registering the view by a pure shift (du, dv)
    of whole pixels within +/-search mm (the drawing's own center line is only good to a few tenths). Returns a dict.
    (step is accepted for older callers and ignored: the search runs on the pixel grid.)"""
    img = drawing_raster(pdf, page, x0, y0, s, canvas, flip_u)
    ref = drawing_mask(img, canvas, box_mm, open_mm=open_mm, erase_mm=erase_mm)
    return _check(img, ref, V, T, proj, canvas, search, overlay_path)


def drawing_raster_rot90(pdf, page, X0, Y0, s_pt_per_mm, canvas: Canvas):
    """Like drawing_raster for a drawing laid on the page turned 90 deg (upright X = -y_page, upright Y down = x_page):
    u = (X_up - X0)/s, v = (Y0 - Y_down)/s."""
    import pymupdf
    p = pymupdf.open(pdf)[page - 1]
    xa, xb = Y0 - canvas.vmax * s_pt_per_mm, Y0 - canvas.vmin * s_pt_per_mm
    ya, yb = -(X0 + canvas.umax * s_pt_per_mm), -(X0 + canvas.umin * s_pt_per_mm)
    z = canvas.ppm / s_pt_per_mm
    pix = p.get_pixmap(matrix=pymupdf.Matrix(z, z).prerotate(90), clip=pymupdf.Rect(xa, ya, xb, yb),
                       colorspace=pymupdf.csGRAY)
    img = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width)
    return cv2.resize(img, (canvas.w, canvas.h), interpolation=cv2.INTER_AREA)


def drawing_check_img(V, T, proj, img, canvas, box_mm, erase_mm=(), search=1.0, step=None, overlay_path=None,
                      open_mm=0.35, ref=None):
    """drawing_check for an already rasterized view (e.g. drawing_raster_rot90); ref: a ready-made reference mask."""
    if ref is None:
        ref = drawing_mask(img, canvas, box_mm, open_mm=open_mm, erase_mm=erase_mm)
    return _check(img, ref, V, T, proj, canvas, search, overlay_path)


def grid_overlay(img, canvas, out, step=1.0, major=5.0):
    """A drawing raster with a labeled mm grid (for reading features by eye); stays in /tmp."""
    im = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR); ov = im.copy()
    for x in np.arange(np.ceil(canvas.umin / step) * step, canvas.umax + 1e-9, step):
        c = int(round((x - canvas.umin) * canvas.ppm)); maj = abs(x / major - round(x / major)) < 1e-6
        cv2.line(ov, (c, 0), (c, canvas.h - 1), (255, 120, 0) if maj else (255, 215, 170), 1)
        if maj:
            cv2.putText(ov, f"{x:g}", (c + 2, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 60, 0), 1)
    for y in np.arange(np.ceil(canvas.vmin / step) * step, canvas.vmax + 1e-9, step):
        r = int(round((canvas.vmax - y) * canvas.ppm)); maj = abs(y / major - round(y / major)) < 1e-6
        cv2.line(ov, (0, r), (canvas.w - 1, r), (0, 140, 255) if maj else (175, 225, 255), 1)
        if maj:
            cv2.putText(ov, f"{y:g}", (2, r - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 90, 200), 1)
    o = cv2.addWeighted(ov, 0.45, im, 0.55, 0); o[img < 128] = (0, 0, 0)
    cv2.imwrite(str(out), o)


# ------------------------------------------------------------------ joint point + silhouette camera fit
def boundary_dt(mask):
    e = cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0
    return cv2.distanceTransform((~e).astype(np.uint8), cv2.DIST_L2, 5), e

def hull_polys(parts, K, rv, tv):
    out = []
    for P in parts:
        q, _ = cv2.projectPoints(P, rv, tv, K, None)
        out.append(cv2.convexHull(q.reshape(-1, 2).astype(np.float32)).reshape(-1, 2))
    return out

def union_mask(polys, w, h):
    m = np.zeros((h, w), np.uint8)
    for p in polys:
        cv2.fillConvexPoly(m, np.round(p * 16).astype(np.int32), 255, shift=4)
    return m > 0

def sample_dt(dt, pts):
    return cv2.remap(dt, pts[:, 0].astype(np.float32).reshape(-1, 1), pts[:, 1].astype(np.float32).reshape(-1, 1),
                     cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).ravel()

def fit_points_silhouette(obj, img, parts, sam, w, h, f0, rv0, tv0, sigma_px=1.5, wsil=1.0, fixed_f=None):
    """Camera (f, pose) fitted jointly to point correspondences (sigma_px) and a SAM silhouette: parts are point
    sets whose convex hulls make up the outline (a box, knobs); the silhouette term is the mean squared boundary
    distance both ways (capped at 30 px). Powell, three restarts; fixed_f holds the focal length."""
    dt, edge = boundary_dt(sam)
    ey, ex = np.nonzero(edge)
    sel = np.linspace(0, len(ex) - 1, min(1500, len(ex))).astype(int)
    epts = np.c_[ex[sel], ey[sel]].astype(np.float64)
    obj = np.asarray(obj, float); img = np.asarray(img, float)
    def unpack(x):
        f = fixed_f if fixed_f else np.exp(x[0]); return f, x[1:4].reshape(3, 1), x[4:7].reshape(3, 1)
    def cost(x, detail=False):
        f, rv, tv = unpack(x)
        K = np.array([[f, 0, w / 2], [0, f, h / 2], [0, 0, 1.0]])
        q, _ = cv2.projectPoints(obj, rv, tv, K, None); r = (q.reshape(-1, 2) - img) / sigma_px
        polys = union_mask(hull_polys(parts, K, rv, tv), w, h)
        dtc, ec = boundary_dt(polys)
        d1 = sample_dt(dtc, epts)            # SAM boundary -> CAD hull boundary
        cy, cx = np.nonzero(ec)
        if len(cx) < 10:
            return 1e12 if not detail else (1e12, np.full(len(obj), np.nan), np.nan, np.nan, K)
        s2 = np.linspace(0, len(cx) - 1, min(1500, len(cx))).astype(int)
        d2 = sample_dt(dt, np.c_[cx[s2], cy[s2]].astype(np.float64))   # CAD -> SAM
        sil = 0.5 * (np.mean(np.minimum(d1, 30) ** 2) + np.mean(np.minimum(d2, 30) ** 2))
        c = float(np.sum(r ** 2) + wsil * len(obj) * sil / sigma_px ** 2)
        if detail:
            return c, np.linalg.norm(q.reshape(-1, 2) - img, axis=1), float(np.mean(d1)), float(np.mean(d2)), K
        return c
    x0 = np.r_[np.log(f0), np.ravel(rv0), np.ravel(tv0)]
    best = None
    for it in range(3):
        from scipy.optimize import minimize
        res = minimize(cost, x0 if best is None else best.x, method="Powell", options={"maxiter": 6000, "xtol": 1e-4, "ftol": 1e-6})
        if best is None or res.fun < best.fun - 1e-9:
            best = res
    c, err, d1, d2, K = cost(best.x, detail=True)
    f, rv, tv = unpack(best.x)
    return {"f": float(f), "rvec": rv, "tvec": tv, "K": K, "cost": c, "err": err, "sil_sam_to_cad": d1, "sil_cad_to_sam": d2}
