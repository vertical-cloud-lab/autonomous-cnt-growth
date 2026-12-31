"""Finding Q: the sparse model's first fit at the twin's seed 1 collapses, and warm-started refits keep it collapsed.
Reads data/twin_s1_sparse_fits.npz: the readings (unit stripe inputs, ln(H + 1)) twin/policies.py SparseArm passed to
engine.Model.update at its first update (18 in-situ readings from the first two runs) and at the update where it had
1,200, in the campaign of twin_flat_model.py (sparse_hybrid~s30sweeprp, child 1's facility, child 2's truth, seed 1).
``--capture`` remakes that file from the campaign (about a minute). Prints the share of the prior variance the model's
features hold at 256 Sobol runs after each refit, warm-started (the code) and cold.

    python q_collapse.py [--capture]
"""
import os, sys, warnings
from pathlib import Path
os.environ.setdefault("OMP_NUM_THREADS", "1")
warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "simulation" / "campaign"))
import numpy as np, torch
from scipy.stats import qmc
DATA = HERE.parent / "data" / "twin_s1_sparse_fits.npz"

if "--capture" in sys.argv:
    from twin import campaign as TC, policies as P
    from twin.seeding import SeedRecord
    from twin.truth import Truth

    class Stop(Exception):
        pass
    caps = []
    pol = P.make("sparse_hybrid~s30sweeprp", seed=1, seed_record=SeedRecord(1, arm="proposed+sparse_hybrid~s30sweeprp"))
    orig = pol.model.update

    def upd(U, y, Uend=None):
        caps.append((np.array(U), np.array(y)))
        r = orig(U, y, Uend=Uend)
        if len(y) >= 1200:
            raise Stop()
        return r
    pol.model.update = upd
    try:
        TC.run_one(case="proposed", policy=pol, seed=1, years=1.0, truth=Truth(seed=1), score=False)
    except Stop:
        pass
    np.savez(DATA, U=caps[0][0], y=caps[0][1], U_last=caps[-1][0], y_last=caps[-1][1])

import engine as E
d = np.load(DATA)
U0, y0, U1, y1 = d["U"], d["y"], d["U_last"], d["y_last"]
ref = torch.as_tensor(qmc.Sobol(10, scramble=True, seed=5).random(256))


def share(gp):
    with torch.no_grad():
        F = gp.feat(ref)
    return float(torch.median((F * F).sum(-1)) / gp.os)


m = E.Model(1, m=128)
m.update(U0, y0)
print(f"Model(1) on the first {len(y0)} readings: lengthscales {np.round(m.hyp[0], 4).tolist()}; features hold "
      f"{share(m.gp):.3g} of the prior variance")
for n in (36, 72, 144, 288, 576, 1200):
    m.update(U1[:n], y1[:n])
    print(f"  as the code refits (warm-started), {n:5d} readings: smallest lengthscales "
          f"{np.round(np.sort(m.hyp[0])[:3], 4).tolist()}, features hold {share(m.gp):.3g}")
for n in (18, 36, 72, 1200):
    c = E.Model(1, m=128)
    c.update(U1[:n], y1[:n])
    print(f"  a cold fit on the first {n:5d} readings: smallest lengthscales {np.round(np.sort(c.hyp[0])[:3], 4).tolist()}, "
          f"features hold {share(c.gp):.3g}")
