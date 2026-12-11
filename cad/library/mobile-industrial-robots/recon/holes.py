import sys, numpy as np, cv2
from PIL import Image
sys.path.insert(0, '/tmp/an16'); import fitlib as F
from jointfit import tower_outline
o = np.load('/tmp/an16/joint_obj.npy'); cams = np.load('/tmp/an16/joint_cams.npy')
Lt, Wt, xd0, xd1, wd, zdb, bev = o
cam = F.Cam.from_params(cams[0][:8], 1680, 2240)
img = np.array(Image.open('/tmp/src16/er-004_comp.png').convert('L')).astype(np.float32)
# deck top region: deck outline at z=357, shrunk 12 mm, minus the tower footprint grown 12 mm
deck = np.array(F.rrect(xd0 + 12, xd1 - 12, -wd / 2 + 12, wd / 2 - 12, 28))
uvd, _ = cam.project(np.c_[deck, np.full(len(deck), 357.0)])
m = np.zeros(img.shape, np.uint8); cv2.fillPoly(m, [np.round(uvd).astype(np.int32)], 1)
tw = np.array([(xd0 - 20, -Wt / 2 - 12), (xd0 + Lt + 12, -Wt / 2 - 12), (xd0 + Lt + 12, Wt / 2 + 12), (xd0 - 20, Wt / 2 + 12)])
uvt, _ = cam.project(np.c_[tw, np.full(4, 357.0)]); cv2.fillPoly(m, [np.round(uvt).astype(np.int32)], 0)
# also mask the arm/tool region
m[1062:1262, 400:640] = 0
# blob detection: dark small spots relative to local background
bgd = cv2.GaussianBlur(img, (0, 0), 4.0)
dog = bgd - img
cand = (dog > 6) & (m > 0)
n, lab, stats, cent = cv2.connectedComponentsWithStats(cand.astype(np.uint8))
pts = []
for i in range(1, n):
    a = stats[i, cv2.CC_STAT_AREA]
    if 2 <= a <= 60:
        w = dog[lab == i]; ys, xs = np.where(lab == i)
        pts.append(((xs * w).sum() / w.sum(), (ys * w).sum() / w.sum(), a))
pts = np.array(pts); print('blobs', len(pts))
XY = np.array([cam.hit_plane((u, v), (0, 0, 357.0), (0, 0, 1))[:2] for u, v, _ in pts])
np.save('/tmp/an16/deck_holes_xy.npy', XY)
# lattice: pairwise differences, histogram of dx where |dy| small and of dy where |dx| small
D = XY[:, None, :] - XY[None, :, :]
dx = D[..., 0][(np.abs(D[..., 1]) < 10) & (D[..., 0] > 20)]; dy = D[..., 1][(np.abs(D[..., 0]) < 10) & (D[..., 1] > 20)]
for nm, d in [('dx (same row)', dx), ('dy (same column)', dy)]:
    h, e = np.histogram(d, bins=np.arange(20, 420, 5))
    top = np.argsort(-h)[:6]
    print(nm, [(int(e[k] + 2.5), int(h[k])) for k in sorted(top)])
vis = cv2.cvtColor(img.astype(np.uint8), cv2.COLOR_GRAY2RGB)
for u, v, _ in pts: cv2.circle(vis, (int(round(u)), int(round(v))), 5, (255, 0, 0), 1)
cv2.polylines(vis, [np.round(uvd).astype(np.int32)], True, (0, 200, 0), 1)
Image.fromarray(vis[1450:1800, 150:1150]).save('/tmp/an16/deck_holes.png')
for p in XY[np.argsort(XY[:, 0])]: pass
print(np.round(XY[np.lexsort((XY[:, 1], np.round(XY[:, 0] / 20)))], 1)[:80].tolist())
