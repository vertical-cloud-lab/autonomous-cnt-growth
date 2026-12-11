"""Depth Anything V2 against the calibrated cameras: hidden depths from relative depth.

For each calibrated view: render the model's depth and face labels at the fitted camera (z-buffer),
run Depth Anything V2 on a crop around the cell, fit the network's disparity D on the top face with an
affine function of (u, v) (the inverse depth of a plane is affine in pixel coordinates, and the
network's output is disparity up to scale and shift), and read the drop R = D_plane - D on the
recessed floors. The load seat inside the U-notch is 0.080 in. below the top (drawing, fit 0.079), so
it calibrates the unknown scale; the counterbore floor and the set-screw tops are read against it.
In oblique views the scale also follows from the top face's own depth gradient (D = s/Z + t), which
gives an independent check that the notch comes out at 0.080 in.
Usage: da2_depth.py <model-id> <out.json> [views...]
"""
import sys, os, json, glob, time
import numpy as np, cv2, torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tapemask import tape_mask
from transformers import AutoImageProcessor, AutoModelForDepthEstimation

ROOT = '/tmp/recon'
MID, OUT = sys.argv[1], sys.argv[2]
cams = json.load(open(f'{ROOT}/views/cams.json'))
VIEWS = sys.argv[3:] or list(cams)
M = np.load(f'{ROOT}/da2/mesh_lab.npz')
V, F, LAB = M['V'], M['F'], M['L']
zH, zN, zC = float(M['zH']), float(M['zN']), float(M['zC'])
IN = 25.4
D_NOTCH, D_CB = (zH - zN) / IN, (zH - zC) / IN   # 0.090 (plate + gap), 0.120 in the model
SKIP = {'i47': ('set',), 'i01': ('notch',), 'i03': ('notch',)}   # ball plugs; load stem in the notch
torch.set_num_threads(os.cpu_count())
proc = AutoImageProcessor.from_pretrained(MID)
net = AutoModelForDepthEstimation.from_pretrained(MID).eval()


def raster(cam, W, H):
    R, _ = cv2.Rodrigues(np.array(cam['rvec'], float))
    Xc = V @ R.T + np.array(cam['tvec'], float)
    Z = Xc[:, 2]; iz = 1.0 / Z
    u = cam['f'] * Xc[:, 0] / Z + cam['cx']; v = cam['f'] * Xc[:, 1] / Z + cam['cy']
    zb = np.full((H, W), np.inf); lb = np.full((H, W), -1, np.int16)
    for t, (a, b, c) in enumerate(F):
        xs, ys = u[[a, b, c]], v[[a, b, c]]
        x0, x1 = max(int(np.floor(xs.min())), 0), min(int(np.ceil(xs.max())), W - 1)
        y0, y1 = max(int(np.floor(ys.min())), 0), min(int(np.ceil(ys.max())), H - 1)
        if x1 < x0 or y1 < y0:
            continue
        d = (ys[1] - ys[2]) * (xs[0] - xs[2]) + (xs[2] - xs[1]) * (ys[0] - ys[2])
        if abs(d) < 1e-12:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1, dtype=float), np.arange(y0, y1 + 1, dtype=float))
        w0 = ((ys[1] - ys[2]) * (gx - xs[2]) + (xs[2] - xs[1]) * (gy - ys[2])) / d
        w1 = ((ys[2] - ys[0]) * (gx - xs[2]) + (xs[0] - xs[2]) * (gy - ys[2])) / d
        w2 = 1 - w0 - w1
        m = (w0 >= -1e-9) & (w1 >= -1e-9) & (w2 >= -1e-9)
        if not m.any():
            continue
        zz = 1.0 / (w0 * iz[a] + w1 * iz[b] + w2 * iz[c])
        sub, sl = zb[y0:y1 + 1, x0:x1 + 1], lb[y0:y1 + 1, x0:x1 + 1]
        upd = m & (zz < sub)
        sub[upd] = zz[upd]; sl[upd] = LAB[t]
    return zb, lb, R


