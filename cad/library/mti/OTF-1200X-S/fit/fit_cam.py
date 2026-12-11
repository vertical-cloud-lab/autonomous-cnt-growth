import sys, json, numpy as np, cv2
from scipy.optimize import least_squares
PRM = ['xi', 'T', 'S', 'c', 'bw', 'ybf', 'dy', 'zft', 'zb0']
def landmarks(s):
    xe, xi = 165.0, s['xi']; yf, yr = -135.0, 135.0; T, S, c = s['T'], s['S'], s['c']
    out = {}
    for side, sg in (('L', -1), ('R', 1)):
        for tag, xx in (('o', xe), ('i', xi)):
            X = sg * xx
            out[f'{side}_tr_{tag}'] = (X, yr, T); out[f'{side}_tf_{tag}'] = (X, yf + c, T)
            out[f'{side}_bb_{tag}'] = (X, yf, T - c); out[f'{side}_sp_{tag}'] = (X, yf, 0.0)
            out[f'{side}_bo_{tag}'] = (X, yf, -S)
    bw, ybf, dy, zft, zb0 = s['bw'], s['ybf'], s['dy'], s['zft'], s['zb0']
    out['B_ft_L'] = (-bw, ybf + dy, zft); out['B_ft_R'] = (bw, ybf + dy, zft)
    out['B_fb_L'] = (-bw, ybf, zb0); out['B_fb_R'] = (bw, ybf, zb0)
    return out
def project(X, rvec, tvec, f, k1, W, H):
    R, _ = cv2.Rodrigues(np.asarray(rvec, float))
    Xc = (R @ np.asarray(X, float).T).T + tvec
    x = Xc[:, :2] / Xc[:, 2:3]
    r2 = (x ** 2).sum(1, keepdims=True)
    return x * (1 + k1 * r2) * f + [W / 2, H / 2]
def fit(obs, W, H, s0, f0, fix=(), use_k1=False, drop=(), prior=None):
    names = [k for k in obs if k not in drop]
    free = [p for p in PRM if p not in fix]
    def unpack(v):
        rvec, tvec, f = v[:3], v[3:6], v[6]
        k1 = v[7] if use_k1 else 0.0
        s = dict(s0); s.update(dict(zip(free, v[8 if use_k1 else 7:])))
        return rvec, tvec, f, k1, s
    def res(v):
        rvec, tvec, f, k1, s = unpack(v)
        lm = landmarks(s)
        X = np.array([lm[k] for k in names]); u = np.array([obs[k] for k in names])
        r = (project(X, rvec, tvec, f, k1, W, H) - u).ravel()
        if prior:
            r = np.r_[r, [(s[k] - m) / sd for k, (m, sd) in prior.items()]]
        return r
    # initial pose: solvePnP with f0
    lm = landmarks(s0); X = np.array([lm[k] for k in names], float); u = np.array([obs[k] for k in names], float)
    K = np.array([[f0, 0, W / 2], [0, f0, H / 2], [0, 0, 1]])
    ok, rv, tv = cv2.solvePnP(X, u, K, None, flags=cv2.SOLVEPNP_ITERATIVE)
    v0 = np.r_[rv.ravel(), tv.ravel(), f0, [0.0] if use_k1 else [], [s0[p] for p in free]]
    sol = least_squares(res, v0, x_scale='jac', method='lm', max_nfev=20000)
    rvec, tvec, f, k1, s = unpack(sol.x)
    lm = landmarks(s); X = np.array([lm[k] for k in names]); u = np.array([obs[k] for k in names])
    e = project(X, rvec, tvec, f, k1, W, H) - u
    # covariance
    J = sol.jac; dof = max(1, len(sol.fun) - len(sol.x))
    s2 = (sol.fun ** 2).sum() / dof
    try:
        cov = np.linalg.inv(J.T @ J) * s2
        sd = np.sqrt(np.diag(cov))
    except np.linalg.LinAlgError:
        sd = np.full(len(sol.x), np.nan)
    sdd = dict(zip(free, sd[8 if use_k1 else 7:]))
    return dict(rvec=rvec, tvec=tvec, f=f, k1=k1, s=s, sd=sdd, f_sd=sd[6], err=dict(zip(names, np.linalg.norm(e, axis=1))),
                rms=float(np.sqrt((e ** 2).sum(1).mean())), names=names)
