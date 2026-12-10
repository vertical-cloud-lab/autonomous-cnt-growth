import json, numpy as np
from scipy.optimize import least_squares
exec(open('/tmp/an16/chg/chg_measure.py').read().split('def calib')[0])
foot = np.array([633.5, 779.6]); foot_top = np.array([632.0, 721.0])
def solve(K, R, H=287.0, tip=None, foot_setback=0.0):
    def pr(C, X): x = K @ (R @ (np.asarray(X, float) - C)); return x[:2] / x[2]
    def floor(C, u): r = R.T @ (np.linalg.inv(K) @ np.array([u[0], u[1], 1.0])); return C + (-C[2] / r[2]) * r
    def res(p):
        C, W, xf = p[:3], p[3], p[4]; tp = p[5] if tip is None else tip; r = []
        r += list(pr(C, (xf, -W / 2, H)) - PT['TL']); r += list(pr(C, (xf, W / 2, H)) - PT['TR']); r += list(pr(C, (0.0, W / 2, H)) - PT['BTR'])
        for k in ('F1', 'F2'): q = floor(C, PT[k]); r += list(pr(C, (tp, q[1], 0.0)) - PT[k])
        q = floor(C, foot); r += list(pr(C, (xf - foot_setback, q[1], 0.0)) - foot)
        return np.array(r)
    p0 = [1400, 1000, 500, 560, 160] + ([487] if tip is None else [])
    s = least_squares(res, p0, x_scale='jac'); e = np.hypot(*res(s.x).reshape(-1, 2).T)
    return s.x, e
for cam in ('ortho', 'center'):
    K, R = np.array(c[cam]['K']), np.array(c[cam]['R'])
    for lab, kw in (('D + foot flush, tip 487', dict(tip=487.0)), ('D + foot flush, tip free', dict()), ('D + foot 20 behind, tip free', dict(foot_setback=20.0)),
                    ('D + foot 40 behind, tip free', dict(foot_setback=40.0)), ('D + foot 62 behind (D), tip 487', dict(tip=487.0, foot_setback=62.0))):
        x, e = solve(K, R, **kw)
        print(f'{cam:6s} {lab:34s} rms {np.sqrt((e**2).mean()):5.2f} max {e.max():5.2f}  W {x[3]:.0f} xf {x[4]:.0f}' + (f' tip {x[5]:.0f}' if len(x) > 5 else ''))
