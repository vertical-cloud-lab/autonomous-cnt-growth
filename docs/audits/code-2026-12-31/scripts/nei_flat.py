"""Noisy log EI (twin/acqopt.py SparseRun._nei, lines 551-572): how much of the recipe space is flat at log(1e-300)?
The improvement's softplus is taken in linear space with tau = 1e-3, so tau*softplus(imp/tau) underflows to 0 once
every draw's improvement is below about -0.745 (ln units). BoTorch's qLogNEI works in log space instead."""
import sys, warnings, math
warnings.filterwarnings("ignore")
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from common import *
A = E.acqopt()
for n_runs in (150, 600):
    ds, U = make_dataset(n_runs, seed=3)
    model = E.Model(3); model.update(*ds.arrays("H"), Uend=ds.get("Uend"))
    mu = model.mean_end(); order = torch.argsort(mu, descending=True)[:32].numpy()
    inc = ds.get("Uend")[order]
    Uc = torch.as_tensor(qmc.Sobol(V.D, scramble=True, seed=11).random(1024))
    for left in (True, False):
        sc = A.SparseRun(model.gp, "nei", incumbents=inc, leftover=left)
        X = Uc.clone().requires_grad_(True)
        v = sc.score(X); g, = torch.autograd.grad(v.sum(), X)
        flat = (v <= math.log(1e-300) + 1e-9)
        # the same runs' plain log EI against the best mean (finite everywhere it can be)
        sc2 = A.SparseRun(model.gp, "ei", best=float(mu[order[0]]), leftover=left)
        v2 = sc2.score(Uc)
        print(f"{n_runs} runs leftover={left}: {int(flat.sum())} of 1024 Sobol runs at the floor {math.log(1e-300):.1f} "
              f"(grad norm max there {float(g[flat].abs().max()) if flat.any() else 0:.1e}); noisy log EI range of the rest "
              f"[{float(v[~flat].min()) if (~flat).any() else float('nan'):.1f}, {float(v.max()):.1f}]; plain log EI of the flat ones "
              f"[{float(v2[flat].min()) if flat.any() else float('nan'):.1f}, {float(v2[flat].max()) if flat.any() else float('nan'):.1f}]", flush=True)
