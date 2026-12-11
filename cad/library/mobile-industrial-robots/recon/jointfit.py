"""Joint multi-view silhouette fit: shared ER-FLEX module parameters, one camera per render."""
import sys, json, time, numpy as np, cv2, trimesh
from PIL import Image
from scipy.optimize import minimize
from multiprocessing import Pool
sys.path.insert(0, '/tmp/an16'); import fitlib as F
B = '/tmp/src16/pdf/brimg'  # brochure images from pdfimages (erbro in SOURCES.md), kept in /tmp
VIEWS = [
    dict(name='erspec', img='/tmp/src16/pdf/erimg/er-004.png', alpha='/tmp/src16/pdf/erimg/er-005.png', ycut=1062, excl=[(400, 1062, 640, 1262)]),
    dict(name='br001', img=f'{B}/br-001.png', alpha=f'{B}/br-002.png', ycut=820),
    dict(name='br004', img=f'{B}/br-004.png', alpha=f'{B}/br-005.png', ycut=1200),
    dict(name='br019', img=f'{B}/br-019.png', alpha=f'{B}/br-020.png', ycut=735),
    dict(name='ef250', img='/tmp/src16/img/ef-250-ur16e-front-right-split.png', ycut=945, exploded=True),
]
OBJ = ['Lt', 'Wt', 'xd0', 'xd1', 'wd', 'zdb', 'bev']
mir = trimesh.load('/tmp/an16/mir250_dfki_dec.ply')
_cache = {}
def load(v):
    if v['name'] in _cache: return _cache[v['name']]
    im = Image.open(v['img']).convert('RGBA')
    if v.get('alpha'): im.putalpha(Image.open(v['alpha']).convert('L'))
    A = np.array(im)[..., 3]; H, W = A.shape
    roi = np.zeros((H, W), bool); roi[v['ycut']:, :] = True
    for (x0, y0, x1, y1) in v.get('excl', []): roi[y0:y1, x0:x1] = False
    _cache[v['name']] = (A > 128, roi, W, H)
    return _cache[v['name']]
def tower_outline(xd0, Lt, Wt, bev, r=8.0):
    xf, w = xd0 + Lt, Wt / 2
    pts = [(xf, -w + bev), (xf, w - bev), (xf - bev, w)]
    for cx, cy, a0 in ((xd0 + r, w - r, 90), (xd0 + r, -w + r, 180)):
        for i in range(5):
            a = np.radians(a0 + 90 * i / 4); pts.append((cx + r * np.cos(a), cy + r * np.sin(a)))
    pts.append((xf - bev, -w))
    return pts
def module(o, dz=0.0):
    Lt, Wt, xd0, xd1, wd, zdb, bev = o
    return [F.rbox(xd0, xd1, -wd / 2, wd / 2, zdb + dz, 357.0 + dz, 40.0),
            F.prism(tower_outline(xd0, Lt, Wt, max(bev, 0.5)), 357.0 + dz, 836.0 + dz)]
def view_loss(cam_p, o, v, scale, ret=False):
    tgt0, roi0, W, H = load(v)
    dz = cam_p[8] if v.get('exploded') else 0.0
    cam = F.Cam.from_params(cam_p[:8], W, H)
    pred = F.render([mir] + module(o, dz), cam, W, H, scale)
    tgt = cv2.resize(tgt0.astype(np.uint8), pred.shape[::-1], interpolation=cv2.INTER_NEAREST).astype(bool)
    r = cv2.resize(roi0.astype(np.uint8), pred.shape[::-1], interpolation=cv2.INTER_NEAREST).astype(bool)
    i = F.iou(pred, tgt, r)
    if ret: return i, F.contour_dist(pred, tgt, r), pred, tgt, r
    return 1 - i
def fit_cam(args):
    cam_p, o, vi, scale, iters = args
    v = VIEWS[vi]
    r = minimize(view_loss, cam_p, args=(o, v, scale), method='Nelder-Mead', options={'maxiter': iters, 'xatol': 1e-3, 'fatol': 1e-8, 'adaptive': True})
    return r.x, r.fun
def total(o, cams, scale):
    return sum(view_loss(c, o, VIEWS[i], scale) for i, c in enumerate(cams))
if __name__ == '__main__':
    t0 = time.time()
    o = np.array([298.0, 520.0, -390.0, 388.0, 555.0, 303.0, 15.0])
    cams = []
    for v in VIEWS:
        n = v['name']
        p = np.load(f'/tmp/an16/fit_{n}.npy' if n != 'erspec' else '/tmp/an16/erspec_fit3.npy')[:8] if n != 'ef250' else np.zeros(8)
        cams.append(np.r_[p, 600.0] if v.get('exploded') else p)
    # ef250 has no independent fit yet: start from a grid search on its own
    import initcam as I
    v = VIEWS[4]; tgt, roi, W, H = load(v)
    bm = tgt.copy(); bm[:900, :] = False
    best = None
    for dz in (500.0, 650.0, 800.0):
        res = I.grid_init([mir] + module(o, dz), tgt, roi, W, H, range(0, 360, 15), range(2, 43, 8), bbox_mask=bm)
        if best is None or res[0][0] > best[0][0]: best = (res[0], dz)
    cams[4] = np.r_[best[0][1], best[1]]
    print('ef250 init', round(best[0][0], 3), np.round(cams[4], 1).tolist(), flush=True)
    with Pool(4) as pool:
        for it, (scale, iters) in enumerate([(0.25, 2500), (0.4, 2000), (0.6, 1500), (1.0, 1200)]):
            out = pool.map(fit_cam, [(c, o, i, scale, iters) for i, c in enumerate(cams)])
            cams = [x for x, _ in out]
            r = minimize(total, o, args=(cams, scale), method='Nelder-Mead', options={'maxiter': 800, 'xatol': 1e-2, 'fatol': 1e-7, 'adaptive': True})
            o = r.x
            print(f'iter {it} scale {scale}: per-view IoU', [round(1 - f, 4) for _, f in out], 'obj', dict(zip(OBJ, np.round(o, 1).tolist())), round(time.time() - t0), 's', flush=True)
    np.save('/tmp/an16/joint_obj.npy', o); np.save('/tmp/an16/joint_cams.npy', np.array([np.r_[c, 0.0] if len(c) == 8 else c for c in cams]))
    rows = []
    for i, (c, v) in enumerate(zip(cams, VIEWS)):
        iou, d, pred, tgt, rr = view_loss(c, o, v, 1.0, ret=True)
        rows.append((v['name'], round(float(iou), 4), round(float(d), 2), round(float(c[7]), 1)))
        H, W = tgt.shape
        vis = np.full((H, W, 3), 255, np.uint8); vis[tgt & rr] = (90, 160, 255); vis[pred & rr] = (vis[pred & rr] * 0.5 + np.array([200, 60, 0]) * 0.5).astype(np.uint8)
        vis[~rr] = (vis[~rr] * 0.4 + 150).astype(np.uint8); Image.fromarray(vis).save(f'/tmp/an16/joint_{v["name"]}.png')
    print('final', rows)
    print('obj', dict(zip(OBJ, np.round(o, 2).tolist())))
