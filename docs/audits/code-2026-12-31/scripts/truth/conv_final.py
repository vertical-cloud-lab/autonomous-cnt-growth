"""TRUTH.md: 'final' (the conventional lab) is one optical height, sqrt(2^2 + (2 % H)^2). The facility's conventional
furnace (twin/facility.py:1362) samples 'insitu' (or 'indent') and keeps the camera's last reading (_final_only).
Compare the measured final height's scatter about the noise-free stripe height in both paths."""
import numpy as np
from common import *
from twin.facility import _final_only
tr = T.Truth(seed=0)
x = G.byu_baseline()[0].copy(); x[G.I_TG] = 10.0
X = [('BYU baseline 10 min', x), ('oracle x* seed 0', None)]
import json
o = json.load(open(ROOT + '/twin/out/truth/oracle.json'))
X[1] = ('oracle x* seed 0', G.from_unit(np.array(o['seeds']['0']['H']['u_star'])[None])[0])
for name, x in X:
    # remove run-level growth scatter so only measurement noise remains: zero the intrinsic and input scatter
    quiet = dict(dT=0, dW=0, dW_abs=0, dQ=0, dTp=0, run_lv=0, run_lt=0, run_ln=0, str_lv=0, str_lt=0, str_ln=0, lt_cliff=0)
    tq = T.Truth(seed=0, noise=quiet)
    rng = np.random.default_rng(1)
    Hf, Hc, sf, sc = [], [], [], []
    for i in range(4000):
        a = tq.sample(x, rng, fidelity='final')
        b = _final_only(tq.sample(x, rng, fidelity='insitu'))
        Hf.append(a['H_um'][:, -1]); Hc.append(b['H_um'][:, -1])
        sf.append(a['sigma']['H_um'][:, -1]); sc.append(b['sigma']['H_um'][:, -1])
    Hf, Hc = np.array(Hf), np.array(Hc)
    Htrue = np.median(Hf, 0)
    print(f'{name}: true stripe heights {np.round(Htrue,1)} um')
    print(f'   final (optical) relative SD per stripe {np.round(Hf.std(0)/Hf.mean(0),4)}; reported sigma/H {np.round(np.mean(sf,0)/Htrue,4)}')
    print(f'   facility path (insitu + _final_only) relative SD {np.round(Hc.std(0)/Hc.mean(0),4)}; reported sigma/H {np.round(np.mean(sc,0)/Htrue,4)}')
    print(f'   keys returned by final fidelity: {sorted(k for k in a if k!="sigma")}; terminated={a["terminated"]}, t_term_min={np.round(a["t_term_min"],2)}')
