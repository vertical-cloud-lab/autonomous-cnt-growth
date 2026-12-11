"""Independent corner measurements for the reprojection error: for every visible box corner, the image lines
of two incident visible box edges are fitted at sub-pixel precision (gradient maxima along the normal of the
projected model edge, searched +-r px, Tukey line fit on the middle of the edge) and intersected. The
reprojection error is the distance from that measured corner to the fitted model's projected corner."""
import sys, json, itertools, numpy as np, cv2
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import camfit, meas, tapemask
IN = 25.4
L, W, H = 1.35 * IN, 0.9 * IN, 0.63 * IN
C = {f'x{i}y{"mp"[j]}z{k}': (i * L, (j - 0.5) * W, k * H) for i in (0, 1) for j in (0, 1) for k in (0, 1)}
FACES = {'x0': (-1, 0, 0), 'x1': (1, 0, 0), 'ym': (0, -1, 0), 'yp': (0, 1, 0), 'z0': (0, 0, -1), 'z1': (0, 0, 1)}
def faces_of(a, b):
    """The two faces shared by corners a and b."""
    fa = {a[0:2], a[2:4], a[4:6]}; fb = {b[0:2], b[2:4], b[4:6]}
    return fa & fb
EDGES = [(a, b) for a, b in itertools.combinations(C, 2) if len(faces_of(a, b)) == 2]
def run(v, cam, r=7, verbose=False):
    img = f'/tmp/recon/src/img/{v}.jpg'
    _, g = meas.load_gray(img); gx, gy = meas.grad(g)
    ign = tapemask.tape_mask(img) if v in ('i02', 'i04') else None
    R, _ = cv2.Rodrigues(np.asarray(cam['rvec'], float).reshape(3, 1)); Cc = (-R.T @ np.asarray(cam['tvec'], float).reshape(3, 1)).ravel()
    def P(n):
        pr, _ = camfit.project(np.array([C[n]], float), cam['f'], cam['cx'], cam['cy'], np.array(cam['rvec']), np.array(cam['tvec']), cam.get('k1', 0.0))
        return pr[0]
    def visible(face):
        n = np.array(FACES[face]); c = np.array([L / 2, 0, H / 2]) + n * np.array([L / 2, W / 2, H / 2])
        return np.dot(Cc - c, n) > 0
    lines = {}
    h, w = g.shape
    for a, b in EDGES:
        fs = faces_of(a, b)
        vis = [visible(f) for f in fs]
        if not any(vis): continue
        pa, pb = P(a), P(b)
        if np.linalg.norm(pb - pa) < 40: continue
        skip = None
        if a[0:2] == 'x1' and b[0:2] == 'x1' and (a[4:6] == b[4:6]) and a[2:4] != b[2:4]:
            skip = [(0.36, 0.64)]  # U-notch in the load-end top and bottom edges
        if ign is not None:
            ts = np.linspace(0.1, 0.9, 40); pts = pa[None] + ts[:, None] * (pb - pa)[None]
            bad = [t for t, p in zip(ts, pts) if 0 <= p[0] < w and 0 <= p[1] < h and ign[int(p[1]), int(p[0])]]
            if len(bad) > 30: continue
            if bad: skip = (skip or []) + [(t - 0.03, t + 0.03) for t in bad]
        try:
            m, d, rms, n, pts = meas.fit_edge(gx, gy, pa, pb, r=r, n=60, trim=0.15, skip=skip)
        except Exception:
            continue
        if n < 12 or not np.isfinite(rms) or rms > 1.5: continue
        lines[(a, b)] = (m, d, rms, n, all(vis) is False)
    res = {}
    for c in C:
        inc = [(e, lines[e]) for e in lines if c in e]
        if len(inc) < 2: continue
        best = None
        for (e1, l1), (e2, l2) in itertools.combinations(inc, 2):
            ang = np.degrees(np.arccos(min(1, abs(np.dot(l1[1], l2[1])))))
            if ang < 25: continue
            sc = l1[4] + l2[4] + ang / 90  # prefer silhouette edges and wide angles
            if best is None or sc > best[0]: best = (sc, l1, l2)
        if best is None: continue
        q = meas.intersect((best[1][0], best[1][1]), (best[2][0], best[2][1]))
        p = P(c)
        if np.linalg.norm(q - p) > 25: continue
        res[c] = dict(measured=[float(q[0]), float(q[1])], model=[float(p[0]), float(p[1])], err=float(np.linalg.norm(q - p)))
    return res
if __name__ == '__main__':
    cams = json.load(open('/tmp/recon/views/cams.json'))
    out = {}
    for v in (sys.argv[1].split(',') if len(sys.argv) > 1 else cams):
        c = cams[v]; c = dict(c, rvec=np.array(c['rvec']), tvec=np.array(c['tvec']))
        res = run(v, c)
        e = np.array([x['err'] for x in res.values()])
        out[v] = dict(corners=res, rms=float(np.sqrt(np.mean(e ** 2))) if len(e) else None, max=float(e.max()) if len(e) else None, n=len(e))
        print(f"{v}: {len(e)} corners, reprojection rms {out[v]['rms']:.2f} px, max {out[v]['max']:.2f} px" if len(e) else f"{v}: no corners")
    json.dump(out, open('/tmp/recon/views/reproj_auto.json', 'w'), indent=1)
