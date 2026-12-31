"""Is the stand-in lab's truth_max.json the global max of V.Truth().targets H over the box?"""
from pathlib import Path as _P
_REPO = str(_P(__file__).resolve().parents[5])   # the repo root

import sys, json, math, time
import numpy as np
sys.path.insert(0, _REPO + '/simulation/campaign')
import virtual_lab as V
from scipy import optimize

tr = V.Truth()
tm = json.load(open(_REPO + '/simulation/campaign/out/truth_max.json'))
print('committed H_max_um', tm['H_max_um'], flush=True)
u0 = np.array(tm['u_star'])
print('recomputed at committed u_star', tr.targets(V.from_unit(u0[None]))['H'][0], flush=True)

def H(U):
    return tr.targets(V.from_unit(np.clip(U, 0, 1)))['H']
f = lambda u: -math.log(H(u[None])[0] + 1.0)
t0 = time.time()
rng = np.random.default_rng(12345)
best = (tm['H_max_um'], u0)
res = []
for i in range(int(sys.argv[1]) if len(sys.argv) > 1 else 60):
    u = rng.random(V.D)
    r = optimize.minimize(f, u, method='L-BFGS-B', bounds=[(0, 1)] * V.D)
    v = math.exp(-r.fun) - 1
    res.append(v)
    if v > best[0] + 1e-6:
        best = (v, np.clip(r.x, 0, 1))
print(len(res), 'random-start L-BFGS-B: max', max(res), 'quantiles 50/90', np.quantile(res, [0.5, 0.9]), f'{time.time()-t0:.0f}s', flush=True)
# vectorized DE
fv = lambda U: -np.log(H(U.T) + 1.0)
for s in range(2):
    r = optimize.differential_evolution(fv, [(0, 1)] * V.D, seed=s, maxiter=1500, tol=1e-10, polish=False, popsize=40, vectorized=True, updating='deferred')
    r2 = optimize.minimize(f, r.x, method='L-BFGS-B', bounds=[(0, 1)] * V.D)
    v = math.exp(-min(r.fun, r2.fun)) - 1
    print('DE seed', s, v, f'{time.time()-t0:.0f}s', flush=True)
    if v > best[0] + 1e-6:
        best = (v, np.clip(r2.x if r2.fun < r.fun else r.x, 0, 1))
print('best found', best[0], 'ratio to committed', best[0] / tm['H_max_um'])
print('u_best', np.round(best[1], 4))
print('x_best', dict(zip(V.NAMES, np.round(V.from_unit(best[1][None])[0], 4))))
print(f'{time.time()-t0:.0f}s')
