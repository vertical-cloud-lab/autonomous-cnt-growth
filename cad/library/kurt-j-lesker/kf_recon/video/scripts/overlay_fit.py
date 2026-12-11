"""Overlay the projected Lesker mesh silhouette (green) and the SAM mask (red) for a few views.
Usage: python overlay_fit.py <PN> <fit.json> <out.jpg> <views...>"""
import sys, os, json
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
from camlib import load_lesker, render
pn, fj, outp = sys.argv[1], sys.argv[2], sys.argv[3]
views = [int(v) for v in sys.argv[4:]]
base = os.path.join('/tmp/kfwork/video', pn)
fit = json.load(open(fj))
V, F, _ = load_lesker(pn)
f = fit['f_best']
tiles = []
for k in views:
    pv = fit['per_view'][k]
    im = cv2.imread(os.path.join(base, 'views', f'v{k:02d}.png'))
    m = cv2.imread(os.path.join(base, 'masks', f'v{k:02d}.png'), 0) > 0
    s = render(V, F, np.array(pv['R']), np.array(pv['t']), f, fit.get('k1', 0.0))
    o = im.copy()
    for mm, col in ((m, (0, 0, 255)), (s > 0, (0, 200, 0))):
        cs, _ = cv2.findContours(mm.astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
        cv2.drawContours(o, cs, -1, col, 2)
    ys, xs = np.nonzero(m | (s > 0)); x0, x1, y0, y1 = max(xs.min() - 20, 0), xs.max() + 20, max(ys.min() - 20, 0), ys.max() + 20
    t = o[y0:y1, x0:x1]; t = cv2.resize(t, (int(t.shape[1] * 400 / t.shape[0]), 400))
    cv2.putText(t, f'v{k:02d}', (5, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2)
    tiles.append(t)
cv2.imwrite(outp, np.hstack(tiles), [cv2.IMWRITE_JPEG_QUALITY, 85]); print(outp)
