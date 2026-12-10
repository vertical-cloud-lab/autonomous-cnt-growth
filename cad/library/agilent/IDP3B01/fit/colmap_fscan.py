"""Focal-length scan on a COLMAP model, robust alignment.
1. For each f: global BA with f held (k1 free, principal point at the image center), continuing from the
   neighboring f so BA stays in one basin. 2. Align every cloud (same point ids) to the CAD by trimmed
   similarity ICP, starting from 24 PCA frames (each refined fully) and from every other f's alignment carried over by the
   id-to-id similarity between the clouds; keep the lowest trimmed RMS. Report per section.
python colmap_fscan.py sparse/0 out.json stl1[,stl2] f1 f2 ..."""
import sys, json, copy, itertools, numpy as np, trimesh, pycolmap
from scipy.spatial import cKDTree
src, outp, stls = sys.argv[1], sys.argv[2], sys.argv[3].split(','); fs = sorted(float(v) for v in sys.argv[4:])
def umeyama(A, B):
    ma, mb = A.mean(0), B.mean(0); A0, B0 = A - ma, B - mb
    U, S, Vt = np.linalg.svd(B0.T @ A0 / len(A)); D = np.eye(3)
    if np.linalg.det(U) * np.linalg.det(Vt) < 0: D[2, 2] = -1
    R = U @ D @ Vt; s = np.trace(np.diag(S) @ D) / A0.var(0).sum(); return s, R, mb - s * R @ ma
base = pycolmap.Reconstruction(src)
ids = [pid for pid, p in base.points3D.items() if p.error < 2.0 and p.track.length() >= 3]
cid = list(base.cameras.keys())[0]
def ba(rec, refine_f):
    o = pycolmap.BundleAdjustmentOptions(); o.refine_focal_length = refine_f; o.refine_principal_point = False; o.refine_extra_params = True
    pycolmap.bundle_adjustment(rec, o)
ref = copy.deepcopy(base); ba(ref, True); f0 = float(ref.cameras[cid].params[0])
recs = {round(f0, 1): ref}
for direction in (sorted([f for f in fs if f > f0]), sorted([f for f in fs if f < f0], reverse=True)):
    rec = copy.deepcopy(ref); fcur = f0
    for ft in direction:
        steps = max(1, int(abs(ft - fcur) / 50))
        for k in range(1, steps + 1):
            c = rec.cameras[cid]; p = np.array(c.params); p[0] = fcur + (ft - fcur) * k / steps; c.params = p; ba(rec, False)
        fcur = ft; recs[round(ft, 1)] = copy.deepcopy(rec)
