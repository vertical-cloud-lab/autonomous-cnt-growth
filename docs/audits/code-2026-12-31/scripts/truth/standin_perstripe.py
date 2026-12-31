"""virtual_lab.Lab._perturb draws every input's scatter once per STRIPE (m = 3 rows), although a coupon's stripes share
one furnace run; line 320's comment calls the Fe draw 'run-level'. Compare within-coupon and run-to-run spread with
one draw per run."""
from pathlib import Path as _P
_REPO = str(_P(__file__).resolve().parents[5])   # the repo root

import sys, json, math
import numpy as np
ROOT = _REPO
sys.path.insert(0, ROOT + '/simulation/campaign')
import virtual_lab as V

class LabRunLevel(V.Lab):
    def _perturb(self, xs):
        # same draws as the original but one value per run, broadcast to the stripes
        n, r = self.n, self.rng
        xp = xs.copy()
        xp[:, 0] += r.normal(0, n["dT"])
        xp[:, 1] *= np.exp(r.normal(0, n["dFe"]))
        xp[:, 2] *= np.exp(r.normal(0, n["dAl"]))
        xp[:, 6] = np.clip(xp[:, 6] * np.exp(r.normal(0, n["dW"])) + r.normal(0, n["dW_abs"]), 0.3, None)
        xp[:, 7] *= np.exp(r.normal(0, n["dQ"]))
        xp[:, 3] *= np.exp(r.normal(0, n["dQ"]))
        xp[:, 8] += np.where(xs[:, 8] > 100, r.normal(0, n["dTp"]), 0.0)
        return xp

def stats(L, x, n_mc=2000, wedge=1.0):
    lab = L(0, wedge=wedge, noise=dict(p_fault=0.0))
    recs = lab.run(np.repeat(x, n_mc, 0))
    H = np.array([r["H_obs"][:, -1] for r in recs])          # (n, 3)
    within = np.median(H.std(1) / H.mean(1))
    run_cv = H[:, 1].std() / H[:, 1].mean()
    coup_cv = H.mean(1).std() / H.mean(1).mean()              # CV of the coupon mean
    return within, run_cv, coup_cv

tm = json.load(open(ROOT + '/simulation/campaign/out/truth_max.json'))
xstar = V.from_unit(np.array(tm['u_star'])[None])
for name, x in [('Oliver 2013 standard', V.standard_recipe_oliver2013()), ('BYU baseline', V.byu_baseline()), ('true max x*', xstar)]:
    for wedge in (1.0, 1.5):
        a = stats(V.Lab, x, wedge=wedge); b = stats(LabRunLevel, x, wedge=wedge)
        print(f'{name:22s} wedge {wedge}: per-stripe draws (code): within-coupon CV {a[0]:.3f}, middle-stripe run CV {a[1]:.3f}, coupon-mean CV {a[2]:.3f} | '
              f'one draw per run: {b[0]:.3f}, {b[1]:.3f}, {b[2]:.3f}')
print('checks() reports', {k: v for k, v in V.checks(n_mc=400).items() if 'cv' in k})
