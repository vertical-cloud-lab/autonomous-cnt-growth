"""Sub-pixel straight-edge fits: rough endpoints -> gradient maxima along the normal -> robust line.
Lines are (p, d): point and unit direction in full-image pixels."""
import numpy as np, cv2
from scipy.ndimage import map_coordinates

_cache = {}
def grads(path, sigma=1.2):
    key = (path, sigma)
    if key not in _cache:
        g = cv2.imread(path, cv2.IMREAD_GRAYSCALE).astype(np.float32)
        g = cv2.GaussianBlur(g, (0, 0), sigma)
        _cache[key] = (cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3) / 8.0, cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3) / 8.0)
    return _cache[key]

def refine(path, a, b, hw=8, n=40, trim=0.12, sigma=1.2, polarity=0, thr=1.0):
    gx, gy = grads(path, sigma)
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = (b - a) / np.linalg.norm(b - a); nrm = np.array([-d[1], d[0]])
    ss = np.linspace(trim, 1 - trim, n)
    offs = np.linspace(-hw, hw, int(hw * 4) + 1)
    pts = []
    for s in ss:
        c = a + s * (b - a)
        q = c[None, :] + offs[:, None] * nrm[None, :]
        gxs = map_coordinates(gx, [q[:, 1], q[:, 0]], order=1)
        gys = map_coordinates(gy, [q[:, 1], q[:, 0]], order=1)
        gn = gxs * nrm[0] + gys * nrm[1]
        v = gn * polarity if polarity else np.abs(gn)
        k = int(np.argmax(v))
        if v[k] < thr or k == 0 or k == len(v) - 1:
            continue
        y0, y1, y2 = v[k - 1], v[k], v[k + 1]
        den = y0 - 2 * y1 + y2
        dk = 0.5 * (y0 - y2) / den if den != 0 else 0.0
        o = offs[k] + dk * (offs[1] - offs[0])
        pts.append(c + o * nrm)
    pts = np.array(pts)
    if len(pts) < 5:
        raise ValueError(f'edge {a}->{b}: only {len(pts)} points')
    # robust fit: iterate, drop > 2.5 px, then Huber-like reweighting
    w = np.ones(len(pts))
    for it in range(6):
        m = np.average(pts, axis=0, weights=w)
        X = (pts - m) * np.sqrt(w)[:, None]
        _, _, vt = np.linalg.svd(X, full_matrices=False)
        dd = vt[0]; nn = np.array([-dd[1], dd[0]])
        r = (pts - m) @ nn
        s = 1.4826 * np.median(np.abs(r)) + 1e-3
        w = np.where(np.abs(r) < 2.5 * max(s, 0.3), 1.0, 0.0) * (1.0 / np.maximum(1.0, np.abs(r) / max(s, 0.3)))
    keep = w > 0
    rms = float(np.sqrt(np.mean(r[keep] ** 2)))
    return {'p': m, 'd': dd, 'rms': rms, 'n': int(keep.sum()), 'pts': pts[keep]}

def intersect(L1, L2):
    p1, d1, p2, d2 = L1['p'], L1['d'], L2['p'], L2['d']
    A = np.array([d1, -d2]).T
    t = np.linalg.solve(A, p2 - p1)
    return p1 + t[0] * d1

def run(path, edges, corners, **kw):
    """edges: {name: (a, b[, hw])}; corners: {name: (edge1, edge2)} -> (lines, corner px, report)."""
    L = {}
    for k, e in edges.items():
        hw = e[2] if len(e) > 2 else kw.get('hw', 8)
        L[k] = refine(path, e[0], e[1], hw=hw, sigma=kw.get('sigma', 1.2))
    P = {k: intersect(L[a], L[b]) for k, (a, b) in corners.items()}
    return L, P

def overlay(path, L, P, out, box=None, scale=1.0):
    im = cv2.imread(path)
    for k, l in L.items():
        p, d = l['p'], l['d']
        q0, q1 = p - 2000 * d, p + 2000 * d
        cv2.line(im, tuple(int(v) for v in q0), tuple(int(v) for v in q1), (0, 255, 255), 1, cv2.LINE_AA)
        for q in l['pts']:
            cv2.circle(im, (int(round(q[0])), int(round(q[1]))), 1, (0, 0, 255), -1)
    for k, q in P.items():
        cv2.drawMarker(im, (int(round(q[0])), int(round(q[1]))), (255, 0, 255), cv2.MARKER_CROSS, 14, 2)
        cv2.putText(im, k, (int(q[0]) + 5, int(q[1]) - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 0, 255), 1, cv2.LINE_AA)
    if box:
        im = im[box[1]:box[3], box[0]:box[2]]
    if scale != 1.0:
        im = cv2.resize(im, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_CUBIC)
    cv2.imwrite(out, im, [cv2.IMWRITE_JPEG_QUALITY, 88])
