"""Sheath line, sheath tip, plug entry and pin tips from a white-background product photo of a probe."""
import sys, json, cv2, numpy as np
img = cv2.imread(sys.argv[1]); m = (img.min(2) < 245).astype(np.uint8)
H, W = m.shape
# sheath samples: rows where the mask run is thin (< 40 px) in the upper-left part of the probe
pts = []
for y in range(0, H, 5):
    xx = np.nonzero(m[y])[0]
    if 0 < len(xx) < 40 and xx.max() - xx.min() < 45:
        pts.append((xx.mean(), y))
pts = np.array(pts, np.float32)
vx, vy, x0, y0 = cv2.fitLine(pts, cv2.DIST_L2, 0, 0.01, 0.01).ravel()
ys, xs = np.nonzero(m)
s = (xs - x0) * vx + (ys - y0) * vy
tip = (xs[np.argmin(s)], ys[np.argmin(s)])
# walk along the line from the tip: width perpendicular
nx, ny = -vy, vx
prof = []
for t in np.arange(s.min(), s.max(), 0.5):
    cx, cy = x0 + vx * t, y0 + vy * t
    w = 0
    for d in np.arange(-60, 60, 0.5):
        u, v = int(round(cx + nx * d)), int(round(cy + ny * d))
        if 0 <= u < W and 0 <= v < H: w += m[v, u]
    prof.append((t, w * 0.5))
prof = np.array(prof)
thin = np.median(prof[: len(prof) // 2, 1])
entry_t = prof[np.argmax(prof[:, 1] > thin + 6), 0]
entry = (x0 + vx * entry_t, y0 + vy * entry_t)
print(json.dumps(dict(line=[float(vx), float(vy), float(x0), float(y0)], tip=[int(tip[0]), int(tip[1])], sheath_width_px=float(thin),
                      entry=[round(float(entry[0]), 1), round(float(entry[1]), 1)], len_tip_to_entry_px=float(entry_t - s.min()))))
