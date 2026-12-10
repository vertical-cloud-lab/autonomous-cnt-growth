import sys, os, numpy as np, pycolmap, cv2
from collections import Counter
recdir, labdir, out = sys.argv[1], sys.argv[2], sys.argv[3]
r = pycolmap.Reconstruction(recdir)
labs = {}
def lab_of(name):
    if name not in labs: labs[name] = cv2.imread(os.path.join(labdir, name + '.png'), 0)
    return labs[name]
P, C, V, E, TL = [], [], [], [], []
for pid, p in r.points3D.items():
    votes = Counter()
    for el in p.track.elements:
        im = r.images[el.image_id]; xy = im.points2D[el.point2D_idx].xy
        L = lab_of(im.name); x, y = int(round(xy[0])), int(round(xy[1]))
        if 0 <= x < L.shape[1] and 0 <= y < L.shape[0]: votes[int(L[y, x])] += 1
    n = sum(votes.values())
    P.append(p.xyz); C.append(p.color); E.append(p.error); TL.append(p.track.length())
    V.append([votes[0] / max(n, 1), votes[1] / max(n, 1), votes[2] / max(n, 1)])
P, C, V, E, TL = map(np.array, (P, C, V, E, TL))
np.savez(out, P=P, C=C, V=V, E=E, TL=TL)
hous = V[:, 1] > 0.5
print('points', len(P), 'housing-majority', hous.sum(), 'rest-majority', (V[:, 2] > 0.5).sum(), 'track len median', np.median(TL))
