import sys, json, numpy as np, cv2, trimesh, time
from PIL import Image
from scipy.optimize import minimize
sys.path.insert(0, '/tmp/an16'); import fitlib as F, initcam as I
mask = np.array(Image.open('/tmp/an16/rf/g33_mask2.png')) > 127; H, W = mask.shape
roi = np.zeros((H, W), bool); roi[95:1000, 560:1480] = True; roi[0:560, 1020:1480] = False; roi[0:120, 740:1120] = False
mir = trimesh.load('/tmp/an16/val/cad_mir.ply'); erf = trimesh.load('/tmp/an16/val/cad_erf.ply')
fv = json.load(open('/tmp/an16/val/vggt_intrinsics.json'))['f_px_1920'][3][0]   # frame 33.0 s
def loss(q, sc, f=fv):
    p = np.r_[q, f]
    pred = F.render([mir, erf], F.Cam.from_params(p, W, H), W, H, sc)
    t = cv2.resize(mask.astype(np.uint8), pred.shape[::-1], interpolation=cv2.INTER_NEAREST).astype(bool)
    r = cv2.resize(roi.astype(np.uint8), pred.shape[::-1], interpolation=cv2.INTER_NEAREST).astype(bool)
    return 1 - F.iou(pred, t, r)
p0 = np.load('/tmp/an16/val/real_g33_cam.npy')
best = None
for k in (0.45, 0.5, 0.55):
    q = p0[:7].copy(); q[2] = p0[2] * k
    for sc, it in ((0.25, 1500), (0.5, 1200)):
        r = minimize(loss, q, args=(sc,), method='Nelder-Mead', options={'maxiter': it, 'xatol': 1e-3, 'fatol': 1e-8, 'adaptive': True}); q = r.x
    print('start dist x%.2f -> IoU %.4f' % (k, 1 - r.fun), np.round(q, 1).tolist())
    if best is None or r.fun < best.fun: best = r
r = minimize(loss, best.x, args=(1.0,), method='Nelder-Mead', options={'maxiter': 1200, 'xatol': 1e-3, 'fatol': 1e-8, 'adaptive': True})
p = np.r_[r.x, fv]; cam = F.Cam.from_params(p, W, H); pred = F.render([mir, erf], cam, W, H, 1.0)
iou = F.iou(pred, mask, roi); cd = F.contour_dist(pred, mask, roi)
print('f fixed %.0f: IoU %.4f contour %.1f px, camera at %s mm, dist %.0f' % (fv, iou, cd, np.round(cam.C), p[2]))
json.dump({'f_vggt': fv, 'iou': float(iou), 'contour_px': float(cd), 'params': [float(v) for v in p], 'C': [float(v) for v in cam.C]}, open('/tmp/an16/val/real_g33_fvggt.json', 'w'), indent=1)
im = np.array(Image.open('/tmp/an16/rf/g_33.png').convert('RGB')).astype(float) * 0.55; ov = pred & roi
im[ov] = im[ov] * 0.4 + np.array([0, 160, 255]) * 0.6; e = cv2.Canny(mask.astype(np.uint8) * 255, 50, 150) > 0; im[e & roi] = (255, 60, 0)
Image.fromarray(im.astype(np.uint8)).resize((W // 2, H // 2)).save('/tmp/an16/val/real_g33_fvggt.png')
