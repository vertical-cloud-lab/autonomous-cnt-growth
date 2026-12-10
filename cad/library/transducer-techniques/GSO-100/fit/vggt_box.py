"""Box proportions from VGGT's point maps alone (no input from the per-view cameras or the model).

For each unit in data/vggt.json: VGGT-1B world points inside the SAM 2.1 silhouettes (eroded 5 px to stay
off the outline; top 60 % by VGGT confidence), a RANSAC plane through the top face, W/L from the
min-area rectangle of the in-plane points (0.5 to 99.5 percentile core), and H/L from the 99th
percentile of the side-face points' distance below that plane. Units whose VGGT relative rotations
disagree with the per-view cameras by 10 deg or more are reported but left out of the summary median.

usage: python vggt_box.py <dir with vggt_<view>.npz from vggt_check.py> <dir with sam_<view>.png> data/vggt.json data/vggt_box.json
"""
import sys, json, statistics as st
import numpy as np, cv2

NPZ_DIR, MASK_DIR, VG, OUT = sys.argv[1:5]
rng = np.random.default_rng(0)


def ransac_plane(X, thr, it=3000):
    best = None
    for _ in range(it):
        a, b, c = X[rng.choice(len(X), 3, replace=False)]
        n = np.cross(b - a, c - a); nn = np.linalg.norm(n)
        if nn < 1e-12:
            continue
        n /= nn; inl = np.abs((X - a) @ n) < thr
        if best is None or inl.sum() > best.sum():
            best = inl
    Xi = X[best]; c0 = Xi.mean(0)
    n = np.linalg.eigh(np.cov((Xi - c0).T))[1][:, 0]
    return n, c0, np.abs((X - c0) @ n) < thr


def unit(views):
    z = np.load(f'{NPZ_DIR}/vggt_{views[0]}.npz', allow_pickle=True)
    wp, wpc, tf = z['wp'], z['wpc'], json.loads(str(z['tf']))
    pts = []
    for k, v in enumerate(views):
        m = cv2.imread(f'{MASK_DIR}/sam_{v}.png', 0) > 127
        s = tf[k]['scale']
        M = np.array([[s, 0, -tf[k]['x0'] * s], [0, s, -tf[k]['y0'] * s]])
        mc = cv2.warpAffine(m.astype(np.uint8), M, (wp.shape[2], wp.shape[1]), flags=cv2.INTER_NEAREST)
        mc = cv2.erode(mc, np.ones((5, 5), np.uint8)) > 0
        p, c = wp[k][mc], wpc[k][mc]
        pts.append(p[c > np.percentile(c, 40)])
    P = np.concatenate(pts)
    thr = 0.02 * np.median(np.linalg.norm(P - np.median(P, 0), axis=1))
    n, c0, top = ransac_plane(P, thr)
    if np.median((P[~top] - c0) @ n) > 0:
        n = -n
    u = np.cross(n, [1, 0, 0]); u /= np.linalg.norm(u); w = np.cross(n, u)
    T2 = np.c_[(P[top] - c0) @ u, (P[top] - c0) @ w].astype(np.float32)
    lo, hi = np.percentile(T2, 0.5, 0), np.percentile(T2, 99.5, 0)
    core = T2[np.all((T2 > lo) & (T2 < hi), 1)]
    (_, _), (a, b), _ = cv2.minAreaRect(core)
    L, W = max(a, b), min(a, b)
    below = -((P[~top] - c0) @ n)
    below = below[below > 0]
    return dict(views=views, n_points=int(len(P)), top_inliers=int(top.sum()), W_over_L=round(float(W / L), 4),
                H_over_L_p99=round(float(np.percentile(below, 99) / L), 4), H_over_L_p95=round(float(np.percentile(below, 95) / L), 4))


vg = json.load(open(VG))
units = {}
for name, d in vg.items():
    r = unit(d['views'])
    r['max_rot_disagreement_deg'] = max(p['rot_disagreement_deg'] for p in d['pairs'].values())
    units[name] = r
    print(name, r)
ok = [k for k in units if units[k]['max_rot_disagreement_deg'] < 10]
summary = dict(consistent_units=ok,
               W_over_L_median=round(st.median(units[k]['W_over_L'] for k in ok), 4),
               H_over_L_p99_median=round(st.median(units[k]['H_over_L_p99'] for k in ok), 4),
               W_over_L_median_all=round(st.median(u['W_over_L'] for u in units.values()), 4),
               H_over_L_p99_median_all=round(st.median(u['H_over_L_p99'] for u in units.values()), 4),
               drawing_W_over_L=round(0.900 / 1.350, 4), drawing_H_over_L=round(0.630 / 1.350, 4))
print(summary)
json.dump(dict(units=units, summary=summary), open(OUT, 'w'), indent=1)
