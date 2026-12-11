"""Fit a pinhole camera (f, principal point with a weak prior, optional k1) and pose to named 3D model points."""
from __future__ import annotations
import numpy as np, cv2
from scipy.optimize import least_squares

def project(P, f, cx, cy, rvec, tvec, k1=0.0):
    R, _ = cv2.Rodrigues(np.asarray(rvec, float).reshape(3, 1))
    Xc = (R @ np.asarray(P, float).T).T + np.asarray(tvec, float)
    x, y = Xc[:, 0] / Xc[:, 2], Xc[:, 1] / Xc[:, 2]
    s = 1 + k1 * (x * x + y * y)
    return np.stack([f * x * s + cx, f * y * s + cy], 1), Xc[:, 2]

def fit(model_pts: dict, obs: dict, img_size, pp_sigma_frac=0.15, free_pp=True, k1=False, f_range=(0.4, 40),
        weights=None, loss='soft_l1', f_scale=2.0, init=None):
    w, h = img_size
    names = [n for n in obs if n in model_pts]
    P = np.array([model_pts[n] for n in names], float)
    uv = np.array([obs[n] for n in names], float)
    wts = np.array([(weights or {}).get(n, 1.0) for n in names])
    c0 = np.array([w / 2.0, h / 2.0])
    best = None
    if init is None:
        for fg in np.geomspace(f_range[0] * max(w, h), f_range[1] * max(w, h), 60):
            K = np.array([[fg, 0, c0[0]], [0, fg, c0[1]], [0, 0, 1.0]])
            try:
                ok, rv, tv = cv2.solvePnP(P, uv, K, None, flags=cv2.SOLVEPNP_SQPNP)
            except cv2.error:
                continue
            if not ok:
                continue
            pr, z = project(P, fg, c0[0], c0[1], rv.ravel(), tv.ravel())
            if (z <= 0).any():
                continue
            e = np.sqrt(np.mean(np.sum((pr - uv) ** 2, 1)))
            if best is None or e < best[0]:
                best = (e, fg, rv.ravel(), tv.ravel())
        _, fg, rv, tv = best
    else:
        fg, rv, tv = init['f'], np.asarray(init['rvec']), np.asarray(init['tvec'])
    sig = pp_sigma_frac * max(w, h)

    def unpack(p):
        f = np.exp(p[0]); cx, cy = (p[1], p[2]) if free_pp else (c0[0], c0[1])
        i = 3 if free_pp else 1
        rv_, tv_ = p[i:i + 3], p[i + 3:i + 6]
        kk = p[i + 6] if k1 else 0.0
        return f, cx, cy, rv_, tv_, kk

    def resid(p):
        f, cx, cy, rv_, tv_, kk = unpack(p)
        pr, z = project(P, f, cx, cy, rv_, tv_, kk)
        r = ((pr - uv) * wts[:, None]).ravel()
        if free_pp:
            r = np.concatenate([r, [(cx - c0[0]) / sig * 1.0, (cy - c0[1]) / sig * 1.0]])
        if k1:
            r = np.concatenate([r, [kk / 0.05]])
        return r

    p0 = [np.log(fg)] + ([c0[0], c0[1]] if free_pp else []) + list(rv) + list(tv) + ([0.0] if k1 else [])
    r = least_squares(resid, np.array(p0, float), loss=loss, f_scale=f_scale, x_scale='jac', max_nfev=4000)
    f, cx, cy, rv_, tv_, kk = unpack(r.x)
    pr, _ = project(P, f, cx, cy, rv_, tv_, kk)
    res = pr - uv
    # covariance (Gauss-Newton) for f and the principal point
    J = r.jac
    dof = max(1, 2 * len(names) - len(r.x))
    s2 = float(np.sum(res ** 2)) / dof
    try:
        cov = np.linalg.pinv(J.T @ J) * s2
        sd = np.sqrt(np.abs(np.diag(cov)))
    except Exception:
        sd = np.full(len(r.x), np.nan)
    return dict(f=f, f_sd=f * sd[0], cx=cx, cy=cy, cx_sd=sd[1] if free_pp else 0.0, cy_sd=sd[2] if free_pp else 0.0,
                rvec=rv_, tvec=tv_, k1=kk, names=names, res=res, rms=float(np.sqrt(np.mean(np.sum(res ** 2, 1)))),
                dist_mm=float(np.linalg.norm(tv_)), n=len(names))
