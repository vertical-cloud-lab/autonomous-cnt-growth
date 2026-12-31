"""What does the twin's sparse EI search see at each pick? Runs the same campaign as twin_repeats.py (child 1's
facility, the cell, `sparse_hybrid~s30sweeprp`) and, at every EI pick, records the raw list's log-EI values (how many
sit at the code's floor log(1e-300) = -690.8), the best z = (mu - best) / sd on the list, and what L-BFGS-B did
(iterations, whether the pick came from the optimizer or the raw list). Nothing is written into the repo.

    python twin_ei_trace.py <seed> <years> [policy]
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
from twin.seeding import SeedRecord
from twin.truth import Truth

seed, years = int(sys.argv[1]), float(sys.argv[2])
name = sys.argv[3] if len(sys.argv) > 3 else "sparse_hybrid~s30sweeprp"
FLOOR = float(np.log(1e-300))
state = dict(kind=None, z=None, n=None)
rows = []


def zmax(sc, U):
    """The best stripe's z = (mu - best) / sd for each run, as SparseRun.score computes it (leftover on)."""
    with torch.no_grad():
        U = torch.as_tensor(U, dtype=torch.float64)
        b = U.shape[0]
        Xs = sc.stripes(U)
        q = Xs.shape[-2]
        F = sc.feat(Xs.reshape(-1, A.D)).reshape(b, q, -1)
        V = F @ sc.P
        mu = sc.gp.mean + F @ sc.w_mu
        var = (V * F).sum(-1) + ((sc.os - (F * F).sum(-1)).clamp(min=0.0) if sc.leftover else 0.0)
        sd = torch.sqrt(var.clamp(min=1e-12))
        return ((mu - sc.best) / sd).max(1).values.numpy()


orig_search = P.SparseArm._search_sparse
def search(self, kind, Uc, n, best):
    state.update(kind=kind, n=int(self.data.n_runs), best=best)
    if kind == "ei":
        sc = A.SparseRun(self.model.gp, kind, Uref=self.ref, best=best)
        state["z"] = zmax(sc, Uc)
    return orig_search(self, kind, Uc, n, best)
P.SparseArm._search_sparse = search

orig_pick = A.optimize_pick
def pick(fun, U_raw, v_raw, *a, **k):
    u, val, rec = orig_pick(fun, U_raw, v_raw, *a, **k)
    if state["kind"] == "ei":
        v = np.asarray(v_raw, float)
        z = state["z"]
        rows.append(dict(n_runs=state["n"], n_list=len(v), v_max=float(np.max(v)), at_floor=float(np.mean(v <= FLOOR + 1e-6)),
                         n_unique=int(len(np.unique(np.round(v, 9)))), z_max=float(np.max(z)) if z is not None and len(z) == len(v) else None,
                         z_lt_m8=float(np.mean(z < -8.0)) if z is not None and len(z) == len(v) else None,
                         src=rec["src"], nit=int(rec["nit"]), joint_nit=int(rec["joint"]["nit"]), value=float(val),
                         start_values=[round(x, 3) for x in rec["start_values"][:3] if x is not None],
                         end_max=float(np.max(rec["end_values"])), u=[float(x) for x in u]))
    return u, val, rec
A.optimize_pick = pick
P.A.optimize_pick = pick

pol = P.make(name, seed=seed, seed_record=SeedRecord(seed, arm="proposed+" + name))
t0 = time.time()
TC.run_one(case="proposed", policy=pol, seed=seed, years=years, truth=Truth(seed=seed), score=False)
print(f"seed {seed}, {years} years, {name}: {len(rows)} EI picks, {time.time() - t0:.0f} s")
if rows:
    at = np.array([r["at_floor"] for r in rows])
    nit = np.array([r["nit"] for r in rows])
    src = [r["src"] for r in rows]
    zm = np.array([r["z_max"] for r in rows if r["z_max"] is not None])
    print(f"  share of the raw list at the floor log(1e-300): median {np.median(at):.2f} (min {at.min():.2f}, max {at.max():.2f})")
    print(f"  picks whose whole list is at the floor: {int(np.sum(at >= 1.0))} of {len(rows)}")
    print(f"  best z on the list: median {np.median(zm):.2f}, min {zm.min():.2f}, max {zm.max():.2f}")
    print(f"  L-BFGS-B iterations at the pick: median {np.median(nit):.0f}, zero in {int(np.sum(nit == 0))} of {len(rows)}")
    print(f"  pick taken from: optimized {src.count('optimized')}, raw {src.count('raw')}")
    print(f"  pick value (log EI): median {np.median([r['value'] for r in rows]):.2f}")
    for r in rows[:: max(1, len(rows) // 12)]:
        print("   ", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items() if k != "u"})
    out = os.environ.get("TRACE_OUT")
    if out:
        json.dump(rows, open(out, "w"))
