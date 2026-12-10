"""Joint camera + dimension fits on chamfer distance, per view, and local feature fits with the camera fixed.

fit_joint(view, names): camera (f, pp, pose) and the listed Dims fields refined together on all model edges.
fit_local(view, names, groups): camera fixed, only the edge polylines of the listed feature groups scored.
Polyline sample counts are frozen from the nominal model so residual vectors keep a fixed length."""
import sys, json, numpy as np, cv2
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from scipy.optimize import least_squares
import camfit, chamfer, fitview, tapemask

IN = 25.4
G = fitview.model()

def edges_tagged(d, step=0.4, counts=None):
    """Like chamfer.model_edges but tagging each polyline with a feature group and allowing fixed counts."""
    L, W, H, T = d.L * IN, d.W * IN, d.H * IN, d.T * IN
    nx0, nx1, ny0, ny1, nz0, nz1 = (-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, -1), (0, 0, 1)
    out = []; k = [0]
    def nget(default):
        if counts is None: return default
        n = counts[k[0]]; return n
    def seg(a, b, normals, grp):
        a, b = np.array(a, float), np.array(b, float)
        n = nget(max(2, int(np.linalg.norm(b - a) / step)))
        out.append((np.linspace(a, b, n), normals, grp)); k[0] += 1
    def circ(c, r, axis, normals, grp, a0=0, a1=2 * np.pi):
        n = nget(max(8, int(abs(a1 - a0) * r / step)))
        t = np.linspace(a0, a1, n)
        if axis == 'z': p = np.stack([c[0] + r * np.cos(t), c[1] + r * np.sin(t), np.full(n, c[2])], 1)
        else: p = np.stack([np.full(n, c[0]), c[1] + r * np.cos(t), c[2] + r * np.sin(t)], 1)
        out.append((p, normals, grp)); k[0] += 1
    hw = W / 2; nw = d.NOTCH_W * IN / 2; xl = d.X_LOAD * IN; xb = d.X_BOLT * IN; pz = d.PIN_Z * IN
    seg((0, -hw, 0), (L, -hw, 0), (ny0, nz0), 'box'); seg((0, hw, 0), (L, hw, 0), (ny1, nz0), 'box')
    seg((0, -hw, H), (L, -hw, H), (ny0, nz1), 'box'); seg((0, hw, H), (L, hw, H), (ny1, nz1), 'box')
    seg((0, -hw, 0), (0, hw, 0), (nx0, nz0), 'box'); seg((0, -hw, H), (0, hw, H), (nx0, nz1), 'box')
    for z, nz in ((0, nz0), (H, nz1)):
        seg((L, -hw, z), (L, -nw, z), (nx1, nz), 'box'); seg((L, nw, z), (L, hw, z), (nx1, nz), 'box')
    for y, ny in ((-hw, ny0), (hw, ny1)):
        seg((0, y, 0), (0, y, H), (nx0, ny), 'box'); seg((L, y, 0), (L, y, H), (nx1, ny), 'box')
    for z, nz, tag in ((H, nz1, 'notch_top'), (0, nz0, 'notch_bot')):
        seg((xl, -nw, z), (L, -nw, z), (nz,), tag); seg((xl, nw, z), (L, nw, z), (nz,), tag)
        circ((xl, 0, z), nw, 'z', (nz,), tag, np.pi / 2, 3 * np.pi / 2)
    for z0, z1 in ((H - T, H), (0, T)):
        seg((L, -nw, z0), (L, -nw, z1), (nx1,), 'window'); seg((L, nw, z0), (L, nw, z1), (nx1,), 'window')
    yi = hw - T
    for (a, b) in (((L, -yi, T), (L, -nw, T)), ((L, nw, T), (L, yi, T)), ((L, -yi, H - T), (L, -nw, H - T)), ((L, nw, H - T), (L, yi, H - T)),
                   ((L, -yi, T), (L, -yi, H - T)), ((L, yi, T), (L, yi, H - T))):
        seg(a, b, (nx1,), 'window')
    circ((xb, 0, H), d.CB_D * IN / 2, 'z', (nz1,), 'cb'); circ((xb, 0, 0), d.CLR_D * IN / 2, 'z', (nz0,), 'clr')
    circ((0, d.CABLE_Y * IN, d.CABLE_Z * IN), d.CABLE_D * IN / 2, 'x', (nx0,), 'cable')
    zf = (d.H - getattr(d, 'CB_DEPTH', 0.12)) * IN
    circ((xb, 0, zf), d.CLR_D * IN / 2, 'z', (nz1,), 'cb_floor_hole'); circ((xb, 0, zf), d.CB_D * IN / 2, 'z', (nz1,), 'cb_floor_wall')
    xlp = getattr(d, 'X_LP', d.X_LOAD) * IN
    circ((xlp, 0, H - T), d.TAP_D * IN / 2, 'z', (nz1,), 'lp_top'); circ((xlp, 0, T), d.TAP_D * IN / 2, 'z', (nz0,), 'lp_bot')
    for s in (-1, 1):
        circ((xb, s * d.SET_Y * IN, H), d.SET_D * IN / 2, 'z', (nz1,), 'set_top'); circ((xb, s * d.SET_Y * IN, 0), d.SET_D * IN / 2, 'z', (nz0,), 'set_bot')
        circ((L, s * d.PIN_Y * IN, pz), d.PIN_D * IN / 2, 'x', (nx1,), 'pins')
    return out

