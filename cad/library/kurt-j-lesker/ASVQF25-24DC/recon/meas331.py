import cv2, numpy as np
def lines_of(mask, eps=8, minn=60):
    cnts, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    B = max(cnts, key=cv2.contourArea)[:, 0, :].astype(float)
    poly = cv2.approxPolyDP(B.astype(np.float32), eps, True)[:, 0, :]
    idx = [int(np.argmin(np.hypot(B[:, 0] - p[0], B[:, 1] - p[1]))) for p in poly]
    out = []
    for k in range(len(idx)):
        a, b = idx[k], idx[(k + 1) % len(idx)]
        seg = B[a:b] if a < b else np.r_[B[a:], B[:b]]
        n = len(seg)
        if n < minn:
            continue
        seg = seg[int(0.2 * n): int(0.8 * n)]
        vx, vy, x0, y0 = cv2.fitLine(seg.astype(np.float32), cv2.DIST_HUBER, 0, 0.01, 0.01).ravel()
        res = (seg[:, 0] - x0) * vy - (seg[:, 1] - y0) * vx
        out.append(dict(ang=float(np.degrees(np.arctan2(vy, vx)) % 180), p=(float(x0), float(y0)), v=(float(vx), float(vy)), n=n, rms=float(res.std())))
    return out, B
m = cv2.imread("/tmp/r13/vid/m331/bonnet.png", 0) > 0
L, B = lines_of(m)
for l in L:
    print("edge ang %.2f n %d rms %.2f at (%.0f, %.0f)" % (l["ang"], l["n"], l["rms"], *l["p"]))
# opposite pairs: angle within 4 deg; AF = distance between the parallel lines (measured from the second line's point)
af = []
for i in range(len(L)):
    for j in range(i + 1, len(L)):
        d = abs(((L[i]["ang"] - L[j]["ang"]) + 90) % 180 - 90)
        if d < 4:
            vx, vy = L[i]["v"]; x0, y0 = L[i]["p"]; x1, y1 = L[j]["p"]
            dist = abs((x1 - x0) * vy - (y1 - y0) * vx)
            if dist > 300:
                af.append(dist); print("pair %.1f/%.1f deg: AF %.1f px" % (L[i]["ang"], L[j]["ang"], dist))
AFpx = float(np.mean(af)); print("bonnet AF mean %.1f px over %d pairs" % (AFpx, len(af)))
for n in ("diaphragm", "piston"):
    mm = cv2.imread(f"/tmp/r13/vid/m331/{n}.png", 0) > 0
    cnts, _ = cv2.findContours(mm.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cnts, key=cv2.contourArea)[:, 0, :].astype(np.float32)
    (cx, cy), (a, b), ang = cv2.fitEllipse(c)
    print("%s ellipse center (%.0f, %.0f) axes %.1f x %.1f px" % (n, cx, cy, a, b))
sp = cv2.imread("/tmp/r13/vid/m331/spring.png", 0) > 0
ys, xs = np.nonzero(sp)
print("spring extent x %d..%d (%d px), y %d..%d (%d px)" % (xs.min(), xs.max(), xs.max() - xs.min(), ys.min(), ys.max(), ys.max() - ys.min()))
# coil OD: per-column vertical extent, robust (median of the 90th percentile spans) over the middle of the spring
spans = []
for x in range(xs.min() + 40, xs.max() - 40, 4):
    col = np.nonzero(sp[:, x])[0]
    if len(col) > 5:
        spans.append(col.max() - col.min())
print("column spans: p50 %.0f p90 %.0f max %.0f" % (np.percentile(spans, 50), np.percentile(spans, 90), max(spans)))
np.save("/tmp/r13/vid/m331/AFpx.npy", np.array([AFpx]))
