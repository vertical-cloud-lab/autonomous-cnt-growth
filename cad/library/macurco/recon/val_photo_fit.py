"""Fit a camera (shape fixed) to each Macurco product photo by silhouette IoU, then score the full model:
IoU, contour RMS, and keypoints detected independently in the photo (window corners, LED, cover screw)."""
import sys, json
sys.path.insert(0, "/tmp/work")
import numpy as np, cv2
from scipy.optimize import minimize

M = np.load("/tmp/photo/mesh_part.npz")
KP = {k: np.array(v) for k, v in json.load(open("/tmp/photo/kp_part.json")).items()}
cover = M["cover_V"]; plate = M["plate_V"]
flange = plate[plate[:, 2] <= 1.0 + 1e-3]; collar = plate[plate[:, 2] >= 0.95]
HULLS = {"housing": [cover], "unit": [cover, flange, collar]}
FULL = {"housing": ["cover", "window_panel", "cover_screw"],
        "unit": ["cover", "window_panel", "cover_screw", "plate", "base", "plug_4way", "plug_5way", "device_screws"]}
TARGET = np.array([0.0, 0.0, 27.0])
UP = 4   # supersampling for the fit objective


def cam_axes(az, el, roll):
    a, e = np.radians(az), np.radians(el)
    cdir = np.array([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)])
    fwd = -cdir
    right = np.cross(fwd, [0.0, 1.0, 0.0]); right /= np.linalg.norm(right)
    upo = np.cross(right, fwd)
    r = np.radians(roll)
    right, upo = np.cos(r) * right + np.sin(r) * upo, -np.sin(r) * right + np.cos(r) * upo
    return np.stack([right, -upo, fwd]), cdir


def camera(th):
    az, el, roll, lf, lk, du, dv = th
    f = float(np.exp(lf)); k = float(np.exp(lk)); d = f / k
    R, cdir = cam_axes(az, el, roll)
    return f, R, TARGET + d * cdir, d


def project(X, th, shape):
    f, R, C, _ = camera(th)
    Xc = (X - C) @ R.T
    h, w = shape
    return np.stack([f * Xc[:, 0] / Xc[:, 2] + w / 2 + th[5], f * Xc[:, 1] / Xc[:, 2] + h / 2 + th[6]], 1), Xc[:, 2]


def hull_mask(th, group, shape, up=None):
    up = UP if up is None else up
    m = np.zeros((shape[0] * up, shape[1] * up), np.uint8)
    for X in HULLS[group]:
        uv, _ = project(X, th, shape)
        pts = np.round((uv * up - (up - 1) / 2) * 16).astype(np.int32)
        hull = cv2.convexHull(pts)
        cv2.fillConvexPoly(m, hull, 1, lineType=cv2.LINE_8, shift=4)
    return m > 0


def full_mask(th, group, shape):
    m = np.zeros(shape, np.uint8)
    for p in FULL[group]:
        uv, z = project(M[p + "_V"], th, shape); F = M[p + "_F"]
        tri = np.round(uv[F] * 16 - 8).astype(np.int32)
        for t in tri[(z[F] > 0).all(1)]:
            cv2.fillConvexPoly(m, t, 1, lineType=cv2.LINE_8, shift=4)
    cnt, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    f = np.zeros_like(m); cv2.drawContours(f, cnt, -1, 1, -1)
    return f > 0


def fill(m):
    cnt, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    f = np.zeros(m.shape, np.uint8); cv2.drawContours(f, [max(cnt, key=cv2.contourArea)], -1, 1, -1)
    return f > 0


def iou(a, b):
    return float((a & b).sum() / max((a | b).sum(), 1))


def fit(obs, group, th0, steps, free=(0, 1, 2, 3, 4, 5, 6), iters=3):
    up_obs = cv2.resize(obs.astype(np.uint8), (obs.shape[1] * UP, obs.shape[0] * UP), interpolation=cv2.INTER_NEAREST) > 0
    th0 = np.array(th0, float); free = list(free)

    def cost(x):
        th = th0.copy(); th[free] = x
        return 1.0 - iou(hull_mask(th, group, obs.shape), up_obs)
    x = th0[free]; st = np.array(steps, float)[free]
    best = None
    for it in range(iters):
        sim = np.vstack([x] + [x + np.eye(len(x))[i] * st[i] for i in range(len(x))])
        r = minimize(cost, x, method="Nelder-Mead", options=dict(initial_simplex=sim, xatol=1e-4, fatol=1e-6, maxiter=2500, maxfev=2500))
        x = r.x; st = st * 0.3
        if best is None or r.fun < best[1]:
            best = (r.x.copy(), r.fun)
    th = th0.copy(); th[free] = best[0]
    return th, 1 - best[1]


def contour_rms(a, b):
    def dt(m):
        img = np.ones(m.shape, np.uint8)
        cnt, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        cv2.drawContours(img, [max(cnt, key=cv2.contourArea)], -1, 0, 1)
        return cv2.distanceTransform(img, cv2.DIST_L2, 5)
    def edge(m):
        cnt, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        return max(cnt, key=cv2.contourArea)[:, 0, :]
    h, w = a.shape
    ea, eb = edge(a), edge(b)
    keep = lambda e: e[(e[:, 0] > 1) & (e[:, 0] < w - 2) & (e[:, 1] > 1) & (e[:, 1] < h - 2)]   # drop frame-edge pixels (crops)
    ea, eb = keep(ea), keep(eb)
    da, db = dt(a), dt(b)
    d = np.concatenate([db[ea[:, 1], ea[:, 0]], da[eb[:, 1], eb[:, 0]]])
    return float(np.sqrt((d ** 2).mean())), float(np.percentile(d, 95))
