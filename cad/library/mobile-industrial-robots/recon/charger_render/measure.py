"""Camera from the vanishing points (vp_calib.py) plus the two top-front corners of the body (622 apart);
then back-project features onto known planes. Run for two intrinsics: principal point at the VP
orthocenter (f 3604) and at the image center (f 3666, mean of the three pairs)."""
import json, numpy as np
S = {int(r[0]): r[1:5] for r in np.load('/tmp/an16/chg/lsd_segs.npy')}
V = json.load(open('/tmp/an16/chg/vps.json'))
def hl(p, q): l = np.cross([p[0], p[1], 1.0], [q[0], q[1], 1.0]); return l / np.linalg.norm(l[:2])
def seg(i): s = S[i]; return hl(s[:2], s[2:])
def X(l1, l2): p = np.cross(l1, l2); return p[:2] / p[2]
def fitline(ids):
    pts = np.vstack([[S[i][:2], S[i][2:]] for i in ids]).reshape(-1, 2)
    c = pts.mean(0); u, s, vt = np.linalg.svd(pts - c); d = vt[0]; return hl(c, c + d)
top = fitline([0, 1]); left = seg(2); right = fitline([40, 42]); bot_left = seg(25)
P = {'TL': X(top, left), 'TR': X(top, right), 'BL': X(left, bot_left)}
def camera(pp, f):
    K = np.array([[f, 0, pp[0]], [0, f, pp[1]], [0, 0, 1.0]]); Ki = np.linalg.inv(K)
    d = {k: Ki @ np.array([*V[k], 1.0]) for k in 'xyz'}
    cols = [-d['x'], -d['y'], -d['z']]            # VPs are approached moving along -x, -y, -z
    M = np.stack([c / np.linalg.norm(c) for c in cols], 1)
    U, _, Vt = np.linalg.svd(M); R = U @ Vt       # world -> camera
    return K, R
def locate(K, R, pts3, pts2):
    # least squares for C: [K^-1 u]_x R (X - C) = 0
    Ki = np.linalg.inv(K); A, b = [], []
    for Xw, u in zip(pts3, pts2):
        r = Ki @ np.array([u[0], u[1], 1.0]); Sx = np.array([[0, -r[2], r[1]], [r[2], 0, -r[0]], [-r[1], r[0], 0]])
        A.append(-Sx @ R); b.append(-Sx @ R @ np.asarray(Xw, float))
    C, *_ = np.linalg.lstsq(np.vstack(A), np.concatenate(b), rcond=None); return C
def proj(K, R, C, Xw):
    x = K @ (R @ (np.asarray(Xw, float) - C)); return x[:2] / x[2]
def hit(K, R, C, u, n, d):   # ray through pixel u, plane n.X = d
    r = R.T @ (np.linalg.inv(K) @ np.array([u[0], u[1], 1.0])); s = (d - n @ C) / (n @ r); return C + s * r
OUT = {}
for name, pp, f in (('ortho', V['pp_ortho'], 3604.1), ('center', (1000.0, 643.5), 3665.6)):
    K, R = camera(pp, f)
    print(name, 'det R', round(np.linalg.det(R), 4))
    C = locate(K, R, [(237, -311, 287), (237, 311, 287)], [P['TL'], P['TR']])
    e = [np.linalg.norm(proj(K, R, C, Xw) - P[k]) for Xw, k in (((237, -311, 287), 'TL'), ((237, 311, 287), 'TR'))]
    print('  camera center', np.round(C, 1), 'dist', round(float(np.linalg.norm(C - [237, 0, 143])), 0), 'corner reproj px', np.round(e, 2))
    z = np.array([0, 0, 1.0]); xh = np.array([1.0, 0, 0]); yh = np.array([0, 1.0, 0])
    bl = hit(K, R, C, P['BL'], xh, 237.0); print('  front face bottom-left corner on x=237:', np.round(bl, 1))
    # end face top edge back end on z = 287
    tb = hit(K, R, C, (1613.4, 215.4), z, 287.0); print('  end-face top edge, back end (on z=287):', np.round(tb, 1))
    # plate floor front edge (segments 5, 6): points on z=0
    for i in (5, 6):
        a = hit(K, R, C, S[i][:2], z, 0.0); b2 = hit(K, R, C, S[i][2:], z, 0.0); print('  seg', i, 'on floor:', np.round(a, 1), np.round(b2, 1))
    for i in (18, 20, 41):
        a = hit(K, R, C, S[i][:2], z, 0.0); b2 = hit(K, R, C, S[i][2:], z, 0.0); print('  seg', i, 'on floor:', np.round(a, 1), np.round(b2, 1))
    OUT[name] = {'K': K.tolist(), 'R': R.tolist(), 'C': C.tolist()}
json.dump(OUT | {'points': {k: v.tolist() for k, v in P.items()}}, open('/tmp/an16/chg/cams.json', 'w'), indent=1)
print({k: np.round(v, 1) for k, v in P.items()})
