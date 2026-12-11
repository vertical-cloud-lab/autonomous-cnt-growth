"""Fit housing depth, width, height and an in-plane pose nudge to the SAM 2 housing silhouettes (hole-filled)."""
import sys, json, time
sys.path.insert(0, "/tmp/val"); sys.path.insert(0, "/tmp/work")
import numpy as np, cv2
from scipy.optimize import minimize
import val_validate as V
import val_pose as P
ALL = ["t000.000.jpg", "t001.567.jpg", "t003.067.jpg", "t004.467.jpg", "t005.933.jpg", "t007.233.jpg", "t008.533.jpg", "t009.600.jpg"]
S = 0.5
SAM = {nm: cv2.resize(np.load(f"/tmp/val/sam2_housing_{nm}.npy").astype(np.uint8), (540, 960), interpolation=cv2.INTER_AREA) > 0 for nm in ALL}
PARTS = ["cover", "window_panel", "cover_screw"]
VV = {p: V.MESH[p + "_V"] for p in PARTS}; FF = {p: V.MESH[p + "_F"] for p in PARTS}
def model_mask(nm, th):
    dh, sw, sh, phi, tx, ty = th
    im = V.by_name[nm]; m = np.zeros((960, 540), np.uint8)
    c, s = np.cos(np.radians(phi)), np.sin(np.radians(phi))
    for p in PARTS:
        X = VV[p].copy(); X[:, 0] *= sw; X[:, 1] *= sh; X[:, 2] = (X[:, 2] - 55.4) * dh / 39.5
        x2 = c * X[:, 0] - s * X[:, 1] + tx; y2 = s * X[:, 0] + c * X[:, 1] + ty; X[:, 0] = x2; X[:, 1] = y2
        uv, z = V.project(im, P.to_world(X, z_front=0.0))
        tri = np.round((uv[FF[p]] * S - 0.5 * S) * 16).astype(np.int32); ok = (z[FF[p]] > 0).all(1)
        for t in tri[ok]:
            cv2.fillConvexPoly(m, t, 1, lineType=cv2.LINE_8, shift=4)
    cnt, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    f = np.zeros_like(m); cv2.drawContours(f, [max(cnt, key=cv2.contourArea)], -1, 1, -1)
    return f > 0
def iou(nm, th):
    mm = model_mask(nm, th); sm = SAM[nm]
    return (mm & sm).sum() / (mm | sm).sum()
def cost(th, nms):
    return float(np.mean([1 - iou(nm, th) for nm in nms]))
th0 = np.array([39.5, 1.0, 1.0, 0.0, 0.0, 0.0])
if __name__ == "__main__":
    t = time.time()
    print("start IoU per view:", [round(iou(nm, th0), 4) for nm in ALL], flush=True)
    out = {}
    for split, fit_on in (("even", ALL[0::2]), ("odd", ALL[1::2]), ("all", ALL)):
        r = minimize(cost, th0, args=(fit_on,), method="Powell",
                     bounds=[(30, 45), (0.95, 1.05), (0.95, 1.05), (-2, 2), (-3, 3), (-3, 3)],
                     options=dict(xtol=1e-3, ftol=1e-5, maxfev=600))
        held = [nm for nm in ALL if nm not in fit_on]
        res = dict(theta=[round(float(x), 4) for x in r.x], fit_iou=[round(float(iou(nm, r.x)), 4) for nm in fit_on],
                   held_iou=[round(float(iou(nm, r.x)), 4) for nm in held], held_iou_start=[round(float(iou(nm, th0)), 4) for nm in held], nfev=int(r.nfev))
        out[split] = res
        print(split, res, round(time.time() - t), "s", flush=True)
    json.dump(out, open("/tmp/val/fit_shape.json", "w"), indent=1)
