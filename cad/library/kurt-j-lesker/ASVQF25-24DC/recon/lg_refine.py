"""Local silhouette refinement (no roll scan) from a given pose: Powell then Nelder-Mead on (1 - IoU) + 0.002 x outline,
the fit2.py loss, so a pose found by feature matching is polished without jumping to a hex-symmetric twin."""
import sys, json, numpy as np, cv2
sys.path.insert(0, "/tmp/r13/tools")
from pfit import model_mesh, render, rot, iou, outline_dist
from scipy.optimize import minimize
BP = "/home/runner/work/autonomous-cnt-growth/autonomous-cnt-growth/cad/library/kurt-j-lesker/ASVQF25-24DC/build.py"
mdir, init_js, out_js = sys.argv[1:4]; excl_names = sys.argv[4].split(",")
V, F, _ = model_mesh(BP, dict(part="body"), tol=0.4, ang=0.6)
H, W, ds = 1080, 1920, 2
def ld(n):
    m = cv2.imread(f"{mdir}/{n}.png", 0)
    if m is None:
        return np.zeros((H // ds, W // ds), bool)
    return cv2.resize((m > 0).astype(np.uint8), (W // ds, H // ds), interpolation=cv2.INTER_NEAREST) > 0
valve = ld("valve"); excl = np.zeros_like(valve)
for n in excl_names:
    excl |= ld(n)
care = ~(cv2.dilate(excl.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0)
vb = valve.astype(np.uint8)
dt_mask = cv2.distanceTransform((~((vb - cv2.erode(vb, np.ones((3, 3), np.uint8))) > 0)).astype(np.uint8), cv2.DIST_L2, 5)
def lx(x):
    f, R, t = x[0], rot(x[1:4]), x[4:7]
    if t[2] < 50 or f < 300:
        return 2.0
    m = render(V, F, f, R, t, (H, W), ds)
    e = ((m.astype(np.uint8) - cv2.erode(m.astype(np.uint8), np.ones((3, 3), np.uint8))) > 0) & care
    return (1 - iou(m, valve, care)) + 0.002 * (dt_mask[e].mean() if e.any() else 50)
p = json.load(open(init_js))
x0 = np.r_[p["f"], p["rvec"], p["tvec"]]
r = minimize(lx, x0, method="Powell", options=dict(maxiter=3000, xtol=1e-3, ftol=1e-6))
r = minimize(lx, r.x, method="Nelder-Mead", options=dict(maxiter=2000, xatol=1e-4, fatol=1e-7, adaptive=True))
m = render(V, F, r.x[0], rot(r.x[1:4]), r.x[4:7], (H, W), ds)
od = outline_dist(m & care, valve & care) * ds
R0, R1 = rot(x0[1:4]), rot(r.x[1:4])
dang = float(np.degrees(np.arccos(np.clip((np.trace(R1 @ R0.T) - 1) / 2, -1, 1))))
res = dict(f=float(r.x[0]), rvec=r.x[1:4].tolist(), tvec=r.x[4:7].tolist(), iou=float(iou(m, valve, care)),
           outline_mean_px=float(od.mean()), outline_median_px=float(np.median(od)), outline_rms_px=float(np.sqrt((od ** 2).mean())),
           moved_deg=dang, moved_mm=float(np.linalg.norm(r.x[4:7] - x0[4:7])))
json.dump(res, open(out_js, "w"), indent=1)
print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in res.items() if k not in ("rvec", "tvec")})
