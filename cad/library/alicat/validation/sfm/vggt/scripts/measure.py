"""Per-frame face planes in the box frame; D, W, H with bootstrap over frames.
usage: measure.py RUN ER(erosion px at 518) [frames to exclude by t, comma]"""
import sys, json, os, numpy as np, cv2
sys.path.insert(0, '/tmp/vggt/scripts')
run = sys.argv[1]; er = int(sys.argv[2]); excl = [float(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 and sys.argv[3] else []
d = np.load(f'/tmp/vggt/runs/{run}/pred.npz'); Rb = np.load(f'/tmp/vggt/runs/{run}/box_axes.npy')
P = d['points']; E = d['extrinsic']; K = d['intrinsic']; idx = d['idx']; t = d['t']; S, H, W, _ = P.shape
cams = np.array([-e[:3, :3].T @ e[:3, 3] for e in E])
def housing_label(i):
    rp = f'/tmp/sfm/refined/k_{i:04d}.jpg.png'
    if run.startswith('F'):
        lab = cv2.imread(f'/tmp/vggt/flip/masks/f_{i:04d}_lab.png', 0); hous = lab == 1
    else:
        lab = cv2.imread(f'/tmp/sfm/colmap/labels/k_{i:04d}.jpg.png', 0)
        hous = (cv2.imread(rp, 0) > 0) if os.path.exists(rp) else (lab == 1)
    rest = (lab == 2) & ~hous
    f = lambda m: cv2.resize(m.astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST)
    hous, rest = f(hous), f(rest)
    if er > 0:
        k = np.ones((3, 3), np.uint8); hous = cv2.erode(hous, k, iterations=er); rest = cv2.erode(rest, k, iterations=er)
    return hous > 0, rest > 0
def normals(p):
    n = np.zeros_like(p); dx = p[1:-1, 2:] - p[1:-1, :-2]; dy = p[2:, 1:-1] - p[:-2, 1:-1]
    n[1:-1, 1:-1] = np.cross(dx, dy); return n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12)
def ransac_plane(x, thr, it=300, rng=np.random.default_rng(0)):
    best = None
    for _ in range(it):
        s = x[rng.choice(len(x), 3, replace=False)]
        nn = np.cross(s[1] - s[0], s[2] - s[0]); l = np.linalg.norm(nn)
        if l < 1e-12: continue
        nn /= l; dd = np.abs((x - s[0]) @ nn); inl = dd < thr
        if best is None or inl.sum() > best.sum(): best = inl
    c = x[best].mean(0); _, _, vt = np.linalg.svd(x[best] - c); nn = vt[2]
    inl = np.abs((x - c) @ nn) < thr
    c = x[inl].mean(0); _, _, vt = np.linalg.svd(x[inl] - c); return c, vt[2], inl
faces = {'front': (1, 1), 'back': (1, -1), 'top': (2, 1), 'endP': (0, 1), 'endM': (0, -1)}
# global scale guess: housing size ~ robust extent along u of all housing points
rows = []
allq = []
for s in range(S):
    if any(abs(t[s] - e) < 0.05 for e in excl): continue
    hous, rest = housing_label(int(idx[s]))
    n = normals(P[s]); v = cams[s][None, None] - P[s]; n = n * np.sign((n * v).sum(-1))[..., None]
    q = P[s] @ Rb.T; nq = n @ Rb.T
    for name, (a, sg) in faces.items():
        m = hous & (nq[..., a] * sg > np.cos(np.radians(20)))
        if m.sum() < 300: continue
        allq.append((s, name, q[m]))
        rows.append(dict(s=s, t=float(t[s]), face=name, npts=int(m.sum())))
    # flow-body top surface (label rest, normal ~ +w)
    m = rest & (nq[..., 2] > np.cos(np.radians(20)))
    if m.sum() >= 300: allq.append((s, 'flowtop', q[m])); rows.append(dict(s=s, t=float(t[s]), face='flowtop', npts=int(m.sum())))
# scale: extent along u of back/front face points pooled
pool = np.concatenate([x for s, nm, x in allq if nm in ('front', 'back')])
Wg = np.percentile(pool[:, 0], 99) - np.percentile(pool[:, 0], 1); thr = 0.012 * Wg
res = []
for (s, nm, x), row in zip(allq, rows):
    c, nn, inl = ransac_plane(x, thr)
    a = faces[nm][0] if nm in faces else 2
    nn = nn * np.sign(nn[a]) ; tilt = np.degrees(np.arccos(min(1, abs(nn[a]))))
    xi = x[inl]
    ext = {ax: [float(np.percentile(xi[:, j], 0.5)), float(np.percentile(xi[:, j], 99.5))] for j, ax in enumerate('uvw')}
    row.update(center=c.tolist(), normal=nn.tolist(), tilt_deg=float(tilt), inlier_frac=float(inl.mean()),
               rms=float(np.sqrt(np.mean(((xi - c) @ nn) ** 2))), ext=ext)
    res.append(row)
json.dump(dict(Wg=Wg, thr=thr, rows=res), open(f'/tmp/vggt/runs/{run}/faces_er{er}.json', 'w'), indent=1)
for r in res:
    print('%.1f %-7s n=%5d tilt %5.1f inl %.2f rms/Wg %.4f  c(u,v,w)/Wg = %s  ext_u/Wg %.3f ext_v/Wg %.3f ext_w/Wg %.3f' % (
        r['t'], r['face'], r['npts'], r['tilt_deg'], r['inlier_frac'], r['rms'] / Wg, np.round(np.array(r['center']) / Wg, 3),
        (r['ext']['u'][1] - r['ext']['u'][0]) / Wg, (r['ext']['v'][1] - r['ext']['v'][0]) / Wg, (r['ext']['w'][1] - r['ext']['w'][0]) / Wg))
