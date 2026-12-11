import sys, json, numpy as np, pycolmap, collections
r = pycolmap.Reconstruction(sys.argv[1]); pl = json.load(open(sys.argv[2]))
n0 = np.array(pl['planes'][0]['n'])
for k, q in enumerate(pl['planes']):
    n = np.array(q['n']); c = np.array(q['c'])
    cnt = collections.Counter()
    for pid in q['ids']:
        for el in r.points3D[pid].track.elements: cnt[round(97 + int(r.images[el.image_id].name[2:6]) / 6, 1)] += 1
    top = sorted(cnt.items())
    print(k, 'npts', q['npts'], 'offset along n0: %.4f' % (c @ n0), ' angle to n0 %.1f' % np.degrees(np.arccos(min(1, abs(n @ n0)))))
    print('    obs by t:', [(t, c_) for t, c_ in top if c_ >= 15])
