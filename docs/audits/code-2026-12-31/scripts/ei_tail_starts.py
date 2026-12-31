"""Finding E's reach: in a stand-in-like log-EI decision (Sobol data from the virtual lab, the incumbent = best posterior
mean tested, the list = 1,024 Sobol + 256 local candidates around the 10 best tested stripes, as standin.run_arm), what
share of the list and of the 8 L-BFGS-B starts sit where torch.special.ndtr has lost the tail (z < -7.5)?"""
import sys, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from common import *
A = E.acqopt()
for n_runs, left in ((600, True), (2000, True), (2000, False)):
    ds, U = make_dataset(n_runs, seed=5)
    model = E.Model(5); model.update(*ds.arrays("H"), Uend=ds.get("Uend"))
    mu = model.mean_end(); order = torch.argsort(mu, descending=True)[:10].numpy()
    best = float(mu[order[0]])
    rng = np.random.default_rng(0)
    runs_of_best = np.repeat(ds.get("runs"), V.N_STRIPES, axis=0)[order]
    Uc = np.vstack([qmc.Sobol(V.D, scramble=True, seed=1).random(1024), E.local_candidates(runs_of_best, E.N_LOCAL, rng)])
    sc = A.SparseRun(model.gp, "ei", best=best, leftover=left)
    Ut = torch.as_tensor(Uc)
    F = sc.feat(E.stripes_t(Ut).reshape(-1, V.D)).reshape(len(Uc), V.N_STRIPES, -1)
    m = model.gp.mean + F @ sc.w_mu
    var = ((F @ sc.P) * F).sum(-1) + ((sc.os - (F * F).sum(-1)).clamp(min=0) if left else 0.0)
    z = ((m - best) / var.clamp(min=1e-12).sqrt()).max(1).values.numpy()       # the best stripe's z
    v = sc.score(Ut).numpy()
    st = A.pick_starts(v, Uc, 8)
    print(f"{n_runs} runs, leftover={left}: list z < -7.5: {np.mean(z < -7.5):.2f}; the 8 starts' z: {np.round(z[st], 1).tolist()}", flush=True)
