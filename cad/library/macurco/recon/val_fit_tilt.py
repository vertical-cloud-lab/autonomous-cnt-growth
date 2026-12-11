"""Fit (housing only): front width scale, housing center offset vs the window frame, and a depth-direction tilt
(rx about front-frame x, ry about y, applied to all model points about the front-face origin). H fixed at the
published 114.3 at the front face (draft 1 deg); depth fixed at 39.5 (side photos)."""
import sys, json, time
sys.path.insert(0, "/tmp/val"); sys.path.insert(0, "/tmp/work")
import numpy as np, cv2
from scipy.optimize import minimize
import val_validate as V, val_pose as P
import val_fit_shape as FS
ALL = FS.ALL
def rot(rx, ry):
    a, b = np.radians(rx), np.radians(ry)
    Rx = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
    Ry = np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]])
    return Ry @ Rx
def xf(X, th, housing=True):
    sw, tx, ty, rx, ry = th
    X = X.copy(); X[:, 2] -= 55.4
    if housing:
        X[:, 0] = X[:, 0] * sw + tx; X[:, 1] = X[:, 1] + ty
    return X @ rot(rx, ry).T
def mask(nm, th, parts, S=0.5, shape=(960, 540), housing=True, fill=True):
    im = V.by_name[nm]; m = np.zeros(shape, np.uint8)
    for p in parts:
        uv, z = V.project(im, P.to_world(xf(V.MESH[p + "_V"], th, housing), z_front=0.0))
        F = V.MESH[p + "_F"]; tri = np.round((uv[F] * S - 0.5 * S) * 16).astype(np.int32); ok = (z[F] > 0).all(1)
        for t in tri[ok]:
            cv2.fillConvexPoly(m, t, 1, lineType=cv2.LINE_8, shift=4)
    if fill:
        cnt, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        f = np.zeros_like(m); cv2.drawContours(f, [max(cnt, key=cv2.contourArea)], -1, 1, -1); m = f
    return m > 0
def iou(nm, th):
    mm = mask(nm, th, ["cover", "window_panel", "cover_screw"]); sm = FS.SAM[nm]
    return (mm & sm).sum() / (mm | sm).sum()
def cost(th, nms):
    return float(np.mean([1 - iou(nm, th) for nm in nms]))
th0 = np.array([1.0, 0.0, 0.0, 0.0, 0.0])
if __name__ == "__main__":
    t = time.time(); out = {}
    for split, fit_on in (("even", ALL[0::2]), ("odd", ALL[1::2]), ("all", ALL)):
        r = minimize(cost, th0, args=(fit_on,), method="Powell", bounds=[(0.97, 1.06), (-2, 2), (-3, 3), (-10, 10), (-10, 10)],
                     options=dict(xtol=1e-3, ftol=1e-6, maxfev=800))
        held = [nm for nm in ALL if nm not in fit_on]
        out[split] = dict(theta=[round(float(x), 4) for x in r.x], W_front=round(75.7 * float(r.x[0]), 2),
                          fit_iou=[round(float(iou(nm, r.x)), 4) for nm in fit_on], held_iou=[round(float(iou(nm, r.x)), 4) for nm in held])
        print(split, out[split], round(time.time() - t), "s", flush=True)
    json.dump(out, open("/tmp/val/fit_tilt.json", "w"), indent=1)
