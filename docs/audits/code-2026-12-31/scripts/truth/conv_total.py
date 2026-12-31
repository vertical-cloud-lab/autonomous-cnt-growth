import json
import numpy as np
from common import *
from twin.facility import _final_only
o = json.load(open(ROOT + '/twin/out/truth/oracle.json'))
tr = T.Truth(seed=0)
xb = G.byu_baseline()[0].copy(); xb[G.I_TG] = 10.0
xs = G.from_unit(np.array(o['seeds']['0']['H']['u_star'])[None])[0]
for name, x in (('BYU baseline 10 min', xb), ('oracle x* seed 0', xs)):
    rng = np.random.default_rng(3)
    a = np.array([tr.sample(x, rng, fidelity='final')['H_um'][1, -1] for _ in range(3000)])
    b = np.array([_final_only(tr.sample(x, rng, fidelity='insitu'))['H_um'][1, -1] for _ in range(3000)])
    print(f'{name}: total CV of the middle stripe final height (all scatter): optical final {a.std()/a.mean():.4f}; facility conventional path {b.std()/b.mean():.4f}')
