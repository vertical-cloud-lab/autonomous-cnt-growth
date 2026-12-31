import json
import numpy as np
from common import *
o = json.load(open(ROOT + '/twin/out/truth/oracle.json'))
for s in (2, 6, 8):
    tr = T.Truth(seed=s)
    x = G.from_unit(np.array(o['seeds'][str(s)]['H']['u_star'])[None])[0]
    h0 = tr.expected(x)['H']
    worst = 0
    for f in (1.05, 1.10, 1.20):
        x2 = x.copy(); x2[G.I_AL] *= f
        worst = max(worst, tr.expected(x2)['H'] / o['seeds'][str(s)]['H']['max'])
    print(f'seed {s}: AlOx* {x[G.I_AL]:.2f} nm; H at x* / max = {h0/o["seeds"][str(s)]["H"]["max"]:.8f}; with AlOx x1.05-1.2 (outside the box): max share {worst:.8f}')
