"""Final calibrated measurement of the product render with the height anchor: overall height 287 (IDEC; the docked
render gives 265 to 290 against the MiR250's 300 mm) and the left foot standing on the floor flush with the front
face (0 to 30 mm set back, as seen in the docked render). Everything else comes from the image. Monte Carlo as in
chg_measure.py. Writes chg_final.json."""
import json, numpy as np, cv2
from PIL import Image
from scipy.optimize import least_squares
exec(open('/tmp/an16/chg/chg_measure.py').read().split('def calib')[0])
def hit(K, R, C, u, n, d):
    r = R.T @ (np.linalg.inv(K) @ np.array([u[0], u[1], 1.0])); n = np.asarray(n, float); s = (d - n @ C) / (n @ r); return C + s * r
FOOT = np.array([633.5, 779.6])
def calib(K, R, pts, H, setback):
    def pr(C, X): x = K @ (R @ (np.asarray(X, float) - C)); return x[:2] / x[2]
    def floor(C, u): r = R.T @ (np.linalg.inv(K) @ np.array([u[0], u[1], 1.0])); return C + (-C[2] / r[2]) * r
    def res(p):
        C, W, xf, tip = p[:3], p[3], p[4], p[5]; r = []
        r += list(pr(C, (xf, -W / 2, H)) - pts['TL']); r += list(pr(C, (xf, W / 2, H)) - pts['TR']); r += list(pr(C, (0.0, W / 2, H)) - pts['BTR'])
        for k in ('F1', 'F2'): q = floor(C, pts[k]); r += list(pr(C, (tip, q[1], 0.0)) - pts[k])
        q = floor(C, pts['FOOT']); r += list(pr(C, (xf - setback, q[1], 0.0)) - pts['FOOT'])
        return np.array(r)
    s = least_squares(res, [1300, 900, 450, 510, 147, 390], x_scale='jac'); e = np.hypot(*res(s.x).reshape(-1, 2).T)
    return s.x[:3], s.x[3], s.x[4], s.x[5], e
rgb = np.array(Image.open('/tmp/src16/img/charger-48v.png').convert('RGB')); hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
orange = (hsv[..., 0] >= 5) & (hsv[..., 0] <= 25) & (hsv[..., 1] > 70) & (hsv[..., 2] > 120)
n, lab, st, cen = cv2.connectedComponentsWithStats(orange.astype(np.uint8), 8)
blobs = sorted([i for i in range(1, n) if st[i, 4] > 800], key=lambda i: cen[i][0])
BP = [np.c_[np.where(lab == i)[1], np.where(lab == i)[0]][::4] for i in blobs]
F = {'BL': (511.7, 690.0), 'win_TL': (566.0, 302.5), 'win_BL': (572.5, 538.8), 'win_BR': (950.2, 614.8),
     'foot_top_front': (632.0, 721.0), 'foot_bot_right': (687.0, 780.0), 'body_bot_front_R': (1435.0, 912.0),
     'ramp_top_L': (752.0, 955.3), 'ramp_top_R': (1111.0, 1059.5), 'ramp_floor_L': (688.9, 1090.8), 'ramp_floor_R': (989.3, 1188.3),
     'side_floor_a': tuple(S[20][:2]), 'side_floor_c': tuple(S[41][2:])}
rng = np.random.default_rng(1616); runs = []
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
for cam in ('ortho', 'center'):
    K, R = np.array(c[cam]['K']), np.array(c[cam]['R'])
    for it in range(40):
        H = 287.0 if it == 0 else rng.choice([280.0, 287.0, 294.0]); sb = 0.0 if it == 0 else rng.uniform(0, 30)
        pts = {k: v + (rng.normal(0, {'BTR': 4.0, 'F1': 2.0, 'F2': 2.0}.get(k, 1.5), 2) if it else 0) for k, v in dict(PT, FOOT=FOOT).items()}
        C, W, xf, tip, e = calib(K, R, pts, H, sb)
        f = {k: np.array(v) + (rng.normal(0, 2.0, 2) if it else 0) for k, v in F.items()}
        m = dict(cam=cam, H=H, setback=sb, W=W, xf=xf, tip=tip, rms=float(np.sqrt((e ** 2).mean())))
        m['body_bottom_z'] = hit(K, R, C, f['BL'], X, xf)[2]
        for k in ('win_TL', 'win_BL', 'win_BR'): p = hit(K, R, C, f[k], X, xf); m[k + '_y'], m[k + '_z'] = p[1], p[2]
        fb = hit(K, R, C, pts['FOOT'], Z, 0.0); fr = hit(K, R, C, f['foot_bot_right'], Z, 0.0)
        m['foot_x'], m['foot_y0'], m['foot_y1'] = fb[0], fb[1], fr[1]; m['foot_top_z'] = hit(K, R, C, f['foot_top_front'], X, fb[0])[2]
        m['body_bottom_R_z'] = hit(K, R, C, f['body_bot_front_R'], X, xf)[2]
        for t in (20.0,):
            tl = hit(K, R, C, f['ramp_top_L'], Z, t); tr = hit(K, R, C, f['ramp_top_R'], Z, t)
            m['plate_top_front_x'], m['plate_top_y0'], m['plate_top_y1'] = 0.5 * (tl[0] + tr[0]), tl[1], tr[1]
            for j, B in enumerate(BP):
                Q = np.array([hit(K, R, C, u, Z, t + 0.5)[:2] for u in B])
                m[f'c{j}'] = (*np.percentile(Q[:, 0], [1, 99]), *np.percentile(Q[:, 1], [2, 98]))
        fl = hit(K, R, C, f['ramp_floor_L'], Z, 0.0); fr2 = hit(K, R, C, f['ramp_floor_R'], Z, 0.0)
        m['plate_floor_y0'], m['plate_floor_y1'] = fl[1], fr2[1]
        m['plate_side_floor_y'] = np.mean([hit(K, R, C, f[k], Z, 0.0)[1] for k in ('side_floor_a', 'side_floor_c')])
        runs.append(m)
def S_(k, i=None):
    v = np.array([r[k] if i is None else r[k][i] for r in runs], float); return dict(value=round(float(v[0] if False else np.median(v)), 1), sd=round(float(v.std()), 1), lo=round(float(v.min()), 1), hi=round(float(v.max()), 1))
out = {k: S_(k) for k in ('W', 'xf', 'tip', 'rms', 'body_bottom_z', 'body_bottom_R_z', 'win_TL_y', 'win_TL_z', 'win_BL_y', 'win_BL_z', 'win_BR_y', 'win_BR_z',
                          'foot_x', 'foot_y0', 'foot_y1', 'foot_top_z', 'plate_top_front_x', 'plate_top_y0', 'plate_top_y1', 'plate_floor_y0', 'plate_floor_y1', 'plate_side_floor_y')}
for j in range(len(BP)):
    for i, nm in enumerate(('x0', 'x1', 'y0', 'y1')): out[f'contact{j}_{nm}'] = S_(f'c{j}', i)
for k, v in out.items(): print(f'{k:20s} {v["value"]:8.1f} sd {v["sd"]:5.1f} [{v["lo"]:7.1f}, {v["hi"]:7.1f}]')
json.dump(dict(note=__doc__, n_runs=len(runs), results=out), open('/tmp/an16/chg/chg_final.json', 'w'), indent=1)
