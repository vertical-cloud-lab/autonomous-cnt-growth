"""Which reading of IDEC's 237 x 622 x 287 (487 with the plate) fits the product render? Camera rotation and focal
length from the vanishing points (fixed); unknowns: camera center plus the free dimensions of each hypothesis.
Observations: top-front corners TL, TR; the top's back-right corner BTR (at the wall); the plate's floor front edge
(two points, x = tip, z = 0, y free)."""
import json, numpy as np
from scipy.optimize import least_squares
c = json.load(open('/tmp/an16/chg/cams.json'))
S = {int(r[0]): r[1:5] for r in np.load('/tmp/an16/chg/lsd_segs.npy')}
P = c['points']; TL, TR = np.array(P['TL']), np.array(P['TR']); BTR = np.array([1681.5, 203.5])
F1, F2 = np.array(S[6][:2]), np.array(S[6][2:])   # plate floor front edge (floor contact line)
def run(name, K, R, free, fixed):
    def unpack(p):
        d = dict(fixed); d.update({k: v for k, v in zip(free, p[3:])}); return p[:3], d
    def pr(C, X):
        x = K @ (R @ (np.asarray(X, float) - C)); return x[:2] / x[2]
    def ray_floor(C, u):
        r = R.T @ (np.linalg.inv(K) @ np.array([u[0], u[1], 1.0])); s = -C[2] / r[2]; return C + s * r
    def res(p):
        C, d = unpack(p); W, xf, H, tip, xb = d['W'], d['xf'], d['H'], d['tip'], d['xb']
        r = []
        r += list(pr(C, (xf, -W / 2, H)) - TL); r += list(pr(C, (xf, W / 2, H)) - TR); r += list(pr(C, (xb, W / 2, H)) - BTR)
        for u in (F1, F2):   # floor point's x must equal tip: residual in px by projecting (tip, y_hit, 0)
            q = ray_floor(C, u); r += list(pr(C, (tip, q[1], 0.0)) - u)
        return np.array(r)
    p0 = np.r_[np.array([1600.0, 1100.0, 520.0]), [dict(W=622, xf=237, H=287, tip=487, xb=0)[k] for k in free]]
    sol = least_squares(res, p0, x_scale='jac')
    C, d = unpack(sol.x); rr = res(sol.x).reshape(-1, 2); e = np.hypot(rr[:, 0], rr[:, 1])
    print(f"{name:58s} rms {np.sqrt((e**2).mean()):6.2f} px  max {e.max():6.2f}  C {np.round(C, 0)}  " + ", ".join(f"{k}={d[k]:.0f}" for k in free))
    return sol
for cam in ('ortho', 'center'):
    K, R = np.array(c[cam]['K']), np.array(c[cam]['R']); print('--', cam)
    run('A: W 622 front face, top 237 deep, H 287, tip 487', K, R, [], dict(W=622, xf=237, H=287, tip=487, xb=0))
    run('B: W free (622 incl. bracket tabs), 237, 287, 487', K, R, ['W'], dict(xf=237, H=287, tip=487, xb=0))
    run('C: top depth free, W 622, 287, 487', K, R, ['xf'], dict(W=622, H=287, tip=487, xb=0))
    run('D: W and top depth free, 287, 487', K, R, ['W', 'xf'], dict(H=287, tip=487, xb=0))
    run('E: W and top depth free, H 287, tip free', K, R, ['W', 'xf', 'tip'], dict(H=287, xb=0))
