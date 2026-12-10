"""Silhouette check of the MiR Charge 48V model against MiR's product render (charger-48v.png, 2000 x 1287).

Target: SAM 2.1 (hiera-small, CPU) mask of the unit from a box prompt around it plus five points on the body and
plate and two on the floor shadow, union the copper contact strips (SAM leaves them out), holes filled. Camera:
focal length, principal point and rotation fixed by the three vanishing points (vp_calib.py, 'ortho' solution);
only the camera center is fitted, then (as a sensitivity check) the rotation too. Models:
  idec      build.py with IDEC_ENVELOPE applied (237 x 622 x 287, plate to 487), tessellated from CadQuery
  free      a box model whose proportions are fitted to the silhouette with the width held at 622 (scale anchor):
            height, body front-face depth, body bottom, plate tip, plate width and center
  model     the committed build.py (the 'free' proportions, rounded), tessellated from CadQuery (camera refitted)
(build.py now uses the 'free' proportions, rounded; 'idec' applies its IDEC_ENVELOPE overrides.)
Writes sil_fit.json next to this script; overlays go to /tmp/an16/sil (third-party image, not committed).
Run with /tmp/cadvenv/bin/python (CadQuery, trimesh, OpenCV, SciPy); the SAM mask comes from /tmp/visvenv
(see make_mask below).
"""
import json, math, sys, time, importlib.util
import numpy as np, cv2, trimesh
from scipy import ndimage as ndi
from scipy.optimize import minimize
from scipy.spatial.transform import Rotation
HERE = '/tmp/wt16/cad/library/mobile-industrial-robots/recon/'
sys.path.insert(0, HERE)
import fitlib as fl
IMG = '/tmp/src16/img/charger-48v.png'
OUT = '/tmp/an16/sil/'
W_IMG, H_IMG = 2000, 1287


def target_mask():
    """SAM mask (made by make_mask in /tmp/visvenv) union copper strips, holes filled."""
    from PIL import Image
    m = np.array(Image.open('/tmp/an16/chg/chg_mask1.png')) > 0
    rgb = np.array(Image.open(IMG).convert('RGB')); hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    cu = (hsv[..., 0] >= 5) & (hsv[..., 0] <= 25) & (hsv[..., 1] > 70) & (hsv[..., 2] > 120)
    n, lab, st, _ = cv2.connectedComponentsWithStats(cu.astype(np.uint8), 8)
    cu = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 800])
    t = ndi.binary_fill_holes(m | cu)
    t = ndi.binary_opening(t, iterations=2)
    return t


def load_build():
    s = importlib.util.spec_from_file_location('chg_build', HERE + '../mir-charge-48v/build.py')
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


def cq_mesh(overrides=None, tol=0.5):
    b = load_build()
    if overrides:
        b.K.update(overrides)
    vs, fs, off = [], [], 0
    for sol in b.build().vals():
        v, f = sol.tessellate(tol, 0.3)
        vs.append(np.array([(p.x, p.y, p.z) for p in v])); fs.append(np.array(f) + off); off += len(v)
    return trimesh.Trimesh(np.vstack(vs), np.vstack(fs), process=False), dict(b.K)


def box_model(p):
    """Box model in the charger frame: body (x 4..D, y +/-W/2, z bh..H), left foot, plate base, plate with front ramp."""
    W, H, D, bh, tip, pw, py = p['W'], p['H'], p['D'], p['bh'], p['tip'], p['pw'], p['py']
    pt, ramp = p.get('pt', 22.0), p.get('ramp', 85.0)
    ms = [fl.box(4.0, D, -W / 2, W / 2, bh, H),
          fl.box(0.0, D - p.get('foot_setback', 15.0), p['foot_y0'], p['foot_y1'], 0.0, bh),          # left foot
          fl.box(0.0, D, py - pw / 2 - 20.0, min(W / 2, py + pw / 2 + 20.0), 0.0, bh)]               # plate base
    prof = [(D, 0.0), (tip, 0.0), (tip - ramp, pt), (D, pt)]                                       # plate side profile (x, z)
    V = []; y0, y1 = py - pw / 2, py + pw / 2
    for y in (y0, y1):
        V += [(x, y, z) for x, z in prof]
    V = np.array(V); F = [(0, 1, 2), (0, 2, 3), (4, 6, 5), (4, 7, 6)]
    for i in range(4):
        j = (i + 1) % 4; F += [(i, j, 4 + j), (i, 4 + j, 4 + i)]
    ms.append(trimesh.Trimesh(V, np.array(F), process=False))
    return ms


