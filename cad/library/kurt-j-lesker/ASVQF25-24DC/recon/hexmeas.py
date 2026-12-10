import cv2, numpy as np
m = cv2.imread("/tmp/r13/vid/m234/hexface.png", 0) > 0
o = cv2.imread("/tmp/r13/vid/m234/orifice.png", 0) > 0
cnts, _ = cv2.findContours(o.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
c = max(cnts, key=cv2.contourArea)[:, 0, :].astype(float)
(ox, oy), (ea, eb), ang = cv2.fitEllipse(c.astype(np.float32))
print("orifice center %.1f %.1f, ellipse axes %.1f %.1f px, angle %.0f" % (ox, oy, ea, eb, ang))
cnts, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
B = max(cnts, key=cv2.contourArea)[:, 0, :].astype(float)
poly = cv2.approxPolyDP(B.astype(np.float32), 8, True)[:, 0, :]
print("approx polygon vertices:", poly.round(0).tolist())
# fit a line to the boundary points between consecutive polygon vertices (trim 15 % at each end)
idx = [int(np.argmin(np.hypot(B[:, 0] - p[0], B[:, 1] - p[1]))) for p in poly]
lines = []
for k in range(len(idx)):
    a, b = idx[k], idx[(k + 1) % len(idx)]
    seg = B[a:b] if a < b else np.r_[B[a:], B[:b]]
    n = len(seg)
    if n < 40:
        continue
    seg = seg[int(0.15 * n): int(0.85 * n)]
    vx, vy, x0, y0 = cv2.fitLine(seg.astype(np.float32), cv2.DIST_HUBER, 0, 0.01, 0.01).ravel()
    res = np.abs((seg[:, 0] - x0) * vy - (seg[:, 1] - y0) * vx)
    angd = np.degrees(np.arctan2(vy, vx)) % 180
    dist_c = abs((ox - x0) * vy - (oy - y0) * vx)   # distance from the orifice center
    lines.append((angd, dist_c, n, res.std(), (x0, y0, vx, vy)))
    print("side %d: angle %.2f deg, distance to axis %.1f px, n %d, rms %.2f px" % (k, angd, dist_c, n, res.std()))
np.save("/tmp/r13/vid/m234/lines.npy", np.array([[l[0], l[1], l[2], l[3], *l[4]] for l in lines]))
