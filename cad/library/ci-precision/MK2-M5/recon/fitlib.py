"""Small camera and fitting library for the MK2-M5 reconstruction (pinhole, no third-party data).

Observations are pixel measurements made on the reference images (kept in /tmp only); this module holds
only the geometry: projection, point-to-line and point-to-curve residuals, and a convex-hull silhouette
distance for solids of revolution. Units: millimeters and pixels.
"""
from __future__ import annotations

import cv2
import numpy as np


def rodrigues(r):
    return cv2.Rodrigues(np.asarray(r, float).reshape(3, 1))[0]


def look_at(cam_pos, target, up=(0.0, 0.0, 1.0)):
    """rvec, tvec (OpenCV convention, x right, y down, z forward) for a camera at cam_pos looking at target."""
    c, t, u = (np.asarray(v, float) for v in (cam_pos, target, up))
    z = t - c
    z /= np.linalg.norm(z)
    x = np.cross(z, u)
    x /= np.linalg.norm(x)
    y = np.cross(z, x)
    R = np.vstack([x, y, z])
    return cv2.Rodrigues(R)[0].ravel(), -R @ c


class Cam:
    """Pinhole camera: f (px), principal point (cx, cy), radial k1, pose rvec/tvec (world to camera)."""

    def __init__(self, f, cx, cy, rvec, tvec, k1=0.0):
        self.f, self.cx, self.cy, self.k1 = float(f), float(cx), float(cy), float(k1)
        self.rvec, self.tvec = np.asarray(rvec, float).ravel(), np.asarray(tvec, float).ravel()

    @property
    def R(self):
        return rodrigues(self.rvec)

    def center(self):
        return -self.R.T @ self.tvec

    def project(self, P):
        P = np.atleast_2d(np.asarray(P, float))
        Xc = P @ self.R.T + self.tvec
        x, y = Xc[:, 0] / Xc[:, 2], Xc[:, 1] / Xc[:, 2]
        if self.k1:
            r2 = x * x + y * y
            s = 1 + self.k1 * r2
            x, y = x * s, y * s
        return np.column_stack([self.f * x + self.cx, self.f * y + self.cy])

    def depth(self, P):
        P = np.atleast_2d(np.asarray(P, float))
        return (P @ self.R.T + self.tvec)[:, 2]

    def ray(self, uv):
        """Unit ray direction (world) through pixel uv (no distortion)."""
        d = np.array([(uv[0] - self.cx) / self.f, (uv[1] - self.cy) / self.f, 1.0])
        d = self.R.T @ d
        return d / np.linalg.norm(d)

    def backproject_plane(self, uv, n, d0):
        """Intersect the ray through uv with the plane n.X = d0."""
        c, r = self.center(), self.ray(uv)
        s = (d0 - n @ c) / (n @ r)
        return c + s * r

    def as_dict(self):
        return {"f": self.f, "cx": self.cx, "cy": self.cy, "k1": self.k1,
                "rvec": self.rvec.tolist(), "tvec": self.tvec.tolist(), "center": self.center().tolist()}


def line_res(cam, seg, A, B):
    """Distances (px) of a segment's two endpoints from the projected infinite line A-B."""
    a, b = cam.project([A, B])
    d = b - a
    n = np.array([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-12)
    p = np.asarray(seg, float).reshape(2, 2)
    return (p - a) @ n


def circle_pts(center, radius, n=180, axis=(0, 0, 1)):
    """Points of a 3D circle with the given center, radius and axis."""
    a = np.asarray(axis, float)
    a /= np.linalg.norm(a)
    u = np.cross(a, [1.0, 0, 0] if abs(a[0]) < 0.9 else [0, 1.0, 0])
    u /= np.linalg.norm(u)
    v = np.cross(a, u)
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return np.asarray(center, float) + radius * (np.outer(np.cos(t), u) + np.outer(np.sin(t), v))


def curve_dist(poly, pts, closed=True):
    """Unsigned distance of each point to a polyline (projected curve)."""
    poly = np.asarray(poly, float)
    if closed:
        poly = np.vstack([poly, poly[:1]])
    a, b = poly[:-1], poly[1:]
    ab = b - a
    L2 = (ab ** 2).sum(1) + 1e-12
    out = []
    for p in np.atleast_2d(pts):
        t = np.clip(((p - a) * ab).sum(1) / L2, 0, 1)
        q = a + t[:, None] * ab
        out.append(np.sqrt(((q - p) ** 2).sum(1)).min())
    return np.array(out)


def hull_dist(cam, P3, pts):
    """Signed distance (px) of image points to the boundary of the convex hull of projected 3D points."""
    uv = cam.project(P3).astype(np.float32)
    hull = cv2.convexHull(uv)
    return np.array([cv2.pointPolygonTest(hull, (float(x), float(y)), True) for x, y in np.atleast_2d(pts)])


def fit_lines_intersection(segs):
    """Least-squares intersection (vanishing point) of 2D lines given as segments (x1, y1, x2, y2)."""
    A, b = [], []
    for x1, y1, x2, y2 in segs:
        n = np.array([y2 - y1, -(x2 - x1)], float)
        n /= np.linalg.norm(n)
        A.append(n)
        b.append(n @ [x1, y1])
    return np.linalg.lstsq(np.array(A), np.array(b), rcond=None)[0]
