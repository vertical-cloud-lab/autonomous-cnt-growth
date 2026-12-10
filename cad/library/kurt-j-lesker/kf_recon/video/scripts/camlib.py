"""Shared camera / mesh helpers for the KF clamp video check (projection with SIMPLE_RADIAL k1,
triangle rasterization, IoU and contour distances)."""
import sys, json, os
import numpy as np, cv2

W, H = 1920, 1080
LESKER = {'QF25-100-C': ('/tmp/lesker/iv3d/qf25-100-c.iv3d', 25.4),
          'QF16-075-C': ('/tmp/lesker/iv3d/qf16-075-c.iv3d', 1.0)}


def load_lesker(pn):
    """Lesker's meshes (all bodies) in Lesker's frame, scaled to mm. Check reference only."""
    sys.path.insert(0, '/tmp/kfwork')
    import iv3d
    path, s = LESKER[pn]
    js, parts = iv3d.world(path)
    Vs, Fs, off = [], [], 0
    for name, v, f, mtl in parts:
        Vs.append(np.asarray(v, float) * s); Fs.append(np.asarray(f, int) + off); off += len(v)
    return np.vstack(Vs), np.vstack(Fs), s


def project(X, R, t, f, k1, cx=W / 2, cy=H / 2):
    Xc = X @ R.T + t
    z = Xc[:, 2]
    xn, yn = Xc[:, 0] / z, Xc[:, 1] / z
    d = 1 + k1 * (xn * xn + yn * yn)
    return np.c_[f * d * xn + cx, f * d * yn + cy], z


def render(V, F, R, t, f, k1, scale=1.0, shape=(H, W)):
    """Silhouette at resolution `scale` (1 = 1920x1080): union of all projected triangles."""
    uv, z = project(V, R, t, f, k1)
    img = np.zeros((int(round(shape[0] * scale)), int(round(shape[1] * scale))), np.uint8)
    if (z <= 0).any():
        return img
    P = np.round((uv * scale - 0.5 * (scale != 1)) * 16).astype(np.int32)   # pixel centers, 4-bit subpixel
    T = P[F]
    for tri in T:
        cv2.fillConvexPoly(img, tri, 1, cv2.LINE_8, 4)
    return img


def iou(a, b):
    a = a > 0; b = b > 0
    u = (a | b).sum()
    return float((a & b).sum() / u) if u else 0.0


def contour_dist(a, b):
    """Symmetric contour distance between two silhouettes (px): distances from each contour pixel
    of one to the nearest contour pixel of the other. Returns the pooled distances."""
    def edge(m):
        m = (m > 0).astype(np.uint8)
        return (m - cv2.erode(m, np.ones((3, 3), np.uint8))) > 0
    ea, eb = edge(a), edge(b)
    if not ea.any() or not eb.any():
        return np.array([np.inf])
    da = cv2.distanceTransform((~eb).astype(np.uint8), cv2.DIST_L2, 5)
    db = cv2.distanceTransform((~ea).astype(np.uint8), cv2.DIST_L2, 5)
    return np.concatenate([da[ea], db[eb]])


def turntable_poses(q, sigma, ctr, n=32):
    """Poses of the turntable model used by fit_silhouette.py (world = Lesker frame, mm)."""
    from scipy.spatial.transform import Rotation as Rot
    step = 2 * np.pi / n
    def Rz(t): c, s = np.cos(t), np.sin(t); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    e, roll = q[5], q[6]
    Rc = np.array([[1, 0, 0], [0, -np.sin(e), -np.cos(e)], [0, np.cos(e), -np.sin(e)]])
    c, s = np.cos(roll), np.sin(roll)
    Rc = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) @ Rc
    Ro = Rot.from_rotvec(q[0:3]).as_matrix(); to = np.array([q[3], q[4], 0.0]); tc = np.array(q[7:10])
    out = []
    for k in range(n):
        Rt = Rz(sigma * k * (step + q[11]))
        out.append((Rc @ Rt @ Ro, Rc @ Rt @ (to - Ro @ np.asarray(ctr)) + tc))
    return out
