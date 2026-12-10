#!/usr/bin/env python3
"""Edge-refine named model edges in a reference image, starting from their projection through the fitted camera.

    python refine_lines.py VIEW IMAGE "A-B:s0:s1,C-D:s0:s1,..." [--search PX] [--overlay /tmp/out.png]

For each model edge A-B (model_points.py names), the part between fractions s0 and s1 of its length (the visible part)
is projected through VIEW's camera in fit_result.yaml. At 60 stations along it, the image gradient is searched along
the normal within +-PX pixels (parabolic sub-pixel peak); a robust total-least-squares line through the peaks gives the
edge. The output is one annotation line per edge, "A-B: [u0, v0, u1, v1]" (the projected ends dropped onto the refined
line), with its rms about the line and its offset from the current model, for annotations.yaml. The image is
third-party: keep it and the overlay in /tmp, never commit them. Check the overlay by eye: an edge hidden in the view
(a closed lid covers the fixed wall's front) shows up as a large rms or few stations kept.
"""
import argparse, os, sys
import numpy as np, cv2, yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import model_points as mp, fit_views as fv


def grad(img):
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32) if img.ndim == 3 else img.astype(np.float32)
    g = cv2.GaussianBlur(g, (0, 0), 1.0)
    return cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3)


def bilinear(a, x, y):
    h, w = a.shape
    x = np.clip(x, 0, w - 1.001); y = np.clip(y, 0, h - 1.001)
    x0 = np.floor(x).astype(int); y0 = np.floor(y).astype(int); dx = x - x0; dy = y - y0
    return (a[y0, x0] * (1 - dx) * (1 - dy) + a[y0, x0 + 1] * dx * (1 - dy) + a[y0 + 1, x0] * (1 - dx) * dy
            + a[y0 + 1, x0 + 1] * dx * dy)


def refine_edge(gx, gy, p1, p2, search=5.0, n=60):
    """Gradient peak along the normal at n stations from p1 to p2, then a robust line. None if under 5 stations."""
    p1 = np.asarray(p1, float); p2 = np.asarray(p2, float)
    d = p2 - p1; t = d / np.linalg.norm(d); nrm = np.array([-t[1], t[0]])
    offs = np.arange(-search, search + 0.01, 0.25)
    pts = []
    for s in np.linspace(0.0, 1.0, n):
        c = p1 + s * d
        xs = c[0] + offs * nrm[0]; ys = c[1] + offs * nrm[1]
        m = np.abs(bilinear(gx, xs, ys) * nrm[0] + bilinear(gy, xs, ys) * nrm[1])
        k = int(np.argmax(m))
        if 0 < k < len(m) - 1 and m[k] > 0:
            a, b, cc = m[k - 1], m[k], m[k + 1]; den = a - 2 * b + cc
            sub = 0.5 * (a - cc) / den if den != 0 else 0.0
            pts.append((c + (offs[k] + sub * 0.25) * nrm, m[k]))
    if len(pts) < 5:
        return None
    P = np.array([p for p, _ in pts]); wts = np.array([w for _, w in pts])
    P = P[wts > 0.25 * np.median(wts)]
    for _ in range(3):   # total least squares, trimming outliers
        mu = P.mean(0); dirv = np.linalg.svd(P - mu)[2][0]; nv = np.array([-dirv[1], dirv[0]])
        r = (P - mu) @ nv
        sd = max(1.4826 * np.median(np.abs(r - np.median(r))), 0.05)
        ok = np.abs(r) < 3 * sd + 0.3
        if ok.all():
            break
        P = P[ok]
    mu = P.mean(0); dirv = np.linalg.svd(P - mu)[2][0]; nv = np.array([-dirv[1], dirv[0]])
    r = (P - mu) @ nv
    return dict(point=mu, dir=dirv, rms=float(np.sqrt(np.mean(r ** 2))), n=len(P))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("view"); ap.add_argument("image"); ap.add_argument("edges")
    ap.add_argument("--search", type=float, default=5.0, help="search half-width along the normal, px")
    ap.add_argument("--result", default=os.path.join(HERE, "fit_result.yaml"))
    ap.add_argument("--annotations", default=os.path.join(HERE, "annotations.yaml"))
    ap.add_argument("--overlay", default=None, help="write the model (green) and refined (red) lines here, at 2x")
    a = ap.parse_args(argv)
    ann = yaml.safe_load(open(a.annotations)); res = yaml.safe_load(open(a.result))
    p = dict(mp.START); p.update(ann.get("fixed") or {}); p.update({k: v[0] for k, v in res["params"].items()})
    rv = res["views"][a.view]
    cam = dict(f=rv["f_px"][0], r=np.array(rv["r"]), t=np.array(rv["t"]), cx=rv["cx"], cy=rv["cy"], k1=rv["k1"])
    P = mp.points(p, rv["lid_deg"][0])
    img = cv2.imread(a.image)
    gx, gy = grad(img)
    vis = img.copy()

    def pr(X):
        return fv.project(np.atleast_2d(np.asarray(X, float)), cam)[0][0]

    for spec in a.edges.split(","):
        name, s0, s1 = spec.split(":"); s0, s1 = float(s0), float(s1)
        A, B = (np.array(P[k]) for k in name.split("-"))
        q0, q1 = pr(A + s0 * (B - A)), pr(A + s1 * (B - A))
        r = refine_edge(gx, gy, q0, q1, search=a.search)
        if r is None:
            print(f"# {name}: no edge found"); continue
        e0 = r["point"] + ((q0 - r["point"]) @ r["dir"]) * r["dir"]
        e1 = r["point"] + ((q1 - r["point"]) @ r["dir"]) * r["dir"]
        t = (q1 - q0) / np.linalg.norm(q1 - q0); nrm = np.array([-t[1], t[0]])
        print(f"{name}: [{e0[0]:.1f}, {e0[1]:.1f}, {e1[0]:.1f}, {e1[1]:.1f}]   # {np.linalg.norm(q1 - q0):.0f} px, "
              f"rms {r['rms']:.2f} px over {r['n']} stations, model offset {(e0 - q0) @ nrm:+.2f} / {(e1 - q1) @ nrm:+.2f} px")
        cv2.line(vis, tuple(int(round(v)) for v in q0), tuple(int(round(v)) for v in q1), (0, 255, 0), 1, cv2.LINE_AA)
        cv2.line(vis, tuple(int(round(v)) for v in e0), tuple(int(round(v)) for v in e1), (0, 0, 255), 1, cv2.LINE_AA)
    if a.overlay:
        cv2.imwrite(a.overlay, cv2.resize(vis, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC))


if __name__ == "__main__":
    main()
