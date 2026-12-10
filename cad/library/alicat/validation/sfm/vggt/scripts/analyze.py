"""Housing plane analysis on a VGGT run. usage: analyze.py RUN [erode_px] [conf_q]"""
import sys, json, numpy as np, cv2
run = sys.argv[1]; er = int(sys.argv[2]) if len(sys.argv) > 2 else 2
d = np.load(f'/tmp/vggt/runs/{run}/pred.npz')
P = d['points']; C = d['depth_conf']; E = d['extrinsic']; K = d['intrinsic']; idx = d['idx']; t = d['t']
S, H, W, _ = P.shape
cams = np.array([-e[:3, :3].T @ e[:3, 3] for e in E])
def labels(i):
    import os
    fp = f'/tmp/vggt/flip/masks/f_{i:04d}_lab.png'
    lab = cv2.imread(fp, 0) if run.startswith('F') else cv2.imread(f'/tmp/sfm/colmap/labels/k_{i:04d}.jpg.png', 0)
    lab = cv2.resize(lab, (W, H), interpolation=cv2.INTER_NEAREST)
    k = np.ones((3, 3), np.uint8)
    hous = cv2.erode((lab == 1).astype(np.uint8), k, iterations=er) > 0
    rest = cv2.erode((lab == 2).astype(np.uint8), k, iterations=er) > 0
    return hous, rest
def normals(p):
    n = np.zeros_like(p); dx = p[1:-1, 2:] - p[1:-1, :-2]; dy = p[2:, 1:-1] - p[:-2, 1:-1]
    n[1:-1, 1:-1] = np.cross(dx, dy); nn = np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12
    return n / nn
out = dict(frames=[])
allp, alln, allf, allc, allr = [], [], [], [], []
for s in range(S):
    hous, rest = labels(int(idx[s]))
    n = normals(P[s])
    v = cams[s][None, None] - P[s]; sgn = np.sign((n * v).sum(-1)); n = n * sgn[..., None]
    for m, tag in ((hous, 1), (rest, 2)):
        sel = m & np.isfinite(P[s]).all(-1)
        allp.append(P[s][sel]); alln.append(n[sel]); allf.append(np.full(sel.sum(), s)); allc.append(C[s][sel]); allr.append(np.full(sel.sum(), tag))
    out['frames'].append(dict(t=float(t[s]), n_h=int(hous.sum()), conf_h=float(np.median(C[s][hous])) if hous.any() else None,
                              depth_h=float(np.median(d['depth'][s][hous])) if hous.any() else None))
allp = np.concatenate(allp); alln = np.concatenate(alln); allf = np.concatenate(allf); allc = np.concatenate(allc); allr = np.concatenate(allr)
np.savez_compressed(f'/tmp/vggt/runs/{run}/labeled_points.npz', p=allp, n=alln, f=allf, c=allc, r=allr, cams=cams, t=t, idx=idx)
for f in out['frames']: print(f)
print('points housing', (allr == 1).sum(), 'rest', (allr == 2).sum())
