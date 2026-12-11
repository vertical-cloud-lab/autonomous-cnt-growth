"""Silhouette fitting of a parametric miniature-plug probe model to a photo (all geometry in mm).

Plug frame: +z along the probe axis toward the pins, pin face at z = 0, the body from z = -L to 0, the
boss from -L - Lb to -L, the sheath behind it; x across the width (pins at x = +-X/2, the wider negative
pin at +x), y through the thickness. Every part is convex, so its silhouette is the convex hull of its
projected vertices: rasterize each hull and take the union.
"""
from __future__ import annotations

import math

import cv2
import numpy as np

SH = 4                      # fixed-point bits for sub-pixel rasterization
DEFAULT = dict(W=16.8, T=7.9, L=24.0, Db=6.35, Lb=1.4, X=7.9, wp=2.3, wn=3.3, tp=0.8, P=12.7,
               ds=1.575, S=152.4, ribs=0.0, rc=0.0, rib_z0=8.0, rib_z1=13.0)


def _box(x0, x1, y0, y1, z0, z1):
    return np.array([[x, y, z] for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], float)


def _cyl(r, z0, z1, n=48):
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    ring = np.stack([r * np.cos(a), r * np.sin(a)], 1)
    return np.concatenate([np.c_[ring, np.full(n, z0)], np.c_[ring, np.full(n, z1)]])


def _rrect_prism(W, T, r, z0, z1, n=6):
    r = max(0.0, min(r, W / 2 - 1e-3, T / 2 - 1e-3))
    pts = []
    for cx, cy, a0 in ((W / 2 - r, T / 2 - r, 0), (-W / 2 + r, T / 2 - r, 90), (-W / 2 + r, -T / 2 + r, 180), (W / 2 - r, -T / 2 + r, 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    pts = np.array(pts)
    return np.concatenate([np.c_[pts, np.full(len(pts), z0)], np.c_[pts, np.full(len(pts), z1)]])


def parts(p, sheath=True, pins=True, sheath_len=None):
    """List of (name, vertices) convex parts in the plug frame."""
    W, T, L = p["W"], p["T"], p["L"]
    out = [("body", _rrect_prism(W, T, p.get("rc", 0.0), -L, 0.0))]
    if p.get("ribs", 0) > 0:      # a raised rib band around the body: from rib_z0 to rib_z1 behind the pin face
        e = p["ribs"]
        out.append(("ribs", _rrect_prism(W + 2 * e, T + 2 * e, p.get("rc", 0.0) + e, -p["rib_z1"], -p["rib_z0"])))
    if p["Lb"] > 0:
        out.append(("boss", _cyl(p["Db"] / 2, -L - p["Lb"], -L)))
    if sheath:
        s = p["S"] if sheath_len is None else sheath_len
        out.append(("sheath", _cyl(p["ds"] / 2, -L - p["Lb"] - s, -L - p["Lb"], n=24)))
    if pins:
        X, t = p["X"], p["tp"]
        for name, x, w in (("pin_pos", -X / 2, p["wp"]), ("pin_neg", X / 2, p["wn"])):
            out.append((name, _box(x - w / 2, x + w / 2, -t / 2, t / 2, 0.0, p["P"])))
    return out


def rodrigues(rv):
    R, _ = cv2.Rodrigues(np.asarray(rv, float).reshape(3, 1))
    return R


def project(V, R, t, f, cx, cy):
    Xc = V @ R.T + t
    z = np.maximum(Xc[:, 2], 1e-6)
    return np.stack([f * Xc[:, 0] / z + cx, f * Xc[:, 1] / z + cy], 1)


def render(plist, R, t, f, cx, cy, shape, names=None):
    m = np.zeros(shape, np.uint8)
    for name, V in plist:
        if names is not None and name not in names:
            continue
        uv = project(V, R, t, f, cx, cy)
        hull = cv2.convexHull((uv * (1 << SH)).round().astype(np.int32))
        cv2.fillConvexPoly(m, hull, 1, lineType=cv2.LINE_8, shift=SH)
    return m


def iou(a, b):
    a = a.astype(bool); b = b.astype(bool)
    u = (a | b).sum()
    return (a & b).sum() / u if u else 0.0


def edge_dist(model, obs_dt):
    """Mean distance (px) from the model's boundary pixels to the observed boundary."""
    e = cv2.morphologyEx(model, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)) > 0
    return float(obs_dt[e].mean()) if e.any() else 1e3


def boundary_dt(mask):
    e = cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8))
    return cv2.distanceTransform((1 - (e > 0)).astype(np.uint8), cv2.DIST_L2, 5)


def look_at(cam, target, up=(0, -1, 0)):
    """Rotation (world to camera) for a camera at cam looking at target (OpenCV axes: x right, y down, z ahead)."""
    cam, target, up = map(lambda v: np.asarray(v, float), (cam, target, up))
    z = target - cam; z /= np.linalg.norm(z)
    x = np.cross(up, z); x /= np.linalg.norm(x)
    y = np.cross(z, x)
    R = np.stack([x, y, z])
    return R, -R @ cam
