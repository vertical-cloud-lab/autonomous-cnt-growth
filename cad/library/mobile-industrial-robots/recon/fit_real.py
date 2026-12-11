"""Fit a camera to the SAM 2 mask of the real ER-FLEX frame (unboxing video 0:33) with the reconstructed CAD."""
import sys, json, numpy as np, cv2, trimesh, time
from PIL import Image
from scipy.optimize import minimize
sys.path.insert(0, '/tmp/an16'); import fitlib as F, initcam as I
t0 = time.time()
mask = np.array(Image.open('/tmp/an16/rf/g33_mask2.png')) > 127; H, W = mask.shape
roi = np.zeros((H, W), bool); roi[95:1000, 560:1480] = True
roi[0:560, 1020:1480] = False      # the UR arm and its cable
roi[0:120, 740:1120] = False       # the UR base on the tower top
mir = trimesh.load('/tmp/an16/val/cad_mir.ply'); erf = trimesh.load('/tmp/an16/val/cad_erf.ply')
meshes = [mir, erf]
tgt = mask.copy()
res = I.grid_init(meshes, tgt, roi, W, H, range(0, 360, 15), (-8, -3, 2, 7, 12), dist=3500.0, scale=0.25, bbox_mask=tgt & roi)
print('grid top', [(round(r[0], 3), round(r[1][0]), round(r[1][1])) for r in res[:5]], round(time.time() - t0))
def loss(p, sc):
    pred = F.render(meshes, F.Cam.from_params(p, W, H), W, H, sc)
    t = cv2.resize(tgt.astype(np.uint8), pred.shape[::-1], interpolation=cv2.INTER_NEAREST).astype(bool)
    r = cv2.resize(roi.astype(np.uint8), pred.shape[::-1], interpolation=cv2.INTER_NEAREST).astype(bool)
    return 1 - F.iou(pred, t, r)
best = None
for r0 in res[:4]:
    p = r0[1]
    for sc in (0.25, 0.5):
        r = minimize(loss, p, args=(sc,), method='Nelder-Mead', options={'maxiter': 1800, 'xatol': 1e-3, 'fatol': 1e-7, 'adaptive': True}); p = r.x
    print(' start', round(r0[0], 3), '->', round(1 - r.fun, 4), np.round(p, 1).tolist())
    if best is None or r.fun < best.fun: best = r
best = minimize(loss, best.x, args=(1.0,), method='Nelder-Mead', options={'maxiter': 1500, 'xatol': 1e-3, 'fatol': 1e-8, 'adaptive': True})
p = best.x; cam = F.Cam.from_params(p, W, H)
pred = F.render(meshes, cam, W, H, 1.0)
iou = F.iou(pred, tgt, roi); cd = F.contour_dist(pred, tgt, roi)
print('final IoU', round(iou, 4), 'contour px', cd, 'params', np.round(p, 2).tolist(), round(time.time() - t0))
np.save('/tmp/an16/val/real_g33_cam.npy', p)
im = np.array(Image.open('/tmp/an16/rf/g33.png' if False else '/tmp/an16/rf/g_33.png').convert('RGB')).astype(float)
vis = im * 0.55; ov = pred & roi
vis[ov] = vis[ov] * 0.4 + np.array([0, 160, 255]) * 0.6
e = cv2.Canny(tgt.astype(np.uint8) * 255, 50, 150) > 0; vis[e & roi] = (255, 60, 0)
x0, y0 = 560, 95; cv2.rectangle(vis, (560, 95), (1480, 1000), (255, 255, 0), 2)
Image.fromarray(vis.astype(np.uint8)).resize((W // 2, H // 2)).save('/tmp/an16/val/real_g33_fit.png')
json.dump({'iou': float(iou), 'contour_px': float(cd) if not isinstance(cd, tuple) else [float(v) for v in cd], 'params': [float(v) for v in p], 'W': W, 'H': H}, open('/tmp/an16/val/real_g33_fit.json', 'w'), indent=1)
