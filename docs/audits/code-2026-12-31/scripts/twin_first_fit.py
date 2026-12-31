"""How many twin seeds start the sparse arm on a degenerate fit, and does a later refit escape it? For each seed,
runs the facility campaign (child 1's facility, the cell, `sparse_hybrid~s30sweeprp`) and stops once the arm has
made ``stop_runs`` runs; at every refit it records the smallest lengthscales and the share of the prior variance the
inducing features hold on the decision's list (0 means the posterior is the prior everywhere off the inducing
points: every run of the list scores the same). Nothing is written into the repo.

    python twin_first_fit.py <stop_runs> <seed> [<seed> ...]
"""
import os, sys, time, warnings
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

stop_runs = int(sys.argv[1])
seeds = [int(s) for s in sys.argv[2:]]
POLICY = os.environ.get("TFF_POLICY", "sparse_hybrid~s30sweeprp")      # the STALL_PLAN twin arm by default
WINDOW = os.environ.get("TFF_WINDOW")                                  # e.g. 24: twin/bench.py's "-w24" decision window
KW = dict(window_h=float(WINDOW), plan_runs=16) if WINDOW else {}


class Stop(Exception):
    pass


for seed in seeds:
    fits, last = [], None
    orig = P.SparseArm._search_sparse

    def search(self, kind, Uc, n, best, _orig=orig):
        gp = self.model.gp
        key = (tuple(np.round(np.asarray(gp.ls, float), 6)), float(gp.os))
        if not fits or fits[-1]["key"] != key:
            sc = A.SparseRun(gp, "ucb")
            with torch.no_grad():
                F = sc.feat(sc.stripes(torch.as_tensor(Uc, dtype=torch.float64)).reshape(-1, A.D))
                expl = float(torch.median((F * F).sum(-1)) / sc.os)
            fits.append(dict(key=key, n_runs=int(self.data.n_runs), n_data=int(len(self.data.get("yend"))),
                             ls=np.sort(np.asarray(gp.ls, float))[:3], expl=expl))
        if self.data.n_runs >= stop_runs:
            raise Stop()
        return _orig(self, kind, Uc, n, best)
    P.SparseArm._search_sparse = search
    arm = "proposed+" + POLICY + (f"-w{WINDOW}" if WINDOW else "")
    pol = P.make(POLICY, seed=seed, seed_record=SeedRecord(seed, arm=arm), **KW)
    t0 = time.time()
    try:
        TC.run_one(case="proposed", policy=pol, seed=seed, years=1.0, truth=Truth(seed=seed), score=False)
    except Stop:
        pass
    P.SparseArm._search_sparse = orig
    flat = [f for f in fits if f["expl"] < 1e-6]
    first = fits[0] if fits else None
    print(f"{arm} seed {seed:2d}: {len(fits)} fits to {stop_runs} runs; first fit (after {first['n_runs']} runs, {first['n_data']} final readings): smallest "
          f"lengthscales {np.round(first['ls'], 4).tolist()}, features hold {first['expl']:.3g} of the prior variance; "
          f"flat fits {len(flat)} of {len(fits)}"
          + (f", last flat at {flat[-1]['n_runs']} runs" if flat else "") + f"  ({time.time() - t0:.0f} s)", flush=True)
    E_ = sys.modules.get("engine")                     # what the engine's fixes did at this seed (floor, jitter, cold)
    if E_ is not None and getattr(E_, "FIX_LOG", None):
        print(f"    engine FIX_LOG: {[(k[0], k[1]) for k in E_.FIX_LOG]}", flush=True)
        E_.FIX_LOG.clear()
