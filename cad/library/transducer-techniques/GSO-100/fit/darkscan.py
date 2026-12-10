"""Counterbore floor by its shadow line: the concave wall-floor corner is the darkest curve inside the bore.
For d below the plate seam (0.09 to 0.22 in.), project the visible far-side arc of the junction circle at the
calibrated camera and take the mean gray level along it; the minimum gives d. Reported with the contrast of
the minimum against the scan's median, and the second-darkest separated minimum."""
import sys, os, json, glob
import numpy as np, cv2, importlib.util
here = os.path.dirname(os.path.abspath(__file__))
build = os.environ.get('GSO_BUILD', os.path.join(here, '..', 'build.py'))
spec = importlib.util.spec_from_file_location('g', build); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
IN = 25.4
cams = json.load(open('/tmp/recon/views/cams.json'))
OUT = sys.argv[1]; VIEWS = sys.argv[2:]
DS = np.round(np.arange(0.090, 0.2201, 0.002), 4)
res = {}
for vid in VIEWS:
    cam = cams[vid]; R, _ = cv2.Rodrigues(np.array(cam['rvec'], float)); t = np.array(cam['tvec'], float)
    C = -R.T @ t
    im = cv2.imread(glob.glob(f'/tmp/recon/src/img/{vid}.*')[0], cv2.IMREAD_GRAYSCALE).astype(np.float32)
    im = cv2.GaussianBlur(im, (0, 0), 1.0)
    a = np.linspace(0, 2 * np.pi, 720, endpoint=False)
    r = g.CB_D / 2 - 0.004
    sc, nv = [], []
    for d in DS:
        P = np.c_[(g.X_BOLT + r * np.cos(a)) * IN, r * np.sin(a) * IN, np.full(720, (g.H - d) * IN)]
        lam = (g.H * IN - P[:, 2]) / (C[2] - P[:, 2]); Q = P + lam[:, None] * (C - P)
        vis = (Q[:, 0] / IN - g.X_BOLT) ** 2 + (Q[:, 1] / IN) ** 2 < (g.CB_D / 2 - 0.006) ** 2
        Pc = P @ R.T + t
        u = cam['f'] * Pc[:, 0] / Pc[:, 2] + cam['cx']; v = cam['f'] * Pc[:, 1] / Pc[:, 2] + cam['cy']
        ok = vis & (u > 1) & (v > 1) & (u < im.shape[1] - 2) & (v < im.shape[0] - 2)
        nv.append(int(ok.sum()))
        if ok.sum() < 15:
            sc.append(np.nan); continue
        sc.append(float(np.mean(cv2.remap(im, u[ok].astype(np.float32)[:, None], v[ok].astype(np.float32)[:, None], cv2.INTER_LINEAR)[:, 0])))
    sc = np.array(sc); okd = np.isfinite(sc)
    if okd.sum() < 5:
        continue
    i = int(np.nanargmin(np.where(okd, sc, np.inf)))
    j = int(np.argmin(np.where(okd & (np.abs(DS - DS[i]) > 0.02), sc, np.inf)))
    last = np.nonzero(okd)[0][-1]
    res[vid] = dict(d_dark_in=float(DS[i]), gray=round(float(sc[i]), 1), median=round(float(np.nanmedian(sc[okd])), 1),
                    second_d_in=float(DS[j]), second_gray=round(float(sc[j]), 1), n_vis=nv[i], at_visibility_limit=bool(i == last),
                    deepest_visible_in=float(DS[last]), scan=[None if not np.isfinite(x) else round(float(x), 1) for x in sc])
    print(vid, res[vid]['d_dark_in'], 'gray', res[vid]['gray'], 'median', res[vid]['median'], '2nd', res[vid]['second_d_in'], res[vid]['second_gray'],
          'n', res[vid]['n_vis'], 'LIMIT' if res[vid]['at_visibility_limit'] else '', 'deepest visible', res[vid]['deepest_visible_in'], flush=True)
json.dump(dict(ds_in=DS.tolist(), views=res), open(OUT, 'w'), indent=0)
