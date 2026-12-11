"""Front-frame (mm) -> bench SfM world, through the same chain that made the kbd-scaled orthophoto."""
import json, numpy as np, cv2, pycolmap
MM_PER_UNIT = 5.5103        # the orthophoto's scale (0.1 mm/px); final kbd scale 5.518 differs by 0.14 %
d = np.load('/tmp/work/cloud_frontframe.npz'); n, dd, c0, e1, e2 = d['n'], float(d['d']), d['c0'], d['e1'], d['e2']
c0p = c0 - (n @ c0 + dd) * n
ff = json.load(open('/tmp/work/front_frame.json')); res, u0, v0 = ff['res'], ff['u0'], ff['v0']
wm = np.load('/tmp/work/ortho_win_t007.233.npy'); hm = np.load('/tmp/work/ortho_house_t007.233.npy')
cnt, _ = cv2.findContours(wm.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cnt, key=cv2.contourArea)
(cx, cy), (w, h), ang = cv2.minAreaRect(c)
best = None
for a in (ang, ang + 90, ang + 180, ang + 270):
    M = cv2.getRotationMatrix2D((cx, cy), a, 1.0); M[:, 2] += [937 - cx, 937 - cy]
    rh = cv2.warpAffine(hm.astype(np.uint8), M, (1874, 1874), flags=cv2.INTER_NEAREST) > 0
    ys, xs = np.where(rh); below = ys.max() - 937; above = 937 - ys.min()
    if best is None or below - above > best[0]: best = (below - above, a, M)
ROT = best[1]; M = best[2]; Minv = cv2.invertAffineTransform(M)
XC, YC = 930.5, 614 + 571.5

def plane_pt(x, y):
    cr = XC + 10 * np.asarray(x, float); rr = YC - 10 * np.asarray(y, float)
    colf = Minv[0, 0] * cr + Minv[0, 1] * rr + Minv[0, 2]; rowf = Minv[1, 0] * cr + Minv[1, 1] * rr + Minv[1, 2]
    col = 1873 - colf; row = rowf
    U = u0 + col * res; V = v0 + row * res
    return c0p + U[..., None] * e1 + V[..., None] * e2

O = plane_pt(0.0, 0.0); XH = plane_pt(1.0, 0.0) - O; YH = plane_pt(0.0, 1.0) - O
sx, sy = np.linalg.norm(XH), np.linalg.norm(YH)
XH /= sx; YH /= sy; ZH = np.cross(XH, YH)

def to_world(P_part, z_front=55.4, R_adj=None, t_adj=None, scale=1.0):
    """Part frame (mm; z=0 at the plate back, front face at z_front) -> SfM world."""
    P = np.asarray(P_part, float).copy(); P[:, 2] -= z_front
    if R_adj is not None: P = P @ R_adj.T
    if t_adj is not None: P = P + t_adj
    P = P * scale
    return O + (P[:, :1] * XH + P[:, 1:2] * YH + P[:, 2:3] * ZH) / MM_PER_UNIT
