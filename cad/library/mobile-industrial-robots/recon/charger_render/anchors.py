import json, numpy as np
from scipy.optimize import least_squares
exec(open('/tmp/an16/chg/chg_measure.py').read().split('def calib')[0])
foot = np.array([633.5, 779.6])
def solve(K, R, H=None, tip=None, W=None, setback=0.0):
    def pr(C, X): x = K @ (R @ (np.asarray(X, float) - C)); return x[:2] / x[2]
    def floor(C, u): r = R.T @ (np.linalg.inv(K) @ np.array([u[0], u[1], 1.0])); return C + (-C[2] / r[2]) * r
    names = [n for n, v in (('H', H), ('tip', tip), ('W', W)) if v is None]
    def unpack(p):
        d = dict(H=H, tip=tip, W=W); d.update(zip(names, p[4:])); return p[:3], p[3], d
    def res(p):
        C, xf, d = unpack(p); r = []
        r += list(pr(C, (xf, -d['W'] / 2, d['H'])) - PT['TL']); r += list(pr(C, (xf, d['W'] / 2, d['H'])) - PT['TR']); r += list(pr(C, (0.0, d['W'] / 2, d['H'])) - PT['BTR'])
        for k in ('F1', 'F2'): q = floor(C, PT[k]); r += list(pr(C, (d['tip'], q[1], 0.0)) - PT[k])
        q = floor(C, foot); r += list(pr(C, (xf - setback, q[1], 0.0)) - foot)
        return np.array(r)
    p0 = [1400, 1000, 500, 160] + [dict(H=287, tip=450, W=540)[n] for n in names]
    s = least_squares(res, p0, x_scale='jac'); C, xf, d = unpack(s.x); e = np.hypot(*res(s.x).reshape(-1, 2).T)
    return xf, d, float(np.sqrt((e ** 2).mean()))
rows = []
for cam in ('ortho', 'center'):
    K, R = np.array(c[cam]['K']), np.array(c[cam]['R'])
    for lab, kw in (('H 287, foot flush', dict(H=287.0)), ('H 287, foot 30 behind', dict(H=287.0, setback=30.0)),
                    ('tip 487, foot flush', dict(tip=487.0)), ('tip 487, foot 30 behind', dict(tip=487.0, setback=30.0)),
                    ('W 622, foot flush', dict(W=622.0)), ('W 622, foot 30 behind', dict(W=622.0, setback=30.0))):
        xf, d, rms = solve(K, R, **kw)
        print(f"{cam:6s} {lab:24s} rms {rms:4.2f}  front face x {xf:5.0f}  W {d['W']:5.0f}  H {d['H']:5.0f}  tip {d['tip']:5.0f}   xf/H {xf/d['H']:.3f}  W/H {d['W']/d['H']:.3f}  tip/H {d['tip']/d['H']:.3f}")
