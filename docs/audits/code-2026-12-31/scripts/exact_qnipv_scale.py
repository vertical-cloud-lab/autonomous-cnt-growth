"""Same question for the twin's exact-GP qNIPV search (twin/policies.py GPArm._search, lines 897-913): ExactIPV values
go to optimize_pick unscaled."""
import sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from common import *
from twin import surrogates as SU
A = E.acqopt()
for n_runs in (40, 150, 400):
    ds, U = make_dataset(n_runs, seed=2)
    UH, yH = ds.arrays("H")
    gp = SU.ExactGP(n_fit_max=600, n_cond_max=4000).fit(UH, yH, seed=3)
    ref = qmc.Sobol(V.D, scramble=True, seed=4242).random(256)
    Uc = qmc.Sobol(V.D, scramble=True, seed=7).random(256)
    for label in ("unscaled (twin GPArm)", "scaled"):
        ipv = A.ExactIPV(gp.model, ref)
        blk = ipv.block(A.stripes_t(torch.as_tensor(Uc)))
        out = []
        for k in range(3):
            with torch.no_grad():
                v_raw = ipv.score(None, blk).numpy()
            s = float(np.abs(v_raw).max()) if label == "scaled" else 1.0
            f = lambda X: ipv.score(A.stripes_t(X)) / s
            u, val, rec = A.optimize_pick(f, Uc, v_raw / s, grad="autograd")
            out.append((rec["joint"]["nit"], round(val * s / float(v_raw.max()), 3)))
            ipv.add(A.stripes_t(torch.as_tensor(u)[None]).reshape(-1, V.D))
        print(f"{len(yH):5d} readings | {label:22s} | list best {float(v_raw.max()):.2e} | (joint iterations, pick/list best) {out}", flush=True)
