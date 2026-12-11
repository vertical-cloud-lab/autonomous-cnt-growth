"""Side-by-side per reference view (kept in /tmp, never committed): photo | our model rendered through the
fitted camera (flat-shaded, painter's algorithm) | 50 % blend."""
import sys, json, numpy as np, cv2
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import camfit
cams = json.load(open('/tmp/recon/views/cams.json'))
T = np.load('/tmp/recon/work/gso_tris_col.npz')
V, F, C = T['V'], T['F'], T['C']
for v in (sys.argv[1].split(',') if len(sys.argv) > 1 else cams):
    c = cams[v]; img = cv2.imread(f'/tmp/recon/src/img/{v}.jpg'); h, w = img.shape[:2]
    R, _ = cv2.Rodrigues(np.array(c['rvec']).reshape(3, 1)); t = np.array(c['tvec'])
    Xc = V @ R.T + t
    pr, _ = camfit.project(V, c['f'], c['cx'], c['cy'], np.array(c['rvec']), t, c.get('k1', 0.0))
    tri = Xc[F]; n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    cen = tri.mean(1); vd = -cen / np.linalg.norm(cen, axis=1, keepdims=True)
    lam = np.sum(n * vd, 1)
    front = lam > 0
    light = np.array([0.3, -0.5, -0.8]); light /= np.linalg.norm(light)
    shade = 0.35 + 0.65 * np.clip(np.abs(n @ light), 0, 1)
    order = np.argsort(-cen[:, 2])
    out = np.full_like(img, 255)
    for i in order:
        if not front[i]: continue
        col = np.clip(C[i] * shade[i], 0, 255)
        cv2.fillConvexPoly(out, np.int32(np.round(pr[F[i]] * 8)), tuple(float(x) for x in col[::-1]), lineType=cv2.LINE_AA, shift=3)
    blend = cv2.addWeighted(img, 0.5, out, 0.5, 0)
    sbs = np.concatenate([img, out, blend], 1)
    s = min(1.0, 2400 / sbs.shape[1]); sbs = cv2.resize(sbs, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    cv2.imwrite(f'/tmp/recon/work/sbs_{v}.jpg', sbs, [cv2.IMWRITE_JPEG_QUALITY, 88]); print(v, sbs.shape)
