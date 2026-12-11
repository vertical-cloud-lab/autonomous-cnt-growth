"""Align a VGGT point cloud to the CAD mesh (similarity: scale, rotation, translation) and report cloud-to-CAD distances.
python cloud_to_cad.py vggt.npz model.stl out.json [conf_quantile]"""
import sys, json, itertools, numpy as np, trimesh
from scipy.spatial import cKDTree
npz, stl, outp = sys.argv[1:4]; q = float(sys.argv[4]) if len(sys.argv) > 4 else 0.4
d = np.load(npz, allow_pickle=True)
P, C, M = d['world_points'], d['world_points_conf'], d['masks']
pts, view = [], []
for i in range(P.shape[0]):
    m = M[i] & np.isfinite(P[i]).all(-1)
    c = C[i][m]; thr = np.quantile(c, q)
    sel = P[i][m][c >= thr]; pts.append(sel); view.append(np.full(len(sel), i))
X = np.vstack(pts).astype(np.float64); V = np.concatenate(view)
rng = np.random.default_rng(0)
mesh = trimesh.load(stl)
Y, fidx = trimesh.sample.sample_surface_even(mesh, 400000, seed=1)
tree = cKDTree(Y)
sub = rng.choice(len(X), min(30000, len(X)), replace=False)
Xs = X[sub]
def umeyama(A, B):
    ma, mb = A.mean(0), B.mean(0); A0, B0 = A - ma, B - mb
    U, S, Vt = np.linalg.svd(B0.T @ A0 / len(A)); D = np.eye(3)
    if np.linalg.det(U) * np.linalg.det(Vt) < 0: D[2, 2] = -1
    R = U @ D @ Vt; s = np.trace(np.diag(S) @ D) / A0.var(0).sum(); t = mb - s * R @ ma
    return s, R, t
def icp(s, R, t, A, iters=60, keep=0.8):
    for it in range(iters):
        Z = s * A @ R.T + t; dd, ii = tree.query(Z)
        k = dd <= np.quantile(dd, keep)
        s, R, t = umeyama(A[k], Y[ii[k]])
    Z = s * A @ R.T + t; dd, _ = tree.query(Z)
    return s, R, t, float(np.sqrt(np.mean(np.sort(dd)[:int(keep * len(dd))] ** 2)))
# PCA init: cloud axes -> CAD axes, all 24 proper permutations/sign flips
def pca(A):
    m = A.mean(0); w, v = np.linalg.eigh(np.cov((A - m).T)); return m, v[:, ::-1], np.sqrt(w[::-1])
mx, vx, sx = pca(Xs); my, vy, sy = pca(Y)
best = None
for perm in itertools.permutations(range(3)):
    for signs in itertools.product((1, -1), repeat=3):
        Pm = np.zeros((3, 3))
        for a, (b, sg) in enumerate(zip(perm, signs)): Pm[b, a] = sg
        if np.linalg.det(Pm) < 0: continue
        R0 = vy @ Pm @ vx.T
        s0 = np.sqrt((sy ** 2).sum() / (sx ** 2).sum()); t0 = my - s0 * R0 @ mx
        s, R, t, e = icp(s0, R0, t0, Xs, iters=25)
        if best is None or e < best[3]: best = (s, R, t, e)
s, R, t, e = icp(*best[:3], Xs, iters=80)
Z = s * X @ R.T + t; dd, ii = tree.query(Z)
# fine pass on all points with a tighter trim
s, R, t, e = icp(s, R, t, X[rng.choice(len(X), min(80000, len(X)), replace=False)], iters=30, keep=0.9)
Z = s * X @ R.T + t; dd, ii = tree.query(Z)
sec = np.where(Y[ii][:, 1] < 93.47, 'front cowl', np.where(Y[ii][:, 1] < 207.78, 'frame', 'rear cowl'))
res = dict(n_points=int(len(X)), conf_quantile_kept=1 - q, scale_mm_per_unit=float(s), trimmed_rms_mm=e,
           dist_mm=dict(median=float(np.median(dd)), mean=float(dd.mean()), p90=float(np.percentile(dd, 90)), p95=float(np.percentile(dd, 95)),
                        within_2mm=float((dd < 2).mean()), within_5mm=float((dd < 5).mean())),
           per_section={k: dict(n=int((sec == k).sum()), median=float(np.median(dd[sec == k])), p90=float(np.percentile(dd[sec == k], 90))) for k in ('front cowl', 'frame', 'rear cowl')},
           per_view_median_mm=[float(np.median(dd[V == i])) for i in range(P.shape[0])],
           R=R.tolist(), t=t.tolist())
# VGGT focal lengths converted back to the original 1920 x 1080 frames
K = d['intrinsic']; boxes = d['boxes']
res['vggt_focal_px_original'] = [float(K[i, 0, 0] * (boxes[i][2] - boxes[i][0]) / 518.0) for i in range(len(K))]
res['frames'] = [str(f) for f in d['frames']]
json.dump(res, open(outp, 'w'), indent=1)
np.save(outp.replace('.json', '_aligned.npy'), np.c_[Z, dd])
print(json.dumps({k: v for k, v in res.items() if k not in ('R', 't')}, indent=0)[:2500])
