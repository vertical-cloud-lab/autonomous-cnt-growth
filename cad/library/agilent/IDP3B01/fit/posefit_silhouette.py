"""Fit a pinhole camera (focal length, pose) so the model's silhouette matches a target mask.
python posefit.py model.stl image.png mask.png out_prefix [--az a0,a1 --el e0,e1 --f0 f]
Writes out_prefix.json (camera, IoU, contour error px) and out_prefix_overlay.png (kept in /tmp)."""
import sys, json, argparse, numpy as np, cv2, trimesh
from scipy.optimize import minimize
ap = argparse.ArgumentParser()
ap.add_argument('stl'); ap.add_argument('image'); ap.add_argument('mask'); ap.add_argument('out')
ap.add_argument('--az', default='0,360'); ap.add_argument('--el', default='-5,60'); ap.add_argument('--f0', type=float, default=0)
ap.add_argument('--fixf', type=float, default=0)
a = ap.parse_args()
mesh = trimesh.load(a.stl)
Vw, F = mesh.vertices.astype(np.float64), mesh.faces
Nf = mesh.face_normals
C0 = Vw.mean(0) * 0 + np.array([0, 179.0, 90.0])
img = cv2.imread(a.image); tgt_full = (cv2.imread(a.mask, 0) > 127).astype(np.uint8)
H0, W0 = tgt_full.shape

def cam(p, W, H):
    az, el, roll, ld, lf, dx, dy = p
    d = np.array([np.cos(np.radians(el)) * np.cos(np.radians(az)), np.cos(np.radians(el)) * np.sin(np.radians(az)), np.sin(np.radians(el))])
    dist = np.exp(ld); f = np.exp(lf) * W / 1000.0
    fwd = -d
    right = np.cross(fwd, [0, 0, 1]); right /= np.linalg.norm(right)
    down = np.cross(fwd, right)
    c, s = np.cos(np.radians(roll)), np.sin(np.radians(roll))
    r2 = c * right + s * down; d2 = -s * right + c * down
    T = C0 + dx * r2 + dy * d2
    E = T + dist * d
    R = np.vstack([r2, d2, fwd])
    return R, E, f

def render(p, W, H, full=False):
    R, E, f = cam(p, W, H)
    Xc = (Vw - E) @ R.T
    if (Xc[:, 2] <= 1).any(): return None, None
    uv = np.c_[f * Xc[:, 0] / Xc[:, 2] + W / 2, f * Xc[:, 1] / Xc[:, 2] + H / 2]
    ctr = mesh.triangles_center
    vis = ((ctr - E) * Nf).sum(1) < 0                   # front-facing
    q = np.round(uv * 4).astype(np.int32)               # 2 bits subpixel
    m = np.zeros((H, W), np.uint8)
    for t in q[F[vis]]:
        cv2.fillConvexPoly(m, t, 1, lineType=cv2.LINE_8, shift=2)
    return m, uv

def iou(m, t):
    i = np.logical_and(m, t).sum(); u = np.logical_or(m, t).sum()
    return i / max(u, 1)

def at_scale(s):
    W, H = int(W0 * s), int(H0 * s)
    return W, H, cv2.resize(tgt_full, (W, H), interpolation=cv2.INTER_NEAREST)

