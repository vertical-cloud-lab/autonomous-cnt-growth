"""Does the twin's SparseArm._search_sparse (twin/policies.py:1554-1570) optimize qNIPV picks, given that it passes
SparseRun.score to optimize_pick unscaled, while engine.search_batch (simulation/campaign/engine.py:556-565) divides
by the list's largest |value| because unscaled qNIPV values fall under L-BFGS-B's gradient tolerance?"""
import sys, os, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from common import *          # E, V, make_dataset, qmc, np, torch
A = E.acqopt()
for n_runs in (150, 440, 1500):
    ds, U = make_dataset(n_runs, seed=1)
    model = E.Model(1); model.update(*ds.arrays("H"), Uend=ds.get("Uend"))
    ref = qmc.Sobol(V.D, scramble=True, seed=4242).random(1024)
    Uc = qmc.Sobol(V.D, scramble=True, seed=7).random(512)
    for label in ("unscaled (twin SparseArm)", "scaled (engine.search_batch)"):
        sc = A.SparseRun(model.gp, "qnipv", Uref=ref)
        srcs, nits, gains = [], [], []
        for k in range(4):
            with torch.no_grad():
                v_raw = sc.score(torch.as_tensor(Uc)).numpy()
            scale = float(np.max(np.abs(v_raw))) if label.startswith("scaled") else 1.0
            u, val, rec = A.optimize_pick(lambda X: sc.score(X) / scale, Uc, v_raw / scale, grad="autograd")
            srcs.append(rec["src"]); nits.append(rec["joint"]["nit"])
            gains.append(val * scale / float(v_raw.max()))
            sc.add(u)
        print(f"{len(ds.get('yH')):6d} readings | {label:28s} | list max {float(v_raw.max()):.2e} | src {srcs} | "
              f"joint L-BFGS-B iterations {nits} | pick value / list best {np.round(gains, 3).tolist()}")
