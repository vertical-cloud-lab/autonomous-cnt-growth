"""Model-edge to image-edge (chamfer) alignment of the GSO model in a photo.

The model's visible edges (box, load-end window, U-notches, holes, set screws, pin holes, cable exit) are
sampled in 3D, projected through the camera, and scored on the distance transform of the photo's Canny
edges. Camera parameters (f, principal point, pose, optional k1) are refined by robust least squares."""
from __future__ import annotations
import numpy as np, cv2
from scipy.optimize import least_squares
import camfit

IN = 25.4

def model_edges(g, step=0.4):
    """List of (points Nx3, face normals tuple) for edge polylines. A polyline is visible when any of its
    faces faces the camera."""
    L, W, H, T = g.L * IN, g.W * IN, g.H * IN, g.T * IN
    nx0, nx1, ny0, ny1, nz0, nz1 = (-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, -1), (0, 0, 1)
    out = []
    def seg(a, b, normals):
        a, b = np.array(a, float), np.array(b, float)
        n = max(2, int(np.linalg.norm(b - a) / step))
        out.append((np.linspace(a, b, n), normals))
    def circ(c, r, axis, normals, a0=0, a1=2 * np.pi):
        n = max(8, int(abs(a1 - a0) * r / step))
        t = np.linspace(a0, a1, n)
        if axis == 'z': p = np.stack([c[0] + r * np.cos(t), c[1] + r * np.sin(t), np.full(n, c[2])], 1)
        else: p = np.stack([np.full(n, c[0]), c[1] + r * np.cos(t), c[2] + r * np.sin(t)], 1)
        out.append((p, normals))
    hw = W / 2; nw = g.NOTCH_W * IN / 2; xl = g.X_LOAD * IN; xb = g.X_BOLT * IN
    pz = getattr(g, "PIN_Z", g.H / 2) * IN
    # box edges (top and bottom load-end edges interrupted by the notches)
    seg((0, -hw, 0), (L, -hw, 0), (ny0, nz0)); seg((0, hw, 0), (L, hw, 0), (ny1, nz0))
    seg((0, -hw, H), (L, -hw, H), (ny0, nz1)); seg((0, hw, H), (L, hw, H), (ny1, nz1))
    seg((0, -hw, 0), (0, hw, 0), (nx0, nz0)); seg((0, -hw, H), (0, hw, H), (nx0, nz1))
    for z, nz in ((0, nz0), (H, nz1)):
        seg((L, -hw, z), (L, -nw, z), (nx1, nz)); seg((L, nw, z), (L, hw, z), (nx1, nz))
    for y, ny in ((-hw, ny0), (hw, ny1)):
        seg((0, y, 0), (0, y, H), (nx0, ny)); seg((L, y, 0), (L, y, H), (nx1, ny))
    # U-notch outlines on the top and bottom faces, and their walls' edges on the end face
    for z, nz in ((H, nz1), (0, nz0)):
        seg((xl, -nw, z), (L, -nw, z), (nz,)); seg((xl, nw, z), (L, nw, z), (nz,))
        circ((xl, 0, z), nw, 'z', (nz,), np.pi / 2, 3 * np.pi / 2)
    for z0, z1 in ((H - T, H), (0, T)):
        seg((L, -nw, z0), (L, -nw, z1), (nx1,)); seg((L, nw, z0), (L, nw, z1), (nx1,))
    # load-end window (housing walls) and the inner block outline
    yi = hw - T; gp = g.GAP * IN
    for (a, b) in (((L, -yi, T), (L, -nw, T)), ((L, nw, T), (L, yi, T)), ((L, -yi, H - T), (L, -nw, H - T)), ((L, nw, H - T), (L, yi, H - T)),
                   ((L, -yi, T), (L, -yi, H - T)), ((L, yi, T), (L, yi, H - T))):
        seg(a, b, (nx1,))
    # holes and screws on top and bottom, pin holes on the load end, counterbore, cable exit
    circ((xb, 0, H), g.CB_D * IN / 2, 'z', (nz1,)); circ((xb, 0, 0), g.CLR_D * IN / 2, 'z', (nz0,))
    for s in (-1, 1):
        circ((xb, s * g.SET_Y * IN, H), g.SET_D * IN / 2, 'z', (nz1,)); circ((xb, s * g.SET_Y * IN, 0), g.SET_D * IN / 2, 'z', (nz0,))
        circ((L, s * g.PIN_Y * IN, pz), g.PIN_D * IN / 2, 'x', (nx1,))
    return out

