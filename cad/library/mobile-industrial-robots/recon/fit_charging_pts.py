"""Docked render: silhouette + the two near-side caster axle points (scale along the robot), then the wall."""
import sys, json, numpy as np, cv2, trimesh
from PIL import Image
from scipy.optimize import minimize
sys.path.insert(0, '/tmp/an16'); import fitlib as F
im = np.array(Image.open('/tmp/src16/img/charging.png').convert('RGB')).astype(int); H, W = im.shape[:2]
dark = cv2.morphologyEx((im.mean(2) < 110).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8)).astype(bool); dark[:, 990:] = False
roi = np.zeros((H, W), bool); roi[240:530, 280:990] = True
uv_obs = np.array([[417.3, 541.0], [955.7, 537.7]])
res = {}
for mname, path in (('cad', '/tmp/an16/val/cad_mir.ply'), ('dfki', '/tmp/an16/mir250_dfki_dec.ply')):
    m = trimesh.load(path)
    for trail in (-38.2, 38.2):   # casters trailing behind their pivots (drove in forward) or ahead (reversed)
        X = np.array([[303.7 + trail, 204.0, 62.5], [-296.0 + trail, 204.0, 62.5]])
        def loss(p, sc):
            cam = F.Cam.from_params(p, W, H)
            pred = F.render([m], cam, W, H, sc)
            t = cv2.resize(dark.astype(np.uint8), pred.shape[::-1], interpolation=cv2.INTER_NEAREST).astype(bool)
            r = cv2.resize(roi.astype(np.uint8), pred.shape[::-1], interpolation=cv2.INTER_NEAREST).astype(bool)
            uv, _ = cam.project(X)
            return (1 - F.iou(pred, t, r)) + 0.0005 * ((uv - uv_obs) ** 2).sum(1).mean()
        p = np.load('/tmp/an16/charging_cam.npy')
        for sc, it in ((0.5, 1500), (1.0, 700)):
            p = minimize(loss, p, args=(sc,), method='Nelder-Mead', options={'maxiter': it, 'xatol': 1e-3, 'fatol': 1e-9, 'adaptive': True}).x
        cam = F.Cam.from_params(p, W, H); pred = F.render([m], cam, W, H, 1.0)
        uv, _ = cam.project(X); err = np.linalg.norm(uv - uv_obs, axis=1)
        walls = [float(cam.hit_plane(np.array([70., 460.]), np.array([0, ye, 0.]), np.array([0, 1., 0]))[0]) for ye in (445, 505, 565)]
        key = f'{mname} trail {"back" if trail < 0 else "ahead"}'
        res[key] = dict(iou=float(F.iou(pred, dark, roi)), axle_px=[float(e) for e in err], f=float(p[7]), C=[float(v) for v in cam.C], wall_x=walls)
        print(key, 'IoU %.4f' % res[key]['iou'], 'axle px', np.round(err, 1), 'f %.0f' % p[7], 'C', np.round(cam.C), 'wall', np.round(walls, 1))
json.dump(res, open('/tmp/an16/val/charging_points.json', 'w'), indent=1)
