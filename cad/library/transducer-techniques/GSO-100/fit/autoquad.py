"""Rough face quadrilateral from a bright, unsaturated region (the white top face in the green-background photos)."""
import numpy as np, cv2
def bright_quad(path, roi, vmin=200, smax=60):
    im = cv2.imread(path)
    x0, y0, x1, y1 = roi
    sub = im[y0:y1, x0:x1]
    hsv = cv2.cvtColor(sub, cv2.COLOR_BGR2HSV)
    m = ((hsv[..., 2] >= vmin) & (hsv[..., 1] <= smax)).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    comp = (lab == k).astype(np.uint8)
    cnts, _ = cv2.findContours(comp, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    hull = cv2.convexHull(cnts[0])
    peri = cv2.arcLength(hull, True)
    for eps in np.linspace(0.005, 0.08, 60):
        ap = cv2.approxPolyDP(hull, eps * peri, True)
        if len(ap) == 4:
            break
    q = ap.reshape(-1, 2).astype(float) + [x0, y0]
    # order: start at top-left (min x+y), go clockwise in image
    c = q.mean(0)
    ang = np.arctan2(q[:, 1] - c[1], q[:, 0] - c[0])
    q = q[np.argsort(ang)]
    k0 = int(np.argmin(q.sum(1)))
    q = np.roll(q, -k0, axis=0)
    return q, comp
