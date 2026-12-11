import sys, json, numpy as np, cv2, trimesh, time
from PIL import Image
from scipy.optimize import minimize
sys.path.insert(0, '/tmp/an16'); import fitlib as F
t0 = time.time()
mask = np.array(Image.open('/tmp/an16/rf/g33_mask2.png')) > 127; H, W = mask.shape
roi = np.zeros((H, W), bool); roi[95:1000, 560:1480] = True; roi[0:560, 1020:1480] = False; roi[0:120, 740:1120] = False
mir = trimesh.load('/tmp/an16/val/cad_mir.ply')
deck = F.rbox(-389.8, 390.1, -275.9, 275.9, 303.0, 357.0, 40.0)
def tower(Lt, Wt, x0=-389.8, bev=14.9, z0=357.0, z1=836.0):
    x1 = x0 + Lt; hw = Wt / 2
    return F.prism([(x0, -hw), (x1 - bev, -hw), (x1, -hw + bev), (x1, hw - bev), (x1 - bev, hw), (x0, hw)], z0, z1)
p0 = np.load('/tmp/an16/val/real_g33_cam.npy')
def loss(q, sc):
    cam = F.Cam.from_params(q[:8], W, H)
    pred = F.render([mir, deck, tower(q[8], q[9])], cam, W, H, sc)
    t = cv2.resize(mask.astype(np.uint8), pred.shape[::-1], interpolation=cv2.INTER_NEAREST).astype(bool)
    r = cv2.resize(roi.astype(np.uint8), pred.shape[::-1], interpolation=cv2.INTER_NEAREST).astype(bool)
    return 1 - F.iou(pred, t, r)
q = np.r_[p0, 297.5, 520.7]
for sc, it in ((0.5, 2500), (1.0, 1500)):
    r = minimize(loss, q, args=(sc,), method='Nelder-Mead', options={'maxiter': it, 'xatol': 1e-3, 'fatol': 1e-8, 'adaptive': True}); q = r.x
    print('scale', sc, 'IoU', round(1 - r.fun, 4), 'Lt', round(q[8], 1), 'Wt', round(q[9], 1), round(time.time() - t0))
# profile: IoU vs Lt with the camera refit lightly (scale 0.5) to get a spread
prof = []
for Lt in (277.5, 287.5, 297.5, 307.5, 317.5):
    qq = q.copy(); qq[8] = Lt
    f = lambda z: loss(np.r_[z[:8], Lt, z[8]], 0.5)
    rr = minimize(f, np.r_[qq[:8], qq[9]], method='Nelder-Mead', options={'maxiter': 900, 'xatol': 1e-3, 'fatol': 1e-8, 'adaptive': True})
    prof.append((Lt, round(1 - rr.fun, 5))); print('  Lt', Lt, 'IoU', round(1 - rr.fun, 5))
json.dump({'Lt': float(q[8]), 'Wt': float(q[9]), 'iou': float(1 - r.fun), 'cam': [float(v) for v in q[:8]], 'profile': prof}, open('/tmp/an16/val/real_g33_lt.json', 'w'), indent=1)
