"""Silhouette analysis-by-synthesis: pinhole camera, triangle rasterization, IoU, fits."""
import math, numpy as np, cv2, trimesh

def look_at(az, el, dist, target, roll=0.0):
    """Camera center and rotation (world->camera) for azimuth az (deg, from +x toward +y), elevation el (deg)."""
    a, e = math.radians(az), math.radians(el)
    t = np.asarray(target, float)
    C = t + dist * np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])
    z = (t - C) / np.linalg.norm(t - C)              # camera forward
    up = np.array([0.0, 0.0, 1.0])
    x = np.cross(z, up); x /= np.linalg.norm(x)       # image right
    y = np.cross(z, x)                                # image down
    R = np.stack([x, y, z])
    if roll:
        r = math.radians(roll); c, s = math.cos(r), math.sin(r)
        R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) @ R
    return C, R

class Cam:
    def __init__(self, f, cx, cy, C, R):
        self.f, self.cx, self.cy, self.C, self.R = f, cx, cy, np.asarray(C, float), np.asarray(R, float)
    @staticmethod
    def from_params(p, W, H, free_pp=False):
        az, el, dist, tx, ty, tz, roll, f = p[:8]
        cx, cy = (W / 2 + p[8], H / 2 + p[9]) if free_pp else (W / 2, H / 2)
        C, R = look_at(az, el, dist, (tx, ty, tz), roll)
        return Cam(f, cx, cy, C, R)
    def project(self, X):
        Xc = (np.asarray(X, float) - self.C) @ self.R.T
        z = Xc[:, 2]
        return np.stack([self.f * Xc[:, 0] / z + self.cx, self.f * Xc[:, 1] / z + self.cy], 1), z
    def K(self):
        return np.array([[self.f, 0, self.cx], [0, self.f, self.cy], [0, 0, 1.0]])
    def ray(self, uv):
        d = np.array([(uv[0] - self.cx) / self.f, (uv[1] - self.cy) / self.f, 1.0]) @ self.R
        return self.C, d / np.linalg.norm(d)
    def hit_plane(self, uv, p0, n):
        o, d = self.ray(uv); n = np.asarray(n, float); p0 = np.asarray(p0, float)
        s = np.dot(p0 - o, n) / np.dot(d, n)
        return o + s * d

def render(meshes, cam, W, H, scale=1.0):
    """Binary silhouette (H*scale, W*scale) of a list of trimesh meshes (each triangle filled on its own)."""
    w, h = int(round(W * scale)), int(round(H * scale))
    m = np.zeros((h, w), np.uint8)
    for me in meshes:
        uv, z = cam.project(me.vertices)
        tri = me.faces[(z[me.faces] > 1).all(1)]
        P = np.round(uv[tri] * scale * 4).astype(np.int32)   # 2 bits of subpixel precision
        for t in P:
            cv2.fillConvexPoly(m, t, 1, cv2.LINE_8, 2)
    return m.astype(bool)

def iou(a, b, roi=None):
    if roi is not None:
        a, b = a & roi, b & roi
    u = (a | b).sum()
    return (a & b).sum() / u if u else 0.0

def contour_dist(pred, target, roi=None):
    """Mean symmetric distance (px) between silhouette boundaries."""
    def edge(m):
        m8 = m.astype(np.uint8)
        return (m8 - cv2.erode(m8, np.ones((3, 3), np.uint8))).astype(bool)
    ep, et = edge(pred), edge(target)
    if roi is not None:
        ep &= roi; et &= roi
    if ep.sum() == 0 or et.sum() == 0:
        return 1e3
    dt_t = cv2.distanceTransform((~et).astype(np.uint8), cv2.DIST_L2, 3)
    dt_p = cv2.distanceTransform((~ep).astype(np.uint8), cv2.DIST_L2, 3)
    return 0.5 * (dt_t[ep].mean() + dt_p[et].mean())

def box(x0, x1, y0, y1, z0, z1):
    b = trimesh.creation.box(extents=(x1 - x0, y1 - y0, z1 - z0))
    b.apply_translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    return b

def prism(outline, z0, z1):
    """Vertical prism over a convex outline [(x, y), ...] (fan-triangulated caps)."""
    P = np.asarray(outline, float); n = len(P)
    V = np.vstack([np.c_[P, np.full(n, z0)], np.c_[P, np.full(n, z1)]])
    F = []
    for i in range(1, n - 1):
        F.append((0, i + 1, i)); F.append((n, n + i, n + i + 1))
    for i in range(n):
        j = (i + 1) % n
        F.append((i, j, n + j)); F.append((i, n + j, n + i))
    return trimesh.Trimesh(V, np.array(F), process=False)

def rrect(x0, x1, y0, y1, r, k=8):
    pts = []
    for cx, cy, a0 in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)):
        for i in range(k + 1):
            a = math.radians(a0 + 90 * i / k)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts

def rbox(x0, x1, y0, y1, z0, z1, r, sections=8):
    """Box with vertical edges rounded (radius r)."""
    r = max(0.0, min(r, (x1 - x0) / 2 - 1e-3, (y1 - y0) / 2 - 1e-3))
    return prism(rrect(x0, x1, y0, y1, r, sections) if r > 0 else [(x1, y1), (x0, y1), (x0, y0), (x1, y0)], z0, z1)

def cyl(r, h, center, axis='z', sections=32):
    c = trimesh.creation.cylinder(radius=r, height=h, sections=sections)
    if axis == 'y':
        c.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2, (1, 0, 0)))
    elif axis == 'x':
        c.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2, (0, 1, 0)))
    c.apply_translation(center)
    return c
