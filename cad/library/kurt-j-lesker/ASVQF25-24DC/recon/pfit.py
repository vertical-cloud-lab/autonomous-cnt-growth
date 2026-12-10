"""Pinhole silhouette fitting of a CadQuery model to a mask (used for frames of third-party video; /tmp only).

model_mesh(build_py, kw)            -> V (n,3) float, F (m,3) int, from reconstruction(**kw), tessellated
render(V, F, K, R, t, shape, ds)    -> bool mask (downscaled by ds)
pose(rvec, tvec)                    -> R, t
fit(...)                            -> best params, IoU
Camera: x right, y down, z forward; principal point at the image center, square pixels, no distortion.
"""
import importlib.util

import cadquery as cq
import cv2
import numpy as np
from scipy.optimize import minimize


def model_mesh(build_py, kw=None, tol=0.3, ang=0.5):
    spec = importlib.util.spec_from_file_location("m_fit", build_py)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    w = m.reconstruction(**(kw or {}))
    shapes = [v for v in w.vals()]
    vs, fs = cq.Compound.makeCompound(shapes).tessellate(tol, ang)
    return np.array([v.toTuple() for v in vs]), np.array(fs, int), m


def rot(rvec):
    R, _ = cv2.Rodrigues(np.asarray(rvec, float).reshape(3, 1))
    return R


def project(V, f, R, t, cx, cy):
    P = V @ R.T + t
    z = np.maximum(P[:, 2], 1e-3)
    return np.c_[f * P[:, 0] / z + cx, f * P[:, 1] / z + cy], P[:, 2]


def render(V, F, f, R, t, shape, ds=2):
    h, w = shape
    uv, _ = project(V, f, R, t, w / 2, h / 2)
    uv = uv / ds
    img = np.zeros((h // ds, w // ds), np.uint8)
    tri = np.round(uv[F] * 4).astype(np.int32)   # 2 bits of sub-pixel precision
    # one call per triangle: fillPoly with many contours uses the even-odd rule, so overlapping triangles cancel
    a2 = (tri[:, 1, 0] - tri[:, 0, 0]) * (tri[:, 2, 1] - tri[:, 0, 1]) - (tri[:, 2, 0] - tri[:, 0, 0]) * (tri[:, 1, 1] - tri[:, 0, 1])
    for tr in tri[a2 != 0]:
        cv2.fillConvexPoly(img, tr, 1, lineType=cv2.LINE_8, shift=2)
    return img > 0


def iou(a, b, care=None):
    if care is not None:
        a, b = a & care, b & care
    u = (a | b).sum()
    return (a & b).sum() / u if u else 0.0


def outline_dist(a, b):
    """Symmetric outline distances (px, at the mask's scale): from each outline pixel of a to b's outline and back."""
    def edge(m):
        m8 = m.astype(np.uint8)
        return (m8 - cv2.erode(m8, np.ones((3, 3), np.uint8))) > 0
    ea, eb = edge(a), edge(b)
    da = cv2.distanceTransform((~eb).astype(np.uint8), cv2.DIST_L2, 5)
    db = cv2.distanceTransform((~ea).astype(np.uint8), cv2.DIST_L2, 5)
    return np.r_[da[ea], db[eb]]


def fit(V, F, mask, care, x0, shape, ds=2, fixed_f=None, maxiter=3000, method="Nelder-Mead"):
    """x = [f, r1, r2, r3, t1, t2, t3] (f omitted when fixed_f is given). Loss 1 - IoU on care pixels."""
    def unpack(x):
        if fixed_f is not None:
            return fixed_f, x[0:3], x[3:6]
        return x[0], x[1:4], x[4:7]

    def loss(x):
        f, r, t = unpack(x)
        if t[2] < 10 or f < 100:
            return 2.0
        m = render(V, F, f, rot(r), np.asarray(t), shape, ds)
        return 1.0 - iou(m, mask, care)

    res = minimize(loss, np.asarray(x0, float), method=method,
                   options=dict(maxiter=maxiter, xatol=1e-4, fatol=1e-6, adaptive=True))
    f, r, t = unpack(res.x)
    return dict(f=float(f), rvec=np.asarray(r, float), tvec=np.asarray(t, float), iou=1.0 - res.fun, x=res.x)