# --- grid search at low resolution
s0 = 240.0 / W0
W, H, tgt = at_scale(s0)
ys, xs = np.nonzero(tgt); cy_t, cx_t = ys.mean(), xs.mean(); diag_t = np.hypot(np.ptp(xs), np.ptp(ys))
lf0 = np.log(a.fixf if a.fixf else (a.f0 if a.f0 else 2000.0))
az0, az1 = map(float, a.az.split(',')); el0, el1 = map(float, a.el.split(','))
best = []
for az in np.arange(az0, az1, 10.0):
    for el in np.arange(el0, el1 + 0.1, 7.5):
        p = np.array([az, el, 0.0, np.log(1200.0), lf0, 0.0, 0.0])
        for _ in range(2):
            m, uv = render(p, W, H)
            if m is None: break
            yy, xx = np.nonzero(m)
            if len(xx) < 10: break
            diag = np.hypot(np.ptp(xx), np.ptp(yy)); p[3] += np.log(diag / diag_t)
            m, uv = render(p, W, H)
            if m is None: break
            yy, xx = np.nonzero(m); R, E, f = cam(p, W, H)
            dist = np.exp(p[3])
            p[5] -= (cx_t - xx.mean()) * dist / f; p[6] -= (cy_t - yy.mean()) * dist / f
        m, _ = render(p, W, H)
        if m is None: continue
        best.append((iou(m, tgt), p.copy()))
best.sort(key=lambda b: -b[0])
print('grid top:', [(round(b[0], 3), int(b[1][0]), round(b[1][1], 1)) for b in best[:5]])

def refine(p, s, iters, fix_f):
    W, H, tgt = at_scale(s)
    def loss(q):
        qq = q.copy()
        if fix_f: qq[4] = lf0
        m, _ = render(qq, W, H)
        return 1.0 if m is None else 1.0 - iou(m, tgt)
    steps = np.array([4.0, 3.0, 2.0, 0.08, 0.15 if not fix_f else 0.0, 8.0, 8.0])
    sim = [p] + [p + np.eye(7)[i] * steps[i] for i in range(7)]
    r = minimize(loss, p, method='Nelder-Mead', options=dict(maxiter=iters, initial_simplex=np.array(sim), xatol=1e-3, fatol=1e-5))
    return r.x, 1 - r.fun

cands = []
for sc, p in best[:3]:
    p1, s1 = refine(p, 480.0 / W0, 500, bool(a.fixf))
    cands.append((s1, p1))
cands.sort(key=lambda c: -c[0])
p1, s1 = refine(cands[0][1], min(1.0, 900.0 / W0), 600, bool(a.fixf))
# final evaluation at full resolution
m, uv = render(p1, W0, H0)
I = iou(m, tgt_full)
cm = max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)[:, 0, :]
ct = max(cv2.findContours(tgt_full, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)[:, 0, :]
dt_t = cv2.distanceTransform(255 - cv2.drawContours(np.zeros_like(tgt_full) , [ct], -1, 255, 1), cv2.DIST_L2, 5)
dt_m = cv2.distanceTransform(255 - cv2.drawContours(np.zeros_like(m), [cm], -1, 255, 1), cv2.DIST_L2, 5)
d1 = dt_t[cm[:, 1], cm[:, 0]]; d2 = dt_m[ct[:, 1], ct[:, 0]]
R, E, f = cam(p1, W0, H0)
fov = 2 * np.degrees(np.arctan(W0 / 2 / f))
res = dict(image=a.image, size=[W0, H0], iou=round(float(I), 4), contour_rms_px=round(float(np.sqrt(np.mean(np.r_[d1, d2] ** 2))), 2),
           contour_mean_px=round(float(np.mean(np.r_[d1, d2])), 2), contour_p95_px=round(float(np.percentile(np.r_[d1, d2], 95)), 2),
           f_px=round(float(f), 1), hfov_deg=round(float(fov), 2), az=round(float(p1[0]) % 360, 2), el=round(float(p1[1]), 2), roll=round(float(p1[2]), 2),
           dist_mm=round(float(np.exp(p1[3])), 1), eye_mm=[round(float(x), 1) for x in E], params=[float(x) for x in p1])
json.dump(res, open(a.out + '.json', 'w'), indent=1)
ov = img.copy()
cv2.drawContours(ov, [ct], -1, (0, 0, 255), 2); cv2.drawContours(ov, [cm], -1, (0, 255, 0), 2)
cv2.imwrite(a.out + '_overlay.png', ov)
print(json.dumps({k: v for k, v in res.items() if k not in ('params',)}))
