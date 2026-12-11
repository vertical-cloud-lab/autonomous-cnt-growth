import sys, json, itertools
sys.path.insert(0, "/tmp/photo")
import numpy as np, cv2
import val_photo_fit as F
n = "2018_06_macurco-whitehousing.jpg"; g = "housing"
obs = F.fill(np.load(f"/tmp/photo/{g}_{n}.npy")); H, W = obs.shape
yo, xo = np.where(obs)
print("obs bbox", xo.min(), xo.max(), yo.min(), yo.max())
F.UP = 1
best = None
for az, el, f0 in itertools.product((30, 38, 46), (4, 12), (500, 900, 1500)):
    th = np.array([az, el, 0, np.log(f0), 0.0, 0.0, 0.0])
    m = F.hull_mask(th, g, obs.shape, up=1); ys, xs = np.where(m)
    k = (xo.max() - xo.min()) / max(xs.max() - xs.min(), 1); th[4] = np.log(k)
    m = F.hull_mask(th, g, obs.shape, up=1); ys, xs = np.where(m)
    th[5] = (xo.max() + xo.min()) / 2 - (xs.max() + xs.min()) / 2; th[6] = (yo.max() + yo.min()) / 2 - (ys.max() + ys.min()) / 2
    thf, iou = F.fit(obs, g, th, [3.0, 3.0, 1.0, 0.3, 0.02, 6.0, 6.0], iters=2)
    print(az, el, f0, "->", [round(float(v), 2) for v in thf[:3]], round(float(np.exp(thf[3]))), round(float(iou), 4), flush=True)
    if best is None or iou > best[1]: best = (thf, iou)
F.UP = 2
thf, iou = F.fit(obs, g, best[0], [1.0, 1.0, 0.5, 0.1, 0.01, 2.0, 2.0], iters=3)
full = F.full_mask(thf, g, obs.shape); fi = F.iou(full, obs); rms, p95 = F.contour_rms(full, obs)
f, R, C, d = F.camera(thf)
r = dict(group=g, theta=[round(float(x), 5) for x in thf], f_px=round(f, 1), distance_mm=round(d, 1), px_per_mm=round(float(np.exp(thf[4])), 4), iou_full=round(fi, 4), contour_rms_px=round(rms, 2), contour_p95_px=round(p95, 1))
print("BEST", r)
np.save(f"/tmp/photo/full_{g}_{n}.npy", full)
fits = json.load(open("/tmp/photo/fits.json")); fits[n] = r; json.dump(fits, open("/tmp/photo/fits.json", "w"), indent=1)
