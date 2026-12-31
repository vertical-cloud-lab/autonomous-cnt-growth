"""More random L-BFGS-B starts per seed; count distinct local maxima and compare with the oracle."""
import time, json, math, sys
import numpy as np
from common import *
from scipy import optimize
o = json.load(open(ROOT + '/twin/out/truth/oracle.json'))
seeds = [int(s) for s in sys.argv[1].split(',')]
nst = int(sys.argv[2])
t0 = time.time()
for s in seeds:
    tr = T.Truth(seed=s)
    Hf = lambda U: H_fast(tr, G.from_unit(np.clip(U, 0, 1)))
    f = lambda u: -float(Hf(u[None])[0])
    om = o['seeds'][str(s)]['H']['max']
    rng = np.random.default_rng(1000 + s)
    rs, us = [], []
    for i in range(nst):
        r = optimize.minimize(f, rng.random(G.D), method='L-BFGS-B', bounds=[(0, 1)] * G.D, options=dict(maxiter=500, eps=1e-7))
        rs.append(-r.fun); us.append(np.clip(r.x, 0, 1))
    rs = np.array(rs); i = int(np.argmax(rs))
    ver = float(tr.expected(G.from_unit(us[i][None])[0])['H'])
    top = np.sort(rs)[::-1]
    # distinct maxima (within 0.1 %)
    d = [top[0]]
    for v in top[1:]:
        if all(abs(v - w) / w > 1e-3 for w in d):
            d.append(v)
    print(f'seed {s}: oracle {om:.1f}; {nst} random starts best {ver:.1f} ratio {ver/om:.6f}; share of starts within 0.1% of oracle '
          f'{np.mean(rs >= om*(1-1e-3)):.2f}; distinct maxima>1000um {len([v for v in d if v>1000])}, top3 {np.round(d[:3],0)} [{time.time()-t0:.0f}s]', flush=True)
