"""Per-frame box axes from that frame's own two dominant housing faces (main = back/front, top), so frames need not be registered.
usage: within_frame_local.py RUN ER"""
import sys, json, os, numpy as np, cv2
run, er = sys.argv[1], int(sys.argv[2])
d = np.load(f'/tmp/vggt/runs/{run}/pred.npz'); P = d['points']; E = d['extrinsic']; idx = d['idx']; t = d['t']; S, H, W, _ = P.shape
cams = np.array([-e[:3, :3].T @ e[:3, 3] for e in E])
def lab(i):
    fp = f'/tmp/vggt/flip/masks/f_{i:04d}_lab.png'
    L = cv2.imread(fp, 0) if os.path.exists(fp) else cv2.imread(f'/tmp/sfm/colmap/labels/k_{i:04d}.jpg.png', 0)
    h = cv2.resize((L == 1).astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST)
    if er: h = cv2.erode(h, np.ones((3, 3), np.uint8), iterations=er)
    return h > 0
def normals(p):
    n = np.zeros_like(p); dx = p[1:-1, 2:] - p[1:-1, :-2]; dy = p[2:, 1:-1] - p[:-2, 1:-1]
    n[1:-1, 1:-1] = np.cross(dx, dy); return n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12)
def dominant(nn, rem):
    best, bc = None, -1
    rng = np.random.default_rng(0)
    for c in nn[rem][rng.choice(rem.sum(), min(400, rem.sum()), replace=False)]:
        cnt = (nn[rem] @ c > np.cos(np.radians(12))).sum()
        if cnt > bc: best, bc = c, cnt
    sel = rem & (nn @ best > np.cos(np.radians(15)))
    m = nn[sel].mean(0); return m / np.linalg.norm(m)
def ransac(x, thr, it=300, rng=np.random.default_rng(1)):
    best = None
    for _ in range(it):
        s = x[rng.choice(len(x), 3, replace=False)]; nn = np.cross(s[1] - s[0], s[2] - s[0]); l = np.linalg.norm(nn)
        if l < 1e-12: continue
        nn /= l; inl = np.abs((x - s[0]) @ nn) < thr
        if best is None or inl.sum() > best.sum(): best = inl
    return best
rows = []
for s in range(S):
    hm = lab(int(idx[s])); n = normals(P[s]); n = n * np.sign((n * (cams[s] - P[s])).sum(-1))[..., None]
    ok = hm & np.isfinite(P[s]).all(-1); nn = n[ok]; X = P[s][ok]
    if len(X) < 2000: continue
    rem = np.ones(len(nn), bool); n1 = dominant(nn, rem); rem &= nn @ n1 < np.cos(np.radians(35)); n2 = dominant(nn, rem)
    ang = np.degrees(np.arccos(np.clip(n1 @ n2, -1, 1)))
    u = np.cross(n1, n2); u /= np.linalg.norm(u)
    f1 = nn @ n1 > np.cos(np.radians(20)); f2 = nn @ n2 > np.cos(np.radians(20))
    if f1.sum() < 300 or f2.sum() < 300: continue
    # in-plane direction of face A perpendicular to the shared edge = the other face's normal, orthogonalized
    p1 = n2 - (n2 @ n1) * n1; p1 /= np.linalg.norm(p1); p2 = n1 - (n1 @ n2) * n2; p2 /= np.linalg.norm(p2)
    ext = lambda Y, a: np.percentile(Y @ a, 99.5) - np.percentile(Y @ a, 0.5)
    Y1, Y2 = X[f1], X[f2]
    scale = max(ext(Y1, u), ext(Y2, u)); thr = 0.012 * scale
    Y1 = Y1[ransac(Y1, thr)]; Y2 = Y2[ransac(Y2, thr)]
    e1, e2 = ext(Y1, p1), ext(Y2, p2)        # extent perpendicular to the shared edge
    main, top = ((Y1, n1, p1), (Y2, n2, p2)) if e1 > e2 else ((Y2, n2, p2), (Y1, n1, p1))
    Wm, Hm = ext(main[0], u), ext(main[0], main[2]); Wt, Dt = ext(top[0], u), ext(top[0], top[2])
    rows.append(dict(t=round(float(t[s]), 2), angle_main_top=round(float(ang), 1), D_top_over_W=float(Dt / Wm), D_top_over_Wtop=float(Dt / Wt), H_over_W=float(Hm / Wm), Wtop_over_W=float(Wt / Wm),
                     n_main=int(len(main[0])), n_top=int(len(top[0]))))
    print('%.2f angle %.1f  D/W %.3f  D/Wtop %.3f  H/W %.3f  Wtop/W %.3f  (n %d, %d)' % (t[s], ang, Dt / Wm, Dt / Wt, Hm / Wm, Wt / Wm, len(main[0]), len(top[0])))
json.dump(rows, open(f'/tmp/vggt/runs/{run}/within_frame_local_er{er}.json', 'w'), indent=1)
good = [r for r in rows if abs(r['angle_main_top'] - 90) <= 5 and r['n_main'] >= 1500 and r['n_top'] >= 1500]
print('frames kept (angle 85-95 deg, >=1500 pts per face):', [r['t'] for r in good])
for k in ('D_top_over_W', 'D_top_over_Wtop', 'H_over_W', 'Wtop_over_W'):
    v = np.array([r[k] for r in good]); print('%-16s median %.3f  sd %.3f  n %d' % (k, np.median(v), np.std(v, ddof=1), len(v)))
