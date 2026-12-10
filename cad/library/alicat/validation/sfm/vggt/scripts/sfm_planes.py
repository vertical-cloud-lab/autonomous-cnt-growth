"""Label sparse points (housing / flow body) by mask votes; multi-plane RANSAC on housing points."""
import sys, os, json, numpy as np, cv2, pycolmap
model = sys.argv[1]; outp = sys.argv[2]
r = pycolmap.Reconstruction(model)
labs = {}
def lab(name):
    if name not in labs and name.startswith('f_'):
        labs[name] = cv2.imread(f'/tmp/vggt/flip/masks/{name[:6]}_lab.png', 0)
    if name not in labs:
        i = int(name[2:6]); rp = f'/tmp/sfm/refined/k_{i:04d}.jpg.png'
        L = cv2.imread(f'/tmp/sfm/colmap/labels/{name}.png', 0).copy()
        if os.path.exists(rp):
            H = cv2.imread(rp, 0) > 0; L[(L == 1) & ~H] = 0; L[H] = 1
        labs[name] = L
    return labs[name]
P, V, IDs, OBS = [], [], [], []
for pid, p in r.points3D.items():
    votes = []
    for el in p.track.elements:
        im = r.images[el.image_id]; xy = im.points2D[el.point2D_idx].xy
        L = lab(im.name); x, y = int(xy[0]), int(xy[1])
        votes.append(L[min(max(y, 0), 1079), min(max(x, 0), 1919)])
    votes = np.array(votes)
    v = 1 if (votes == 1).mean() > 0.6 else (2 if (votes == 2).mean() > 0.6 else 0)
    P.append(p.xyz); V.append(v); IDs.append(pid); OBS.append(sorted({r.images[el.image_id].name for el in p.track.elements}))
P = np.array(P); V = np.array(V); IDs = np.array(IDs)
print('points', len(P), 'housing', (V == 1).sum(), 'flow', (V == 2).sum(), 'none', (V == 0).sum())
def ransac(x, thr, it=2000, rng=np.random.default_rng(1)):
    best = None
    for _ in range(it):
        s = x[rng.choice(len(x), 3, replace=False)]; nn = np.cross(s[1] - s[0], s[2] - s[0]); l = np.linalg.norm(nn)
        if l < 1e-12: continue
        nn /= l; inl = np.abs((x - s[0]) @ nn) < thr
        if best is None or inl.sum() > best.sum(): best = inl
    for _ in range(3):
        c = x[best].mean(0); _, _, vt = np.linalg.svd(x[best] - c); nn = vt[2]; best = np.abs((x - c) @ nn) < thr
    return c, nn, best
X = P[V == 1]; ids = IDs[V == 1]
ext = np.percentile(X, 95, 0) - np.percentile(X, 5, 0); scale = np.linalg.norm(ext)
thr = 0.006 * scale
rem = np.ones(len(X), bool); planes = []
for k in range(6):
    if rem.sum() < 30: break
    c, nn, inl = ransac(X[rem], thr)
    idx = np.where(rem)[0][inl]
    planes.append(dict(c=c.tolist(), n=nn.tolist(), npts=int(len(idx)), rms=float(np.sqrt(np.mean(((X[idx] - c) @ nn) ** 2))), ids=ids[idx].tolist()))
    rem[idx] = False
    # which images see these points
    cnt = {}
    for i in idx:
        for nm in OBS[list(IDs).index(ids[i])] if False else []: pass
    print('plane', k, 'npts', len(idx), 'n', np.round(nn, 3), 'rms/scale %.4f' % (planes[-1]['rms'] / scale))
N = np.array([q['n'] for q in planes])
print('angles (deg, folded to 0-90):'); print(np.degrees(np.arccos(np.clip(np.abs(N @ N.T), 0, 1))).round(1))
json.dump(dict(scale=scale, thr=thr, planes=planes), open(outp, 'w'))
np.savez(outp.replace('.json', '_pts.npz'), P=P, V=V, IDs=IDs)