def plane_Z(cam, R, zp, W, H):
    """Camera-frame depth of the model plane z = zp along every pixel's ray."""
    n = R[:, 2]; p = R @ np.array([0, 0, zp]) + np.array(cam['tvec'], float)
    gx, gy = np.meshgrid(np.arange(W, dtype=float), np.arange(H, dtype=float))
    den = n[0] * (gx - cam['cx']) / cam['f'] + n[1] * (gy - cam['cy']) / cam['f'] + n[2]
    return (n @ p) / den


def run_net(rgb, box, long_side):
    x0, y0, x1, y1 = box
    crop = rgb[y0:y1, x0:x1]
    h, w = crop.shape[:2]; s = long_side / max(h, w)
    th, tw = max(14, int(round(h * s / 14)) * 14), max(14, int(round(w * s / 14)) * 14)
    inp = proc(images=crop, return_tensors='pt', size={'height': th, 'width': tw},
               keep_aspect_ratio=False, do_resize=True)
    with torch.no_grad():
        pd = net(**inp).predicted_depth            # (1, th, tw), relative disparity
    pd = torch.nn.functional.interpolate(pd[:, None], size=(h, w), mode='bicubic', align_corners=False)[0, 0]
    return pd.numpy().astype(np.float64)


def irls_plane(gx, gy, d, it=6):
    A = np.c_[gx, gy, np.ones_like(gx)]
    w = np.ones_like(d)
    for _ in range(it):
        c, *_ = np.linalg.lstsq(A * w[:, None], d * w, rcond=None)
        r = d - A @ c; sc = 1.4826 * np.median(np.abs(r)) + 1e-12
        w = 1.0 / np.maximum(1.0, np.abs(r) / (2.0 * sc))
    return c, sc


