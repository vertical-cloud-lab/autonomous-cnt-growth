"""Run every per-view fit with the final cameras and combine them into one table (JSON + markdown)."""
import sys, json, numpy as np
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import dimfit, camfit, fitview
cams = json.load(open('/tmp/recon/views/cams.json'))
G = dimfit.G; kp = G.keypoints()
GROUPS = {
    'box_WH': (['W', 'H'], ['i06', 'i40', 'i22', 'i47', 'i16', 'i11', 'i33', 'i03', 'i02', 'i04', 'i01', 'i45']),
    'box_L': (['L'], ['i06', 'i40', 'i22', 'i47', 'i16', 'i11', 'i33', 'i02', 'i04', 'i01', 'i45']),
    'top': (['X_BOLT', 'CB_D', 'SET_Y', 'SET_D', 'NOTCH_W', 'X_LOAD'], ['i06', 'i40', 'i22', 'i47', 'i16', 'i33', 'i03', 'i02', 'i04']),
    'top_nonotch': (['X_BOLT', 'CB_D', 'SET_Y', 'SET_D'], ['i01', 'i45']),
    'end': (['T', 'PIN_Y', 'PIN_Z', 'PIN_D'], ['i11', 'i02', 'i01']),
    'lp': (['X_LP', 'TAP_D'], ['i40', 'i22', 'i06', 'i02', 'i01', 'i47', 'i04', 'i45']),
}
LOCAL = {'lp': (['lp_top', 'lp_bot'], False)}
BOUNDS = dict(X_LP=(1.19, 1.26), TAP_D=(0.09, 0.16), W=(0.85, 0.95), H=(0.58, 0.68), L=(1.30, 1.40), X_BOLT=(0.14, 0.21), CB_D=(0.18, 0.30), SET_Y=(0.24, 0.31), SET_D=(0.08, 0.15),
              NOTCH_W=(0.22, 0.28), X_LOAD=(1.19, 1.27), T=(0.06, 0.10), PIN_Y=(0.22, 0.28), PIN_Z=(0.28, 0.36), PIN_D=(0.10, 0.15))
per = {}
for gname, (names, views) in GROUPS.items():
    for v in views:
        grp, free = LOCAL.get(gname, (None, True))
        r = dimfit.fit(v, cams, names, grp, free_cam=free)
        for n in names:
            per.setdefault(n, {})[v] = dict(val=r['dims'][n], sd=r['sd'][n], med=r['med'])
json.dump(per, open('/tmp/recon/views/perview_dims.json', 'w'), indent=1)
SYS = 0.002  # in.; edge localization on chamfered / anodized edges, per dimension
out = {}
for n, d in per.items():
    lo, hi = BOUNDS[n]
    vals = [(v, x['val'], x['sd']) for v, x in d.items() if np.isfinite(x['sd']) and 0 < x['sd'] < 0.02 and lo < x['val'] < hi and x['med'] < (3.0 if v == 'i01' else 2.5)]
    if not vals: continue
    a = np.array([x[1] for x in vals]); med = np.median(a); mad = max(1.4826 * np.median(np.abs(a - med)), 0.002)
    keep = [x for x in vals if abs(x[1] - med) < 3 * mad]
    b = np.array([x[1] for x in keep]); m = b.mean(); sd = b.std(ddof=1) if len(b) > 1 else np.nan
    unc = np.sqrt((sd / np.sqrt(len(b)) if len(b) > 1 else max(x[2] for x in keep)) ** 2 + SYS ** 2)
    out[n] = dict(mean=float(m), std=float(sd), n=len(b), unc=float(unc), views=[x[0] for x in keep],
                  rejected=[v for v in d if v not in [x[0] for x in keep]])
    print(f"{n:8s} {m:.4f} in ({m * 25.4:.3f} mm) +- {unc:.4f} in ({unc * 25.4:.3f} mm); std {sd:.4f}; n {len(b)}; views {','.join(x[0] for x in keep)}; dropped {','.join(out[n]['rejected'])}")
pairs = [(v, per['X_LOAD'][v]['val'] - per['X_LP'][v]['val']) for v in per.get('X_LP', {}) if v in per.get('X_LOAD', {})
         and v in out['X_LP']['views'] and v in out['X_LOAD']['views']]
if pairs:
    a = np.array([p[1] for p in pairs])
    out['NOTCH_OFFSET'] = dict(mean=float(a.mean()), std=float(a.std(ddof=1)) if len(a) > 1 else None, n=len(a), unc=float(np.sqrt((a.std(ddof=1) / np.sqrt(len(a))) ** 2 + 0.002 ** 2)) if len(a) > 1 else None, views=[p[0] for p in pairs], values=[float(x) for x in a])
    print('notch offset (X_LOAD - X_LP), paired:', out['NOTCH_OFFSET'])
json.dump(out, open('/tmp/recon/views/combined_dims.json', 'w'), indent=1)
# keypoint reprojection error with the final cameras
rough = json.load(open('/tmp/recon/views/rough_obs.json'))
rep = {}
for v, c in cams.items():
    try:
        obs = json.load(open(f'/tmp/recon/views/{v}_obs.json')); src = 'sub-pixel edge corners'
    except FileNotFoundError:
        obs = rough.get(v, {}); src = 'hand-picked corners'
    names = [k for k in obs if k in kp]
    if not names: continue
    P = np.array([kp[k] for k in names], float); o = np.array([obs[k] for k in names], float)
    pr, _ = camfit.project(P, c['f'], c['cx'], c['cy'], np.array(c['rvec']), np.array(c['tvec']), c.get('k1', 0.0))
    e = np.linalg.norm(pr - o, axis=1)
    rep[v] = dict(rms=float(np.sqrt(np.mean(e ** 2))), max=float(e.max()), n=len(e), source=src)
    print(f"{v}: keypoint reprojection rms {rep[v]['rms']:.2f} px, max {e.max():.2f} px, n {len(e)} ({src})")
json.dump(rep, open('/tmp/recon/views/reproj.json', 'w'), indent=1)