def cam_from(C, R, Kf):
    return fl.Cam(Kf[0, 0], Kf[0, 2], Kf[1, 2], C, R)


def score(meshes, cam, tgt, scale):
    pred = fl.render(meshes, cam, W_IMG, H_IMG, scale)
    return 1.0 - fl.iou(pred, tgt)


def fit_camera(meshes, C0, R0, Kf, tgts, free_rot=False, iters=(600, 400)):
    """Nelder-Mead on the camera center (mm), optionally plus a rotation vector (deg) applied to R0."""
    def unpack(x):
        C = C0 + x[:3]
        R = R0 if not free_rot else Rotation.from_rotvec(np.radians(x[3:6])).as_matrix() @ R0
        return C, R
    x = np.zeros(6 if free_rot else 3)
    for (scale, tgt), it, step in zip(tgts, iters, (40.0, 8.0)):
        f = lambda x: score(meshes, cam_from(*unpack(x), Kf), tgt, scale)
        simp = np.vstack([x] + [x + np.eye(len(x))[i] * (step if i < 3 else step / 40.0) for i in range(len(x))])
        r = minimize(f, x, method='Nelder-Mead', options=dict(maxiter=it, xatol=0.05, fatol=1e-6, adaptive=True, initial_simplex=simp))
        x = r.x
    return unpack(x)


def metrics(meshes, cam, tgt):
    pred = fl.render(meshes, cam, W_IMG, H_IMG, 1.0)
    return dict(iou=round(float(fl.iou(pred, tgt)), 4), contour_px=round(float(fl.contour_dist(pred, tgt)), 2),
                pred_px=int(pred.sum()), target_px=int(tgt.sum()),
                extra_px=int((pred & ~tgt).sum()), missed_px=int((tgt & ~pred).sum())), pred


def overlay(pred, tgt, name):
    from PIL import Image
    rgb = np.array(Image.open(IMG).convert('RGB')).astype(float) * 0.6 + 100
    rgb[pred & tgt] = [120, 200, 120]; rgb[pred & ~tgt] = [230, 60, 60]; rgb[tgt & ~pred] = [60, 90, 230]
    Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).resize((1000, 644)).save(OUT + name)