res = {}
for vid in VIEWS:
    t0 = time.time()
    cam = cams[vid]
    path = glob.glob(f'{ROOT}/src/img/{vid}.*')[0]
    bgr = cv2.imread(path); H, W = bgr.shape[:2]
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    zb, lb, R = raster(cam, W, H)
    ys, xs = np.nonzero(lb >= 0)
    bw, bh = xs.max() - xs.min(), ys.max() - ys.min(); mg = int(0.25 * max(bw, bh))
    box = (max(xs.min() - mg, 0), max(ys.min() - mg, 0), min(xs.max() + mg, W), min(ys.max() + mg, H))
    ign = tape_mask(path) > 0 if vid in ('i02', 'i04') else np.zeros((H, W), bool)
    out = {'model': MID, 'crop': [int(b) for b in box]}
    for long_side in (518, 1036):
        D = np.full((H, W), np.nan)
        D[box[1]:box[3], box[0]:box[2]] = run_net(rgb, box, long_side)
        top_side = R[2, 2] < 0
        zP, sg = (zH, -1.0) if top_side else (0.0, 1.0)
        labs = (1, 2, 3, 4) if top_side else (5, 6, None, 7)
        ZT = plane_Z(cam, R, zP, W, H)
        Zd = plane_Z(cam, R, zP + sg * 0.1 * IN, W, H)
        perin = (1.0 / ZT - 1.0 / Zd) / 0.1                 # drop in 1/Z per inch of recess, per pixel
        k3 = np.ones((3, 3), np.uint8)
        px_mm = cam['f'] / float(np.median(zb[lb == labs[0]]))   # pixels per mm on the visible face
        e_top = max(2, int(round(0.5 * px_mm)))            # keep 0.5 mm off every edge
        e_fl = max(1, int(round(0.15 * px_mm)))
        top = cv2.erode((lb == labs[0]).astype(np.uint8), k3, iterations=e_top) > 0
        top &= ~ign
        gy_, gx_ = np.nonzero(top)
        c, sc = irls_plane(gx_.astype(float), gy_.astype(float), D[gy_, gx_])
        gx, gy = np.meshgrid(np.arange(W, dtype=float), np.arange(H, dtype=float))
        Rm = (c[0] * gx + c[1] * gy + c[2]) - D             # drop below the face's plane (network units)
        row = {'side': 'top' if top_side else 'bottom', 'px_per_mm': round(px_mm, 2), 'face_px': int(top.sum()),
               'face_resid_mad': float(sc)}
        iz_top = 1.0 / ZT[top]; span = float(iz_top.max() / iz_top.min() - 1)
        A = np.c_[iz_top, np.ones_like(iz_top)]
        s_top = float(np.linalg.lstsq(A, D[top], rcond=None)[0][0])
        row['face_1overZ_span'] = round(span, 4); row['s_face'] = s_top
        floors = {}
        skip = SKIP.get(vid, ())
        for lab, name in zip(labs[1:], ('notch', 'cb', 'set')):
            if lab is None or name in skip:
                floors[name] = None; continue
            m = cv2.erode((lb == lab).astype(np.uint8), k3, iterations=e_fl) > 0
            m &= ~ign & np.isfinite(D)
            if m.sum() < 15:
                floors[name] = None; continue
            floors[name] = dict(n=int(m.sum()), R=float(np.median(Rm[m])), perin=float(np.median(perin[m])),
                                R_q=[float(np.percentile(Rm[m], 25)), float(np.percentile(Rm[m], 75))])
            floors[name]['s_depth'] = floors[name]['R'] / floors[name]['perin']   # scale x depth (in.)
        row['floors'] = floors
        fN = floors.get('notch')
        if fN and fN['R'] > 0:
            s_n = fN['s_depth'] / D_NOTCH
            row['s_notch'] = s_n
            for nm in ('cb', 'set'):
                if floors.get(nm):
                    row[f'{nm}_depth_in'] = floors[nm]['s_depth'] / s_n
        if span > 0.01:
            for nm in ('notch', 'cb', 'set'):
                if floors.get(nm):
                    row[f'{nm}_depth_from_face_gradient_in'] = floors[nm]['s_depth'] / s_top
        out[str(long_side)] = row
        # profiles across the counterbore and across the load hole, perpendicular to the body axis
        prof = {}
        for name, x_in in (('cb', 0.175), ('notch', 1.225)):
            ys_in = np.linspace(-0.30, 0.30, 121)
            P = np.c_[np.full_like(ys_in, x_in * IN), ys_in * IN, np.full_like(ys_in, zP)]
            Pc = P @ R.T + np.array(cam['tvec'], float)
            uu = cam['f'] * Pc[:, 0] / Pc[:, 2] + cam['cx']; vv = cam['f'] * Pc[:, 1] / Pc[:, 2] + cam['cy']
            ok = (uu >= 0) & (uu < W - 1) & (vv >= 0) & (vv < H - 1)
            rv = np.full(len(ys_in), np.nan)
            rv[ok] = cv2.remap(Rm.astype(np.float32), uu[ok].astype(np.float32)[:, None], vv[ok].astype(np.float32)[:, None], cv2.INTER_LINEAR)[:, 0]
            dv = np.full(len(ys_in), np.nan)
            dv[ok] = cv2.remap(perin.astype(np.float32), uu[ok].astype(np.float32)[:, None], vv[ok].astype(np.float32)[:, None], cv2.INTER_LINEAR)[:, 0]
            prof[name] = dict(y_in=ys_in.round(4).tolist(), R=[None if not np.isfinite(a) else float(a) for a in rv],
                              perin=[None if not np.isfinite(a) else float(a) for a in dv])
        out[f'profiles_{long_side}'] = prof
    out['seconds'] = round(time.time() - t0, 1)
    res[vid] = out
    r5, r10 = out['518'], out['1036']
    f3 = lambda r, k: round(r.get(k, np.nan), 3)
    print(vid, r5['side'], f"{out['seconds']}s", 'px/mm', r5['px_per_mm'], 'span', r5['face_1overZ_span'],
          '| 518: cb', f3(r5, 'cb_depth_in'), 'set', f3(r5, 'set_depth_in'), 'notch_g', f3(r5, 'notch_depth_from_face_gradient_in'),
          'cb_g', f3(r5, 'cb_depth_from_face_gradient_in'),
          '| 1036: cb', f3(r10, 'cb_depth_in'), 'set', f3(r10, 'set_depth_in'), 'notch_g', f3(r10, 'notch_depth_from_face_gradient_in'),
          'cb_g', f3(r10, 'cb_depth_from_face_gradient_in'), flush=True)
    json.dump(res, open(OUT, 'w'))
