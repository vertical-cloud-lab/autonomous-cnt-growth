"""Joint camera fit: PnP on hand-picked landmarks (focal length free) then silhouette IoU + landmark refinement.
python posefit2.py model.stl image.png mask.png points.json out_prefix [--lam 0.0011]
points.json: {"image": ..., "points": [{"name":..., "X":[x,y,z], "uv":[u,v], "sigma": px}, ...]}
Writes out_prefix.json and out_prefix_overlay.png (overlay kept in /tmp, never committed)."""
import sys, json, argparse, numpy as np, cv2, trimesh
from scipy.optimize import minimize, least_squares
ap = argparse.ArgumentParser()
ap.add_argument('stl'); ap.add_argument('image'); ap.add_argument('mask'); ap.add_argument('points'); ap.add_argument('out')
ap.add_argument('--lam', type=float, default=0.0011); ap.add_argument('--fixf', type=float, default=0); ap.add_argument('--fmin', type=float, default=300); ap.add_argument('--fmax', type=float, default=20000)
a = ap.parse_args()
mesh = trimesh.load(a.stl); V, F, N = mesh.vertices.astype(np.float64), mesh.faces, mesh.face_normals
ctr = mesh.triangles_center
img = cv2.imread(a.image); tgt_full = (cv2.imread(a.mask, 0) > 127).astype(np.uint8)
H0, W0 = tgt_full.shape
pj = json.load(open(a.points)); P = pj['points']
X3 = np.array([p['X'] for p in P], float); U2 = np.array([p['uv'] for p in P], float)
sig = np.array([p.get('sigma', 2.0) for p in P], float)

def proj(x, s, Xw):
    rv, tv, lf = x[:3], x[3:6], x[6]
    R = cv2.Rodrigues(rv)[0]; f = np.exp(lf) * s
    Xc = Xw @ R.T + tv
    return np.c_[f * Xc[:, 0] / Xc[:, 2] + W0 * s / 2, f * Xc[:, 1] / Xc[:, 2] + H0 * s / 2], Xc, R

def render(x, s):
    W, H = int(round(W0 * s)), int(round(H0 * s))
    uv, Xc, R = proj(x, s, V)
    if (Xc[:, 2] <= 1).any(): return None
    E = -R.T @ x[3:6]
    vis = ((ctr - E) * N).sum(1) < 0
    q = np.round(uv * 4).astype(np.int32); m = np.zeros((H, W), np.uint8)
    for t in q[F[vis]]: cv2.fillConvexPoly(m, t, 1, lineType=cv2.LINE_8, shift=2)
    return m

def iou(m, t): return np.logical_and(m, t).sum() / max(np.logical_or(m, t).sum(), 1)

# --- PnP over a focal-length sweep (principal point at the image center, square pixels, no distortion)
best = None
for f in ([a.fixf] if a.fixf else np.geomspace(a.fmin, a.fmax, 60)):
    K = np.array([[f, 0, W0 / 2], [0, f, H0 / 2], [0, 0, 1]])
    ok, rv, tv = cv2.solvePnP(X3, U2, K, None, flags=cv2.SOLVEPNP_SQPNP)
    if not ok: continue
    rv, tv = cv2.solvePnPRefineLM(X3, U2, K, None, rv, tv)
    e = np.linalg.norm(cv2.projectPoints(X3, rv, tv, K, None)[0][:, 0] - U2, axis=1)
    if tv[2, 0] > 0 and (best is None or np.sqrt(np.mean(e ** 2)) < best[0]):
        best = (np.sqrt(np.mean(e ** 2)), f, rv.ravel(), tv.ravel())
x0 = np.r_[best[2], best[3], np.log(best[1])]
if a.fixf:
    r = least_squares(lambda y: ((proj(np.r_[y, x0[6]], 1.0, X3)[0] - U2) / sig[:, None]).ravel(), x0[:6], x_scale=np.r_[0.01, 0.01, 0.01, 5, 5, 20]); x_pnp = np.r_[r.x, x0[6]]
else:
    r = least_squares(lambda x: ((proj(x, 1.0, X3)[0] - U2) / sig[:, None]).ravel(), x0, x_scale=np.r_[0.01, 0.01, 0.01, 5, 5, 20, 0.05]); x_pnp = r.x
e_pnp = np.linalg.norm(proj(x_pnp, 1.0, X3)[0] - U2, axis=1)
print('PnP: f %.0f rms %.2f px  per point %s' % (np.exp(x_pnp[6]), np.sqrt(np.mean(e_pnp ** 2)), np.round(e_pnp, 1)))

