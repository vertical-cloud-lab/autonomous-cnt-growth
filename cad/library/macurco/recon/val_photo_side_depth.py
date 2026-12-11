"""Side photos: fit the camera plus the housing depth and plate raise (shape free in depth only)."""
import sys, json
sys.path.insert(0, "/tmp/photo")
import numpy as np, cv2
from scipy.optimize import minimize
import val_photo_fit as F
ZB, DT = 15.875, 53.975
cover0, flange0, collar0 = F.HULLS["unit"]


def shaped(sh, sp):
    Rn = ZB * sp
    cov = cover0.copy(); cov[:, 2] = Rn + (cov[:, 2] - ZB) * sh
    col = collar0.copy(); col[:, 2] = 1.0 + (col[:, 2] - 1.0) * (Rn - 1.0) / (ZB - 1.0)
    return [cov, flange0, col]


def mask(th, sets, shape, up):
    m = np.zeros((shape[0] * up, shape[1] * up), np.uint8)
    for X in sets:
        uv, _ = F.project(X, th, shape)
        cv2.fillConvexPoly(m, cv2.convexHull(np.round((uv * up - (up - 1) / 2) * 16).astype(np.int32)), 1, lineType=cv2.LINE_8, shift=4)
    return m > 0


fits = json.load(open("/tmp/photo/fits.json")); out = {}
for n in ("2018_07_GD-6-Side-View-UL-Listing-1.jpg", "2018_07_label-view.jpg"):
    obs = F.fill(np.load(f"/tmp/photo/unit_{n}.npy")); up = 4
    up_obs = cv2.resize(obs.astype(np.uint8), (obs.shape[1] * up, obs.shape[0] * up), interpolation=cv2.INTER_NEAREST) > 0
    th0 = np.array(fits[n]["theta"])

    def cost(x):
        th = x[:7]; sh, sp = x[7], x[8]
        return 1.0 - F.iou(mask(th, shaped(sh, sp), obs.shape, up), up_obs)
    x = np.concatenate([th0, [1.0, 1.0]]); st = np.array([1.0, 1.0, 0.5, 0.2, 0.01, 1.5, 1.5, 0.05, 0.05]); best = None
    for it in range(4):
        sim = np.vstack([x] + [x + np.eye(9)[i] * st[i] for i in range(9)])
        r = minimize(cost, x, method="Nelder-Mead", options=dict(initial_simplex=sim, xatol=1e-5, fatol=1e-7, maxiter=5000, maxfev=5000))
        x = r.x; st = st * 0.4
        if best is None or r.fun < best[1]: best = (r.x.copy(), r.fun)
    x = best[0]
    # profile: IoU vs total depth with the camera refitted at fixed shape scales around the optimum
    prof = {}
    for sh in (0.94, 0.97, 1.0, 1.03, 1.06):
        def c2(y):
            return 1.0 - F.iou(mask(y, shaped(sh, x[8]), obs.shape, up), up_obs)
        y = x[:7].copy(); st2 = np.array([0.5, 0.5, 0.2, 0.1, 0.005, 1.0, 1.0])
        sim = np.vstack([y] + [y + np.eye(7)[i] * st2[i] for i in range(7)])
        rr = minimize(c2, y, method="Nelder-Mead", options=dict(initial_simplex=sim, xatol=1e-5, fatol=1e-7, maxiter=3000, maxfev=3000))
        prof[round(38.1 * sh, 2)] = round(1 - rr.fun, 4)
    out[n] = dict(housing_depth=round(38.1 * x[7], 2), plate_raise=round(ZB * x[8], 2), total_depth=round(38.1 * x[7] + ZB * x[8], 2), iou_hull=round(1 - best[1], 4),
                  iou_hull_published=round(1 - cost(np.concatenate([x[:7], [1.0, 1.0]])), 4), f_px=round(float(np.exp(x[3])), 1), az_el=[round(float(v), 2) for v in x[:2]],
                  iou_vs_housing_depth=prof)
    print(n, out[n], flush=True)
json.dump(out, open("/tmp/photo/side_depth.json", "w"), indent=1)
