"""Find dominant housing face normals (oriented toward camera), per-frame membership."""
import sys, numpy as np, json
run = sys.argv[1]
z = np.load(f'/tmp/vggt/runs/{run}/labeled_points.npz')
p, n, f, c, r, t = z['p'], z['n'], z['f'], z['c'], z['r'], z['t']
h = (r == 1)
ph, nh, fh, ch = p[h], n[h], f[h], c[h]
# Fibonacci sphere
M = 4000; i = np.arange(M) + 0.5
phi = np.arccos(1 - 2 * i / M); th = np.pi * (1 + 5 ** 0.5) * i
B = np.stack([np.cos(th) * np.sin(phi), np.sin(th) * np.sin(phi), np.cos(phi)], 1)
w = np.ones(len(nh))
# weight each frame equally
for s in np.unique(fh): w[fh == s] = 1.0 / (fh == s).sum()
rem = np.ones(len(nh), bool); peaks = []
for k in range(8):
    dots = nh[rem] @ B.T
    score = ((dots > np.cos(np.radians(12))) * w[rem][:, None]).sum(0)
    b = B[np.argmax(score)]
    sel = rem & (nh @ b > np.cos(np.radians(20)))
    for it in range(5):
        m = (nh[sel] * w[sel, None]).sum(0); m /= np.linalg.norm(m)
        sel = rem & (nh @ m > np.cos(np.radians(15)))
    frames = {int(s): int((fh[sel] == s).sum()) for s in np.unique(fh[sel])}
    fr = sorted(frames.items(), key=lambda x: -x[1])
    peaks.append(dict(n=m.tolist(), wscore=float(w[sel].sum()), npts=int(sel.sum()), frames=[(round(float(t[s]), 1), k_) for s, k_ in fr if k_ > 200]))
    print(k, 'n', m.round(3), 'wscore %.2f' % w[sel].sum(), 'npts', sel.sum(), 'frames(t:count)', [(round(float(t[s]), 1), k_) for s, k_ in fr if k_ > 300])
    rem &= ~(nh @ m > np.cos(np.radians(30)))
N = np.array([q['n'] for q in peaks])
print('angles between peaks (deg):')
print(np.degrees(np.arccos(np.clip(N @ N.T, -1, 1))).round(0))
json.dump(peaks, open(f'/tmp/vggt/runs/{run}/peaks.json', 'w'), indent=1)
