"""What one exact-GP decision costs, by part, at k results with m runs in flight (twin/out/checks/pace, issue 72).

    python table_cost.py REPO ARM OUT YEARS K:M [K:M ...]   # ARM: ucb or qnipv (made with the -w24 window)

The data are the first k results of a YEARS-long proposed+sobol history (twin.decision_cost's make_history), and m
Sobol designs are in flight (proposed, not landed): the pending points the arm conditions on, as in a real row, where
inflight() never clears a run (twin/out/checks/pace/README.md). twin.decision_cost
measures the same arms with nothing in flight, which is why its UCB decisions cost seconds and a real row's thousands.
Each (k, m) gets a fresh arm in this process; the parts are CPU seconds of the fit, the candidates, S.tabulate, the
greedy picks (greedy_runs) and qNIPV's posterior and picks (_ipv_cost)."""
import json, pickle, resource, sys, time, warnings
sys.path.insert(0, sys.argv[1])
from twin import repro as R
R.apply()
import numpy as np
from twin import decision_cost as DC
from twin import policies as P
from twin import surrogates as S
from twin.seeding import SeedRecord

arm, out_path = sys.argv[2], sys.argv[3]
years = float(sys.argv[4])
pairs = [tuple(int(v) for v in a.split(":")) for a in sys.argv[5:]]
parts = {}


def timed(name, f):
    def g(*a, **k):
        t0 = time.process_time()
        try:
            return f(*a, **k)
        finally:
            parts[name] = parts.get(name, 0.0) + time.process_time() - t0
    return g


S.tabulate = timed("tabulate", S.tabulate)
P.greedy_runs = timed("greedy_runs", P.greedy_runs)
S.ExactGP.fit = timed("fit", S.ExactGP.fit)
P.GPArm.candidates = timed("candidates", P.GPArm.candidates)
P.GPArm._ipv_cost = timed("ipv_cost", P.GPArm._ipv_cost)
hp = DC.hist_path(years)
d = pickle.loads(hp.read_bytes()) if hp.exists() else DC.make_history(0, years)
hist, budgets = d["history"], d["budgets"]
res = []
for k, m in pairs:
    sr = SeedRecord(0, arm=f"proposed+{arm}")
    pol = P.make(arm, seed=0, seed_record=sr, window_h=24.0, plan_runs=16)
    pol.seed_queue = []
    from scipy.stats import qmc
    pol.proposed = [np.asarray(u, float) for u in qmc.Sobol(P.D, scramble=True, seed=7_000 + m).random(m)] if m else []
    j = min(range(len(budgets)), key=lambda i: abs(budgets[i]["runs_done"] - k))
    b = dict(budgets[j], n=4)
    rng = np.random.default_rng([0, 5])
    parts.clear()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        t0, w0 = time.process_time(), time.time()
        pol.propose(hist[:k], b, rng)
        c = time.process_time() - t0
    U, y = pol.data.height()
    row = dict(arm=arm, k=k, m=m, stripes=int(len(pol.data.get("Uend"))), readings=int(len(y)),
               n_cond=int(min(len(y), pol.sur.n_cond_max)), pending_stripes=3 * len(pol.inflight()),
               path=("table" if arm == "ucb" and len(pol.data.get("Uend")) > pol.TABULATE_ABOVE else
                     "direct" if arm == "ucb" else "ipv"),
               cpu_s=round(c, 2), wall_s=round(time.time() - w0, 2), parts={a: round(v, 2) for a, v in parts.items()},
               maxrss_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1))
    res.append(row)
    print(json.dumps(row), flush=True)
    json.dump(res, open(out_path, "w"), indent=1)
