import json, time
import numpy as np
from common import *
from scipy import optimize
o = json.load(open(ROOT + '/twin/out/truth/oracle.json'))
iq = G.I_Q
t0 = time.time()
rows = []
for s in range(16):
    tr = T.Truth(seed=s)
    u0 = np.array(o['seeds'][str(s)]['H']['u_star']); hmax = o['seeds'][str(s)]['H']['max']
    out = []
    for qu in (0.0, 0.5, 1.0):
        free = [i for i in range(G.D) if i != iq]
        def f(v):
            u = u0.copy(); u[free] = np.clip(v, 0, 1); u[iq] = qu
            return -float(H_fast(tr, G.from_unit(u[None]))[0])
        best = -f(u0[free])
        rng = np.random.default_rng(s)
        for k in range(8):
            st = u0[free] if k == 0 else np.clip(u0[free] + rng.normal(0, 0.1, len(free)), 0, 1)
            r = optimize.minimize(f, st, method='L-BFGS-B', bounds=[(0, 1)] * len(free))
            best = max(best, -r.fun)
        out.append(best / hmax)
    rows.append(out)
    print(f'seed {s}: Q* {o["seeds"][str(s)]["H"]["x_star"]["Q"]:.0f} sccm; best H with Q fixed at 200 / 632 / 2000 sccm as share of max: {np.round(out, 3)} [{time.time()-t0:.0f}s]', flush=True)
rows = np.array(rows)
print('median share at Q=200, 632, 2000:', np.round(np.median(rows, 0), 3), 'min', np.round(rows.min(0), 3))
