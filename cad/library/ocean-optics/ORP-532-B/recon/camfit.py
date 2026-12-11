"""Camera calibration of reference views against the drawn model, and silhouette scoring.

Pinhole camera, no distortion (Ocean's photos are cut-outs from product shots; YouTube frames are
already undistorted by the phone): K = [[f, 0, cx], [0, f, cy], [0, 0, 1]], pose (rvec, t) maps part
coordinates (mm) to camera coordinates. Per view:

1. keypoints: 3D points of the drawn model (screw centers, corners, the shaft tip) clicked in the
   image; solve pose and f by least squares (f scanned, then freed);
2. silhouettes: the model mesh is rasterized with OpenCV (fillPoly of every projected triangle; the
   union is the silhouette) and compared with the view's mask inside the view's region of interest
   (regions the model does not contain, such as the far run of the fiber cables or a hand, are
   excluded); pose and f are refined to maximize IoU, keeping the keypoint error in the objective;
3. report: f with a 1-sigma interval from the Gauss-Newton covariance, the keypoint reprojection
   RMS (px), IoU, and the silhouette boundary distance (px).
"""
from __future__ import annotations

import cv2
import numpy as np
from scipy.optimize import least_squares, minimize


def rodrigues(r):
    R, _ = cv2.Rodrigues(np.asarray(r, float).reshape(3, 1))
    return R


def project(X, rvec, t, f, cx, cy):
    Xc = X @ rodrigues(rvec).T + np.asarray(t, float)
    z = Xc[:, 2:3]
    return np.hstack([f * Xc[:, 0:1] / z + cx, f * Xc[:, 1:2] / z + cy]), Xc[:, 2]


def rasterize(meshes, rvec, t, f, cx, cy, shape, names=None):
    """Binary silhouette (uint8 0/1) of the given meshes: the union of the projected triangles.

    Each triangle is filled on its own (cv2.fillConvexPoly); filling them together with cv2.fillPoly would
    apply the even-odd rule and cancel overlaps."""
    H, W = shape
    m = np.zeros((H, W), np.uint8)
    R = rodrigues(rvec)
    for n, me in meshes.items():
        if names is not None and n not in names:
            continue
        Xc = me["V"] @ R.T + np.asarray(t, float)
        if (Xc[:, 2] <= 1).any():
            continue
        uv = np.stack([f * Xc[:, 0] / Xc[:, 2] + cx, f * Xc[:, 1] / Xc[:, 2] + cy], 1)
        tri = uv[me["F"]]
        a = (tri[:, 1, 0] - tri[:, 0, 0]) * (tri[:, 2, 1] - tri[:, 0, 1]) - (tri[:, 1, 1] - tri[:, 0, 1]) * (tri[:, 2, 0] - tri[:, 0, 0])
        tri = np.round(tri[np.abs(a) > 1e-6] * 16).astype(np.int32)    # every non-degenerate triangle
        for tr in tri:
            cv2.fillConvexPoly(m, tr, 1, lineType=cv2.LINE_8, shift=4)
    return m


def iou(a, b, roi=None):
    if roi is not None:
        a, b = a & roi, b & roi
    inter = np.logical_and(a, b).sum()
    uni = np.logical_or(a, b).sum()
    return inter / max(uni, 1)


