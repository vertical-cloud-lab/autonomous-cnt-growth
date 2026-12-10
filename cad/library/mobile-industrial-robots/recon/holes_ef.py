import sys, numpy as np, cv2
from PIL import Image
sys.path.insert(0, '/tmp/an16'); import fitlib as F
o = np.load('/tmp/an16/joint_obj.npy'); cams = np.load('/tmp/an16/joint_cams.npy')
Lt, Wt, xd0, xd1, wd, zdb, bev = o
c = cams[4]; cam = F.Cam.from_params(c[:8], 1680, 2240); dz = c[8]
print('ef250 cam', np.round(c, 1).tolist())
im = Image.open('/tmp/src16/img/ef-250-ur16e-front-right-split.png').convert('RGBA'); bg = Image.new('RGBA', im.size, (255, 255, 255, 255)); bg.alpha_composite(im)
img = np.array(bg.convert('L')).astype(np.float32)
zt = 357.0 + dz
deck = np.array(F.rrect(xd0 + 10, xd1 - 10, -wd / 2 + 10, wd / 2 - 10, 30))
uvd, _ = cam.project(np.c_[deck, np.full(len(deck), zt)])
m = np.zeros(img.shape, np.uint8); cv2.fillPoly(m, [np.round(uvd).astype(np.int32)], 1)
tw = np.array([(xd0 - 20, -Wt / 2 - 15), (xd0 + Lt + 15, -Wt / 2 - 15), (xd0 + Lt + 15, Wt / 2 + 15), (xd0 - 20, Wt / 2 + 15)])
uvt, _ = cam.project(np.c_[tw, np.full(4, zt)]); cv2.fillPoly(m, [np.round(uvt).astype(np.int32)], 0)
bgd = cv2.GaussianBlur(img, (0, 0), 4.0); dog = bgd - img
cand = (dog > 5) & (m > 0)
n, lab, stats, cent = cv2.connectedComponentsWithStats(cand.astype(np.uint8))
pts = [cent[i] for i in range(1, n) if 2 <= stats[i, cv2.CC_STAT_AREA] <= 80]
pts = np.array(pts); print('blobs', len(pts))
XY = np.array([cam.hit_plane(p, (0, 0, zt), (0, 0, 1))[:2] for p in pts])
np.save('/tmp/an16/deck_holes_ef.npy', XY)
D = XY[:, None, :] - XY[None, :, :]
for nm, d in [('dx', D[..., 0][(np.abs(D[..., 1]) < 12) & (D[..., 0] > 20)]), ('dy', D[..., 1][(np.abs(D[..., 0]) < 12) & (D[..., 1] > 20)])]:
    h, e = np.histogram(d, bins=np.arange(20, 520, 5)); top = np.argsort(-h)[:6]
    print(nm, [(int(e[k] + 2.5), int(h[k])) for k in sorted(top)])
print(np.round(XY[np.lexsort((XY[:, 1], np.round(XY[:, 0] / 25)))], 0).astype(int).tolist())
vis = cv2.cvtColor(img.astype(np.uint8), cv2.COLOR_GRAY2RGB)
for p in pts: cv2.circle(vis, (int(round(p[0])), int(round(p[1]))), 6, (255, 0, 0), 2)
cv2.polylines(vis, [np.round(uvd).astype(np.int32)], True, (0, 200, 0), 1)
Image.fromarray(vis[1300:1520, 500:1340]).save('/tmp/an16/deck_holes_ef.png')
