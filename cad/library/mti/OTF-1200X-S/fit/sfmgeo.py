import numpy as np, pycolmap
from matplotlib.path import Path as MPath
R_ = pycolmap.Reconstruction(__import__('os').environ.get('SFM_MODEL', '/tmp/sfm/xrda/sparse_wide/0'))
CAM = list(R_.cameras.values())[0]
f, cx, cy, k1 = CAM.params
IMS = {im.name: im for im in R_.images.values()}
def pose(name):
    im = IMS[name]
    cw = im.cam_from_world() if callable(im.cam_from_world) else im.cam_from_world
    R = cw.rotation.matrix(); t = np.asarray(cw.translation)
    return R, t, -R.T @ t
def undistort(px):
    """SIMPLE_RADIAL: x_d = x (1 + k1 r^2); invert by fixed point."""
    xd = (np.asarray(px, float) - [cx, cy]) / f
    x = xd.copy()
    for _ in range(20):
        r2 = (x ** 2).sum(-1, keepdims=True)
        x = xd / (1 + k1 * r2)
    return x
def ray(name, px):
    R, t, C = pose(name)
    x = undistort(px)
    d = R.T @ np.array([x[0], x[1], 1.0])
    return C, d / np.linalg.norm(d)
def project(name, X):
    R, t, C = pose(name)
    Xc = (R @ np.asarray(X, float).T).T + t
    x = Xc[:, :2] / Xc[:, 2:3]
    r2 = (x ** 2).sum(1, keepdims=True)
    return x * (1 + k1 * r2) * f + [cx, cy]
def points_in_poly(name, poly, min_track=3):
    im = IMS[name]
    path = MPath(np.asarray(poly, float))
    P = []
    for p2 in im.points2D:
        if not p2.has_point3D():
            continue
        if path.contains_point(p2.xy):
            p3 = R_.points3D[p2.point3D_id]
            if p3.track.length() >= min_track:
                P.append(p3.xyz)
    return np.array(P)
def fit_plane(P, thr=None, iters=2000, seed=0):
    rng = np.random.default_rng(seed)
    best = None
    if thr is None:
        thr = 0.01 * np.linalg.norm(P.max(0) - P.min(0))
    for _ in range(iters):
        s = P[rng.choice(len(P), 3, replace=False)]
        n = np.cross(s[1] - s[0], s[2] - s[0]); nn = np.linalg.norm(n)
        if nn < 1e-12: continue
        n /= nn; d = -n @ s[0]
        inl = np.abs(P @ n + d) < thr
        if best is None or inl.sum() > best[2].sum():
            best = (n, d, inl)
    n, d, inl = best
    Q = P[inl]; m = Q.mean(0)
    _, _, vt = np.linalg.svd(Q - m)
    n = vt[2]; d = -n @ m
    res = Q @ n + d
    return n, d, inl, float(np.sqrt(np.mean(res ** 2)))
def hit(name, px, n, d):
    C, r = ray(name, px)
    s = -(n @ C + d) / (n @ r)
    return C + s * r
