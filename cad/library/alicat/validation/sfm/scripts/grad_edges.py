import sys, os, json, numpy as np, cv2, pycolmap
recdir, maskdir, imgdir, s1npz, valid_json, fbjson, out = sys.argv[1:8]
S = np.load(s1npz); n, p0, cen, A3, B3, a, b = S['n'], S['p0'], S['cen'], S['A3'], S['B3'], S['a'], S['b']; rx, ry = S['rect'][:2]
ctr = p0 + cen[0] * a + cen[1] * b + rx * a + ry * b
V = json.load(open(valid_json)); FB = {x['name']: x for x in json.load(open(fbjson))}
r = pycolmap.Reconstruction(recdir); cam = list(r.cameras.values())[0]; f, cx, cy, k = cam.params
byname = {im.name: im for im in r.images.values()}
def undist(u, v):
    xd, yd = (np.asarray(u, float) - cx) / f, (np.asarray(v, float) - cy) / f; x, y = xd.copy(), yd.copy()
    for _ in range(20):
        dd = 1 + k * (x * x + y * y); x, y = xd / dd, yd / dd
    return np.stack([x, y, np.ones_like(x)], 1)
def subpix(p, j):
    if 0 < j < len(p) - 1:
        den = p[j - 1] - 2 * p[j] + p[j + 1]
        return 0.5 * (p[j - 1] - p[j + 1]) / den if den != 0 else 0.0
    return 0.0
rows = []
for q in V:
    nm = q['name']; im = byname[nm]; M = cv2.imread(os.path.join(maskdir, nm + '.png'), 0) > 0
    g = cv2.GaussianBlur(cv2.cvtColor(cv2.imread(os.path.join(imgdir, nm)), cv2.COLOR_BGR2GRAY).astype(np.float32), (0, 0), 1.0)
    ys, xs = np.nonzero(M); xa, xb = np.percentile(xs, [20, 80]).astype(int); ya, yb = np.percentile(ys, [25, 70]).astype(int)
    top_pts, left_pts, right_pts, dtop, dl, dr = [], [], [], [], [], []
    for xc in range(xa, xb, 2):
        col = np.nonzero(M[:, xc])[0]
        if len(col) == 0: continue
        yt = col.min(); lo = max(yt - 12, 1); seg = g[lo:yt + 12, xc]; dg = np.abs(np.diff(seg)); j = int(np.argmax(dg))
        if dg[j] < 15: continue
        yy = lo + j + 0.5 + subpix(dg, j); top_pts.append((xc, yy)); dtop.append(yy - (yt - 0.5))
    for yc in range(ya, yb, 2):
        row = np.nonzero(M[yc])[0]
        if len(row) == 0: continue
        xl, xr = row.min(), row.max()
        lo = max(xl - 12, 1); seg = g[yc, lo:xl + 12]; dg = np.abs(np.diff(seg)); j = int(np.argmax(dg))
        if dg[j] >= 15: xx = lo + j + 0.5 + subpix(dg, j); left_pts.append((xx, yc)); dl.append(xx - (xl - 0.5))
        lo = max(xr - 12, 1); seg = g[yc, lo:min(xr + 13, 1919)]; dg = np.abs(np.diff(seg)); j = int(np.argmax(dg))
        if dg[j] >= 15: xx = lo + j + 0.5 + subpix(dg, j); right_pts.append((xx, yc)); dr.append(xx - (xr + 0.5))
    cw = im.cam_from_world() if callable(im.cam_from_world) else im.cam_from_world
    Rm = cw.rotation.matrix(); t = cw.translation; C = -Rm.T @ t
    def bp(pts):
        pts = np.array(pts); rays = undist(pts[:, 0], pts[:, 1]) @ Rm; lam = ((ctr - C) @ n) / (rays @ n); X = C + lam[:, None] * rays
        return (X - ctr) @ A3, (X - ctr) @ B3
    _, ht = bp(top_pts); ul, _ = bp(left_pts); ur, _ = bp(right_pts)
    top_g, left_g, right_g = np.median(ht), np.median(ul), np.median(ur)
    W = abs(right_g - left_g); bot = FB[nm]['fb_edge_h']
    rows.append(dict(name=nm, top=float(top_g), left=float(left_g), right=float(right_g), W=float(W), H_fb=float(top_g - bot), H_mask=float(top_g - FB[nm]['mask_bottom_h']),
                     shift_px=dict(top=float(np.median(dtop)), left=float(np.median(dl)), right=float(np.median(dr))), n=(len(top_pts), len(left_pts), len(right_pts))))
    print(f"{nm}: top {top_g:+.4f} L {left_g:+.4f} R {right_g:+.4f} W {W:.4f} | edge minus mask px: top {np.median(dtop):+.1f} left {np.median(dl):+.1f} right {np.median(dr):+.1f} | H/W bottom=flow-body edge {(top_g - bot) / W:.4f}, bottom=mask {(top_g - FB[nm]['mask_bottom_h']) / W:.4f}")
r1 = np.array([x['H_fb'] / x['W'] for x in rows]); r2 = np.array([x['H_mask'] / x['W'] for x in rows])
print(f'gradient edges: H/W (bottom = flow-body top edge) median {np.median(r1):.4f} mean {r1.mean():.4f} sd {r1.std(ddof=1):.4f}; (bottom = SAM mask) median {np.median(r2):.4f} sd {r2.std(ddof=1):.4f}')
json.dump(rows, open(out, 'w'), indent=0)
