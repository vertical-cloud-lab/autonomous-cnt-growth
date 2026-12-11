#!/usr/bin/env python3
# Usage: python transfer_lines.py FRAME [FRAME ...]  (frames as PNG under /tmp/yt/bgJf/clips/V1/; output /tmp/work/v1/v1_ann.json)
"""Transfer the reference line annotations of V1 frame f04762 to other frames: SIFT homography on the
instrument (x < 700), warp each reference segment, pick the LSD segment of similar angle nearest to it."""
import sys, json, numpy as np, cv2
REF = "04762"
ref = {  # model edge: [u0, v0, u1, v1, sigma]
    "L2R-L3R": [397.8, 316.6, 641.9, -0.3, 1.5], "T2R-T3R": [434.7, 328.1, 684.3, -0.4, 1.5],
    "L1R-L2R": [450.5, 960.5, 399.2, 314.3, 1.5], "T1R-T2R": [482.2, 919.2, 435.6, 327.9, 1.5],
    "winTR-winBR": [217.7, 372.9, 231.6, 522.0, 1.5], "winTL-winTR": [0.5, 348.2, 214.5, 369.6, 1.5],
    "winBL-winBR": [161.9, 513.0, 46.7, 493.1, 2.0], "cFLt-cFRt": [175.7, 887.8, 467.6, 988.4, 2.0],
    "L1L-L1R": [304.1, 911.4, 468.0, 983.6, 2.0], "T1R-T6R": [603.7, 885.0, 482.6, 920.2, 2.0],
    "L1R-L6R": [471.8, 953.0, 580.0, 922.9, 2.0], "cFRb-cFRt": [447.0, 1078.3, 442.3, 1000.7, 2.0],
}
def load(fr):
    return cv2.imread(f"/tmp/yt/bgJf/clips/V1/f{fr}.png")
def segs(img):
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    s = np.asarray(cv2.createLineSegmentDetector(cv2.LSD_REFINE_ADV).detect(g)[0]).reshape(-1, 4)
    return s[np.hypot(s[:, 2] - s[:, 0], s[:, 3] - s[:, 1]) > 40]
def isect(a, b):
    p, r = np.array(a[:2]), np.array(a[2:4]) - np.array(a[:2]); q, s = np.array(b[:2]), np.array(b[2:4]) - np.array(b[:2])
    c2 = lambda u, v: u[0] * v[1] - u[1] * v[0]
    t = c2(q - p, s) / c2(r, s); return (p + t * r).round(2).tolist()
out = {}
A = load(REF); sift = cv2.SIFT_create(6000)
mask = np.zeros(A.shape[:2], np.uint8); mask[:, :700] = 255
ka, da = sift.detectAndCompute(cv2.cvtColor(A, cv2.COLOR_BGR2GRAY), mask)
for fr in sys.argv[1:]:
    B = load(fr)
    if fr == REF:
        lines = {k: v for k, v in ref.items()}
    else:
        mb = np.zeros(B.shape[:2], np.uint8); mb[:, :900] = 255
        kb, db = sift.detectAndCompute(cv2.cvtColor(B, cv2.COLOR_BGR2GRAY), mb)
        m = [x for x, y in cv2.BFMatcher().knnMatch(da, db, k=2) if x.distance < 0.7 * y.distance]
        pa = np.float32([ka[x.queryIdx].pt for x in m]); pb = np.float32([kb[x.trainIdx].pt for x in m])
        H, inl = cv2.findHomography(pa, pb, cv2.RANSAC, 4.0)
        S = segs(B); lines = {}
        for k, v in ref.items():
            w = cv2.perspectiveTransform(np.float32([[v[:2], v[2:4]]]), H)[0]
            ang = np.arctan2(w[1, 1] - w[0, 1], w[1, 0] - w[0, 0])
            best = None
            for s in S:
                a2 = np.arctan2(s[3] - s[1], s[2] - s[0])
                da_ = abs((a2 - ang + np.pi / 2) % np.pi - np.pi / 2)
                if da_ > np.radians(3):
                    continue
                mid = (s[:2] + s[2:]) / 2; d = w[1] - w[0]; nrm = np.array([-d[1], d[0]]) / np.linalg.norm(d)
                dist = abs((mid - w[0]) @ nrm)
                tpar = (mid - w[0]) @ d / (d @ d)
                if dist > 12 or tpar < -0.2 or tpar > 1.2:
                    continue
                L = np.hypot(*(s[2:] - s[:2]))
                if best is None or dist - 0.02 * L < best[0]:
                    best = (dist - 0.02 * L, s, L)
            if best is not None and best[2] > 0.3 * np.hypot(*(w[1] - w[0])):
                lines[k] = [round(float(t), 1) for t in best[1]] + [v[4]]
    pts = {}
    if "T1R-T2R" in lines and "T2R-T3R" in lines: pts["T2R"] = isect(lines["T1R-T2R"], lines["T2R-T3R"]) + [2.0]
    if "L1R-L2R" in lines and "L2R-L3R" in lines: pts["L2R"] = isect(lines["L1R-L2R"], lines["L2R-L3R"]) + [2.0]
    if "winTL-winTR" in lines and "winTR-winBR" in lines: pts["winTR"] = isect(lines["winTL-winTR"], lines["winTR-winBR"]) + [2.0]
    if "winBL-winBR" in lines and "winTR-winBR" in lines: pts["winBR"] = isect(lines["winBL-winBR"], lines["winTR-winBR"]) + [2.5]
    if "T1R-T2R" in lines and "T1R-T6R" in lines: pts["T1R"] = isect(lines["T1R-T2R"], lines["T1R-T6R"]) + [2.5]
    out["f" + fr] = {"lines": lines, "points": pts}
    print(fr, len(lines), sorted(set(ref) - set(lines)), pts)
json.dump(out, open("/tmp/work/v1/v1_ann.json", "w"), indent=1)
