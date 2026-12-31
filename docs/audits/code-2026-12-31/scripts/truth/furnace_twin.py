import json, sys, time
import numpy as np
from common import *
from scipy import optimize
d = json.load(open(ROOT + '/twin/report/out/twin_truth/furnace_ceilings.json'))
case = "furnace, water set by a bubbler, gas at the substrate temperature"
fixed, tied = {"f_He": 0.0}, {"T_p": "T_s"}
free = [i for i, n in enumerate(G.NAMES) if n not in fixed and n not in tied]
def recipes(Uf):
    U = np.full((len(Uf), G.D), 0.5); U[:, free] = np.clip(Uf, 0, 1); X = G.from_unit(U)
    for n, v in fixed.items(): X[:, G.NAMES.index(n)] = v
    for n, s in tied.items(): X[:, G.NAMES.index(n)] = X[:, G.NAMES.index(s)]
    return X
t0 = time.time()
for s in [int(v) for v in sys.argv[1].split(',')]:
    tr = T.Truth(seed=s)
    Hf = lambda Uf: H_fast(tr, recipes(Uf))
    f = lambda u: -float(Hf(u[None])[0])
    committed = [r for r in d['rows'] if r['case'] == case and r['seed'] == s][0]['H_max_um']
    rng = np.random.default_rng(77 + s)
    best = 0
    for i in range(50):
        r = optimize.minimize(f, rng.random(len(free)), method='L-BFGS-B', bounds=[(0, 1)] * len(free), options=dict(maxiter=500))
        best = max(best, -r.fun)
    rde = optimize.differential_evolution(lambda U: -Hf(U.T), [(0, 1)] * len(free), seed=s, maxiter=1500, tol=1e-12, polish=False, popsize=40, vectorized=True, updating='deferred')
    best = max(best, -rde.fun)
    print(f'seed {s}: committed bubbler-furnace ceiling {committed:.1f}; 50 random L-BFGS-B + DE best {best:.1f}; ratio {best/committed:.5f} [{time.time()-t0:.0f}s]', flush=True)
