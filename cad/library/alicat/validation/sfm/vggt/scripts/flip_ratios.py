"""D, W, H from the dense-flip VGGT run, with and without a per-frame depth-scale correction about each camera center
(scale chosen so every frame's top plane lands on the back-view frames' top plane; checked against the W extent)."""
import sys, json, numpy as np
run, er = sys.argv[1], sys.argv[2]
d = np.load(f'/tmp/vggt/runs/{run}/pred.npz'); Rb = np.load(f'/tmp/vggt/runs/{run}/box_axes.npy')
E = d['extrinsic']; cams = np.array([-e[:3, :3].T @ e[:3, 3] for e in E]) @ Rb.T
J = json.load(open(f'/tmp/vggt/runs/{run}/faces_er{er}.json')); rows = J['rows']
F = {}
for r in rows: F.setdefault(r['s'], {})[r['face']] = r
back_fr = [s for s in F if 'back' in F[s] and 'top' in F[s] and F[s]['back']['npts'] > 3000]
front_fr = [s for s in F if 'front' in F[s] and 'top' in F[s] and F[s]['front']['npts'] > 3000]
t = d['t']
print('back frames', [round(t[s], 2) for s in back_fr]); print('front frames', [round(t[s], 2) for s in front_fr])
def ext(r, ax): a = r['ext'][ax]; return a[1] - a[0]
w_ref = np.median([F[s]['top']['center'][2] for s in back_fr])
out = {}
for corr in (False, True):
    res = {'back_v': [], 'front_v': [], 'W_back': [], 'W_front': [], 'W_top': [], 'H_back': [], 'H_front': [], 'flowtop_w': [], 'top_w': [], 'lam': {}, 'lamW': {}}
    Wref = np.median([ext(F[s]['back'], 'u') for s in back_fr])
    for s in back_fr + front_fr:
        C = cams[s]; ctop = np.array(F[s]['top']['center'])
        lam = (w_ref - C[2]) / (ctop[2] - C[2]) if corr else 1.0
        res['lam'][round(float(t[s]), 2)] = round(float(lam), 4)
        face = 'back' if s in back_fr else 'front'
        res['lamW'][round(float(t[s]), 2)] = round(float(Wref / ext(F[s][face], 'u')), 4)
        cf = C + lam * (np.array(F[s][face]['center']) - C)
        res[face + '_v'].append(cf[1]); res['W_' + face].append(lam * ext(F[s][face], 'u')); res['H_' + face].append(lam * ext(F[s][face], 'w'))
        res['W_top'].append(lam * ext(F[s]['top'], 'u')); res['top_w'].append((C + lam * (ctop - C))[2])
        if 'flowtop' in F[s] and F[s]['flowtop']['npts'] > 1000:
            res['flowtop_w'].append((C + lam * (np.array(F[s]['flowtop']['center']) - C))[2])
    D = np.median(res['front_v']) - np.median(res['back_v'])
    W = np.median(res['W_back'] + res['W_front'])
    rng = np.random.default_rng(0); bs = []
    for _ in range(2000):
        bv = rng.choice(res['back_v'], len(res['back_v'])); fv = rng.choice(res['front_v'], len(res['front_v']))
        ww = rng.choice(res['W_back'] + res['W_front'], len(res['W_back'] + res['W_front']))
        bs.append((np.median(fv) - np.median(bv)) / np.median(ww))
    H_ext = np.median(res['H_back'] + res['H_front'])
    H_flow = np.median(res['top_w']) - np.median(res['flowtop_w']) if res['flowtop_w'] else float('nan')
    key = 'corrected' if corr else 'raw'
    out[key] = dict(D=D, W=W, D_over_W=D / W, D_over_W_boot_p16_p84=np.percentile(bs, [16, 84]).tolist(),
                    W_top_over_W=np.median(res['W_top']) / W, H_ext_over_W=H_ext / W, H_flowtop_over_W=H_flow / W,
                    back_v=res['back_v'], front_v=res['front_v'], W_each=res['W_back'] + res['W_front'], lam=res['lam'], lamW=res['lamW'])
    print(f'--- {key} (er={er}) D/W = {D / W:.3f}  boot68 {np.round(np.percentile(bs, [16, 84]), 3)}  W_top/W {np.median(res["W_top"]) / W:.3f}  H_ext/W {H_ext / W:.3f}  H(top-flowtop)/W {H_flow / W:.3f}')
    print('   back_v', np.round(res['back_v'], 3), ' front_v', np.round(res['front_v'], 3))
    print('   W each', np.round(res['W_back'] + res['W_front'], 3))
    print('   lam(top plane)', res['lam']); print('   lam(W extent) ', res['lamW'])
json.dump(out, open(f'/tmp/vggt/runs/{run}/ratios_er{er}.json', 'w'), indent=1, default=float)
