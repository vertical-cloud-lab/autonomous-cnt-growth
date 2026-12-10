"""Project the SMPW-style CAD (build.py plug("smpw")) into V1 turntable frames and fit each frame's pose at a
fixed focal length (phone prior), reporting IoU and edge error per view. Rotation starts from frame 41's soft
fit carried by the SfM relative rotations; translation from the mask's centroid and area."""
import sys, json, math
import numpy as np, cv2, pycolmap
from scipy.optimize import minimize

F = float(sys.argv[1]) if len(sys.argv) > 1 else 1387.0
OUT = sys.argv[2] if len(sys.argv) > 2 else '/tmp/val/v1_smpw'
FRAMES = [41, 45, 50, 55, 60, 64, 68, 76, 80, 86]
mesh = np.load('/tmp/val/smpw_mesh.npz')
shift = np.array([0, 0, -float(mesh['face'])])          # CAD plug frame -> soft-fit frame (mating face at z = 0)
meshes = [(mesh['Vb'] + shift, mesh['Fb']), (mesh['Vp'] + shift, mesh['Fp'])]
rec = pycolmap.Reconstruction('/tmp/sfm/smpw/sparse/2')
by = {im.name: im for im in rec.images.values()}
sv = json.load(open('/tmp/fit/smpw41_f1300.json'))
R41o, _ = cv2.Rodrigues(np.array(sv['rvec'], float))
Rc41 = by['f_041.png'].cam_from_world().matrix()[:, :3]
cx, cy = 960.0, 540.0

def render(R, t, shape, x0, y0):
    m = np.zeros(shape, np.uint8)
    for V, Fc in meshes:
        Xc = V @ R.T + t
        uv = np.stack([F * Xc[:, 0] / Xc[:, 2] + cx - x0, F * Xc[:, 1] / Xc[:, 2] + cy - y0], 1)
        for tr in np.round(uv[Fc] * 16).astype(np.int32):
            cv2.fillConvexPoly(m, tr, 1, shift=4)
    return m

def bdt(mask):
    e = cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8))
    return cv2.distanceTransform((1 - (e > 0)).astype(np.uint8), cv2.DIST_L2, 5), e > 0

res = []
for n in FRAMES:
    name = f'f_{n:03d}.png'
    img = cv2.imread(f'/tmp/frames/smpw/{name}')
    mask = cv2.erode(cv2.imread(f'/tmp/sfm/smpw/plugmasks/{name}.png', 0), np.ones((9, 9), np.uint8)) > 127
    ys, xs = np.nonzero(mask)
    x0, x1, y0, y1 = max(0, xs.min() - 80), min(1920, xs.max() + 80), max(0, ys.min() - 80), min(1080, ys.max() + 80)
    obs = mask[y0:y1, x0:x1].astype(np.uint8)
    Rci = by[name].cam_from_world().matrix()[:, :3]
    R0 = Rci @ Rc41.T @ R41o
    # translation: match centroid and area at a nominal depth
    z0 = sv['tvec'][2] * F / sv['f_px']
    uc, vc = xs.mean(), ys.mean()
    t0 = np.array([(uc - cx) * z0 / F, (vc - cy) * z0 / F, z0])
    for _ in range(3):
        m = render(R0, t0, obs.shape, x0, y0)
        if m.sum() == 0:
            break
        my, mx = np.nonzero(m)
        k = math.sqrt(m.sum() / max(1, obs.sum()))
        t0 = t0 * k
        t0[0] += (uc - (mx.mean() + x0)) * t0[2] / F
        t0[1] += (vc - (my.mean() + y0)) * t0[2] / F
    odt, oe = bdt(obs)
    def metrics(p):
        R, _ = cv2.Rodrigues(p[:3]); m = render(R, p[3:], obs.shape, x0, y0)
        iou = (m & obs).sum() / max(1, (m | obs).sum())
        mdt, me = bdt(m)
        return iou, float(odt[me].mean()) if me.any() else 99.0, float(mdt[oe].mean()), m
    r0 = cv2.Rodrigues(R0)[0].ravel()
    p0 = np.r_[r0, t0]
    sc = np.r_[0.02, 0.02, 0.02, 0.3, 0.3, 2.0]
    best = None
    for start in (np.zeros(6),):
        r = minimize(lambda q: (lambda a: (1 - a[0]) + 0.005 * (a[1] + a[2]))(metrics(p0 + q * sc)), start, method='Powell',
                     options=dict(maxiter=3000, xtol=1e-3, ftol=1e-6))
        if best is None or r.fun < best.fun:
            best = r
    p1 = p0 + best.x * sc
    iou, d1, d2, m = metrics(p1)
    i0 = metrics(p0)[0]
    res.append(dict(frame=name, url_time=f"https://www.youtube.com/watch?v=3YsysXa7tQ4 frame {n}", f_px=F, iou_init=i0, iou=iou,
                    boundary_px_model_to_obs=d1, boundary_px_obs_to_model=d2, px_per_mm=F / p1[5], rvec=p1[:3].tolist(), tvec=p1[3:].tolist()))
    print(name, f'IoU init {i0:.3f} -> {iou:.4f}, edge {d1:.2f}/{d2:.2f} px, {F / p1[5]:.1f} px/mm', flush=True)
    ov = img[y0:y1, x0:x1].copy()
    c1, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c2, _ = cv2.findContours(obs, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(ov, c2, -1, (0, 170, 0), 1); cv2.drawContours(ov, c1, -1, (255, 0, 255), 1)
    cv2.imwrite(f'{OUT}_{name}', ov)
json.dump(res, open(f'{OUT}.json', 'w'), indent=1)
print('mean IoU', np.mean([r['iou'] for r in res]), 'mean edge', np.mean([(r['boundary_px_model_to_obs'] + r['boundary_px_obs_to_model']) / 2 for r in res]))