# --- joint refinement: silhouette IoU + landmark residuals (normalized by sigma)
def at_scale(s): return cv2.resize(tgt_full, (int(round(W0 * s)), int(round(H0 * s))), interpolation=cv2.INTER_NEAREST)
def loss_f(s, tgt):
    def L(x):
        m = render(x, s)
        if m is None: return 2.0
        e = (proj(x, 1.0, X3)[0] - U2) / sig[:, None]
        return (1 - iou(m, tgt)) + a.lam * 4.0 * np.mean(e ** 2)
    return L
steps = np.r_[0.01, 0.01, 0.01, 4, 4, 15, 0.0 if a.fixf else 0.04]
x = x_pnp.copy()
for s, it in ((480 / W0, 500), (min(1.0, 900 / W0), 400)):
    tgt = at_scale(s)
    nf = 6 if a.fixf else 7
    L = loss_f(s, tgt); g = (lambda y: L(np.r_[y, x[6]])) if a.fixf else L
    sim = np.array([x[:nf]] + [x[:nf] + np.eye(nf)[i] * steps[i] for i in range(nf)])
    y = minimize(g, x[:nf], method='Nelder-Mead', options=dict(maxiter=it, initial_simplex=sim, xatol=1e-4, fatol=1e-6)).x
    x = np.r_[y, x[6]] if a.fixf else y
    steps = steps / 2

def evaluate(x, tag):
    m = render(x, 1.0)
    I = iou(m, tgt_full)
    cm = max(cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)[:, 0, :]
    ct = max(cv2.findContours(tgt_full, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)[:, 0, :]
    dt_t = cv2.distanceTransform(255 - cv2.drawContours(np.zeros_like(tgt_full), [ct], -1, 255, 1), cv2.DIST_L2, 5)
    dt_m = cv2.distanceTransform(255 - cv2.drawContours(np.zeros_like(m), [cm], -1, 255, 1), cv2.DIST_L2, 5)
    dd = np.r_[dt_t[cm[:, 1], cm[:, 0]], dt_m[ct[:, 1], ct[:, 0]]]
    uv, Xc, R = proj(x, 1.0, X3)
    e = np.linalg.norm(uv - U2, axis=1)
    f = float(np.exp(x[6])); E = -R.T @ x[3:6]
    fwd = R[2]; az = np.degrees(np.arctan2(-fwd[1], -fwd[0])) % 360; el = np.degrees(np.arcsin(-fwd[2]))
    return dict(tag=tag, iou=round(float(I), 4), contour_rms_px=round(float(np.sqrt(np.mean(dd ** 2))), 2),
                contour_mean_px=round(float(dd.mean()), 2), contour_p95_px=round(float(np.percentile(dd, 95)), 2),
                points_rms_px=round(float(np.sqrt(np.mean(e ** 2))), 2), points_max_px=round(float(e.max()), 2),
                per_point_px={p['name']: round(float(v), 2) for p, v in zip(P, e)},
                f_px=round(f, 1), hfov_deg=round(float(2 * np.degrees(np.arctan(W0 / 2 / f))), 2),
                cx_cy=[W0 / 2, H0 / 2], eye_mm=[round(float(v), 1) for v in E], view_az_deg=round(float(az), 2), view_el_deg=round(float(el), 2),
                params=[float(v) for v in x]), m, cm, ct
r0, *_ = evaluate(x_pnp, 'pnp_only')
r1, m, cm, ct = evaluate(x, 'joint')
out = dict(image=a.image, size=[W0, H0], n_points=len(P), pnp_only=r0, joint=r1)
json.dump(out, open(a.out + '.json', 'w'), indent=1)
ov = img.copy()
cv2.drawContours(ov, [ct], -1, (0, 0, 255), 1); cv2.drawContours(ov, [cm], -1, (0, 255, 0), 1)
uvp = proj(x, 1.0, X3)[0]
for (u, v), (pu, pv) in zip(U2, uvp):
    cv2.circle(ov, (int(round(u)), int(round(v))), 4, (255, 0, 255), 1); cv2.drawMarker(ov, (int(round(pu)), int(round(pv))), (0, 160, 0), cv2.MARKER_CROSS, 8, 1)
cv2.imwrite(a.out + '_overlay.png', ov)
for k in ('pnp_only', 'joint'):
    print(k, json.dumps({kk: vv for kk, vv in out[k].items() if kk not in ('params', 'per_point_px')}))
print('per point (joint):', out['joint']['per_point_px'])
