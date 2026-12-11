"""Robust pinhole fit: roll scan about the valve axis, Powell refinement of all 7 parameters, outline term."""
import sys, json, time
sys.path.insert(0, "/tmp/r13/tools")
import numpy as np, cv2
from pfit import model_mesh, render, rot, iou, outline_dist
from scipy.optimize import minimize
import os
BP = os.environ.get("BP", "/home/runner/work/autonomous-cnt-growth/autonomous-cnt-growth/cad/library/kurt-j-lesker/ASVQF25-24DC/build.py")
frame, mdir, init_js, out_js = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
kw = json.loads(sys.argv[5]) if len(sys.argv) > 5 else dict(part="body")
init = json.load(open(init_js))
V, F, mod = model_mesh(BP, kw, tol=0.4, ang=0.6)
ds = 2; H, W = 1080, 1920
def ld(n):
    try:
        m = cv2.imread(f"{mdir}/{n}.png", 0) > 0
    except Exception:
        return np.zeros((H // ds, W // ds), bool)
    return cv2.resize(m.astype(np.uint8), (W // ds, H // ds), interpolation=cv2.INTER_NEAREST) > 0
valve = ld("valve")
excl = np.zeros_like(valve)
for n in init.get("exclude", []):
    excl |= ld(n)
excl = cv2.dilate(excl.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
care = ~excl
dt_mask = cv2.distanceTransform((~(valve.astype(np.uint8) - cv2.erode(valve.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0)).astype(np.uint8), cv2.DIST_L2, 5)
def loss_of(f, R, t):
    if t[2] < 50 or f < 300:
        return 2.0
    m = render(V, F, f, R, t, (H, W), ds)
    e = (m.astype(np.uint8) - cv2.erode(m.astype(np.uint8), np.ones((3, 3), np.uint8))) > 0
    e &= care
    od = dt_mask[e].mean() if e.any() else 50
    return (1 - iou(m, valve, care)) + 0.002 * od
R0 = np.array(init["R_axes"], float)   # columns: model x, y, z in camera coordinates (roll 0)
t0 = np.array(init["t"], float); f0 = init.get("f", 2400.0)
cands = []
for e_deg in range(0, 360, 10):
    e = np.radians(e_deg)
    Rz = np.array([[np.cos(e), -np.sin(e), 0], [np.sin(e), np.cos(e), 0], [0, 0, 1]])
    R = R0 @ Rz
    r = minimize(lambda x: loss_of(f0, R, x), t0, method="Powell", options=dict(maxiter=600, xtol=0.05, ftol=1e-5))
    cands.append((r.fun, e_deg, R, r.x))
cands.sort(key=lambda c: c[0])
print("roll scan top:", [(c[1], round(c[0], 4)) for c in cands[:6]])
best = None
for fun, e_deg, R, tx in cands[:4]:
    rv = cv2.Rodrigues(R)[0].ravel()
    x0 = np.r_[f0, rv, tx]
    def lx(x):
        return loss_of(x[0], rot(x[1:4]), x[4:7])
    r = minimize(lx, x0, method="Powell", options=dict(maxiter=4000, xtol=1e-3, ftol=1e-6))
    r = minimize(lx, r.x, method="Nelder-Mead", options=dict(maxiter=3000, xatol=1e-4, fatol=1e-7, adaptive=True))
    m = render(V, F, r.x[0], rot(r.x[1:4]), r.x[4:7], (H, W), ds)
    i = iou(m, valve, care)
    print("roll", e_deg, "-> loss %.4f iou %.4f f %.0f" % (r.fun, i, r.x[0]))
    if best is None or r.fun < best[0]:
        best = (r.fun, i, r.x, e_deg)
fun, i, x, e_deg = best
m = render(V, F, x[0], rot(x[1:4]), x[4:7], (H, W), ds)
od = outline_dist(m & care, valve & care) * ds
json.dump(dict(f=float(x[0]), rvec=x[1:4].tolist(), tvec=x[4:7].tolist(), iou=float(i), roll=e_deg,
               outline_mean_px=float(od.mean()), outline_median_px=float(np.median(od)), outline_rms_px=float(np.sqrt((od ** 2).mean()))),
          open(out_js, "w"))
print("BEST iou %.4f f %.0f outline mean %.2f median %.2f rms %.2f px" % (i, x[0], od.mean(), np.median(od), np.sqrt((od ** 2).mean())))
