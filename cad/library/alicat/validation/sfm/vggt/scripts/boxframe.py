"""Build box frame from front/back/top normals, per-frame face assignment, projections."""
import sys, json, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
run = sys.argv[1]; ib, i_f, it = [int(x) for x in sys.argv[2].split(',')]   # peak ids for back, front, top
z = np.load(f'/tmp/vggt/runs/{run}/labeled_points.npz'); pk = json.load(open(f'/tmp/vggt/runs/{run}/peaks.json'))
p, n, f, r, t = z['p'], z['n'], z['f'], z['r'], z['t']
nb, nf, nt = [np.array(pk[i]['n']) for i in (ib, i_f, it)]
v = nf - nb; v /= np.linalg.norm(v)
w = nt - (nt @ v) * v; w /= np.linalg.norm(w)
u = np.cross(v, w)
Rb = np.stack([u, v, w])            # rows: u (W, along flow), v (D, back->front), w (H, up)
print('front-back angle %.1f, top-front %.1f, top-back %.1f' % tuple(np.degrees(np.arccos(np.clip(x, -1, 1))) for x in (nf @ nb, nt @ nf, nt @ nb)))
np.save(f'/tmp/vggt/runs/{run}/box_axes.npy', Rb)
q = p @ Rb.T; nq = n @ Rb.T
h = r == 1
axes = {'+u': (0, 1), '-u': (0, -1), '+v (front)': (1, 1), '-v (back)': (1, -1), '+w (top)': (2, 1), '-w': (2, -1)}
print('per frame: fraction of housing normals within 15 deg of each box axis')
S = len(t)
for s in range(S):
    m = h & (f == s); tot = m.sum()
    fr = {k: (m & (nq[:, a] * sg > np.cos(np.radians(15)))).sum() / max(tot, 1) for k, (a, sg) in axes.items()}
    print('%.1f' % t[s], ' '.join('%s:%.2f' % (k.split()[0], x) for k, x in fr.items()), ' sum %.2f' % sum(fr.values()))
