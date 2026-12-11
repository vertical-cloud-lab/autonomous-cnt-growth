"""Group duplicate video frames into the product-spin stills, then find the loop period.
Usage: python find_stills.py <pn_dir>"""
import sys, os, json
import numpy as np
d = sys.argv[1]
S = np.load(os.path.join(d, 'small_frames.npy'))   # (N, 270, 480) gray, float32
N = len(S)
diff = np.array([np.abs(S[i + 1] - S[i]).mean() for i in range(N - 1)])
groups = [[0]]
for i in range(1, N):
    if diff[i - 1] < 0.5:
        groups[-1].append(i)
    else:
        groups.append([i])
print('stills (runs of identical frames):', len(groups), ' run lengths:', np.bincount([len(g) for g in groups]))
reps = np.array([S[g].mean(0) for g in groups])
n = len(reps)
# loop period: shift k that minimizes mean |rep[i] - rep[i+k]|
best = []
for k in range(5, n // 2 + 1):
    e = np.mean([np.abs(reps[i] - reps[i + k]).mean() for i in range(n - k)])
    best.append((e, k))
best.sort()
print('best loop shifts (err, k):', [(round(e, 3), k) for e, k in best[:6]])
# nearest other still for each still
D = np.array([[np.abs(a - b).mean() for b in reps] for a in reps])
np.fill_diagonal(D, 1e9)
print('nearest-other-still distance: min %.3f med %.3f' % (D.min(), np.median(D.min(1))))
json.dump({'groups': groups}, open(os.path.join(d, 'stills.json'), 'w'))
