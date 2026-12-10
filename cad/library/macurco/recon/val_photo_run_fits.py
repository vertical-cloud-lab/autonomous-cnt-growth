import sys, json
sys.path.insert(0, "/tmp/photo")
import numpy as np, cv2
import val_photo_fit as F
PH = {  # name: (group, az, el, roll, f0)
 "2019_03_gd-6.jpg": ("housing", 0, 0, 0, 3000),
 "2018_07_ox-6.jpg": ("housing", 0, 0, 0, 3000),
 "2018_05_face-view-10.jpg": ("housing", 0, 0, 0, 3000),
 "2019_03_h3-4-view-2.jpg": ("unit", 25, 8, 0, 3000),
 "2018_07_h3-4-view.jpg": ("unit", 25, 8, 0, 3000),
 "2018_05_h3-4-view-10.jpg": ("unit", 25, 8, 0, 3000),
 "2018_07_GD-6-Side-View-UL-Listing-1.jpg": ("unit", -88, 3, 0, 3000),
 "2018_07_label-view.jpg": ("unit", -85, 3, 0, 3000),
 "2019_03_rear-view.jpg": ("unit", 180, 0, 0, 3000),
 "2018_06_macurco-whitehousing.jpg": ("housing", 30, 10, 0, 5000),
}
only = sys.argv[1:]
res = {}
for n, (g, az, el, roll, f0) in PH.items():
    if only and n not in only: continue
    obs = F.fill(np.load(f"/tmp/photo/{g}_{n}.npy"))
    h, w = obs.shape
    th = np.array([az, el, roll, np.log(f0), 0.0, 0.0, 0.0])
    m = F.hull_mask(th, g, obs.shape, up=1)
    ys, xs = np.where(m); yo, xo = np.where(obs)
    k = (xo.max() - xo.min()) / max(xs.max() - xs.min(), 1)
    th[4] = np.log(k)
    m = F.hull_mask(th, g, obs.shape, up=1); ys, xs = np.where(m)
    th[5] = (xo.max() + xo.min()) / 2 - (xs.max() + xs.min()) / 2
    if yo.min() <= 1 and yo.max() < h - 2:     # top cut: align bottoms
        th[6] = yo.max() - ys.max()
    elif yo.max() >= h - 2 and yo.min() > 1:   # bottom cut: align tops
        th[6] = yo.min() - ys.min()
    else:
        th[6] = (yo.max() + yo.min()) / 2 - (ys.max() + ys.min()) / 2
    i0 = F.iou(F.hull_mask(th, g, obs.shape, up=1), obs)
    steps = [3.0, 3.0, 1.0, 0.3, 0.02, 3.0, 3.0]
    thf, best = F.fit(obs, g, th, steps)
    full = F.full_mask(thf, g, obs.shape)
    fi = F.iou(full, obs); rms, p95 = F.contour_rms(full, obs)
    f, R, C, d = F.camera(thf)
    res[n] = dict(group=g, theta=[round(float(x), 5) for x in thf], f_px=round(f, 1), distance_mm=round(d, 1), px_per_mm=round(float(np.exp(thf[4])), 4),
                  iou_init=round(i0, 4), iou_hull_fit=round(best, 4), iou_full=round(fi, 4), contour_rms_px=round(rms, 2), contour_p95_px=round(p95, 1))
    print(n, res[n], flush=True)
    np.save(f"/tmp/photo/full_{g}_{n}.npy", full)
json.dump(res, open("/tmp/photo/fits.json" if not only else "/tmp/photo/fits_partial.json", "w"), indent=1)
