"""Silhouette checks of a reconstruction against a reference view (reconstruction run 13, 2026-12-10).

Two kinds of reference view:
  * a maker's to-scale vector drawing (orthographic): `drawing_mask` rasterizes one view's outline from the
    SVG's own coordinates (parsed with svgelements), `ortho_mask` rasterizes the CAD's orthographic silhouette
    in the same millimeter frame;
  * a photo or video frame (perspective): `persp_mask` projects the CAD through a calibrated pinhole camera
    (K, R, t) into the image; the reference silhouette comes from segmentation (kept in /tmp, never committed).
`compare` gives the silhouette IoU and the outline distance (mean and 95th percentile, in the mask's units)
between the two outlines, both ways. Third-party images and masks stay in /tmp; only numbers are committed.
Needs cadquery, numpy, opencv-python-headless.
"""
from __future__ import annotations

import math
import tempfile
from pathlib import Path

import numpy as np


def mesh(wp, tol: float = 0.05, ang: float = 0.2):
    """(vertices (n,3), triangles (m,3)) of a CadQuery workplane or shape."""
    import cadquery as cq
    shapes = [v for v in wp.vals() if isinstance(v, cq.Shape)] if hasattr(wp, "vals") else [wp]
    comp = cq.Compound.makeCompound(shapes)
    verts, tris = comp.tessellate(tol, ang)
    v = np.array([(p.x, p.y, p.z) for p in verts], float)
    return v, np.array(tris, int)


def _raster(pts2, tris, x0, y0, px, w, h):
    import cv2
    img = np.zeros((h, w), np.uint8)
    uv = np.stack([(pts2[:, 0] - x0) / px, (pts2[:, 1] - y0) / px], 1)
    poly = np.round(uv[tris] * 16).astype(np.int32)          # 4 bits of subpixel precision
    for t in poly:
        cv2.fillConvexPoly(img, t, 255, lineType=cv2.LINE_8, shift=4)
    return img > 0


def ortho_mask(wp, right, up, frame, px: float = 0.1, mesh_vt=None):
    """Orthographic silhouette of the CAD: image x along `right`, image y along -`up` (drawing convention,
    y down). frame = (x0, y0, x1, y1) in mm of the view plane (x = p.right, y = -p.up)."""
    v, t = mesh_vt if mesh_vt is not None else mesh(wp)
    r, u = np.asarray(right, float), np.asarray(up, float)
    p2 = np.stack([v @ r, -(v @ u)], 1)
    x0, y0, x1, y1 = frame
    w, h = int(math.ceil((x1 - x0) / px)), int(math.ceil((y1 - y0) / px))
    return _raster(p2, t, x0, y0, px, w, h)


def drawing_mask(svg_json: list, box_units, scale: float, origin_units, frame, px: float = 0.1,
                 keep=lambda s: (s.get("stroke") or "").lower() not in ("#ed1c24", "#ff0000"), close: float = 0.6,
                 fill_holes: bool = True):
    """Filled outline of one view of a vector drawing, in mm. svg_json: svgdump output (shapes with absolute
    segments). box_units: (x0, y0, x1, y1) selecting the view's shapes (by bbox inside it). scale: mm per SVG
    unit. origin_units: the SVG point that is the part-frame origin of this view (mm 0, 0); SVG y grows down,
    which matches the mask's image y. close: mm of morphological closing to seal hairline gaps."""
    import cv2
    x0, y0, x1, y1 = frame
    w, h = int(math.ceil((x1 - x0) / px)), int(math.ceil((y1 - y0) / px))
    img = np.zeros((h, w), np.uint8)
    bx0, by0, bx1, by1 = box_units
    ox, oy = origin_units

    def to_px(x, y):
        return ((x - ox) * scale - x0) / px, ((y - oy) * scale - y0) / px

    for s in svg_json:
        a, b, c, d = s["bbox"]
        if a < bx0 or c > bx1 or b < by0 or d > by1 or not keep(s):
            continue
        for g in s["segs"]:
            pts = np.array(g[1:], float).reshape(-1, 2)
            q = np.array([to_px(x, y) for x, y in pts])
            cv2.polylines(img, [np.round(q * 16).astype(np.int32)], False, 255, 1, cv2.LINE_8, shift=4)
    k = max(1, int(round(close / px)))
    img = cv2.morphologyEx(img, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k + 1, 2 * k + 1)))
    if fill_holes:
        cnts, _ = cv2.findContours(img, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        img = np.zeros_like(img)
        cv2.drawContours(img, cnts, -1, 255, -1)
    return img > 0


def persp_mask(wp, K, R, t, size, mesh_vt=None):
    """Silhouette of the CAD seen by a pinhole camera x_img ~ K (R X + t); size = (w, h) pixels."""
    v, tr = mesh_vt if mesh_vt is not None else mesh(wp)
    Xc = v @ np.asarray(R).T + np.asarray(t).reshape(1, 3)
    z = np.clip(Xc[:, 2], 1e-6, None)
    uv = (Xc[:, :2] / z[:, None]) @ np.asarray(K)[:2, :2].T + np.asarray(K)[:2, 2]
    w, h = size
    return _raster(uv, tr, 0.0, 0.0, 1.0, w, h)


def filled(mask):
    """Outer silhouette: the mask with its holes filled (through bores seen end on, gaps between parts)."""
    import cv2
    cnts, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    out = np.zeros(mask.shape, np.uint8)
    cv2.drawContours(out, cnts, -1, 1, -1)
    return out > 0


def outline(mask):
    import cv2
    m = mask.astype(np.uint8)
    return (m - cv2.erode(m, np.ones((3, 3), np.uint8))) > 0


def compare(ref, model, px: float = 1.0) -> dict:
    """IoU of two boolean masks and the outline distances (ref->model, model->ref), in units of px."""
    import cv2
    inter, union = np.logical_and(ref, model).sum(), np.logical_or(ref, model).sum()
    ro, mo = outline(ref), outline(model)
    dm = cv2.distanceTransform((~mo).astype(np.uint8), cv2.DIST_L2, 5)
    dr = cv2.distanceTransform((~ro).astype(np.uint8), cv2.DIST_L2, 5)
    a, b = dm[ro] * px, dr[mo] * px
    return dict(iou=float(inter / union) if union else float("nan"),
                d_mean=float(np.mean(np.r_[a, b])) if a.size and b.size else float("nan"),
                d95=float(np.percentile(np.r_[a, b], 95)) if a.size and b.size else float("nan"),
                ref_to_model_mean=float(a.mean()) if a.size else float("nan"),
                model_to_ref_mean=float(b.mean()) if b.size else float("nan"))


def overlay(ref, model, path):
    """Diagnostic picture: reference only red, model only blue, both gray. Keep it in /tmp when ref comes
    from a third-party image."""
    import cv2
    img = np.full(ref.shape + (3,), 255, np.uint8)
    img[np.logical_and(ref, model)] = (170, 170, 170)
    img[np.logical_and(ref, ~model)] = (40, 40, 220)
    img[np.logical_and(~ref, model)] = (220, 120, 40)
    cv2.imwrite(str(path), img)
