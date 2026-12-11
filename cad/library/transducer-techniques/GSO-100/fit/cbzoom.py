"""Private check image: zoom on the counterbore (or notch) with projected curves at several depths."""
import sys, os, json, glob, numpy as np, cv2, importlib.util
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location('g', __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', 'build.py'))
g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
IN = 25.4
cams = json.load(open('/tmp/recon/views/cams.json'))
feat, out = sys.argv[1], sys.argv[2]; views = sys.argv[3:]
tiles = []
for vid in views:
    cam = cams[vid]; R, _ = cv2.Rodrigues(np.array(cam['rvec'], float)); t = np.array(cam['tvec'], float)
    im = cv2.imread(glob.glob(f'/tmp/recon/src/img/{vid}.*')[0])
    def proj(P):
        Pc = P @ R.T + t; return np.c_[cam['f'] * Pc[:, 0] / Pc[:, 2] + cam['cx'], cam['f'] * Pc[:, 1] / Pc[:, 2] + cam['cy']]
    a = np.linspace(0, 2 * np.pi, 360)
    xc = g.X_BOLT if feat == 'cb' else g.X_LOAD
    cols = {0.0: (0, 255, 255), 0.080: (0, 200, 0), 0.120: (255, 0, 0), 0.160: (0, 0, 255)}
    ctr = proj(np.array([[xc * IN, 0, g.H * IN]]))[0]
    pxin = cam['f'] / (R @ np.r_[xc * IN, 0, g.H * IN] + t)[2] * IN
    half = int(0.30 * pxin) + 10
    x0, y0 = int(ctr[0]) - half, int(ctr[1]) - half
    crop = im[max(y0, 0):y0 + 2 * half, max(x0, 0):x0 + 2 * half].copy()
    s = 400 / crop.shape[1]; crop = cv2.resize(crop, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)
    raw = crop.copy()
    for d, col in cols.items():
        for r in ((g.CB_D / 2, g.CLR_D / 2) if feat == 'cb' else (g.NOTCH_W / 2, g.TAP_D / 2)):
            P = np.c_[(xc + r * np.cos(a)) * IN, r * np.sin(a) * IN, np.full(360, (g.H - d) * IN)]
            q = (proj(P) - [max(x0, 0), max(y0, 0)]) * s
            cv2.polylines(crop, [np.int32(q)], True, col, 1, cv2.LINE_AA)
    cv2.putText(crop, vid, (5, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
    tiles.append(np.vstack([raw[:400, :400], crop[:400, :400]]) if raw.shape[0] >= 400 else np.vstack([raw, crop]))
h = max(t_.shape[0] for t_ in tiles)
tiles = [np.pad(t_, ((0, h - t_.shape[0]), (0, 400 - t_.shape[1]), (0, 0))) for t_ in tiles]
cv2.imwrite(out, np.hstack(tiles))
