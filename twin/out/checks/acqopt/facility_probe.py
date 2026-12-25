"""Facility probe for the two BO fixes (issue 72, 2026-12-25).

    TWIN_PIN=portable PYTHONHASHSEED=0 python twin/out/checks/acqopt/facility_probe.py ARM SEED DAYS OUT

Runs one bench row exactly as ``twin.bench`` does (``B.simulate``) and logs every call the facility makes to the
policy: the simulated day, the results landed, whether the call made a new plan (a decision), its CPU seconds and
where they went (the fit, the candidates, the new search, the old list scoring), the pending runs the policy
conditioned on, and the process RSS. ARM takes a mode tag (twin/policies.py ``MODE_TAGS``): ``proposed+qnipv-w24``
runs both fixes, ``proposed+qnipv~old-w24`` the code as on main at ade0b72, ``~list`` and ``~recipe`` one old path
each. Writes OUT.row.json (the row) and OUT.calls.jsonl. Set TWIN_DECISION_LOG to keep every decision's candidates,
values and optimizer traces (twin/acqopt.py ``DecisionLog``). The wrappers only read and time.
"""
import json
import os
import sys
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
ARM, SEED, DAYS, OUT = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
sys.path.insert(0, ROOT)
os.chdir(ROOT)
from twin import bench as B  # noqa: E402  (applies the pin before numpy and torch load)
from twin import repro as R  # noqa: E402

assert R.hash_pinned(), "run with PYTHONHASHSEED=0"
from twin import policies as P  # noqa: E402
from twin import surrogates as S  # noqa: E402

CALLS = open(OUT + ".calls.jsonl", "w")
T0 = time.time()
ACC = {}           # component -> CPU s inside the current call
PEND = {}          # what the policy's own inflight() call returned in the current call


def rss_mb():
    with open("/proc/self/status") as fh:
        for line in fh:
            if line.startswith("VmRSS:"):
                return int(line.split()[1]) / 1024.0
    return float("nan")


def timed(name, fn):
    def w(*a, **k):
        c0 = time.process_time()
        try:
            return fn(*a, **k)
        finally:
            ACC[name] = ACC.get(name, 0.0) + time.process_time() - c0
    return w


def counted(fn):
    def w(self, *a, **k):
        out = fn(self, *a, **k)
        PEND["n"] = int(len(out))
        return out
    return w


S.ExactGP.fit = timed("fit", S.ExactGP.fit)
P.GPArm.candidates = timed("candidates", P.GPArm.candidates)
P.GPArm._search = timed("search", P.GPArm._search)
P.GPArm._ipv_cost = timed("list_qnipv", P.GPArm._ipv_cost)
P.GPArm._greedy_table = timed("list_table", P.GPArm._greedy_table)
P.greedy_runs = timed("list_greedy", P.greedy_runs)
P.GPArm.catalyst_lots = timed("catalyst_lots", P.GPArm.catalyst_lots)
P.Policy.inflight = counted(P.Policy.inflight)
_timed = B._timed


def timed_pol(pol, tlog):
    pol = _timed(pol, tlog)
    inner = pol.propose

    def propose(history, budget, rng=None):
        ACC.clear()
        PEND.clear()
        k0 = getattr(pol, "k", None)
        c0, w0 = time.process_time(), time.time()
        out = inner(history, budget, rng)
        c1, w1 = time.process_time(), time.time()
        d = getattr(pol, "data", None)
        log = getattr(pol, "pending_log", None) or {}
        rec = dict(day=round(float(budget.get("t_now_h", 0.0)) / 24.0, 4), n_results=len(history),
                   n_asked=int(budget.get("n", 0)), decided=getattr(pol, "k", None) != k0,
                   cpu_s=round(c1 - c0, 3), wall_s=round(w1 - w0, 3), cpu_total=round(c1, 2),
                   t=round(w1 - T0, 1), rss_mb=round(rss_mb(), 1),
                   n_open_lab=len(budget.get("open_requests") or []), n_pending=PEND.get("n"),
                   pending_log={k: v for k, v in log.items()},
                   n_train=int(len(d.height()[1])) if d is not None else None,
                   n_stripes=int(len(d.get("yend"))) if d is not None else None,
                   parts={k: round(v, 3) for k, v in ACC.items()})
        if rec["decided"] or rec["cpu_s"] > 1.0:
            CALLS.write(json.dumps(rec) + "\n")
            CALLS.flush()
        return out
    pol.propose = propose
    return pol


B._timed = timed_pol

c = B.cfg("twin", ARM, SEED, DAYS / 365.25)
row = B.simulate(c)
row = json.loads(json.dumps(row))
json.dump(row, open(OUT + ".row.json", "w"))
print(json.dumps(dict(run_id=row["run_id"], row_sha256=row["row_sha256"], cpu_s=row["timing"]["cpu_s"],
                      maxrss_mb=row["timing"]["maxrss_mb"], n_fits=row["timing"]["n_fits"],
                      n_decisions=row["timing"]["n_decisions"], code=row["code"]["code_tree"],
                      dirty=row["code"]["dirty"], cpu=R.cpu_model())))