def visible_idx(edges, cam):
    R, _ = cv2.Rodrigues(np.asarray(cam['rvec'], float).reshape(3, 1))
    C = (-R.T @ np.asarray(cam['tvec'], float).reshape(3, 1)).ravel()
    idx = []
    for i, (p, normals, grp) in enumerate(edges):
        mid = p[len(p) // 2]
        if any(np.dot(C - mid, n) > 0 for n in normals): idx.append(i)
    return idx

def load_view(v, cams):
    chamfer.CANNY.clear()
    if v in ('i01',): chamfer.CANNY.update(sigma=2.5, lo=8, hi=24)
    img = f'/tmp/recon/src/img/{v}.jpg'
    gray = cv2.imread(img, cv2.IMREAD_GRAYSCALE).astype(np.float32)
    ign = tapemask.tape_mask(img) if v in ('i02', 'i04') else None
    if v == 'i45':
        rough = json.load(open('/tmp/recon/views/rough_obs.json'))['i45']
        ign = tapemask.cable_mask(img, list(rough.values()))
    c = cams[v]; cam = dict(f=c['f'], cx=c['cx'], cy=c['cy'], rvec=np.array(c['rvec']), tvec=np.array(c['tvec']), k1=c.get('k1', 0.0))
    return gray, ign, cam

OCC = {}

def through_opening(P, cam, xb, r_open, z_top):
    R, _ = cv2.Rodrigues(np.asarray(cam['rvec'], float).reshape(3, 1)); C = (-R.T @ np.asarray(cam['tvec'], float).reshape(3, 1)).ravel()
    d = C[None] - P; t = (z_top - P[:, 2]) / np.where(np.abs(d[:, 2]) < 1e-9, 1e-9, d[:, 2])
    q = P + t[:, None] * d
    return (np.hypot(q[:, 0] - xb, q[:, 1]) < r_open - 0.05) & (t > 0)

def score(dt, ign, P, cam, trunc, occ=None):
    pr, _ = camfit.project(P, cam['f'], cam['cx'], cam['cy'], cam['rvec'], cam['tvec'], cam['k1'])
    d = cv2.remap(dt, np.float32(pr[:, 0]).reshape(-1, 1), np.float32(pr[:, 1]).reshape(-1, 1), cv2.INTER_LINEAR,
                  borderMode=cv2.BORDER_CONSTANT, borderValue=trunc).ravel()
    w = chamfer._ign(ign, pr)
    if occ is not None: w = w * occ
    return np.minimum(d, trunc), w

def fit(v, cams, names, groups=None, free_cam=True, trunc=6.0, x0=None, bounds=None):
    gray, ign, cam0 = load_view(v, cams)
    dt, e = chamfer.edge_dt(gray)
    nominal = chamfer.Dims(G, **(x0 or {}))
    E0 = edges_tagged(nominal)
    counts = [len(p) for p, _, _ in E0]
    vis = visible_idx(E0, cam0)
    if groups: vis = [i for i in vis if E0[i][2] in groups]
    h, w = gray.shape; c0 = np.array([w / 2, h / 2]); sig = 0.15 * max(w, h)
    nc = 9 if free_cam else 0
    def unpack(p):
        if free_cam:
            cam = dict(f=np.exp(p[0]), cx=p[1], cy=p[2], rvec=p[3:6], tvec=p[6:9], k1=cam0['k1'])
        else:
            cam = cam0
        dims = {n: p[nc + j] for j, n in enumerate(names)}
        return cam, dims
    def resid(p):
        cam, dims = unpack(p)
        d = chamfer.Dims(G, **{**(x0 or {}), **dims})
        E = edges_tagged(d, counts=counts)
        P = np.concatenate([E[i][0] for i in vis], 0)
        occ = None
        if groups and any(gn.startswith('cb_floor') for gn in groups):
            occ = through_opening(P, cam, d.X_BOLT * IN, d.CB_D * IN / 2, d.H * IN).astype(float)
        dd, ww = score(dt, ign, P, cam, trunc, occ)
        r = dd * ww / np.sqrt(max(1.0, ww.sum()))
        if free_cam:
            r = np.concatenate([r, [(cam['cx'] - c0[0]) / sig * 0.05, (cam['cy'] - c0[1]) / sig * 0.05]])
        return r
    p0 = ([np.log(cam0['f']), cam0['cx'], cam0['cy'], *cam0['rvec'], *cam0['tvec']] if free_cam else []) + [getattr(nominal, n) for n in names]
    r = least_squares(resid, np.array(p0, float), x_scale='jac', diff_step=1e-4, max_nfev=400)
    cam, dims = unpack(r.x)
    # Gauss-Newton covariance from the robust residuals (optimistic: neighbouring edge samples are correlated)
    J = r.jac; dof = max(1, len(r.fun) - len(r.x))
    s2 = 2 * r.cost / dof
    try:
        cov = np.linalg.pinv(J.T @ J) * s2
        sd = np.sqrt(np.diag(cov))[nc:]
    except Exception:
        sd = np.full(len(names), np.nan)
    d = chamfer.Dims(G, **{**(x0 or {}), **dims})
    E = edges_tagged(d, counts=counts); P = np.concatenate([E[i][0] for i in vis], 0)
    occ = through_opening(P, cam, d.X_BOLT * IN, d.CB_D * IN / 2, d.H * IN).astype(float) if groups and any(gn.startswith('cb_floor') for gn in groups) else None
    dd, ww = score(dt, ign, P, cam, trunc, occ); dd = dd[ww > 0]
    return dict(dims={n: float(dims[n]) for n in names}, sd={n: float(s) for n, s in zip(names, sd)},
                med=float(np.median(dd)), inl=float(np.mean(dd < 2)), n=int(len(dd)), cam=cam)

if __name__ == '__main__':
    cams = json.load(open('/tmp/recon/views/cams.json'))
    views = sys.argv[1].split(',')
    names = sys.argv[2].split(',')
    groups = sys.argv[3].split(',') if len(sys.argv) > 3 and sys.argv[3] != '-' else None
    free = not (len(sys.argv) > 4 and sys.argv[4] == 'fixed')
    for v in views:
        r = fit(v, cams, names, groups, free_cam=free)
        print(v, ' '.join(f"{n}={r['dims'][n]:.4f}±{r['sd'][n]:.4f}" for n in names), f"med {r['med']:.2f} inl {r['inl']:.2f} n {r['n']}")
