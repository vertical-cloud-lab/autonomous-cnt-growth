import json, numpy as np, cv2
im = cv2.imread("/tmp/work/front_rect_t007.233.png"); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
rh = np.load("/tmp/work/rect_house_t007.233.npy"); rw = np.load("/tmp/work/rect_win_t007.233.npy")
XL, YT = 552, 614; XC = 930.5; YC = YT + 571.5
rel = lambda x, y: (round(float((x - XC) * 0.1), 2), round(float((YC - y) * 0.1), 2))
def corner_radius(mask, corner):
    """fit a circle to the mask boundary points near a corner (within 15 mm of the corner)"""
    cnt, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cnt, key=cv2.contourArea)[:, 0, :].astype(float)
    ys, xs = np.where(mask); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    cx, cy = {"tl": (x0, y0), "tr": (x1, y0), "bl": (x0, y1), "br": (x1, y1)}[corner]
    d = np.hypot(c[:, 0] - cx, c[:, 1] - cy); P = c[d < 150]
    # keep only points off the two straight edges (more than 3 px from both edges)
    P = P[(np.abs(P[:, 0] - cx) > 3) & (np.abs(P[:, 1] - cy) > 3)]
    A = np.c_[2 * P[:, 0], 2 * P[:, 1], np.ones(len(P))]; b = (P ** 2).sum(1)
    sol, *_ = np.linalg.lstsq(A, b, rcond=None); r = np.sqrt(sol[2] + sol[0] ** 2 + sol[1] ** 2)
    return round(float(r * 0.1), 2), len(P)
print("window corner radii (mm):", {k: corner_radius(rw, k) for k in ("tl", "tr", "bl", "br")})
print("housing corner radii (mm, top corners unsmeared):", {k: corner_radius(rh, k) for k in ("tl", "tr")})
# bright blobs inside the window: LED, power symbol, logo, model text
inner = cv2.erode(rw.astype(np.uint8), np.ones((21, 21), np.uint8)).astype(bool)
br = ((g > 150) & inner).astype(np.uint8); br = cv2.dilate(br, np.ones((9, 9), np.uint8))
n, lab, st, cen = cv2.connectedComponentsWithStats(br)
for i in range(1, n):
    x, y, w, h, a = st[i]
    if a > 150: print("bright blob", rel(*cen[i]), "size %.1f x %.1f mm" % (w * 0.1, h * 0.1))
# LED: a round gray dot left of the power symbol; find a dark/gray circle in the window's top-left quadrant
roi = g[680:800, 640:780]; cir = cv2.HoughCircles(cv2.GaussianBlur(roi, (5, 5), 1.2), cv2.HOUGH_GRADIENT, 1, 30, param1=60, param2=12, minRadius=8, maxRadius=30)
print("LED circle candidates (mm):", [] if cir is None else [(rel(640 + x, 680 + y), round(float(r * 0.1), 2)) for x, y, r in cir[0][:3]])
# bottom slots: columns of the dark region in the band 3-9 mm above the bottom edge
YB = YT + 1143; band = g[YB - 90:YB - 30, XL:XL + 780]
cols = (band < 60).mean(0); idx = np.where(cols > 0.5)[0]
groups = np.split(idx, np.where(np.diff(idx) > 3)[0] + 1)
print("bottom slots (x center, width mm):", [(rel(XL + gp.mean(), 0)[0], round(float(len(gp) * 0.1), 2)) for gp in groups if len(gp) > 10])
# how far up the bottom slots reach (slot tops)
for gp in groups:
    if len(gp) <= 10: continue
    x = int(XL + gp.mean()); col = g[YB - 200:YB, x]; dk = np.where(col < 60)[0]
    print("  slot at x %.1f: dark from %.1f mm above the bottom edge" % (rel(x, 0)[0], (200 - dk.min()) * 0.1 if len(dk) else -1))
# DO NOT PAINT text band: low-contrast embossing; find rows with strong horizontal gradients between the window and the grille
gy = np.abs(cv2.Sobel(g.astype(np.float32), cv2.CV_32F, 0, 1, ksize=3))[1240:1380, 700:1160].mean(1)
y_txt = 1240 + int(np.argmax(np.convolve(gy, np.ones(25) / 25, "same"))); print("DO NOT PAINT text center y (mm):", rel(0, y_txt)[1])
