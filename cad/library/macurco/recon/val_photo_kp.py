"""Keypoints detected in each photo, independent of the silhouette fit: window corners (SAM 2.1 window mask, line
fits to its sides), LED (green blob centroid), cover screw (Hough circle). Errors against the fitted camera's
projection of the model's points."""
import sys, json
sys.path.insert(0, "/tmp/photo"); sys.path.insert(0, "/tmp/work")
import numpy as np, cv2
from PIL import Image
import val_photo_fit as F
from sam2_seg import segment
res = json.load(open(sys.argv[1])); out = {}
for n, r in res.items():
    if "side" in n.lower() or "label" in n or "rear" in n or r["iou_full"] < 0.95:
        continue
    th = np.array(r["theta"]); img = cv2.imread("/tmp/src/img/" + n); H, W = img.shape[:2]
    names = ["win_tl", "win_tr", "win_br", "win_bl"]
    P3 = np.array([F.KP[k] for k in names]); uv, _ = F.project(P3, th, (H, W))
    x0, y0 = uv.min(0) - 8; x1, y1 = uv.max(0) + 8
    sm, sc = segment(Image.open("/tmp/src/img/" + n).convert("RGB"), [max(x0, 0), max(y0, 0), min(x1, W - 1), min(y1, H - 1)], [tuple(uv.mean(0))])
    np.save(f"/tmp/photo/window_{n}.npy", sm)
    cnt, _ = cv2.findContours(sm.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cnt, key=cv2.contourArea)[:, 0, :].astype(float)
    lines = []
    for k in range(4):
        p0, p1 = uv[k], uv[(k + 1) % 4]; d = p1 - p0; L = np.linalg.norm(d); t = d / L; nrm = np.array([-t[1], t[0]])
        rel = c - p0; al = rel @ t; off = rel @ nrm
        sel = (al > 0.15 * L) & (al < 0.85 * L) & (np.abs(off) < 12)
        Q = c[sel] + 0.5; mu = Q.mean(0); _, _, vt = np.linalg.svd(Q - mu); lines.append((mu, vt[0]))   # +0.5: pixel centers
    corners = []
    for k in range(4):
        (m1, d1), (m2, d2) = lines[k - 1], lines[k]
        s_ = np.linalg.solve(np.array([d1, -d2]).T, m2 - m1); corners.append(m1 + s_[0] * d1)
    corners = np.array(corners)
    # uv are continuous coords with pixel centers at integer + 0.5? fit.project uses w/2 + ... as the image center; pixel centers at i + 0.5
    err = {names[k]: round(float(np.linalg.norm(corners[k] - uv[k])), 2) for k in range(4)}
    vec = {names[k]: [round(float(v), 2) for v in corners[k] - uv[k]] for k in range(4)}
    # LED
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    led_uv, _ = F.project(F.KP["led"][None], th, (H, W)); lu = led_uv[0]
    g = ((hsv[:, :, 0] > 30) & (hsv[:, :, 0] < 90) & (hsv[:, :, 1] > 70) & (hsv[:, :, 2] > 110)).astype(np.uint8)
    nlab, lab, stats, cents = cv2.connectedComponentsWithStats(g)
    best = None
    for i in range(1, nlab):
        if stats[i, 4] < 4: continue
        dd = np.linalg.norm(cents[i] + 0.5 - lu)
        if dd < 25 and (best is None or dd < best[0]): best = (dd, cents[i] + 0.5)
    if best is not None:
        err["led"] = round(float(best[0]), 2); vec["led"] = [round(float(v), 2) for v in best[1] - lu]
    # screw
    s_uv, _ = F.project(F.KP["screw"][None], th, (H, W)); su = s_uv[0]; k_ = r["px_per_mm"]
    rr = int(max(12, 7 * k_)); xa, ya = int(su[0]) - rr, int(su[1]) - rr
    crop = cv2.medianBlur(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)[max(ya, 0):ya + 2 * rr, max(xa, 0):xa + 2 * rr], 3)
    circ = cv2.HoughCircles(crop, cv2.HOUGH_GRADIENT, dp=1, minDist=rr, param1=60, param2=12,
                            minRadius=int(2.6 * k_), maxRadius=int(5.2 * k_ + 1))
    if circ is not None:
        cxy = circ[0][0][:2] + [max(xa, 0) + 0.5, max(ya, 0) + 0.5]
        err["screw"] = round(float(np.linalg.norm(cxy - su)), 2); vec["screw"] = [round(float(v), 2) for v in cxy - su]
    e = np.array(list(err.values()))
    out[n] = dict(err_px=err, vec_px=vec, rms_px=round(float(np.sqrt((e ** 2).mean())), 2), rms_mm=round(float(np.sqrt((e ** 2).mean()) / k_), 2), sam_window_score=round(sc, 3))
    print(n, out[n], flush=True)
json.dump(out, open(sys.argv[2], "w"), indent=1)
