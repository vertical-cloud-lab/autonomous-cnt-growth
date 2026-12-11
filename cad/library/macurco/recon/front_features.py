import json, numpy as np, cv2
im = cv2.imread("/tmp/work/front_rect_t007.233.png"); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
rh = np.load("/tmp/work/rect_house_t007.233.npy"); rw = np.load("/tmp/work/rect_win_t007.233.npy")
XL, XR, YT = 552, 1325, 614; H = 1143; YB = YT + H; XC = (XL + XR) / 2; YC = (YT + YB) / 2
mm = lambda px: px * 0.1
def rel(x, y): return round(float(mm(x - XC)), 2), round(float(mm(YC - y)), 2)      # +x right, +y up (front view)
out = {"housing_px": dict(XL=XL, XR=XR, YT=YT, YB=YB), "W_mm": float(mm(XR - XL)), "H_mm": float(mm(H))}
wy, wx = np.where(rw); out["window"] = dict(x0=rel(wx.min(), 0)[0], x1=rel(wx.max(), 0)[0], y1=rel(0, wy.min())[1], y0=rel(0, wy.max())[1])
cnt, _ = cv2.findContours(rw.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cnt, key=cv2.contourArea)
A = cv2.contourArea(c); w, h = wx.max() - wx.min(), wy.max() - wy.min(); r = np.sqrt((w * h - A) / (4 - np.pi)); out["window"]["corner_r"] = round(float(mm(r)), 2)
# screw: dark circle near the window bottom center
roi = g[1080:1260, 840:1040]; cir = cv2.HoughCircles(cv2.GaussianBlur(roi, (5, 5), 1.5), cv2.HOUGH_GRADIENT, 1, 50, param1=80, param2=25, minRadius=25, maxRadius=60)
if cir is not None:
    x, y, r = cir[0][0]; out["screw"] = dict(center=rel(840 + x, 1080 + y), r=round(float(mm(r)), 2))
# dark blobs (slots, grille) inside the housing mask, outside the window
dark = ((g < 60) & rh & ~cv2.dilate(rw.astype(np.uint8), np.ones((15, 15), np.uint8)).astype(bool)).astype(np.uint8)
dark = cv2.morphologyEx(dark, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
n, lab, st, cen = cv2.connectedComponentsWithStats(dark)
blobs = []
for i in range(1, n):
    x, y, w, h, a = st[i]
    if a < 300: continue
    cx, cy = cen[i]; blobs.append(dict(c=rel(cx, cy), w=round(float(mm(w)), 2), h=round(float(mm(h)), 2), area_mm2=round(float(a) * 0.01, 1), bbox_px=[int(x), int(y), int(w), int(h)]))
blobs.sort(key=lambda b: (b["c"][0] > -20, b["c"][1]))
out["dark_blobs"] = blobs
json.dump(out, open("/tmp/work/front_features.json", "w"), indent=1)
print("W %.1f H %.1f; window" % (out["W_mm"], out["H_mm"]), out["window"], "screw", out.get("screw"))
for b in blobs: print(b["c"], "w", b["w"], "h", b["h"], "area", b["area_mm2"])
ov = im.copy(); ov[dark > 0] = (0, 0, 255)
cv2.rectangle(ov, (XL, YT), (XR, YB), (255, 0, 255), 2); cv2.line(ov, (int(XC), YT), (int(XC), YB), (255, 0, 255), 1); cv2.line(ov, (XL, int(YC)), (XR, int(YC)), (255, 0, 255), 1)
cv2.imwrite("/tmp/work/front_features_ov.jpg", cv2.resize(ov[500:1850, 450:1430], (588, 810)))
