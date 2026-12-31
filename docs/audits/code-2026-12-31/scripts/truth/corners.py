import itertools, warnings
import numpy as np
from common import *
warnings.simplefilter('error')    # any numpy warning (overflow, divide, invalid) raises
tr = T.Truth(seed=3)
U = np.array(list(itertools.product([0.0, 1.0], repeat=G.D)))
X = G.from_unit(U)
bad = 0
try:
    e = tr.expected_batch(X)
    for k, v in e.items():
        v = np.asarray(v, float)
        if not np.all(np.isfinite(v)):
            print('non-finite in expected_batch', k, int((~np.isfinite(v)).sum())); bad += 1
except Exception as ex:
    print('expected_batch raised at corners:', type(ex).__name__, ex); bad += 1
rng = np.random.default_rng(0)
nwarn = 0
for fid in ('insitu', 'final', 'indent', 'indent_cyclic', 'sem'):
    for i in range(0, len(X), 7):
        try:
            o = tr.sample(X[i], rng, fidelity=fid)
        except Exception as ex:
            nwarn += 1
            if nwarn < 4:
                print('sample raised', fid, 'corner', U[i].astype(int), type(ex).__name__, str(ex)[:100])
print('corners checked', len(X), 'expected_batch problems', bad, 'sample exceptions/warnings', nwarn)
