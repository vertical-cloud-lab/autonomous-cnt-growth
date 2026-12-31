import json
import numpy as np
from common import *
from scipy.stats import qmc
o = json.load(open(ROOT + '/twin/out/truth/oracle.json'))
tr = T.Truth(seed=0)
U = qmc.Sobol(G.D, scramble=True, seed=5).random(8192)
X = G.from_unit(U)
e = tr.expected_batch(X)
cr = e['cyc_retention']
print('cyc_retention over 8192 recipes: min %.6f max %.6f (constant: 1 - D_inf (1 - 100^-p) = %.6f)' % (
    cr.min(), cr.max(), 1 - tr._Truth__mech.p['D_inf'] * (1 - 100 ** (-tr._Truth__mech.p['p_cyc']))))
# hidden-field SDs per seed (over the box)
gt = tr._Truth__growth
sds = []
for s in range(16):
    g = T.Truth(seed=s)._Truth__growth
    lv, lt, ln = g.hidden_logs(X)
    sds.append((lv.std(), lt.std(), ln.std()))
sds = np.array(sds)
print('hidden field log SD over the box, mean over 16 seeds (doc 0.06/0.08/0.10):', np.round(sds.mean(0), 4), 'range lv', np.round([sds[:,0].min(), sds[:,0].max()], 3))
# fault probability and conversion at each seed's oracle optimum
fp, conv, tc, tg = [], [], [], []
for s in range(16):
    t = T.Truth(seed=s)
    xs = G.from_unit(np.array(o['seeds'][str(s)]['H']['u_star'])[None])[0]
    fp.append(t.fault_prob(xs)); st = t._Truth__growth.state(xs[None], stripe=np.ones(1, int))
    conv.append(st['a'][0]); tc.append(st['t_c'][0]); tg.append(xs[G.I_TG])
print('fault_prob at the 16 optima: median %.3f, range %.3f-%.3f; preheat conversion median %.3f' % (np.median(fp), min(fp), max(fp), np.median(conv)))
print('t_c at optima (min):', np.round(tc, 1))
print('t_g at optima (min):', np.round(tg, 1))
# Q at optima
print('Q at optima (sccm):', np.round([o['seeds'][str(s)]['H']['x_star']['Q'] for s in range(16)], 0))
print('T_p at optima (C):', np.round([o['seeds'][str(s)]['H']['x_star']['T_p'] for s in range(16)], 0))
# share of the box with forests, Sobol best vs max
print('Sobol best / max per seed:', np.round([o['seeds'][str(s)]['H']['sobol']['best'] / o['seeds'][str(s)]['H']['max'] for s in range(16)], 3))
print('frac of Sobol within 5% of max:', [o['seeds'][str(s)]['H']['sobol']['frac_within_5pct'] for s in range(4)])