def visible_points(edges, cam):
    R, _ = cv2.Rodrigues(np.asarray(cam['rvec'], float).reshape(3, 1))
    C = -R.T @ np.asarray(cam['tvec'], float)        # camera center in the part frame
    pts = []
    for p, normals in edges:
        mid = p[len(p) // 2]
        if any(np.dot(C - mid, n) > 0 for n in normals):
            pts.append(p)
    return np.concatenate(pts, 0) if pts else np.zeros((0, 3))

CANNY = {}

def edge_dt(gray, sigma=1.5, lo=30, hi=90, mask=None):
    sigma, lo, hi = CANNY.get('sigma', sigma), CANNY.get('lo', lo), CANNY.get('hi', hi)
    gs = cv2.GaussianBlur(gray, (0, 0), sigma)
    e = cv2.Canny(gs.astype(np.uint8), lo, hi, L2gradient=True)
    if mask is not None:
        e = e & mask
    dt = cv2.distanceTransform((e == 0).astype(np.uint8), cv2.DIST_L2, 5)
    return dt, e

def _ign(ignore, pr):
    if ignore is None: return np.ones(len(pr))
    h, w = ignore.shape
    xi = np.clip(np.round(pr[:, 0]).astype(int), 0, w - 1); yi = np.clip(np.round(pr[:, 1]).astype(int), 0, h - 1)
    return 1.0 - (ignore[yi, xi] > 0)

def refine(gray, g, cam0, free_pp=True, k1=False, trunc=12.0, pp_sigma_frac=0.15, f_prior=None, iters=3, mask=None, ignore=None, kp=None, kpw=0.25, kp_scale=1.0):
    h, w = gray.shape
    dt, e = edge_dt(gray, mask=mask)
    edges = model_edges(g)
    c0 = np.array([w / 2.0, h / 2.0]); sig = pp_sigma_frac * max(w, h)
    cam = dict(cam0)
    for it in range(iters):
        P = visible_points(edges, cam)
        def unpack(p):
            f = np.exp(p[0]); cx, cy = (p[1], p[2]) if free_pp else (cam0['cx'], cam0['cy'])
            i = 3 if free_pp else 1
            return f, cx, cy, p[i:i + 3], p[i + 3:i + 6], (p[i + 6] if k1 else 0.0)
        def resid(p):
            f, cx, cy, rv, tv, kk = unpack(p)
            pr, z = camfit.project(P, f, cx, cy, rv, tv, kk)
            d = cv2.remap(dt, np.float32(pr[:, 0]).reshape(-1, 1), np.float32(pr[:, 1]).reshape(-1, 1), cv2.INTER_LINEAR,
                          borderMode=cv2.BORDER_CONSTANT, borderValue=trunc).ravel()
            d = np.minimum(d, trunc) * _ign(ignore, pr) / np.sqrt(len(d))
            extra = []
            if free_pp: extra += [(cx - c0[0]) / sig * 0.05, (cy - c0[1]) / sig * 0.05]
            if f_prior: extra += [np.log(f / f_prior[0]) / f_prior[1] * 0.05]
            if k1: extra += [kk / 0.05 * 0.05]
            if kp is not None:
                kpr, _ = camfit.project(kp[0], f, cx, cy, rv, tv, kk)
                extra += list(((kpr - kp[1] * kp_scale) / kp_scale * kpw).ravel())
            return np.concatenate([d, extra])
        p0 = [np.log(cam['f'])] + ([cam['cx'], cam['cy']] if free_pp else []) + list(cam['rvec']) + list(cam['tvec']) + ([cam.get('k1', 0.0)] if k1 else [])
        r = least_squares(resid, np.array(p0, float), x_scale='jac', diff_step=1e-4, max_nfev=600)
        f, cx, cy, rv, tv, kk = unpack(r.x)
        cam = dict(f=f, cx=cx, cy=cy, rvec=rv, tvec=tv, k1=kk)
    P = visible_points(edges, cam)
    pr, _ = camfit.project(P, cam['f'], cam['cx'], cam['cy'], cam['rvec'], cam['tvec'], cam['k1'])
    d = cv2.remap(dt, np.float32(pr[:, 0]).reshape(-1, 1), np.float32(pr[:, 1]).reshape(-1, 1), cv2.INTER_LINEAR,
                  borderMode=cv2.BORDER_CONSTANT, borderValue=trunc).ravel()
    d = d[_ign(ignore, pr) > 0]
    cam['edge_med'] = float(np.median(d)); cam['edge_inl'] = float(np.mean(d < 2.0)); cam['edge_rms_inl'] = float(np.sqrt(np.mean(d[d < 3] ** 2)))
    return cam, e

class Dims:
    """The build module's dimensions (inches) with overrides, for re-projecting model edges."""
    def __init__(self, g, **over):
        for k in ('L', 'W', 'H', 'T', 'X_BOLT', 'X_LOAD', 'CB_D', 'CB_DEPTH', 'CLR_D', 'TAP_D', 'NOTCH_W', 'SET_Y', 'SET_D', 'PIN_Y',
                  'PIN_D', 'GAP', 'END_RECESS', 'CABLE_D', 'CABLE_Y', 'CABLE_Z'):
            setattr(self, k, getattr(g, k))
        self.PIN_Z = getattr(g, 'PIN_Z', g.H / 2); self.X_LP = g.X_LOAD
        for k, v in over.items():
            setattr(self, k, v)

def refine_ms(gray, g, cam0, scales=(0.25, 0.5, 1.0), truncs=(10, 10, 12), ignore=None, kp=None, **kw):
    cam = dict(cam0)
    for s, tr in zip(scales, truncs):
        if s < 1:
            small = cv2.resize(gray, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
            c = dict(cam); c['f'] *= s; c['cx'] = (c['cx'] + 0.5) * s - 0.5; c['cy'] = (c['cy'] + 0.5) * s - 0.5
            ig = None if ignore is None else cv2.resize(ignore, (small.shape[1], small.shape[0]), interpolation=cv2.INTER_NEAREST)
            c, _ = refine(small, g, c, trunc=tr, ignore=ig, kp=kp, kp_scale=s, **kw)
            c['f'] /= s; c['cx'] = (c['cx'] + 0.5) / s - 0.5; c['cy'] = (c['cy'] + 0.5) / s - 0.5
            cam = c
        else:
            cam, e = refine(gray, g, cam, trunc=tr, ignore=ignore, kp=kp, **kw)
    return cam, e
