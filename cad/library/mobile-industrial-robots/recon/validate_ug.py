"""MiR250 CAD vs MiR's to-scale user-guide views (Figs 19.1 side, 19.3 front): orthographic IoU, no camera."""
import json, numpy as np, cv2, trimesh
from PIL import Image
m = trimesh.load('/tmp/an16/val/cad_mir.ply'); d = trimesh.load('/tmp/an16/mir250_dfki_full.ply')
def ortho(mesh, axes, s, origin_px, size, flip_u):
    """Rasterize the mesh projected on two axes; s px/mm; origin_px = pixel of the model origin."""
    H, W = size; out = np.zeros((H, W), np.uint8)
    V = mesh.vertices[:, axes].copy()
    u = origin_px[0] + (-1 if flip_u else 1) * V[:, 0] * s[0]; v = origin_px[1] - V[:, 1] * s[1]
    P = np.round(np.stack([u, v], 1) * 4).astype(np.int32)
    for t in mesh.faces: cv2.fillConvexPoly(out, P[t], 1, cv2.LINE_8, 2)
    return out.astype(bool)
def target(path, z300_py, floor_py, x_rng):
    im = np.array(Image.open(path).convert('RGB')).astype(int)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    dark = (im.mean(2) < 150) & (b - r < 40)
    dark = cv2.morphologyEx(dark.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    dark = cv2.morphologyEx(dark, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)).astype(bool)
    roi = np.zeros_like(dark); roi[z300_py - 6:floor_py - 1, x_rng[0]:x_rng[1]] = True   # robot band, above the floor line
    return dark, roi, im
res = {}
cases = {
 'side (Fig 19.1)': dict(path='/tmp/src16/pdf/ugimg/p170-000.png', axes=[0, 2], s=(288 / 800, 650 / 1800), origin=(262.0, 688.0), flip=True, z300=579, floor=688, xr=(112, 412)),
 'front (Fig 19.3)': dict(path='/tmp/src16/pdf/ugimg/p172-000.png', axes=[1, 2], s=(105 / 290, 108 / 300), origin=(245.0, 670.0), flip=False, z300=562, floor=670, xr=(134, 356)),
}
for name, c in cases.items():
    tgt, roi, im = target(c['path'], c['z300'], c['floor'], c['xr'])
    H, W = tgt.shape
    best = None
    for mesh_name, mesh in (('cad', m), ('dfki', d)):
        base = None
        for du in np.arange(-3, 3.01, 0.5):
            for dv in np.arange(-3, 3.01, 0.5):
                pred = ortho(mesh, c['axes'], c['s'], (c['origin'][0] + du, c['origin'][1] + dv), (H, W), c['flip'])
                i = (pred & tgt & roi).sum() / max(((pred | tgt) & roi).sum(), 1)
                if du == 0 and dv == 0: base = i
                if best is None or i > best[0]: best = (i, du, dv, pred)
        res[f'{name} {mesh_name}'] = dict(iou_registered=float(base), iou_best_shift=float(best[0]), shift_px=[float(best[1]), float(best[2])])
        if mesh_name == 'cad':
            vis = (im * 0.6).astype(np.uint8); o = best[3] & roi; vis[o] = (vis[o] * 0.4 + np.array([0, 150, 255]) * 0.6).astype(np.uint8)
            e = cv2.Canny(tgt.astype(np.uint8) * 255, 50, 150) > 0; vis[e & roi] = (255, 60, 0)
            Image.fromarray(vis).resize((W * 2, H * 2), Image.NEAREST).save(f'/tmp/an16/val/ug_{name.split()[0]}_cad.png')
        best = None
for k, v in res.items(): print(k, v)
json.dump(res, open('/tmp/an16/val/validation_ug.json', 'w'), indent=1)
