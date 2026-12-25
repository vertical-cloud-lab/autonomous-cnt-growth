"""What one exact-GP decision costs with both fixes, by part, at k results with m runs in flight (issue 72,
2026-12-25). The new-code version of twin/out/checks/pace/table_cost.py, for the ORC re-timing.

    TWIN_PIN=portable PYTHONHASHSEED=0 python twin/out/checks/acqopt/decision_cost.py ARM OUT.json K:M [K:M ...]

ARM: qnipv or ucb, with a mode tag for the old candidate list (``ucb~list``: pending runs cleared by id, the list
scored as before). The data are the first k results of the one-year proposed+sobol history (twin.decision_cost's
make_history, as the pace scan used), and m Sobol designs are open requests the policy has issued that have not
landed: its real queue, which with the pending fix is what it conditions on. Each (k, m) gets a fresh arm in this
process (daily plan: 24 h window, 16 runs); the parts are CPU seconds of the fit, the candidates, the new search
(``search``), the old list's qNIPV scoring, table and greedy picks.
"""
import json
import os
import resource
import sys
import time
import warnings

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
from twin import repro as R  # noqa: E402

R.apply()
import pickle  # noqa: E402

import numpy as np  # noqa: E402
from scipy.stats import qmc  # noqa: E402

from twin import decision_cost as DC  # noqa: E402
from twin import policies as P  # noqa: E402
from twin import surrogates as S  # noqa: E402
from twin.seeding import SeedRecord  # noqa: E402

arm, out_path = sys.argv[1], sys.argv[2]
pairs = [tuple(int(v) for v in a.split(":")) for a in sys.argv[3:]]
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
P.greedy_runs = timed("list_greedy", P.greedy_runs)
S.ExactGP.fit = timed("fit", S.ExactGP.fit)
P.GPArm.candidates = timed("candidates", P.GPArm.candidates)
P.GPArm._ipv_cost = timed("list_qnipv", P.GPArm._ipv_cost)
P.GPArm._greedy_table = timed("list_table", P.GPArm._greedy_table)
P.GPArm._search = timed("search", P.GPArm._search)
hp = DC.hist_path(1.0)
d = pickle.loads(hp.read_bytes()) if hp.exists() else DC.make_history(0, 1.0)
hist, budgets = d["history"], d["budgets"]
res = []
for k, m in pairs:
    sr = SeedRecord(0, arm=f"proposed+{arm}")
    pol = P.make(arm, seed=0, seed_record=sr, window_h=24.0, plan_runs=16)
    pol.seed_queue = []
    j = min(range(len(budgets)), key=lambda i: abs(budgets[i]["runs_done"] - k))
    b = dict(budgets[j], n=4)
    t_now = float(b.get("t_now_h", 0.0))
    if m:                                    # m open requests the lab still holds (issued, not landed)
        U = qmc.Sobol(P.D, scramble=True, seed=7_000 + m).random(m)
        for i, u in enumerate(U):
            pol._req_open[f"queue:{i}"] = dict(u=np.asarray(u, float), t=t_now, k=0)
        b["open_requests"] = list(pol._req_open)
    rng = np.random.default_rng([0, 5])
    parts.clear()
    stats0 = len(pol.search_stats)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        t0, w0 = time.process_time(), time.time()
        pol.propose(hist[:k], b, rng)
        c = time.process_time() - t0
    U_, y = pol.data.height()
    st = pol.search_stats[stats0:]
    row = dict(arm=arm, k=k, m=m, stripes=int(len(pol.data.get("Uend"))), readings=int(len(y)),
               n_cond=int(min(len(y), pol.sur.n_cond_max)), pending_runs=int(len(pol.inflight())),
               acq_search=pol.acq_search, pending_match=pol.pending_match, picks=len(st),
               search_nit_median=float(np.median([s[5] for s in st])) if st else None,
               search_converged=float(np.mean([s[6] == 0 for s in st])) if st else None,
               cpu_s=round(c, 2), wall_s=round(time.time() - w0, 2), parts={a: round(v, 2) for a, v in parts.items()},
               maxrss_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1), cpu=R.cpu_model())
    res.append(row)
    print(json.dumps(row), flush=True)
    json.dump(res, open(out_path, "w"), indent=1)
