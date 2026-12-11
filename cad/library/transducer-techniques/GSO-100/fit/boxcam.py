"""Camera (focal, pose) and box size (W, H; L fixed) from refined box corners in one photo.

Part frame: x along the length from the cable end (0..L), y across the width (centered, +y = the
"Transducer Techniques" label face), z up from the mounting face (0..H). Corner names: e.g. '0-0' =
(x=0, y=-W/2, z=0); first char of the key: x0/x1, then y-/y+, then z0/z1 -> 'x0ymz0'..'x1ypz1'."""
from __future__ import annotations
import numpy as np, cv2
from scipy.optimize import least_squares

IN = 25.4
L_IN = 1.350

def corner_xyz(name, L, W, H):
    x = 0.0 if name[1] == '0' else L
    y = -W / 2 if name[3] == 'm' else W / 2
    z = 0.0 if name[5] == '0' else H
    return np.array([x, y, z])

def project(P, f, rvec, tvec, cx, cy, k1=0.0):
    R, _ = cv2.Rodrigues(np.asarray(rvec, float))
    Xc = (R @ np.asarray(P, float).T).T + tvec
    x, y = Xc[:, 0] / Xc[:, 2], Xc[:, 1] / Xc[:, 2]
    r2 = x * x + y * y
    s = 1 + k1 * r2
    return np.stack([f * x * s + cx, f * y * s + cy], 1), Xc[:, 2]

def solve(corners: dict, img_size, W0=0.900 * IN, H0=0.630 * IN, free_W=True, free_H=True, f0=None,
          cxcy=None, fix_f=None, k1=False):
    """corners: {name: (u, v)} image points. Returns dict with f, rvec, tvec, W, H, residuals."""
    w, h = img_size
    cx, cy = cxcy if cxcy is not None else (w / 2.0, h / 2.0)
    L = L_IN * IN
    names = list(corners)
    uv = np.array([corners[n] for n in names], float)
    best = None
    fgrid = [fix_f] if fix_f else list(np.geomspace(0.5 * max(w, h), 30 * max(w, h), 40))
    for fg in fgrid:
        P = np.array([corner_xyz(n, L, W0, H0) for n in names])
        K = np.array([[fg, 0, cx], [0, fg, cy], [0, 0, 1.0]])
        try:
            ok, rv, tv = cv2.solvePnP(P, uv, K, None, flags=cv2.SOLVEPNP_SQPNP)
        except cv2.error:
            continue
        if not ok:
            continue
        pr, _ = project(P, fg, rv.ravel(), tv.ravel(), cx, cy)
        e = np.sqrt(np.mean(np.sum((pr - uv) ** 2, 1)))
        if best is None or e < best[0]:
            best = (e, fg, rv.ravel(), tv.ravel())
    _, fg, rv, tv = best

    def unpack(p):
        i = 0
        f = fix_f if fix_f else np.exp(p[i]); i += 0 if fix_f else 1
        rv_, tv_ = p[i:i + 3], p[i + 3:i + 6]; i += 6
        W = p[i] if free_W else W0; i += 1 if free_W else 0
        H = p[i] if free_H else H0; i += 1 if free_H else 0
        kk = p[i] if k1 else 0.0
        return f, rv_, tv_, W, H, kk

    def resid(p):
        f, rv_, tv_, W, H, kk = unpack(p)
        P = np.array([corner_xyz(n, L, W, H) for n in names])
        pr, z = project(P, f, rv_, tv_, cx, cy, kk)
        return (pr - uv).ravel()

    p0 = ([] if fix_f else [np.log(fg)]) + list(rv) + list(tv) + ([W0] if free_W else []) + ([H0] if free_H else []) + ([0.0] if k1 else [])
    r = least_squares(resid, np.array(p0, float), method='lm' if len(uv) * 2 >= len(p0) else 'trf', x_scale='jac')
    f, rv_, tv_, W, H, kk = unpack(r.x)
    J = r.jac; res = r.fun
    dof = max(1, len(res) - len(r.x))
    s2 = float(res @ res) / dof
    try:
        cov = np.linalg.inv(J.T @ J) * s2
        sd = np.sqrt(np.diag(cov))
    except np.linalg.LinAlgError:
        sd = np.full(len(r.x), np.nan)
    out = dict(f=f, rvec=rv_, tvec=tv_, W=W, H=H, k1=kk, cx=cx, cy=cy, names=names,
               res=res.reshape(-1, 2), rms=float(np.sqrt(np.mean(res.reshape(-1, 2) ** 2 @ np.ones(2)))),
               dof=dof, sd=sd, x=r.x)
    i = 0 if fix_f else 1
    out['f_sd'] = (f * sd[0]) if not fix_f else 0.0
    j = i + 6
    out['W_sd'] = sd[j] if free_W else 0.0; j += 1 if free_W else 0
    out['H_sd'] = sd[j] if free_H else 0.0
    return out
