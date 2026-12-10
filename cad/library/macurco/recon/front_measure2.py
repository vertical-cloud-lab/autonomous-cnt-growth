import json, numpy as np, cv2
im = cv2.flip(cv2.imread("/tmp/work/front_ortho_t007.233.png"), 1)
wm = np.load("/tmp/work/ortho_win_t007.233.npy"); hm = np.load("/tmp/work/ortho_house_t007.233.npy")
cnt, _ = cv2.findContours(wm.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cnt, key=cv2.contourArea)
(cx, cy), (w, h), ang = cv2.minAreaRect(c)
# choose the rotation that makes the text upright: the window is at the top of the housing
best = None
for a in (ang, ang + 90, ang + 180, ang + 270):
    M = cv2.getRotationMatrix2D((cx, cy), a, 1.0); M[:, 2] += [937 - cx, 937 - cy]
    rh = cv2.warpAffine(hm.astype(np.uint8), M, (1874, 1874), flags=cv2.INTER_NEAREST) > 0
    ys, xs = np.where(rh)
    # window should be near the top of the housing: housing extends further below the window center
    below = ys.max() - 937; above = 937 - ys.min()
    if best is None or below - above > best[0]: best = (below - above, a, M)
_, a, M = best; print("rotation", round(a, 2))
rim = cv2.warpAffine(im, M, (1874, 1874), flags=cv2.INTER_CUBIC, borderValue=(255, 255, 255))
rh = cv2.warpAffine(hm.astype(np.uint8), M, (1874, 1874), flags=cv2.INTER_NEAREST) > 0
rw = cv2.warpAffine(wm.astype(np.uint8), M, (1874, 1874), flags=cv2.INTER_NEAREST) > 0
cv2.imwrite("/tmp/work/front_rect_t007.233.png", rim); np.save("/tmp/work/rect_house_t007.233.npy", rh); np.save("/tmp/work/rect_win_t007.233.npy", rw)
ys, xs = np.where(rh); wy, wx = np.where(rw)
print("housing bbox x %d..%d y %d..%d -> %.1f x %.1f mm" % (xs.min(), xs.max(), ys.min(), ys.max(), (xs.max()-xs.min())*0.1, (ys.max()-ys.min())*0.1))
print("window  bbox x %d..%d y %d..%d -> %.1f x %.1f mm" % (wx.min(), wx.max(), wy.min(), wy.max(), (wx.max()-wx.min())*0.1, (wy.max()-wy.min())*0.1))
for y in range(ys.min() + 50, ys.max() - 49, 100):
    r = np.where(rh[y])[0]; print(f"  row y={y}: housing x {r.min()}..{r.max()} width {(r.max()-r.min())*0.1:.1f} mm")
for x in range(xs.min() + 50, xs.max() - 49, 100):
    r = np.where(rh[:, x])[0]; print(f"  col x={x}: housing y {r.min()}..{r.max()} height {(r.max()-r.min())*0.1:.1f} mm")
big = rim.copy()
for k in range(0, 1874, 100):
    cv2.line(big, (k, 0), (k, 1873), (0, 200, 255), 1); cv2.line(big, (0, k), (1873, k), (0, 200, 255), 1)
cnts, _ = cv2.findContours(rh.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(big, cnts, -1, (255, 0, 255), 2)
cnts, _ = cv2.findContours(rw.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(big, cnts, -1, (0, 255, 0), 2)
cv2.imwrite("/tmp/work/front_rect_ov.jpg", cv2.resize(big[300:1700, 300:1600], (650, 700)))
