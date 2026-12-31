import json, sys, time
import numpy as np
from common import *
from scipy import optimize
o = json.load(open(ROOT + '/twin/out/truth/oracle.json'))
t0 = time.time()
for s in [int(v) for v in sys.argv[1].split(',')]:
    tr = T.Truth(seed=s)
    P = lambda U: tr.expected_batch(G.from_unit(np.clip(U, 0, 1)))['perf']
    f = lambda u: -float(P(u[None])[0])
    om = o['seeds'][str(s)]['perf']['max']
    best = 0
    rng = np.random.default_rng(5 + s)
    for i in range(30):
        r = optimize.minimize(f, rng.random(G.D), method='L-BFGS-B', bounds=[(0, 1)] * G.D, options=dict(maxiter=300))
        best = max(best, -r.fun)
    rde = optimize.differential_evolution(lambda U: -P(U.T), [(0, 1)] * G.D, seed=s, maxiter=600, tol=1e-12, polish=False, popsize=30, vectorized=True, updating='deferred')
    r2 = optimize.minimize(f, rde.x, method='L-BFGS-B', bounds=[(0, 1)] * G.D)
    best = max(best, -rde.fun, -r2.fun)
    print(f'seed {s}: oracle perf {om:.4f}; 30 random L-BFGS-B + DE best {best:.4f}; ratio {best/om:.4f} [{time.time()-t0:.0f}s]', flush=True)
