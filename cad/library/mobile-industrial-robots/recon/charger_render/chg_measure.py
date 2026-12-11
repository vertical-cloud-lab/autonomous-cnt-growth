"""MiR Charge 48V product render (MiR, charger-48v.png, 2000 x 1287): calibrated measurement.
Rotation and focal length from three vanishing points (vp_calib.py); camera center, front-face width W and
top depth xf from four points with IDEC's overall height 287 and length with plate 487 held (hypothesis D in
hyp.py; the other readings of IDEC's numbers miss by 22 to 70 px). Then features are back-projected onto their
planes. Monte Carlo: +/-1.5 px on corners, +/-4 px on the back corner, +/-2 px on floor points, both intrinsics
(principal point at the VP orthocenter or the image center), height 286 or 287. Charger frame: x out of the
wall, y right when facing the unit, z up, origin on the floor at the center of the back face."""
import json, numpy as np, cv2
from PIL import Image
from scipy.optimize import least_squares
c = json.load(open('/tmp/an16/chg/cams.json')); S = {int(r[0]): r[1:5] for r in np.load('/tmp/an16/chg/lsd_segs.npy')}
P = c['points']
PT = dict(TL=np.array(P['TL']), TR=np.array(P['TR']), BTR=np.array([1680.5, 206.0]), F1=np.array(S[6][:2]),
          F2=np.array(S[6][2:]))
FEAT = {  # image points of other features
    'BL': np.array(P['BL']),                         # front face, bottom-left corner
    'BRf': np.array([1435.0, 912.0]),                # front face, bottom-right corner (meets the plate base)
    'back_bottom': np.array([1646.0, 812.0]),        # end face back edge, bottom (at the wall)
    'win_TL': np.array([566.0, 302.5]), 'win_BL': np.array([572.5, 538.8]), 'win_BR': np.array([950.2, 614.8]),
    'win_R_mid': np.array([950.2, 553.1]),
    'foot_front_top': np.array([632.0, 723.1]), 'foot_front_bot': np.array([633.5, 759.4]),
    'ramp_floor_L': np.array([688.9, 1090.8]), 'ramp_floor_R': np.array([989.3, 1188.3]),
    'ramp_top_L': np.array([752.0, 955.3]), 'ramp_top_R': np.array([1111.0, 1059.5]),
    'side_floor_a': np.array(S[20][:2]), 'side_floor_b': np.array(S[20][2:]), 'side_floor_c': np.array(S[41][2:]),
    'chamfer_floor_end': np.array(S[18][2:]),
}
def calib(K, R, pts, H=287.0, tip=487.0):
    def pr(C, X): x = K @ (R @ (np.asarray(X, float) - C)); return x[:2] / x[2]
    def floor(C, u): r = R.T @ (np.linalg.inv(K) @ np.array([u[0], u[1], 1.0])); return C + (-C[2] / r[2]) * r
    def res(p):
        C, W, xf = p[:3], p[3], p[4]; r = []
        r += list(pr(C, (xf, -W / 2, H)) - pts['TL']); r += list(pr(C, (xf, W / 2, H)) - pts['TR'])
        r += list(pr(C, (0.0, W / 2, H)) - pts['BTR'])
        for k in ('F1', 'F2'): q = floor(C, pts[k]); r += list(pr(C, (tip, q[1], 0.0)) - pts[k])
        return np.array(r)
    s = least_squares(res, [1400, 1000, 500, 560, 160], x_scale='jac'); rr = res(s.x).reshape(-1, 2)
    return s.x[:3], s.x[3], s.x[4], np.hypot(rr[:, 0], rr[:, 1])
def hit(K, R, C, u, n, d):
    r = R.T @ (np.linalg.inv(K) @ np.array([u[0], u[1], 1.0])); n = np.asarray(n, float); s = (d - n @ C) / (n @ r); return C + s * r
