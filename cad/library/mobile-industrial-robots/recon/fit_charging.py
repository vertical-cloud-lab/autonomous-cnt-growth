import sys, numpy as np, cv2, trimesh, time
from PIL import Image
from scipy.optimize import minimize
sys.path.insert(0, '/tmp/an16'); import fitlib as F, initcam as I
im = np.array(Image.open('/tmp/src16/img/charging.png').convert('RGB')).astype(int); H, W = im.shape[:2]
dark = (im.mean(2) < 110).astype(np.uint8)
dark = cv2.morphologyEx(dark, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8)).astype(bool)
roi = np.zeros((H, W), bool); roi[240:530, 280:990] = True
mir = trimesh.load('/tmp/an16/mir250_dfki_dec.ply')
tgt = dark.copy(); tgt[:, 990:] = False
res = I.grid_init([mir], tgt, roi, W, H, range(60, 121, 5), range(0, 21, 4), dist=4000.0, scale=0.3, bbox_mask=tgt & roi)
print('grid', [(round(r[0], 3), r[1][0], r[1][1]) for r in res[:3]])
def loss(p, sc):
    pred = F.render([mir], F.Cam.from_params(p, W, H), W, H, sc)
    t = cv2.resize(tgt.astype(np.uint8), pred.shape[::-1], interpolation=cv2.INTER_NEAREST).astype(bool)
    r = cv2.resize(roi.astype(np.uint8), pred.shape[::-1], interpolation=cv2.INTER_NEAREST).astype(bool)
    return 1 - F.iou(pred, t, r)
best = None
for r0 in res[:3]:
    p = r0[1]
    for sc in (0.3, 0.6):
        r = minimize(loss, p, args=(sc,), method='Nelder-Mead', options={'maxiter': 2500, 'xatol': 1e-3, 'fatol': 1e-7, 'adaptive': True}); p = r.x
    if best is None or r.fun < best.fun: best = r
best = minimize(loss, best.x, args=(1.0,), method='Nelder-Mead', options={'maxiter': 2000, 'xatol': 1e-3, 'fatol': 1e-8, 'adaptive': True})
print('IoU', round(1 - best.fun, 4), np.round(best.x, 2).tolist())
np.save('/tmp/an16/charging_cam.npy', best.x)
cam = F.Cam.from_params(best.x, W, H)
pred = F.render([mir], cam, W, H, 1.0)
vis = (im * 0.6).astype(np.uint8); vis[pred & roi] = (vis[pred & roi] * 0.4 + np.array([0, 150, 255]) * 0.6).astype(np.uint8)
cv2.rectangle(vis, (280, 240), (990, 530), (255, 255, 0), 2)
Image.fromarray(vis).resize((W // 2, H // 2)).save('/tmp/an16/charging_fit.png')
