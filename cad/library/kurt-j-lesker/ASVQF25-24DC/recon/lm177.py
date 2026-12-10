import sys, json, importlib.util
sys.path.insert(0, "/tmp/r13/tools")
import numpy as np, cv2, math
from pfit import rot, project
BP = "/home/runner/work/autonomous-cnt-growth/autonomous-cnt-growth/cad/library/kurt-j-lesker/ASVQF25-24DC/build.py"
spec = importlib.util.spec_from_file_location("asv", BP); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
p = json.load(open("/tmp/r13/fit/fit177.json")); R = rot(p["rvec"]); t = np.array(p["tvec"]); f = p["f"]
img = cv2.imread("/tmp/r13/vid/f1/s_0177.jpg")
hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
valve = cv2.imread("/tmp/r13/vid/m177/valve.png", 0) > 0
brass = (hsv[..., 0] >= 8) & (hsv[..., 0] <= 30) & (hsv[..., 1] >= 70) & (hsv[..., 2] >= 90) & valve
brass = cv2.morphologyEx(brass.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
n, lab, st, cen = cv2.connectedComponentsWithStats(brass)
blobs = [(cen[i], st[i, 4]) for i in range(1, n) if st[i, 4] > 300]
print("brass blobs:", [(c.round(0).tolist(), a) for c, a in blobs])
z_top = m.BODY_Z1 + m.BONNET_T + m.SCREW["head_h"]
P = np.array([[m.BONNET_SCREW_R * math.cos(math.radians(30 + 60 * k)), m.BONNET_SCREW_R * math.sin(math.radians(30 + 60 * k)), z_top] for k in range(6)])
uv, _ = project(P, f, R, t, 960, 540)
err = []
for q in uv:
    d = [np.hypot(*(q - c)) for c, a in blobs]
    if d: err.append(min(d))
print("model screw tops px:", uv.round(0).tolist())
print("nearest brass blob per screw, px:", np.round(err, 1).tolist(), "rms %.1f" % np.sqrt(np.mean(np.square(err))))
# fitted screw circle radius from the blobs, with the camera: back-project onto the plane z = z_top
K = np.array([[f, 0, 960], [0, f, 540], [0, 0, 1.0]])
n_ = R @ np.array([0, 0, 1.0]); p0 = R @ np.array([0, 0, z_top]) + t
rad = []
for c, a in blobs:
    ray = np.linalg.solve(K, np.array([c[0], c[1], 1.0]))
    s = (n_ @ p0) / (n_ @ ray); X = s * ray
    Xm = R.T @ (X - t); rad.append(np.hypot(Xm[0], Xm[1]))
print("blob radii from the axis on the screw-top plane, mm:", np.round(rad, 2).tolist(), "mean %.2f" % np.mean(rad))
print("--- windowed search around each projected screw (90 px window, looser brass threshold)")
loose = (hsv[..., 0] >= 5) & (hsv[..., 0] <= 35) & (hsv[..., 1] >= 45) & (hsv[..., 2] >= 70)
err2 = []; found = []
for q in uv:
    x0, y0 = int(q[0]) - 45, int(q[1]) - 45
    w = loose[max(0, y0):y0 + 90, max(0, x0):x0 + 90].astype(np.uint8)
    w = cv2.morphologyEx(w, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n2, lab2, st2, cen2 = cv2.connectedComponentsWithStats(w)
    if n2 <= 1:
        err2.append(np.nan); continue
    k = 1 + int(np.argmax(st2[1:, 4]))
    c = cen2[k] + [max(0, x0), max(0, y0)]
    found.append(c); err2.append(float(np.hypot(*(q - c))))
print("per screw error px:", np.round(err2, 1).tolist(), "rms %.1f (n %d)" % (np.sqrt(np.nanmean(np.square(err2))), np.sum(~np.isnan(err2))))
