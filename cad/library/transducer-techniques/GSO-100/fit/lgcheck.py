"""Independent check of the model-fitted cameras with LightGlue (SuperPoint) matches between two photos of the
same unit: keep matches inside both projected model silhouettes, then measure their symmetric epipolar
distance under the fundamental matrix implied by the two fitted cameras (no fitting to the matches)."""
import sys, json, numpy as np, cv2, torch
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import camfit
from lightglue import LightGlue, SuperPoint
from lightglue.utils import load_image, rbd
torch.set_num_threads(4)
ext = SuperPoint(max_num_keypoints=4096).eval(); mat = LightGlue(features='superpoint').eval()
cams = json.load(open('/tmp/recon/views/cams.json'))
T = np.load('/tmp/recon/work/gso_tris.npz'); V, F = T['V'], T['F']
def K(c): return np.array([[c['f'], 0, c['cx']], [0, c['f'], c['cy']], [0, 0, 1.0]])
def mask(c, shape):
    pr, _ = camfit.project(V, c['f'], c['cx'], c['cy'], np.array(c['rvec']), np.array(c['tvec']), c.get('k1', 0.0))
    M = np.zeros(shape, np.uint8)
    for t in np.int32(np.round(pr[F] * 8)): cv2.fillConvexPoly(M, t, 1, shift=3)
    return cv2.erode(M, np.ones((5, 5), np.uint8))
out = {}
for pair in sys.argv[1].split(';'):
    a, b = pair.split(',')
    ca, cb = cams[a], cams[b]
    ia, ib = load_image(f'/tmp/recon/src/img/{a}.jpg'), load_image(f'/tmp/recon/src/img/{b}.jpg')
    with torch.inference_mode():
        fa, fb = ext.extract(ia, resize=1600), ext.extract(ib, resize=1600)
        m = mat({'image0': fa, 'image1': fb})
    fa, fb, m = [rbd(x) for x in (fa, fb, m)]
    k0 = fa['keypoints'][m['matches'][:, 0]].numpy(); k1 = fb['keypoints'][m['matches'][:, 1]].numpy()
    Ma, Mb = mask(ca, ia.shape[1:]), mask(cb, ib.shape[1:])
    inside = np.array([Ma[int(p[1]), int(p[0])] and Mb[int(q[1]), int(q[0])] for p, q in zip(k0, k1)], bool)
    k0, k1 = k0[inside], k1[inside]
    Ra, _ = cv2.Rodrigues(np.array(ca['rvec']).reshape(3, 1)); Rb, _ = cv2.Rodrigues(np.array(cb['rvec']).reshape(3, 1))
    R = Rb @ Ra.T; t = np.array(cb['tvec']) - R @ np.array(ca['tvec'])
    tx = np.array([[0, -t[2], t[1]], [t[2], 0, -t[0]], [-t[1], t[0], 0]])
    Fm = np.linalg.inv(K(cb)).T @ tx @ R @ np.linalg.inv(K(ca))
    x0 = np.c_[k0, np.ones(len(k0))]; x1 = np.c_[k1, np.ones(len(k1))]
    l1 = x0 @ Fm.T; l0 = x1 @ Fm
    d1 = np.abs(np.sum(l1 * x1, 1)) / np.hypot(l1[:, 0], l1[:, 1]); d0 = np.abs(np.sum(l0 * x0, 1)) / np.hypot(l0[:, 0], l0[:, 1])
    d = 0.5 * (d0 + d1)
    # what a free fit to the matches would give (RANSAC), as a reference for match noise
    if len(k0) >= 8:
        Fr, inl = cv2.findFundamentalMat(k0, k1, cv2.USAC_MAGSAC, 1.0, 0.999, 10000)
        inl = inl.ravel() > 0
        l1r = x0 @ Fr.T; l0r = x1 @ Fr
        dr = 0.5 * (np.abs(np.sum(l1r * x1, 1)) / np.hypot(l1r[:, 0], l1r[:, 1]) + np.abs(np.sum(l0r * x0, 1)) / np.hypot(l0r[:, 0], l0r[:, 1]))
        free_med = float(np.median(dr[inl])); n_inl = int(inl.sum())
        dm = float(np.median(d[inl]))
    else:
        free_med = n_inl = dm = None
    out[pair] = dict(matches_on_body=int(len(k0)), model_epipolar_median_px=float(np.median(d)) if len(d) else None,
                     model_epipolar_median_on_ransac_inliers_px=dm, ransac_inliers=n_inl, free_F_median_px=free_med)
    print(pair, out[pair])
    vis = np.concatenate([cv2.imread(f'/tmp/recon/src/img/{a}.jpg'), cv2.imread(f'/tmp/recon/src/img/{b}.jpg')], 1) if ia.shape == ib.shape else None
json.dump(out, open('/tmp/recon/views/lightglue.json', 'w'), indent=1)
