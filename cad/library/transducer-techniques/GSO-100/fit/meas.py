"""Sub-pixel face-outline refinement, plane rectification and feature measurement for the GSO photos.

All third-party images stay in /tmp; nothing here writes into the repo."""
from __future__ import annotations
import numpy as np, cv2

def load_gray(path):
    im = cv2.imread(path, cv2.IMREAD_COLOR)
    if im is None:  # webp etc
        from PIL import Image
        im = cv2.cvtColor(np.array(Image.open(path).convert('RGB')), cv2.COLOR_RGB2BGR)
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
    return im, g

def grad(g, sigma=1.2):
    gs = cv2.GaussianBlur(g, (0, 0), sigma)
    gx = cv2.Sobel(gs, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(gs, cv2.CV_32F, 0, 1, ksize=3)
    return gx, gy

def bilinear(a, x, y):
    return cv2.remap(a, np.float32(x).reshape(-1, 1), np.float32(y).reshape(-1, 1), cv2.INTER_LINEAR,
                     borderMode=cv2.BORDER_REPLICATE).ravel()

def fit_edge(gx, gy, p0, p1, r=8, n=60, trim=0.12, skip=None):
    """Points of max |directional gradient| along the normal of segment p0-p1 (search +-r px); robust line fit.
    skip: list of (t0, t1) fractions of the segment to ignore (notches, occluders). Returns (point, dir, rms, npts)."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    d = p1 - p0; Lseg = np.linalg.norm(d); d /= Lseg
    nrm = np.array([-d[1], d[0]])
    ts = np.linspace(trim, 1 - trim, n)
    if skip:
        ts = np.array([t for t in ts if not any(a <= t <= b for a, b in skip)])
    offs = np.linspace(-r, r, 8 * r + 1)
    pts = []
    for t in ts:
        c = p0 + t * Lseg * d
        xs, ys = c[0] + offs * nrm[0], c[1] + offs * nrm[1]
        gn = np.abs(bilinear(gx, xs, ys) * nrm[0] + bilinear(gy, xs, ys) * nrm[1])
        k = int(np.argmax(gn))
        if 0 < k < len(offs) - 1:  # parabolic sub-sample peak
            a, b, cc = gn[k - 1], gn[k], gn[k + 1]
            den = a - 2 * b + cc
            dk = 0.5 * (a - cc) / den if abs(den) > 1e-9 else 0.0
        else:
            dk = 0.0
        o = offs[k] + dk * (offs[1] - offs[0])
        pts.append(c + o * nrm)
    pts = np.array(pts)
    # robust line fit (iteratively reweighted, Tukey)
    w = np.ones(len(pts))
    for _ in range(8):
        m = (pts * w[:, None]).sum(0) / w.sum()
        C = ((pts - m) * w[:, None]).T @ (pts - m)
        evals, evecs = np.linalg.eigh(C)
        dirv = evecs[:, 1]; nv = evecs[:, 0]
        res = (pts - m) @ nv
        s = 1.4826 * np.median(np.abs(res)) + 1e-3
        u = res / (4.685 * s)
        w = np.where(np.abs(u) < 1, (1 - u ** 2) ** 2, 0.0)
        if w.sum() < 3:
            w = np.ones(len(pts))
    inl = w > 0
    rms = float(np.sqrt(np.mean(res[inl] ** 2))) if inl.any() else float('nan')
    return m, dirv, rms, int(inl.sum()), pts

def intersect(l1, l2):
    (p, d), (q, e) = l1, l2
    A = np.array([d, -e]).T
    t = np.linalg.solve(A, q - p)
    return p + t[0] * d

def refine_quad(gx, gy, quad, r=8, skips=None):
    """quad: 4 image points in order; side k = quad[k]->quad[k+1]. Returns refined corners and side stats."""
    quad = [np.asarray(q, float) for q in quad]
    lines, stats = [], []
    for k in range(4):
        sk = (skips or {}).get(k)
        m, dv, rms, n, _ = fit_edge(gx, gy, quad[k], quad[(k + 1) % 4], r=r, skip=sk)
        lines.append((m, dv)); stats.append((rms, n))
    corners = [intersect(lines[(k - 1) % 4], lines[k]) for k in range(4)]
    return np.array(corners), stats, lines

def rectify(img, corners_img, corners_mm, px_per_mm=40, margin_mm=1.0):
    """Warp a face to a metric orthographic image: corners_mm are (u, v) mm in the face frame."""
    cm = np.asarray(corners_mm, float)
    u0, v0 = cm.min(0) - margin_mm; u1, v1 = cm.max(0) + margin_mm
    dst = (cm - [u0, v0]) * px_per_mm
    H = cv2.getPerspectiveTransform(np.float32(corners_img), np.float32(dst))
    size = (int(round((u1 - u0) * px_per_mm)), int(round((v1 - v0) * px_per_mm)))
    out = cv2.warpPerspective(img, H, size, flags=cv2.INTER_CUBIC)
    return out, H, (u0, v0)

def img_to_face(H, origin, px_per_mm, pts):
    p = cv2.perspectiveTransform(np.float32(pts).reshape(-1, 1, 2), H).reshape(-1, 2)
    return p / px_per_mm + np.asarray(origin)