def boundary_distance(a, b, roi=None):
    """Mean symmetric distance (px) between the boundaries of masks a and b inside roi."""
    def edge(m):
        m = m.astype(np.uint8)
        return (m - cv2.erode(m, np.ones((3, 3), np.uint8))) > 0
    ea, eb = edge(a), edge(b)
    if roi is not None:
        roi_e = cv2.erode(roi.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
        ea, eb = ea & roi_e, eb & roi_e
    da = cv2.distanceTransform((~eb).astype(np.uint8), cv2.DIST_L2, 5)
    db = cv2.distanceTransform((~ea).astype(np.uint8), cv2.DIST_L2, 5)
    s = np.concatenate([da[ea], db[eb]])
    return float(s.mean()) if s.size else float("nan"), float(np.percentile(s, 90)) if s.size else float("nan")


def solve_keypoints(X, uv, cx, cy, f_grid, r0=None, t0=None, fit_f=True):
    """Pose and f from 3D-2D keypoints. Returns dict with rvec, t, f, rms, cov."""
    X, uv = np.asarray(X, float), np.asarray(uv, float)
    best = None
    for f in f_grid:
        K = np.array([[f, 0, cx], [0, f, cy], [0, 0, 1]], float)
        if r0 is None:
            ok, rv, tv = cv2.solvePnP(X, uv, K, None, flags=cv2.SOLVEPNP_SQPNP)
            if not ok:
                continue
        else:
            rv, tv = np.asarray(r0, float).reshape(3, 1), np.asarray(t0, float).reshape(3, 1)
        ok, rv, tv = cv2.solvePnP(X, uv, K, None, rv, tv, useExtrinsicGuess=True, flags=cv2.SOLVEPNP_ITERATIVE)
        pr, _ = project(X, rv.ravel(), tv.ravel(), f, cx, cy)
        e = np.sqrt(((pr - uv) ** 2).sum(1).mean())
        if best is None or e < best[0]:
            best = (e, f, rv.ravel(), tv.ravel())
    e, f, rv, tv = best

    def res(p):
        pr, _ = project(X, p[:3], p[3:6], p[6] if fit_f else f, cx, cy)
        return (pr - uv).ravel()
    p0 = np.r_[rv, tv, f] if fit_f else np.r_[rv, tv]
    r = least_squares(res, p0, x_scale=np.r_[0.01, 0.01, 0.01, 1, 1, 10, max(f, 100) * 0.05][: len(p0)])
    J = r.jac
    dof = max(len(r.fun) - len(p0), 1)
    s2 = (r.fun ** 2).sum() / dof
    try:
        cov = np.linalg.inv(J.T @ J) * s2
    except np.linalg.LinAlgError:
        cov = np.full((len(p0), len(p0)), np.nan)
    if not fit_f:
        c7 = np.zeros((7, 7)); c7[:6, :6] = cov; cov = c7
    fx = float(r.x[6]) if fit_f else float(f)
    rms = float(np.sqrt((r.fun ** 2).reshape(-1, 2).sum(1).mean()))
    return {"rvec": r.x[:3], "t": r.x[3:6], "f": fx, "rms": rms, "cov": cov,
            "per_point_px": np.sqrt((r.fun ** 2).reshape(-1, 2).sum(1)).tolist(), "grid_best": (float(e), float(f))}


def refine_silhouette(meshes, mask, roi, X, uv, cx, cy, p0, w_kp=0.002, fit_f=True, names=None, iters=600):
    """Maximize IoU (inside roi) minus a small keypoint penalty; Powell over pose (and f)."""
    H, W = mask.shape
    m_img = mask > 0
    X, uv = np.asarray(X, float), np.asarray(uv, float)

    def unpack(q):
        rv, tv = q[:3], q[3:6]
        f = q[6] if fit_f else p0[6]
        return rv, tv, f

    def obj(q):
        rv, tv, f = unpack(q)
        sil = rasterize(meshes, rv, tv, f, cx, cy, (H, W), names) > 0
        j = iou(sil, m_img, roi)
        pr, _ = project(X, rv, tv, f, cx, cy)
        kp = ((pr - uv) ** 2).sum(1).mean()
        return -(j - w_kp * kp / 100.0)

    q0 = np.asarray(p0 if fit_f else p0[:6], float)
    scales = np.r_[0.01, 0.01, 0.01, 0.5, 0.5, 5.0, max(p0[6], 100) * 0.02][: len(q0)]
    r = minimize(lambda z: obj(q0 + z * scales), np.zeros_like(q0), method="Powell",
                 options={"maxiter": iters, "xtol": 1e-3, "ftol": 1e-6})
    q = q0 + r.x * scales
    rv, tv, f = unpack(q)
    return {"rvec": rv, "t": tv, "f": float(f), "iou": -float(r.fun)}
