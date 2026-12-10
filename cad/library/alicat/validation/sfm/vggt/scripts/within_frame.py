"""Within-frame ratios (no cross-frame registration): top face depth extent (D) and face extents (W, H) from one depth map."""
import json, sys, numpy as np
run = sys.argv[1]; out = {}
d = np.load(f'/tmp/vggt/runs/{run}/pred.npz')
for er in ('0', '2'):
    J = json.load(open(f'/tmp/vggt/runs/{run}/faces_er{er}.json'))
    F = {}
    for r in J['rows']: F.setdefault(round(r['t'], 2), {})[r['face']] = r
    ex = lambda r, a: r['ext'][a][1] - r['ext'][a][0]
    rows = []
    for t, f in sorted(F.items()):
        face = 'back' if ('back' in f and f['back']['npts'] > 3000) else ('front' if ('front' in f and f['front']['npts'] > 3000) else None)
        if face is None or 'top' not in f or f['top']['npts'] < 3000: continue
        W = ex(f[face], 'u'); row = dict(t=t, face=face, D_top_over_W=ex(f['top'], 'v') / W, D_top_over_Wtop=ex(f['top'], 'v') / ex(f['top'], 'u'),
                                         Wtop_over_W=ex(f['top'], 'u') / W, H_ext_over_W=ex(f[face], 'w') / W)
        if 'flowtop' in f and f['flowtop']['npts'] > 1000:
            row['H_top_flow_over_W'] = (f['top']['center'][2] - f['flowtop']['center'][2]) / W
        rows.append(row)
    res = {}
    for key in ('D_top_over_W', 'D_top_over_Wtop', 'Wtop_over_W', 'H_ext_over_W', 'H_top_flow_over_W'):
        for grp, sel in (('back_views', lambda r: r['face'] == 'back'), ('front_views', lambda r: r['face'] == 'front'), ('all', lambda r: True)):
            v = np.array([r[key] for r in rows if sel(r) and key in r])
            if len(v) == 0: continue
            bs = [np.median(np.random.default_rng(k).choice(v, len(v))) for k in range(1000)]
            res[f'{key}|{grp}'] = dict(n=len(v), median=float(np.median(v)), sd=float(np.std(v, ddof=1)) if len(v) > 1 else None, boot68=np.percentile(bs, [16, 84]).round(4).tolist())
    out[f'er{er}'] = dict(frames=rows, summary=res)
    print(f'== erosion {er} px (at 518 px input)')
    for k, v in res.items(): print('  %-34s n=%2d median %.3f sd %s boot68 %s' % (k, v['n'], v['median'], None if v['sd'] is None else round(v['sd'], 3), v['boot68']))
json.dump(out, open(f'/tmp/vggt/runs/{run}/within_frame.json', 'w'), indent=1)
