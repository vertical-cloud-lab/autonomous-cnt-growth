import json, sys; sys.path.insert(0, "/tmp/work")
import numpy as np, pycolmap, cv2
from ortho import ortho
rec = pycolmap.Reconstruction("/tmp/sfm/front_on/sparse_SIFT/0")
cf = np.load("/tmp/work/cloud_frontframe.npz"); n, d, c0, e1, e2 = cf["n"], float(cf["d"]), cf["c0"], cf["e1"], cf["e2"]
mmu = json.load(open("/tmp/work/scale_kbd.json"))["mm_per_unit"]; res = 0.1 / mmu
wm = np.load("/tmp/work/ortho_win_t007.233.npy"); cnt, _ = cv2.findContours(wm.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
(cx, cy), _, _ = cv2.minAreaRect(max(cnt, key=cv2.contourArea)); R = cv2.getRotationMatrix2D((cx, cy), 31.75, 1.0); R[:, 2] += [937 - cx, 937 - cy]
frames = ["t000.000.jpg", "t001.567.jpg", "t003.067.jpg", "t005.933.jpg", "t007.233.jpg", "t008.733.jpg"]
def edge_x(a):
    hsv = cv2.cvtColor(a, cv2.COLOR_BGR2HSV).astype(int); xs = []
    for y in range(1150, 1720, 15):
        s = hsv[y, 1300:1650, 1]; v = hsv[y, 1300:1650, 2]; galv = (s < 25) & (v > 150); wood = (s > 40) & (v > 120)
        gi = np.where(galv)[0]
        for x in gi[::-1]:
            if x + 18 < len(s) and wood[x + 3:x + 18].mean() > 0.8: xs.append(1300 + x); break
    return np.median(xs) if len(xs) >= 5 else np.nan
rows = []
for dz in np.arange(50.0, 61.01, 1.0):
    ex = []
    for nm in frames:
        out, _, _ = ortho(rec, "/tmp/sfm/front_on/images", nm, n, d + dz / mmu, c0, e1, e2, (-16, 18), (-18, 16), res)
        a = cv2.warpAffine(cv2.flip(out, 1), R, (1874, 1874), flags=cv2.INTER_CUBIC, borderValue=(255, 255, 255)); ex.append(edge_x(a))
    ex = np.array(ex); ok = ~np.isnan(ex)
    rows.append((dz, np.nanstd(ex) * 0.1, np.nanmean(ex), ok.sum())); print(f"plane {dz:.0f} mm below front: edge x per frame {np.round(ex,1)} -> spread {np.nanstd(ex)*0.1:.3f} mm")
rows = np.array(rows); k = np.argmin(rows[:, 1]); print("best plane depth %.1f mm (spread %.3f mm), half width %.2f mm" % (rows[k, 0], rows[k, 1], (rows[k, 2] - 938) * 0.1))
p = np.polyfit(rows[:, 0], rows[:, 1] ** 2, 2); print("parabola minimum of spread^2 at %.2f mm" % (-p[1] / (2 * p[0])))
