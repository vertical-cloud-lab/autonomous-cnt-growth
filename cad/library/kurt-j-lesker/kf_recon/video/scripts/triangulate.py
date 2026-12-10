"""Triangulate the verified SIFT matches of the masked SfM database with the silhouette-fitted
cameras (two-view DLT, kept if both reprojection errors < 2 px and parallax > 3 deg), then merge
points that agree within 0.5 mm. Writes <pn>/points.npy (Lesker frame, mm).
Usage: python triangulate.py <PN> <database.db>"""
import sys, os, json
import numpy as np, pycolmap
pn, dbp = sys.argv[1], sys.argv[2]
base = os.path.join('/tmp/kfwork/video', pn)
cams = json.load(open(os.path.join(base, 'cameras.json')))
f = cams['intrinsics']['f']; cx, cy = cams['intrinsics']['cx'], cams['intrinsics']['cy']
K = np.array([[f, 0, cx], [0, f, cy], [0, 0, 1]])
Pm = {fr['view']: K @ np.c_[np.array(fr['R']), np.array(fr['t'])] for fr in cams['frames']}
pts, errs = [], []
with pycolmap.Database.open(dbp) as db:
    imgs = {im.image_id: int(im.name[1:3]) for im in db.read_all_images()}
    kps = {i: db.read_keypoints(i)[:, :2] for i in imgs}
    try:
        pair_ids, tvgs = db.read_two_view_geometries()
        def p2ij(p):
            p = int(p); j = p % 2147483647; return ((p - j) // 2147483647, j)
        pairs = [(p2ij(p), g) for p, g in zip(pair_ids, tvgs)]
    except Exception as e:
        pairs = []
        ids = sorted(imgs)
        for i in ids:
            for j in ids:
                if j <= i: continue
                try:
                    g = db.read_two_view_geometry(i, j)
                    pairs.append(((i, j), g))
                except Exception:
                    pass
n_pairs = 0
for (i, j), g in pairs:
    M = np.asarray(g.inlier_matches)
    if len(M) < 8: continue
    n_pairs += 1
    vi, vj = imgs[i], imgs[j]; P1, P2 = Pm[vi], Pm[vj]
    x1 = kps[i][M[:, 0]] - 0.5; x2 = kps[j][M[:, 1]] - 0.5   # COLMAP keypoints: pixel corner origin
    for a, b in zip(x1, x2):
        A = np.stack([a[0] * P1[2] - P1[0], a[1] * P1[2] - P1[1], b[0] * P2[2] - P2[0], b[1] * P2[2] - P2[1]])
        X = np.linalg.svd(A)[2][-1]; X = X[:3] / X[3]
        e = []
        ok = True
        for P, x in ((P1, a), (P2, b)):
            h = P @ np.r_[X, 1]
            if h[2] <= 0: ok = False; break
            e.append(np.linalg.norm(h[:2] / h[2] - x))
        if not ok or max(e) > 2.0: continue
        c1 = -np.array(cams['frames'][vi]['R']).T @ np.array(cams['frames'][vi]['t'])
        c2 = -np.array(cams['frames'][vj]['R']).T @ np.array(cams['frames'][vj]['t'])
        r1, r2 = X - c1, X - c2
        ang = np.degrees(np.arccos(np.clip(r1 @ r2 / np.linalg.norm(r1) / np.linalg.norm(r2), -1, 1)))
        if ang < 3: continue
        pts.append(X); errs.append(np.mean(e))
pts = np.array(pts)
# merge near-duplicates (same feature seen in several pairs)
if len(pts):
    key = np.round(pts / 0.5).astype(int)
    _, idx = np.unique(key, axis=0, return_index=True)
    pts_u = pts[np.sort(idx)]
else:
    pts_u = pts
np.save(os.path.join(base, 'points.npy'), pts_u)
print(pn, 'pairs used', n_pairs, 'two-view points', len(pts), 'mean reproj px %.3f' % (np.mean(errs) if errs else np.nan),
      'unique points', len(pts_u))
json.dump({'pairs_used': n_pairs, 'two_view_points': len(pts), 'mean_reproj_px': float(np.mean(errs)) if errs else None,
           'median_reproj_px': float(np.median(errs)) if errs else None, 'unique_points': int(len(pts_u))},
          open(os.path.join(base, 'points_summary.json'), 'w'), indent=1)
