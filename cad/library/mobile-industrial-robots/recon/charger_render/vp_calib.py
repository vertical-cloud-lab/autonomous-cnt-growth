"""Calibrate the MiR Charge 48V product render (charger-48v.png, 2000 x 1287) from three vanishing points of
line segments (LSD), then locate the camera from the body's known corners. Charger frame: +x out of the wall,
+y right when facing the unit, +z up; origin on the floor at the center of the back face."""
import json, sys, numpy as np, cv2
from PIL import Image
S = {int(r[0]): r[1:5] for r in np.load('/tmp/an16/chg/lsd_segs.npy')}
G = {'y': [0, 1, 3, 12, 13, 19, 25, 4, 5, 6, 22, 43],
     'x': [21, 24, 7, 8, 9, 10, 16, 11, 20, 41, 37],
     'z': [2, 40, 42, 14, 15, 17, 27, 31, 33, 35, 46]}
W, H = 2000, 1287
def hline(s):
    p, q = np.array([s[0], s[1], 1.0]), np.array([s[2], s[3], 1.0]); l = np.cross(p, q); return l / np.linalg.norm(l[:2])
def vp(ids, w=None):
    L = np.array([hline(S[i]) for i in ids]); ln = np.array([np.hypot(S[i][2] - S[i][0], S[i][3] - S[i][1]) for i in ids])
    A = L * np.sqrt(ln)[:, None]
    _, _, Vt = np.linalg.svd(A); v = Vt[-1]; return v / v[2], L, ln
def resid(v, ids):  # angle (deg) between each segment and the line from its midpoint to the VP
    out = []
    for i in ids:
        x0, y0, x1, y1 = S[i]; m = np.array([(x0 + x1) / 2, (y0 + y1) / 2]); d = np.array([x1 - x0, y1 - y0])
        e = v[:2] - m; c = abs(np.dot(d, e)) / np.linalg.norm(d) / np.linalg.norm(e); out.append(np.degrees(np.arccos(min(1, c))))
    return np.array(out)
V = {}
for k, ids in G.items():
    v, L, ln = vp(ids); r = resid(v, ids); V[k] = v
    print(k, 'VP', np.round(v[:2], 1), 'resid deg', np.round(r, 2))
# principal point: orthocenter of the VP triangle; focal from pairs
vx, vy, vz = (V[k][:2] for k in 'xyz')
def ortho(a, b, c):
    # solve (p - a).(b - c) = 0, (p - b).(a - c) = 0
    A = np.array([b - c, a - c]); rhs = np.array([np.dot(a, b - c), np.dot(b, a - c)]); return np.linalg.solve(A, rhs)
pp = ortho(vx, vy, vz)
print('orthocenter (free principal point)', np.round(pp, 1), 'image center', (W / 2, H / 2))
for name, c in (('center', np.array([W / 2, H / 2])), ('ortho', pp)):
    fs = [np.sqrt(max(0, -np.dot(a - c, b - c))) for a, b in ((vx, vy), (vx, vz), (vy, vz))]
    print(name, 'f from (x,y),(x,z),(y,z):', np.round(fs, 1))
json.dump({k: V[k][:2].tolist() for k in V} | {'pp_ortho': pp.tolist()}, open('/tmp/an16/chg/vps.json', 'w'), indent=1)
