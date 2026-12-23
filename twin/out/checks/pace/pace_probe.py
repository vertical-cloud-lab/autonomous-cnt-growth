"""Pace probe for the twin's exact-GP daily-plan rows (issue 72, checkpoint run).

    TWIN_PIN=portable PYTHONHASHSEED=0 python twin/out/checks/pace/pace_probe.py REPO ARM SEED DAYS OUT

REPO is the checkout to run (a worktree of the commit before the memory fix, after it, or this one). Runs one bench
row exactly as ``twin.bench`` does (``B.simulate``) and logs every call the facility makes to the policy: the
simulated day, the results landed, whether the call made a new plan (a decision) or was served from the plan, its CPU
seconds, and where those went (the hyperparameter fit, the candidates, qNIPV's joint posterior and greedy pick,
UCB's or qLogNEI's table and greedy MC pick), plus the training points the GP conditions on, the tested stripes and
the process RSS. Writes OUT.row.json (the row) and OUT.calls.jsonl. The wrappers only read and time: the row is what
twin.bench makes (its row_sha256 is checked against the plain bench elsewhere).
"""
import json
import os
import sys
import time

REPO, ARM, SEED, DAYS, OUT = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
sys.path.insert(0, REPO)
os.chdir(REPO)
from twin import bench as B  # noqa: E402  (applies the pin before numpy and torch load)
from twin import repro as R  # noqa: E402

assert R.hash_pinned(), "run with PYTHONHASHSEED=0"
from twin import policies as P  # noqa: E402
from twin import surrogates as S  # noqa: E402

CALLS = open(OUT + ".calls.jsonl", "w")
T0 = time.time()
ACC = {}           # component -> CPU s inside the current call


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


# where the time goes (the wrappers call the originals with the same arguments)
S.ExactGP.fit = timed("fit", S.ExactGP.fit)
P.GPArm.candidates = timed("candidates", P.GPArm.candidates)
P.GPArm._ipv_cost = timed("qnipv_posterior_and_pick", P.GPArm._ipv_cost)
P.GPArm._greedy_table = timed("table_path", P.GPArm._greedy_table)
P.greedy_runs = timed("greedy_mc_pick", P.greedy_runs)
S.tabulate = timed("tabulate", S.tabulate)
P.GPArm.inflight = timed("inflight", P.GPArm.inflight)
S.Data.sync = timed("data_sync", S.Data.sync)

_timed = B._timed


def timed_pol(pol, tlog):
    pol = _timed(pol, tlog)
    inner = pol.propose

    def propose(history, budget, rng=None):
        ACC.clear()
        k0 = getattr(pol, "k", None)
        c0, w0 = time.process_time(), time.time()
        out = inner(history, budget, rng)
        c1, w1 = time.process_time(), time.time()
        d = getattr(pol, "data", None)
        rec = dict(day=round(float(budget.get("t_now_h", 0.0)) / 24.0, 4), n_results=len(history),
                   n_asked=int(budget.get("n", 0)), decided=getattr(pol, "k", None) != k0,
                   cpu_s=round(c1 - c0, 3), wall_s=round(w1 - w0, 3), cpu_total=round(c1, 2),
                   t=round(w1 - T0, 1), rss_mb=round(rss_mb(), 1),
                   n_train=int(len(d.height()[1])) if d is not None else None,
                   n_stripes=int(len(d.get("yend"))) if d is not None else None,
                   n_cond=int(len(pol.sur.ys)) if getattr(getattr(pol, "sur", None), "ys", None) is not None else None,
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
