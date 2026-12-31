"""How often does the twin's sparse arm re-pick a recipe that is still in flight, in a real facility campaign?
Runs twin.campaign.run_one (child 1's facility, child 2's truth) for the cell with `sparse_hybrid~s30sweeprp`
(the STALL_PLAN twin arm) and records every request: its unit design, the requests still open when it was made, and
whether it came from the EI phase. Nothing is written into the repo.

    python twin_repeats.py <policy> <seed> <years> <out.json>
"""
import json, os, sys, time, warnings
os.environ.setdefault("OMP_NUM_THREADS", "1")
warnings.filterwarnings("ignore")
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[4]))
if os.environ.get("AUDIT_PIN") == "1":   # the portable pin the bench and ORC rows ran under (twin/repro.py)
    from twin import repro as _RP
    _RP.apply()
import numpy as np
from twin import campaign as TC, policies as P
from twin.seeding import SeedRecord
from twin.truth import Truth
name, seed, years, out = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
pol = P.make(name, seed=seed, seed_record=SeedRecord(seed, arm="proposed+" + name))
log = []
orig = pol.propose
def spy(history, budget, rng=None):
    open_before = [p["u"].copy() for p in pol._req_open.values()] if pol.pending_match == "id" else []
    reqs = orig(history, budget, rng)
    for r in reqs or []:
        log.append(dict(t=float(budget.get("t_now_h", 0)) if isinstance(budget, dict) else 0.0, n_runs=int(pol.data.n_runs),
                        u=[float(v) for v in r["u"]], why=r.get("why", "")[:60],
                        d_open=(float(np.abs(np.array(open_before) - r["u"][None]).max(1).min()) if open_before else None),
                        n_open=len(open_before)))
        open_before.append(np.asarray(r["u"], float))
    return reqs
pol.propose = spy
t0 = time.time()
s, f = TC.run_one(case="proposed", policy=pol, seed=seed, years=years, truth=Truth(seed=seed), score=False)
ei = [e for e in log if "EI" in e["why"] or "ei" in e["why"]]
def share(es, tol):
    v = [e["d_open"] for e in es if e["d_open"] is not None]
    return (sum(x < tol for x in v), len(v))
summary = dict(policy=name, seed=seed, years=years, wall_s=round(time.time() - t0, 1), n_requests=len(log),
               n_ei=len(ei), ei_within_0_01_of_an_open_request=share(ei, 0.01), all_within_0_01=share(log, 0.01),
               ei_median_d_open=float(np.median([e["d_open"] for e in ei if e["d_open"] is not None])) if ei else None)
json.dump(dict(summary=summary, log=log), open(out, "w"))
print(json.dumps(summary))