# contacts: orange pixels
rgb = np.array(Image.open('/tmp/src16/img/charger-48v.png').convert('RGB')).astype(int)
hsv = cv2.cvtColor(rgb.astype(np.uint8), cv2.COLOR_RGB2HSV)
orange = (hsv[..., 0] >= 5) & (hsv[..., 0] <= 25) & (hsv[..., 1] > 70) & (hsv[..., 2] > 120)
n, lab, st, cen = cv2.connectedComponentsWithStats(orange.astype(np.uint8), 8)
blobs = [i for i in range(1, n) if st[i, 4] > 800]
blobs = sorted(blobs, key=lambda i: cen[i][0])
print('contact blobs (px area, centroid):', [(int(st[i, 4]), np.round(cen[i], 0).tolist()) for i in blobs])
rng = np.random.default_rng(16); out = {}
def one(cam, jitter, H):
    K, R = np.array(c[cam]['K']), np.array(c[cam]['R'])
    pts = {k: v + (rng.normal(0, {'BTR': 4.0, 'F1': 2.0, 'F2': 2.0}.get(k, 1.5), 2) if jitter else 0) for k, v in PT.items()}
    C, W, xf, e = calib(K, R, pts, H=H)
    f = {k: v + (rng.normal(0, 2.0, 2) if jitter else 0) for k, v in FEAT.items()}
    m = {'W': W, 'xf': xf, 'rms_px': float(np.sqrt((e ** 2).mean())), 'max_px': float(e.max()), 'C': C}
    X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
    m['z_bottom_left_front'] = hit(K, R, C, f['BL'], X, xf)[2]
    m['z_bottom_right_front'] = hit(K, R, C, f['BRf'], X, xf)[2]
    m['z_bottom_back'] = hit(K, R, C, f['back_bottom'], X, 0.0)[2]
    for k in ('win_TL', 'win_BL', 'win_BR', 'win_R_mid'):
        p = hit(K, R, C, f[k], X, xf); m[k + '_y'], m[k + '_z'] = p[1], p[2]
    # foot: bottom of its front-left vertical edge is on the floor: x of the foot's front face and its left y
    fb = hit(K, R, C, f['foot_front_bot'], Z, 0.0); m['foot_front_x'], m['foot_left_y'] = fb[0], fb[1]
    ft = hit(K, R, C, f['foot_front_top'], X, fb[0]); m['foot_top_z'] = ft[2]
    a = hit(K, R, C, f['ramp_floor_L'], Z, 0.0); b = hit(K, R, C, f['ramp_floor_R'], Z, 0.0)
    m['plate_floor_left_y'], m['plate_floor_right_y'], m['plate_tip_x'] = a[1], b[1], (a[0] + b[0]) / 2
    for k in ('side_floor_a', 'side_floor_b', 'side_floor_c', 'chamfer_floor_end'):
        p = hit(K, R, C, f[k], Z, 0.0); m[k + '_xy'] = p[:2]
    m['plate_side_floor_y'] = np.mean([m[k + '_xy'][1] for k in ('side_floor_a', 'side_floor_b', 'side_floor_c')])
    # ramp top corners: solve run and thickness from the floor corner + top corner pair (equal run on both ramps)
    for side, fl, tp, sgn in (('L', 'ramp_floor_L', 'ramp_top_L', +1), ('R', 'ramp_floor_R', 'ramp_top_R', -1)):
        F = hit(K, R, C, f[fl], Z, 0.0)
        def rr(q):
            run, t = q; T = F + np.array([-run, sgn * run, t]); x = K @ (R @ (T - C)); return x[:2] / x[2] - f[tp]
        q = least_squares(rr, [40.0, 25.0]).x; m['ramp_run_' + side], m['plate_t_' + side] = q
    t = 0.5 * (m['plate_t_L'] + m['plate_t_R'])
    # contacts on the plane z = t + 1
    for j, i in enumerate(blobs):
        ys, xs = np.where(lab == i); sel = rng.choice(len(xs), min(4000, len(xs)), replace=False)
        Q = np.array([hit(K, R, C, (x, y), Z, t + 1.0)[:2] for x, y in zip(xs[sel], ys[sel])])
        x0, x1 = np.percentile(Q[:, 0], [1, 99]); y0, y1 = np.percentile(Q[:, 1], [2, 98])
        m[f'contact{j}'] = (x0, x1, y0, y1)
    return m
runs = [one(cam, j, H) for cam in ('ortho', 'center') for j, H in [(False, 287.0)] + [(True, h) for h in (286.0, 287.0) for _ in range(30)]]
def stat(key, idx=None):
    v = np.array([r[key] if idx is None else r[key][idx] for r in runs], float); return float(np.median(v)), float(v.std()), float(v.min()), float(v.max())
keys = ['W', 'xf', 'rms_px', 'max_px', 'z_bottom_left_front', 'z_bottom_right_front', 'z_bottom_back', 'win_TL_y', 'win_TL_z', 'win_BL_y', 'win_BL_z',
        'win_BR_y', 'win_BR_z', 'win_R_mid_z', 'foot_front_x', 'foot_left_y', 'foot_top_z', 'plate_floor_left_y', 'plate_floor_right_y', 'plate_tip_x',
        'plate_side_floor_y', 'ramp_run_L', 'plate_t_L', 'ramp_run_R', 'plate_t_R']
for k in keys:
    md, sd, lo, hi = stat(k); out[k] = dict(median=round(md, 1), sd=round(sd, 1), min=round(lo, 1), max=round(hi, 1)); print(f'{k:22s} {md:8.1f} +/- {sd:5.1f}  [{lo:7.1f}, {hi:7.1f}]')
for k in ('chamfer_floor_end_xy',):
    for ii, ax in enumerate('xy'):
        md, sd, lo, hi = stat(k, ii); out[k + '_' + ax] = dict(median=round(md, 1), sd=round(sd, 1)); print(f'{k}_{ax:3s} {md:8.1f} +/- {sd:5.1f}')
for j in range(len(blobs)):
    for ii, nm in enumerate(('x0', 'x1', 'y0', 'y1')):
        md, sd, lo, hi = stat(f'contact{j}', ii); out[f'contact{j}_{nm}'] = dict(median=round(md, 1), sd=round(sd, 1))
    cj = {nm: out[f'contact{j}_{nm}']['median'] for nm in ('x0', 'x1', 'y0', 'y1')}
    print(f'contact {j}: x {cj["x0"]:.0f}..{cj["x1"]:.0f} (len {cj["x1"]-cj["x0"]:.0f}), y {cj["y0"]:.0f}..{cj["y1"]:.0f} (w {cj["y1"]-cj["y0"]:.0f}, center {0.5*(cj["y0"]+cj["y1"]):.0f})')
C0 = runs[0]['C']; print('camera center (ortho, no jitter)', np.round(C0, 0), 'dist to body center', round(float(np.linalg.norm(C0 - [80, 0, 150])), 0))
json.dump(out, open('/tmp/an16/chg/chg_measure.json', 'w'), indent=1)
