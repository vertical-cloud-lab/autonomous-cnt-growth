"""Hidden depths by edge alignment at the calibrated cameras.

For a feature edge at an unknown depth d below the visible face (a circle or the U-notch outline), project
its visible part for d in a range and score how well it lies on the photo's edges: the mean of the image
gradient along the projected curve's normal. The peak gives d. A point at depth d is visible only if its
ray to the camera passes through the opening above it (checked at the face plane and, for the notch, at the
plate's lower plane). Controls with known depth: the notch plate's lower edge (T = 0.080 in., drawing; fit
0.079 +- 0.003 in. from the end frame) and the rim itself (d = 0).
Usage: depthscan.py <out.json> [views...]"""
import sys, os, json, glob
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tapemask import tape_mask
import importlib.util
ROOT = '/tmp/recon'
spec = importlib.util.spec_from_file_location('g', __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', 'build.py'))
g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
IN = 25.4
cams = json.load(open(f'{ROOT}/views/cams.json'))
OUT = sys.argv[1]; VIEWS = sys.argv[2:] or list(cams)
DS = np.round(np.arange(0.0, 0.2401, 0.002), 4)


def circle(xc, yc, r, n=720):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return np.c_[xc + r * np.cos(a), yc + r * np.sin(a)]


def u_outline(n=720):
    """U-notch outline in the plane: semicircle about (X_NOTCH, 0) toward -x, straight sides to x = L."""
    r = g.NOTCH_W / 2
    a = np.linspace(np.pi / 2, 3 * np.pi / 2, n // 2)
    arc = np.c_[g.X_NOTCH + r * np.cos(a), r * np.sin(a)]
    xs = np.linspace(g.X_NOTCH, g.L - 0.01, n // 4)
    return np.r_[arc, np.c_[xs, np.full_like(xs, -r)], np.c_[xs, np.full_like(xs, r)]]


def in_cb(x, y):
    return (x - g.X_BOLT) ** 2 + y ** 2 < (g.CB_D / 2 - 0.004) ** 2


def in_notch(x, y):
    r = g.NOTCH_W / 2 - 0.004
    return ((x >= g.X_NOTCH) & (np.abs(y) < r)) | ((x - g.X_NOTCH) ** 2 + y ** 2 < r ** 2)


def in_set(x, y, ys):
    return (x - g.X_BOLT) ** 2 + (y - ys) ** 2 < (g.SET_D / 2 - 0.003) ** 2


FEATURES = {
    # name: (outline in plane, opening test(s) [(plane depth, test)], note)
    'cb_floor_hole': (circle(g.X_BOLT, 0, g.CLR_D / 2), [(0.0, in_cb)], 'clearance hole edge on the counterbore floor'),
    'cb_floor_wall': (circle(g.X_BOLT, 0, g.CB_D / 2 - 0.001), [(0.0, in_cb)], 'counterbore wall-floor junction'),
    'notch_plate_lower': (u_outline(), [(0.0, in_notch)], 'notch wall lower edge (control: T)'),
    'load_hole_rim': (circle(g.X_LOAD, 0, g.TAP_D / 2), [(0.0, in_notch), (g.T, in_notch)], 'tapped load hole rim on the free block'),
    'set_top_ym': (circle(g.X_BOLT, -g.SET_Y, g.SET_D / 2 - 0.002), [(0.0, lambda x, y: in_set(x, y, -g.SET_Y))], 'set screw face edge'),
    'set_top_yp': (circle(g.X_BOLT, g.SET_Y, g.SET_D / 2 - 0.002), [(0.0, lambda x, y: in_set(x, y, g.SET_Y))], 'set screw face edge'),
}
SKIP = {'i01': ('load_hole_rim',), 'i03': ('load_hole_rim',), 'i47': ('set_top_ym', 'set_top_yp')}

res = {}
for vid in VIEWS:
    cam = cams[vid]
    R, _ = cv2.Rodrigues(np.array(cam['rvec'], float)); t = np.array(cam['tvec'], float)
    top = R[2, 2] < 0
    if not top:
        continue                                   # bottom view: no counterbore; skip
    C = -R.T @ t                                   # camera center in the model frame (mm)
    path = glob.glob(f'{ROOT}/src/img/{vid}.*')[0]
    im = cv2.imread(path, cv2.IMREAD_GRAYSCALE).astype(np.float32)
    sig = 1.0 if cam['f'] / t[2] < 20 else 1.5
    gim = cv2.GaussianBlur(im, (0, 0), sig)
    gx = cv2.Sobel(gim, cv2.CV_32F, 1, 0, ksize=3) / 8; gy = cv2.Sobel(gim, cv2.CV_32F, 0, 1, ksize=3) / 8
    ign = tape_mask(path) > 0 if vid in ('i02', 'i04') else np.zeros(im.shape, bool)
    Hh, Ww = im.shape
    out = {}
    for name, (pl, opens, note) in FEATURES.items():
        if name in SKIP.get(vid, ()):
            continue
        scores, nvis = [], []
        for d in DS:
            zf = (g.H - d) * IN
            P = np.c_[pl * IN, np.full(len(pl), zf)]
            vis = np.ones(len(P), bool)
            for dz, test in opens:
                if d <= dz + 1e-9:
                    continue
                zp = (g.H - dz) * IN
                lam = (zp - P[:, 2]) / (C[2] - P[:, 2])
                Q = P + lam[:, None] * (C - P)
                vis &= test(Q[:, 0] / IN, Q[:, 1] / IN)
            Pc = P @ R.T + t
            u = cam['f'] * Pc[:, 0] / Pc[:, 2] + cam['cx']; v = cam['f'] * Pc[:, 1] / Pc[:, 2] + cam['cy']
            du = np.roll(u, -1) - np.roll(u, 1); dv = np.roll(v, -1) - np.roll(v, 1)
            nn = np.hypot(du, dv) + 1e-9; nx, ny = dv / nn, -du / nn
            ok = vis & (u > 2) & (u < Ww - 3) & (v > 2) & (v < Hh - 3)
            if name == 'notch_plate_lower':
                ok &= (np.arange(len(P)) > 0)      # keep all; ends of the straight sides are at x = L - 0.01
            ui, vi = u[ok].astype(np.float32), v[ok].astype(np.float32)
            if ok.sum() < 20:
                scores.append(np.nan); nvis.append(int(ok.sum())); continue
            ig = cv2.remap(ign.astype(np.float32), ui[:, None], vi[:, None], cv2.INTER_NEAREST)[:, 0] > 0
            sgx = cv2.remap(gx, ui[:, None], vi[:, None], cv2.INTER_LINEAR)[:, 0]
            sgy = cv2.remap(gy, ui[:, None], vi[:, None], cv2.INTER_LINEAR)[:, 0]
            sc = np.abs(sgx * nx[ok] + sgy * ny[ok])[~ig]
            scores.append(float(np.mean(sc)) if len(sc) > 20 else np.nan); nvis.append(int((~ig).sum()))
        scores = np.array(scores)
        okd = np.isfinite(scores) & (DS >= 0.02)
        if okd.sum() < 5:
            continue
        i = int(np.nanargmax(np.where(okd, scores, -np.inf)))
        # sub-step peak by a parabola; peak contrast against the scan's median
        dpk = DS[i]
        if 0 < i < len(DS) - 1 and np.isfinite(scores[i - 1]) and np.isfinite(scores[i + 1]):
            a, b, c = scores[i - 1], scores[i], scores[i + 1]
            den = a - 2 * b + c
            if den < 0:
                dpk = DS[i] + 0.5 * (a - c) / den * (DS[1] - DS[0])
        contrast = float(scores[i] / np.nanmedian(scores[okd]))
        # second-best separated peak, for ambiguity
        s2 = np.where(okd & (np.abs(DS - DS[i]) > 0.02), scores, -np.inf); j = int(np.argmax(s2))
        Zc = float((R @ np.r_[pl[0] * IN, (g.H - dpk) * IN] + t)[2]); px_per_in = cam['f'] / Zc * IN
        out[name] = dict(note=note, d_peak_in=round(float(dpk), 4), contrast=round(contrast, 3), n_vis=nvis[i],
                         second_d_in=float(DS[j]), second_ratio=round(float(scores[j] / scores[i]), 3),
                         px_per_in=round(px_per_in, 1), scan=[None if not np.isfinite(s) else round(float(s), 3) for s in scores])
    res[vid] = out
    print(vid, ' '.join(f"{k}={v['d_peak_in']:.3f}(c{v['contrast']:.2f},n{v['n_vis']},2nd {v['second_d_in']:.3f}@{v['second_ratio']:.2f})" for k, v in out.items()), flush=True)
json.dump(dict(ds_in=DS.tolist(), views=res), open(OUT, 'w'))
