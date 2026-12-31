from pathlib import Path as _P
_REPO = str(_P(__file__).resolve().parents[5])   # the repo root
import sys, json, math, time
import numpy as np
ROOT = _REPO
sys.path.insert(0, ROOT)
sys.path.insert(0, ROOT + '/simulation/campaign')
import virtual_lab as V
from scipy import optimize
CONV_FIXED = {"f_He": 0.0, "water": 10.0}
CONV_TIED = {"T_p": "T_s"}
def furnace_x(X):
    X = np.array(X, float, copy=True)
    for name, val in CONV_FIXED.items():
        X[:, V.NAMES.index(name)] = val
    for name, src in CONV_TIED.items():
        X[:, V.NAMES.index(name)] = X[:, V.NAMES.index(src)]
    return X
tr = V.Truth()
H = lambda U: tr.targets(furnace_x(V.from_unit(np.clip(U, 0, 1))))['H']
f = lambda u: -math.log(H(u[None])[0] + 1)
fv = lambda U: -np.log(H(U.T) + 1)
best = 0
for s in range(3):
    r = optimize.differential_evolution(fv, [(0, 1)] * V.D, seed=s, maxiter=1500, tol=1e-12, polish=False, popsize=30, vectorized=True, updating='deferred')
    r2 = optimize.minimize(f, r.x, method='L-BFGS-B', bounds=[(0, 1)] * V.D)
    v = math.exp(-min(r.fun, r2.fun)) - 1
    best = max(best, v)
    print('DE', s, v, flush=True)
rng = np.random.default_rng(0)
rs = []
for i in range(60):
    r = optimize.minimize(f, rng.random(V.D), method='L-BFGS-B', bounds=[(0, 1)] * V.D)
    rs.append(math.exp(-r.fun) - 1)
print('60 random L-BFGS-B best', max(rs), 'committed 418.81038953088625; ratio', max(best, max(rs)) / 418.81038953088625)