if __name__ == '__main__':
    t0 = time.time()
    cams = json.load(open('/tmp/an16/chg/cams.json'))
    Kf, R0, Cc = np.array(cams['ortho']['K']), np.array(cams['ortho']['R']), np.array(cams['ortho']['C'], float)
    tgt = target_mask()
    t4 = cv2.resize(tgt.astype(np.uint8), (round(W_IMG / 4), round(H_IMG / 4)), interpolation=cv2.INTER_AREA) > 0
    t2 = cv2.resize(tgt.astype(np.uint8), (round(W_IMG / 2), round(H_IMG / 2)), interpolation=cv2.INTER_AREA) > 0
    tg = [(0.25, t4), (0.5, t2)]
    out = dict(what=__doc__.strip().split('\n')[0], image=IMG.split('/')[-1], image_size=[W_IMG, H_IMG],
               intrinsics=dict(f=round(float(Kf[0, 0]), 1), pp=[round(float(Kf[0, 2]), 1), round(float(Kf[1, 2]), 1)], source='vanishing points (vp_calib.py, ortho)'),
               target=dict(pixels=int(tgt.sum()), sam='facebook/sam2.1-hiera-small, box [480, 95, 1700, 1200], 5 positive and 2 negative points, mask 1 of 3 (score 0.965), plus copper strips, holes filled'))
    res = {}
    # 1. committed model (IDEC envelope)
    mi, Ki = cq_mesh(load_build().IDEC_ENVELOPE)
    # initial camera: scale the stored center so the model's bbox height in the image matches the target's
    rows = np.where(tgt.any(1))[0]; th = rows[-1] - rows[0]
    best = None
    for s in np.linspace(0.6, 2.0, 15):
        C = Cc * s
        pred = fl.render([mi], cam_from(C, R0, Kf), W_IMG, H_IMG, 0.25)
        sc = 1 - fl.iou(pred, t4)
        if best is None or sc < best[0]: best = (sc, C)
    C0 = best[1]
    for name, free_rot in (('idec_R_fixed', False), ('idec_R_free', True)):
        C, R = fit_camera([mi], C0, R0, Kf, tg, free_rot=free_rot)
        cam = cam_from(C, R, Kf); m, pred = metrics([mi], cam, tgt)
        m['camera_center_mm'] = [round(float(v), 1) for v in C]
        m['rotation_change_deg'] = round(float(np.degrees(Rotation.from_matrix(R @ R0.T).magnitude())), 2)
        res[name] = m; overlay(pred, tgt, name + '.png'); print(name, m, round(time.time() - t0, 1), flush=True)
    # 2. free proportions (box model), width 622
    base = dict(W=622.0, foot_y0=-226.0, foot_y1=-192.0)
    names = ['H', 'D', 'bh', 'tip', 'pw', 'py']
    x0 = np.array([345.0, 178.0, 40.0, 487.0, 230.0, 165.0])
    def unpackp(x):
        p = dict(base); p.update(dict(zip(names, x[3:]))); return C0 + x[:3], p
    def fp(x, scale, t):
        C, p = unpackp(x)
        if p['D'] < 60 or p['tip'] < p['D'] + 50 or p['bh'] < 0 or p['pw'] < 60: return 1.0
        return score(box_model(p), cam_from(C, R0, Kf), t, scale)
    x = np.r_[np.zeros(3), x0]
    # start the camera for this scale with a quick center-only fit
    Cs, _ = fit_camera(box_model(unpackp(x)[1]), C0, R0, Kf, tg[:1], iters=(400,))
    x[:3] = Cs - C0
    for (scale, t), it, step in zip(tg, (2500, 1500), (1.0, 0.3)):
        st = np.r_[np.full(3, 30.0), 15.0, 10.0, 5.0, 15.0, 10.0, 10.0] * step
        simp = np.vstack([x] + [x + np.eye(len(x))[i] * st[i] for i in range(len(x))])
        r = minimize(lambda x: fp(x, scale, t), x, method='Nelder-Mead', options=dict(maxiter=it, xatol=0.05, fatol=1e-6, adaptive=True, initial_simplex=simp))
        x = r.x; print("free", scale, round(1 - r.fun, 4), np.round(x[3:], 1), round(time.time() - t0, 1), flush=True)
    C, p = unpackp(x)
    m, pred = metrics(box_model(p), cam_from(C, R0, Kf), tgt)
    m['camera_center_mm'] = [round(float(v), 1) for v in C]
    m['fitted'] = {k: round(float(p[k]), 1) for k in names}; m['held'] = dict(W=622.0, plate_thickness=22.0, front_ramp=85.0, left_foot_y=[-226.0, -192.0])
    res['free_box_R_fixed'] = m; overlay(pred, tgt, 'free_box.png'); print('free_box', m, flush=True)
    # box model at the IDEC values, to show the box model and the CadQuery model agree
    pI = dict(W=622.0, H=287.0, D=237.0, bh=20.0, tip=487.0, pw=198.0, py=194.0, foot_y0=-301.0, foot_y1=-151.0, foot_setback=0.0)
    C, R = fit_camera(box_model(pI), C0, R0, Kf, tg)
    m, pred = metrics(box_model(pI), cam_from(C, R, Kf), tgt); m['camera_center_mm'] = [round(float(v), 1) for v in C]
    res['idec_box_R_fixed'] = m; print('idec_box', m, flush=True)
    # 3. the committed build.py
    mf, Km = cq_mesh()
    for name, free_rot in (('model_R_fixed', False), ('model_R_free', True)):
        C, R = fit_camera([mf], unpackp(x)[0], R0, Kf, tg, free_rot=free_rot)
        cam = cam_from(C, R, Kf); m, pred = metrics([mf], cam, tgt)
        m['camera_center_mm'] = [round(float(v), 1) for v in C]
        m['rotation_change_deg'] = round(float(np.degrees(Rotation.from_matrix(R @ R0.T).magnitude())), 2)
        m['model'] = {k: Km[k] for k in ('width', 'height', 'body_depth', 'base_h', 'plate_total', 'plate_w', 'plate_y', 'plate_ramp')}
        res[name] = m; overlay(pred, tgt, name + '.png'); print(name, m, round(time.time() - t0, 1), flush=True)
    out['results'] = res; out['runtime_s'] = round(time.time() - t0, 1)
    json.dump(out, open(HERE + 'charger_render/sil_fit.json', 'w'), indent=1)
    print('done', out['runtime_s'])
