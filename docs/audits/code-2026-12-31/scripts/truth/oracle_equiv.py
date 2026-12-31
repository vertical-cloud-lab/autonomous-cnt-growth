import time, json
import numpy as np
from common import *
from scipy.stats import qmc
tr = T.Truth(seed=0)
U = qmc.Sobol(G.D, scramble=True, seed=3).random(4096)
X = G.from_unit(U)
t0 = time.time(); e = tr.expected_batch(X); t1 = time.time()
h = H_fast(tr, X); t2 = time.time()
print('expected_batch 4096 pts: %.2fs; H_fast: %.3fs; max |diff| %.3g' % (t1 - t0, t2 - t1, np.max(np.abs(e['H'] - h))))
o = json.load(open(ROOT + '/twin/out/truth/oracle.json'))
for s in (0, 7):
    tr = T.Truth(seed=s)
    u = np.array(o['seeds'][str(s)]['H']['u_star'])
    print('seed', s, 'oracle max', o['seeds'][str(s)]['H']['max'], 'recomputed', H_fast(tr, G.from_unit(u[None]))[0], tr.expected(G.from_unit(u[None])[0])['H'])
print('coupon offsets', tr._Truth__growth.coupon.offsets_K, tr._Truth__growth.coupon.source)
