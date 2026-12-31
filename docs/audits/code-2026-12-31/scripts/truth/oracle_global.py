"""Does the twin oracle's dense search (65,536 Sobol, L-BFGS-B from best 32, Nelder-Mead) find the global max of H?"""
import time, json, math, sys
import numpy as np
from common import *
from scipy import optimize
o = json.load(open(ROOT + '/twin/out/truth/oracle.json'))
seeds = [int(s) for s in sys.argv[1].split(',')] if len(sys.argv) > 1 else list(range(16))
rows = []
t0 = time.time()
for s in seeds:
    tr = T.Truth(seed=s)
    Hf = lambda U: H_fast(tr, G.from_unit(np.clip(U, 0, 1)))
    f = lambda u: -float(Hf(u[None])[0])
    fv = lambda U: -Hf(U.T)
    best_v, best_u = o['seeds'][str(s)]['H']['max'], np.array(o['seeds'][str(s)]['H']['u_star'])
    found = []
    for ds in range(3):
        r = optimize.differential_evolution(fv, [(0, 1)] * G.D, seed=100 + ds, maxiter=2000, tol=1e-12, polish=False,
                                            popsize=40, vectorized=True, updating='deferred')
        r2 = optimize.minimize(f, r.x, method='L-BFGS-B', bounds=[(0, 1)] * G.D, options=dict(maxiter=500))
        v = max(-r.fun, -r2.fun)
        found.append(v)
        if v > best_v * (1 + 1e-9):
            best_v, best_u = v, np.clip(r2.x if -r2.fun >= -r.fun else r.x, 0, 1)
    # random starts
    rng = np.random.default_rng(s)
    rs = []
    for i in range(40):
        r = optimize.minimize(f, rng.random(G.D), method='L-BFGS-B', bounds=[(0, 1)] * G.D, options=dict(maxiter=500))
        rs.append(-r.fun)
        if -r.fun > best_v * (1 + 1e-9):
            best_v, best_u = -r.fun, np.clip(r.x, 0, 1)
    ver = float(tr.expected(G.from_unit(best_u[None])[0])['H'])
    om = o['seeds'][str(s)]['H']['max']
    rows.append((s, om, max(found), max(rs), ver, ver / om))
    print(f'seed {s}: oracle {om:.1f}  DE best {max(found):.1f} (3 runs {np.round(found,1)})  40 random L-BFGS-B best {max(rs):.1f}  '
          f'verified {ver:.1f}  ratio {ver/om:.5f}  [{time.time()-t0:.0f}s]', flush=True)
    if ver / om > 1 + 1e-6:
        print('   new u*', np.round(best_u, 4).tolist(), flush=True)
