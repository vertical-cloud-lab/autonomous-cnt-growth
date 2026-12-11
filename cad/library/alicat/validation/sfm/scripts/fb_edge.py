import sys, os, json, numpy as np, cv2, pycolmap
recdir, ptsnpz, maskdir, imgdir, s1npz, valid_json, out = sys.argv[1:8]
S = np.load(s1npz); n, p0, cen, A3, B3, a, b = S['n'], S['p0'], S['cen'], S['A3'], S['B3'], S['a'], S['b']; rx, ry = S['rect'][:2]
ctr = p0 + cen[0] * a + cen[1] * b + rx * a + ry * b   # on the back-face plane
V = json.load(open(valid_json)); d = np.load(ptsnpz); P, Vt = d['P'], d['V']
X = np.stack([(P - ctr) @ A3, (P - ctr) @ B3, (P - ctr) @ n], 1)   # n toward cameras: flow body back face has +depth
dlo, dhi = (float(sys.argv[8]), float(sys.argv[9])) if len(sys.argv) > 9 else (0.15, 0.6)
sel = (Vt[:, 2] > 0.5) & (X[:, 1] < -1.75) & (X[:, 1] > -3.2) & (X[:, 2] > dlo) & (X[:, 2] < dhi) & (np.abs(X[:, 0]) < 1.6)
Q = P[sel]; rng = np.random.default_rng(4); best = None
for _ in range(3000):
    s = Q[rng.choice(len(Q), 3, replace=False)]; nn = np.cross(s[1] - s[0], s[2] - s[0]); l = np.linalg.norm(nn)
    if l < 1e-12: continue
    nn /= l; inl = np.abs((Q - s[0]) @ nn) < 0.012
    if best is None or inl.sum() > best.sum(): best = inl
F = Q[best]; pf = F.mean(0); nf = np.linalg.svd(F - pf)[2][2]
if nf @ n < 0: nf = -nf
print(f'flow-body back-face plane: {best.sum()} of {len(Q)} pts, rms {((F - pf) @ nf).std():.4f}, angle to housing back face {np.degrees(np.arccos(min(1, nf @ n))):.2f} deg, offset toward camera {(pf - ctr) @ n:.4f} units')
r = pycolmap.Reconstruction(recdir); cam = list(r.cameras.values())[0]; f, cx, cy, k = cam.params
byname = {im.name: im for im in r.images.values()}
def undist(u, v):
    xd, yd = (u - cx) / f, (v - cy) / f; x, y = xd.copy(), yd.copy()
    for _ in range(20):
        dd = 1 + k * (x * x + y * y); x, y = xd / dd, yd / dd
    return np.stack([x, y, np.ones_like(x)], 1)
rows = []
for q in V:
    nm = q['name']; im = byname[nm]; M = cv2.imread(os.path.join(maskdir, nm + '.png'), 0) > 0
    g = cv2.GaussianBlur(cv2.cvtColor(cv2.imread(os.path.join(imgdir, nm)), cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), 1.0)
    ys, xs = np.nonzero(M); x0, x1 = np.percentile(xs, [20, 80]).astype(int)
    us, vs_, vmask = [], [], []
    for xc in range(x0, x1, 2):
        col = np.nonzero(M[:, xc])[0]
        if len(col) == 0: continue
        yb = col.max(); seg = g[yb - 3:yb + 40, xc]; dg = np.diff(seg)
        j = int(np.argmax(dg))           # strongest dark->bright step below the mask edge
        if dg[j] < 25: continue
        if 0 < j < len(dg) - 1:
            den = dg[j - 1] - 2 * dg[j] + dg[j + 1]; sub = 0.5 * (dg[j - 1] - dg[j + 1]) / den if den != 0 else 0
        else: sub = 0
        us.append(xc); vs_.append(yb - 3 + j + 0.5 + sub); vmask.append(yb + 0.5)
    us = np.array(us, float); vs_ = np.array(vs_); vmask = np.array(vmask)
    cw = im.cam_from_world() if callable(im.cam_from_world) else im.cam_from_world
    Rm = cw.rotation.matrix(); t = cw.translation; C = -Rm.T @ t
    def to_plane(uu, vv, pp, nn_):
        rays = undist(uu, vv) @ Rm; lam = ((pp - C) @ nn_) / (rays @ nn_); return C + lam[:, None] * rays
    Xe = to_plane(us, vs_, pf, nf); he = (Xe - ctr) @ B3
    Xm = to_plane(us, vmask, ctr, n); hm = (Xm - ctr) @ B3
    rows.append(dict(name=nm, fb_edge_h=float(np.median(he)), mask_bottom_h=float(np.median(hm)), gap_px=float(np.median(vs_ - vmask)), n=len(us)))
    print(f"{nm}: flow-body edge height {np.median(he):+.4f} (sd {he.std():.4f}, n={len(us)}); mask bottom on housing plane {np.median(hm):+.4f}; image gap mask->edge {np.median(vs_ - vmask):.1f} px; top {q['top']:+.4f}")
fe = np.array([x['fb_edge_h'] for x in rows]); mb = np.array([x['mask_bottom_h'] for x in rows])
top = np.median([q['top'] for q in V]); W = np.median([q['W'] for q in V])
print(f'median flow-body edge height {np.median(fe):+.4f}, mask bottom {np.median(mb):+.4f}; top {top:+.4f}; W {W:.4f}')
print(f'H/W with bottom = flow-body edge: {(top - np.median(fe)) / W:.4f}; with mask bottom: {(top - np.median(mb)) / W:.4f}')
json.dump(rows, open(out, 'w'), indent=0)