F0 = round(f0, 1); F = sorted(recs); clouds = {f: np.array([recs[f].points3D[i].xyz for i in ids]) for f in F}
err = {f: np.array([recs[f].points3D[i].error for i in ids]) for f in F}
tl = np.array([base.points3D[i].track.length() for i in ids])
out = dict(source=src, points=len(ids), note=__doc__.split('\n')[1:5], meshes={})
for stl in stls:
    mesh = trimesh.load(stl); Y, _ = trimesh.sample.sample_surface_even(mesh, 300000, seed=1); tree = cKDTree(Y)
    def icp(s, R, t, A, iters=60, keep=0.85):
        for _ in range(iters):
            if not (np.isfinite(s) and s > 1e-6 and np.all(np.isfinite(R)) and np.all(np.isfinite(t))): return s, R, t, np.inf
            dd, ii = tree.query(s * A @ R.T + t); ok = np.isfinite(dd)
            if ok.sum() < 20: return s, R, t, np.inf
            k = ok & (dd <= np.quantile(dd[ok], keep))
            if k.sum() < 20: return s, R, t, np.inf
            s, R, t = umeyama(A[k], Y[ii[k]])
        if not (np.isfinite(s) and s > 1e-6): return s, R, t, np.inf
        dd, _ = tree.query(s * A @ R.T + t); dd = np.sort(dd[np.isfinite(dd)])
        return (s, R, t, float(np.sqrt(np.mean(dd[:int(keep * len(dd))] ** 2)))) if len(dd) >= 20 else (s, R, t, np.inf)
    my = Y.mean(0); w2, v2 = np.linalg.eigh(np.cov((Y - my).T)); vy = v2[:, ::-1]; sy = np.sqrt(w2[::-1])
    best = {}; sok = {}  # a trimmed similarity ICP can shrink the cloud onto one patch: keep the scale within -30/+40 % of the PCA estimate
    for f in F:
        X = clouds[f]; m = X.mean(0); w, v = np.linalg.eigh(np.cov((X - m).T)); vx = v[:, ::-1]; sx = np.sqrt(w[::-1]); cands = []
        for perm in itertools.permutations(range(3)):
            for signs in itertools.product((1, -1), repeat=3):
                Pm = np.zeros((3, 3))
                for a, (b, sg) in enumerate(zip(perm, signs)): Pm[b, a] = sg
                if np.linalg.det(Pm) < 0: continue
                R0 = vy @ Pm @ vx.T; s0 = np.sqrt((sy ** 2).sum() / (sx ** 2).sum()); cands.append(icp(s0, R0, my - s0 * R0 @ m, X, iters=25))
        # refine every start fully: the best start after a few iterations can be the upside-down pose
        s0 = np.sqrt((sy ** 2).sum() / (sx ** 2).sum()); sok[f] = s0
        best[f] = min((r for r in (icp(*c[:3], X, iters=100, keep=0.9) for c in cands) if 0.7 < r[0] / s0 < 1.4), key=lambda r: r[3])
    for sweep in range(3):  # carry the best alignment between neighbors until nothing improves
        changed = False
        for f in F:
            for g in F:
                if g == f: continue
                s1, R1, t1 = umeyama(clouds[f], clouds[g]); s2, R2, t2, _ = best[g]
                r = icp(s2 * s1, R2 @ R1, s2 * R2 @ t1 + t2, clouds[f], iters=60, keep=0.9)
                if r[3] < best[f][3] - 1e-4 and 0.7 < r[0] / sok[f] < 1.4: best[f] = r; changed = True
        if not changed: break
    rows = []
    for f in F:
        s, R, t, e = best[f]; Z = s * clouds[f] @ R.T + t; dd, ii = tree.query(Z); Yn = Y[ii]
        sec = np.where(Yn[:, 1] < 93.47, 'front cowl', np.where(Yn[:, 1] < 207.78, 'frame', 'rear cowl'))
        cam = recs[f].cameras[cid]
        r = dict(f=round(float(cam.params[0]), 1), k1=round(float(cam.params[3]), 4), mean_reproj_px=round(recs[f].compute_mean_reprojection_error(), 4),
                 subset_reproj_px=round(float(err[f].mean()), 4), scale_mm_per_unit=round(float(s), 3), trimmed_rms_mm=round(e, 3),
                 median_mm=round(float(np.median(dd)), 3), p75_mm=round(float(np.percentile(dd, 75)), 3), p90_mm=round(float(np.percentile(dd, 90)), 3),
                 within_2mm=round(float((dd < 2).mean()), 3), within_5mm=round(float((dd < 5).mean()), 3), per_section={})
        for k in ('front cowl', 'frame', 'rear cowl'):
            kk = sec == k
            r['per_section'][k] = dict(n=int(kk.sum()), median_mm=round(float(np.median(dd[kk])), 3), p75_mm=round(float(np.percentile(dd[kk], 75)), 3),
                                       median_track=float(np.median(tl[kk])), median_reproj_px=round(float(np.median(err[f][kk])), 3)) if kk.any() else dict(n=0)
        rows.append(r)
        if abs(f - F0) < 0.05: np.save(outp.replace('.json', '_%s_aligned.npy' % stl.split('/')[-1].rsplit('.', 1)[0]), np.c_[Z, dd])
        print(stl.split('/')[-1][:14], 'f %7.1f k1 %+.3f reproj %.3f | rms %.2f med %.2f p75 %.2f p90 %.2f w5 %.3f |' % (r['f'], r['k1'], r['mean_reproj_px'], r['trimmed_rms_mm'], r['median_mm'], r['p75_mm'], r['p90_mm'], r['within_5mm']),
              ' '.join('%s %.2f/%d' % (k.split()[0], v.get('median_mm', float('nan')), v['n']) for k, v in r['per_section'].items()), 'scale %.2f' % r['scale_mm_per_unit'], flush=True)
    out['meshes'][stl.split('/')[-1]] = rows
json.dump(out, open(outp, 'w'), indent=1)
