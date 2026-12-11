"""S5 validation: the final CAD (MiR250 + ER-FLEX) projected into every calibrated view; IoU, contour distance,
camera refit with the CAD; deck-hole and arm-base reprojection errors. Overlays stay in /tmp/an16/val."""
import sys, json, time, numpy as np, cv2, trimesh
from PIL import Image
from scipy.optimize import minimize
from multiprocessing import Pool
sys.path.insert(0, '/tmp/an16'); import fitlib as F, jointfit as J
mir = trimesh.load('/tmp/an16/val/cad_mir.ply'); erf = trimesh.load('/tmp/an16/val/cad_erf.ply')
cams = np.load('/tmp/an16/joint_cams.npy')
def meshes(dz):
    e = erf.copy(); e.apply_translation((0, 0, dz)); return [mir, e]
def loss(p, vi, sc, ret=False):
    v = J.VIEWS[vi]; tgt0, roi0, W, H = J.load(v)
    dz = p[8] if v.get('exploded') else 0.0
    cam = F.Cam.from_params(p[:8], W, H)
    pred = F.render(meshes(dz), cam, W, H, sc)
    t = cv2.resize(tgt0.astype(np.uint8), pred.shape[::-1], interpolation=cv2.INTER_NEAREST).astype(bool)
    r = cv2.resize(roi0.astype(np.uint8), pred.shape[::-1], interpolation=cv2.INTER_NEAREST).astype(bool)
    i = F.iou(pred, t, r)
    return (i, F.contour_dist(pred, t, r), pred) if ret else 1 - i
def run(vi):
    p0 = cams[vi].copy(); v = J.VIEWS[vi]
    i0, c0, _ = loss(p0, vi, 1.0, True)
    p = p0.copy()
    for sc, it in ((0.5, 900), (1.0, 500)):
        r = minimize(loss, p, args=(vi, sc), method='Nelder-Mead', options={'maxiter': it, 'xatol': 1e-3, 'fatol': 1e-8, 'adaptive': True}); p = r.x
    i1, c1, pred = loss(p, vi, 1.0, True)
    tgt0, roi0, W, H = J.load(v)
    im = np.array(Image.open(v['img']).convert('RGB')).astype(float) * 0.55
    ov = pred & roi0; im[ov] = im[ov] * 0.4 + np.array([0, 160, 255]) * 0.6
    e = cv2.Canny(tgt0.astype(np.uint8) * 255, 50, 150) > 0; im[e & roi0] = (255, 60, 0)
    Image.fromarray(im.astype(np.uint8)).resize((W // 3, H // 3)).save(f'/tmp/an16/val/{v["name"]}_cad.png')
    return dict(view=v['name'], W=W, H=H, iou_jointcam=float(i0), contour_jointcam=float(c0), iou_refit=float(i1), contour_refit=float(c1),
                cam_refit=[float(x) for x in p], f_px=float(p[7]), cam_shift_mm=float(np.linalg.norm(F.Cam.from_params(p[:8], W, H).C - F.Cam.from_params(p0[:8], W, H).C)))
if __name__ == '__main__':
    t0 = time.time()
    with Pool(4) as pool: rows = pool.map(run, range(len(J.VIEWS)))
    for r in rows: print(r['view'], 'IoU joint-cam %.4f contour %.1f px | refit IoU %.4f contour %.1f px f %.0f shift %.0f mm' % (r['iou_jointcam'], r['contour_jointcam'], r['iou_refit'], r['contour_refit'], r['f_px'], r['cam_shift_mm']))
    # charging.png with the CAD MiR250
    im = np.array(Image.open('/tmp/src16/img/charging.png').convert('RGB')).astype(int); H, W = im.shape[:2]
    dark = cv2.morphologyEx((im.mean(2) < 110).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8)).astype(bool); dark[:, 990:] = False
    roi = np.zeros((H, W), bool); roi[240:530, 280:990] = True
    pc = np.load('/tmp/an16/charging_cam.npy')
    def lc(p, sc):
        pred = F.render([mir], F.Cam.from_params(p, W, H), W, H, sc)
        t = cv2.resize(dark.astype(np.uint8), pred.shape[::-1], interpolation=cv2.INTER_NEAREST).astype(bool)
        r = cv2.resize(roi.astype(np.uint8), pred.shape[::-1], interpolation=cv2.INTER_NEAREST).astype(bool)
        return 1 - F.iou(pred, t, r)
    i0 = 1 - lc(pc, 1.0); p = pc.copy()
    for sc, it in ((0.5, 900), (1.0, 400)):
        p = minimize(lc, p, args=(sc,), method='Nelder-Mead', options={'maxiter': it, 'xatol': 1e-3, 'fatol': 1e-8, 'adaptive': True}).x
    pred = F.render([mir], F.Cam.from_params(p, W, H), W, H, 1.0)
    i1 = F.iou(pred, dark, roi); c1 = F.contour_dist(pred, dark, roi)
    cam = F.Cam.from_params(p, W, H)
    walls = [float(cam.hit_plane(np.array([70., 460.]), np.array([0, ye, 0.]), np.array([0, 1., 0]))[0]) for ye in (445, 505, 565)]
    rows.append(dict(view='charging', W=W, H=H, iou_jointcam=float(i0), iou_refit=float(i1), contour_refit=float(c1), f_px=float(p[7]), wall_x=walls))
    print('charging IoU DFKI-cam %.4f refit %.4f contour %.1f px; wall x %s' % (i0, i1, c1, np.round(walls, 1)))
    json.dump(rows, open('/tmp/an16/val/validation.json', 'w'), indent=1)
    print('time', round(time.time() - t0))
