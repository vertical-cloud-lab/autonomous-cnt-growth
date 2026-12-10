import sys, json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
outdir = sys.argv[1]
d = np.load(f'{outdir}/pts_cls0.npz'); P = d['P']
S = np.load(f'{outdir}/meas_m0_slice1.npz'); n, p0, cen, A3, B3, a, b = S['n'], S['p0'], S['cen'], S['A3'], S['B3'], S['a'], S['b']; rx, ry = S['rect'][:2]
ctr = p0 + cen[0] * a + cen[1] * b + rx * a + ry * b
X = np.stack([(P - ctr) @ A3, (P - ctr) @ B3, -(P - ctr) @ n], 1)
sel = (X[:, 1] > 1.5) & (X[:, 1] < 1.95) & (X[:, 2] > 0.05) & (X[:, 2] < 1.3) & (np.abs(X[:, 0]) < 1.4)
Q = P[sel]; print('candidate top-face points', len(Q))
rng = np.random.default_rng(3); best = None
for _ in range(3000):
    s = Q[rng.choice(len(Q), 3, replace=False)]; nn = np.cross(s[1] - s[0], s[2] - s[0]); l = np.linalg.norm(nn)
    if l < 1e-12: continue
    nn /= l; inl = np.abs((Q - s[0]) @ nn) < 0.012
    if best is None or inl.sum() > best.sum(): best = inl
S2 = Q[best]; c2 = S2.mean(0); nt = np.linalg.svd(S2 - c2)[2][2]
if nt @ B3 < 0: nt = -nt
res = (S2 - c2) @ nt
ang_back = np.degrees(np.arccos(abs(nt @ n))); ang_B3 = np.degrees(np.arccos(abs(nt @ B3)))
htop = (c2 - ctr) @ B3
print(f'top plane: {best.sum()} inliers, rms {res.std():.4f}; angle to back-face plane {ang_back:.1f} deg (90 expected); normal vs silhouette height axis {ang_B3:.1f} deg; height of plane at its centroid {htop:.4f} (silhouette top edge 1.7132)')
# bootstrap of the top plane height and angle
hs, angs = [], []
for _ in range(300):
    i = rng.choice(len(S2), len(S2)); Z = S2[i]; cc = Z.mean(0); nz = np.linalg.svd(Z - cc)[2][2]
    hs.append((cc - ctr) @ B3); angs.append(np.degrees(np.arccos(abs(nz @ n))))
print(f'bootstrap: height sd {np.std(hs):.4f}, angle sd {np.std(angs):.2f} deg')
json.dump(dict(n_inliers=int(best.sum()), rms=float(res.std()), angle_to_back=float(ang_back), angle_to_height_axis=float(ang_B3), height=float(htop), height_sd=float(np.std(hs))), open(f'{outdir}/top_plane.json', 'w'))
fig, ax = plt.subplots(figsize=(5.5, 4)); ax.hist(res, bins=30, color='#2a6f97'); ax.set_xlabel('point-to-plane residual (model units)'); ax.set_ylabel('points')
ax.set_title(f'top face plane, model 0: n={best.sum()}, rms={res.std():.4f}', fontsize=10); plt.tight_layout(); plt.savefig(f'{outdir}/top_plane_residuals.png', dpi=90)
