"""Why is the twin's sparse model flat in some seeds? Runs the same campaign as twin_ei_trace.py and, at every
decision of the sparse arm (qNIPV and EI phases), records the fitted hyperparameters (lengthscales, output scale,
noise, mean), how much of the prior variance the inducing points explain on the decision's list (|phi|^2 / os) and how
many distinct values the list's scores take, plus the engine's FIX_LOG entries. Nothing is written into the repo.

    python twin_flat_model.py <seed> <years> [policy]
"""
import json, os, sys, time, warnings
os.environ.setdefault("OMP_NUM_THREADS", "1")
warnings.filterwarnings("ignore")
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[4]))
if os.environ.get("AUDIT_PIN") == "1":   # the portable pin the bench and ORC rows ran under (twin/repro.py)
    from twin import repro as _RP
    _RP.apply()
import numpy as np
import torch
from twin import campaign as TC, policies as P, acqopt as A
from twin import surrogates as SU
from twin.seeding import SeedRecord
from twin.truth import Truth

seed, years = int(sys.argv[1]), float(sys.argv[2])
name = sys.argv[3] if len(sys.argv) > 3 else "sparse_hybrid~s30sweeprp"
rows = []

orig_search = P.SparseArm._search_sparse
def search(self, kind, Uc, n, best):
    gp = self.model.gp
    sc = A.SparseRun(gp, kind if kind != "nei" else "ei", Uref=self.ref, best=best if best is not None else 0.0)
    with torch.no_grad():
        Xs = sc.stripes(torch.as_tensor(Uc, dtype=torch.float64)).reshape(-1, A.D)
        F = sc.feat(Xs)
        expl = ((F * F).sum(-1) / sc.os).numpy()                       # share of the prior variance the features hold
        v = sc.score(torch.as_tensor(Uc)).numpy()
    rows.append(dict(n_runs=int(self.data.n_runs), kind=kind, ls=[round(float(x), 4) for x in gp.ls],
                     os=float(gp.os), noise=float(gp.noise), mean=float(gp.mean), m=int(gp.Z.shape[0]),
                     expl_median=float(np.median(expl)), expl_max=float(np.max(expl)),
                     n_unique=int(len(np.unique(np.round(v, 12)))), v_max=float(np.max(v)), v_min=float(np.min(v)),
                     n_data=int(len(self.data.get("yend")))))
    return orig_search(self, kind, Uc, n, best)
P.SparseArm._search_sparse = search

pol = P.make(name, seed=seed, seed_record=SeedRecord(seed, arm="proposed+" + name))
t0 = time.time()
TC.run_one(case="proposed", policy=pol, seed=seed, years=years, truth=Truth(seed=seed), score=False)
print(f"seed {seed}, {years} years, {name}: {len(rows)} decisions, {time.time() - t0:.0f} s")
last = None
for r in rows:
    key = (tuple(r["ls"]), r["os"], r["noise"])
    if key != last:                       # print each new fit once (the model is refitted on a doubling schedule)
        print(f"  n_runs {r['n_runs']:5d} ({r['kind']:5s}, {r['n_data']} readings, M={r['m']}): ls {r['ls']}, os {r['os']:.3g}, "
              f"noise {r['noise']:.3g}, mean {r['mean']:.3f}; list: features hold median {r['expl_median']:.3g} "
              f"(max {r['expl_max']:.3g}) of the prior variance, {r['n_unique']} distinct scores")
        last = key
flat = [r for r in rows if r["n_unique"] == 1]
print(f"  decisions whose whole list scores the same: {len(flat)} of {len(rows)}"
      + (f" (n_runs {flat[0]['n_runs']} to {flat[-1]['n_runs']}; kinds {sorted(set(r['kind'] for r in flat))})" if flat else ""))
try:
    import engine as E
    print("  engine FIX_LOG kinds:", sorted({e[0] for e in E.FIX_LOG}))
except Exception as ex:
    print("  FIX_LOG not read:", ex)
out = os.environ.get("TRACE_OUT")
if out:
    json.dump(rows, open(out, "w"))
