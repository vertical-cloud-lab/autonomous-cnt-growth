"""Re-check campaign.py:188 share_runs_forest (yH[3::4]) against each stripe's last kept reading."""
import sys, math
import numpy as np
from scipy.stats import qmc
from pathlib import Path
ROOT = str(Path(__file__).resolve().parents[5])   # the repo root
sys.path.insert(0, ROOT + "/simulation/campaign")
import engine as E
import virtual_lab as V

def shares(ds, recs_kept):
    yH = ds.get("yH")
    code = float(np.mean(np.exp(yH[3::4]) - 1 > 50))
    last = np.array([r["H_obs"][s, -1] for r in recs_kept for s in range(V.N_STRIPES)])
    return code, float(np.mean(last > 50)), len(yH[3::4]), len(last)

def campaign(U, seed, cps):
    lab = V.Lab(seed=10_000 + seed)
    ds = E.Dataset()
    kept = []
    out = []
    B = 7
    i = 0
    while i < len(U):
        Ub = U[i:i + B]
        recs = lab.run(V.from_unit(Ub))
        ds.add(Ub, recs)
        kept += [r for r in recs if r is not None]
        i += len(Ub)
        while cps and i >= cps[0]:
            c = cps.pop(0)
            out.append((c,) + shares(ds, kept))
    return out

for seed in (0, 1, 2):
    n = 5854
    U = qmc.Sobol(V.D, scramble=True, seed=seed).random(8192)[:n]
    ptg = float(np.mean(V.from_unit(U)[:, V.I_TG] < 4.0))
    print(f"Sobol seed {seed}: share of runs with t_g < 4 min (a reading dropped) {ptg:.3f}")
    for c, code, true, n_code, n_true in campaign(U, seed, [98, 400, 1600, 5854]):
        print(f"  runs {c:5d}: code yH[3::4] {code:.4f} (n={n_code})  last reading {true:.4f} (n={n_true})  diff {code-true:+.4f}")

# an optimizer-like campaign: the campaign's 7 Sobol starts, then long growth times only (t_g >= 4 min)
for seed in (0, 1, 2):
    init = qmc.Sobol(V.D, scramble=True, seed=99_000 + seed).random(8)[:7]
    rest = qmc.Sobol(V.D, scramble=True, seed=500 + seed).random(4096)
    lo = (math.log(4.0) - math.log(1.0)) / (math.log(45.0) - math.log(1.0))
    rest[:, V.I_TG] = lo + (1 - lo) * rest[:, V.I_TG]
    U = np.vstack([init, rest[:2000]])
    ndrop = int(np.sum(V.from_unit(init)[:, V.I_TG] < 4.0))
    res = campaign(U, seed, [400, 2007])
    print(f"init seed {seed}: {ndrop} of the 7 starts have t_g < 4 min")
    for c, code, true, n_code, n_true in res:
        print(f"  runs {c:5d}: code {code:.4f}  last reading {true:.4f}  diff {code-true:+.4f}")
