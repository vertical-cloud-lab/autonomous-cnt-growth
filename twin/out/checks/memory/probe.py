"""Memory probe for the twin's exact-GP daily-plan rows (issue 72 clean-up).

    PYTHONHASHSEED=0 python twin/out/checks/memory/probe.py REPO ARM SEED DAYS OUT [census|light]

REPO is the checkout to run (a worktree of the commit before the fix, or this one).

Runs one bench row exactly as ``twin.bench`` does (``B.simulate``), and logs, at every policy fit and every
decision, the process RSS and (census mode) the live SingleTaskGP models and the bytes of live torch tensors.
Writes OUT.row.json (the row) and OUT.trace.jsonl (the trace). Nothing in the row changes: the wrappers only read.
"""
import gc
import json
import os
import sys
import time

REPO, ARM, SEED, DAYS, OUT = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
MODE = sys.argv[6] if len(sys.argv) > 6 else "census"
sys.path.insert(0, REPO)
os.chdir(REPO)
from twin import bench as B  # noqa: E402  (applies the pin before numpy and torch load)
from twin import repro as R  # noqa: E402

assert R.hash_pinned(), "run with PYTHONHASHSEED=0"
import torch  # noqa: E402

from twin import surrogates as S  # noqa: E402

TRACE = open(OUT + ".trace.jsonl", "w")
T0 = time.time()
STATE = dict(day=0.0, fits=0, decisions=0)


def rss_mb():
    with open("/proc/self/status") as fh:
        for line in fh:
            if line.startswith("VmRSS:"):
                return int(line.split()[1]) / 1024.0
    return float("nan")


def census():
    from botorch.models import SingleTaskGP
    n_gp, seen, nbytes, n_t = 0, set(), 0, 0
    for o in gc.get_objects():
        if isinstance(o, SingleTaskGP):
            n_gp += 1
        elif isinstance(o, torch.Tensor):
            n_t += 1
            try:
                st = o.untyped_storage()
                p = st.data_ptr()
                if p not in seen:
                    seen.add(p)
                    nbytes += st.nbytes()
            except Exception:
                pass
    return dict(live_gp=n_gp, live_tensors=n_t, tensor_mb=round(nbytes / 2 ** 20, 1))


def log(kind, **kw):
    rec = dict(kind=kind, t=round(time.time() - T0, 2), cpu=round(time.process_time(), 2), day=STATE["day"],
               fits=STATE["fits"], decisions=STATE["decisions"], rss_mb=round(rss_mb(), 1), **kw)
    if MODE == "census" and kind == "fit":
        rec.update(census())
    TRACE.write(json.dumps(rec) + "\n")
    TRACE.flush()


_fit = S.ExactGP.fit


def fit(self, X, y, seed, refit=True):
    out = _fit(self, X, y, seed, refit)
    STATE["fits"] += 1
    log("fit", n=len(y), refit=bool(refit))
    return out


S.ExactGP.fit = fit

_timed = B._timed


def timed(pol, tlog):
    pol = _timed(pol, tlog)
    inner = pol.propose

    def propose(history, budget, rng=None):
        out = inner(history, budget, rng)
        STATE["day"] = round(float(budget.get("t_now_h", 0.0)) / 24.0, 3)
        STATE["decisions"] += 1
        if STATE["decisions"] % 5 == 0:
            log("decision", n_results=len(history))
        return out
    pol.propose = propose
    return pol


B._timed = timed

c = B.cfg("twin", ARM, SEED, DAYS / 365.25)
row = B.simulate(c)
log("end")
row = json.loads(json.dumps(row))
json.dump(row, open(OUT + ".row.json", "w"))
print(json.dumps(dict(run_id=row["run_id"], row_sha256=row["row_sha256"], cpu_s=row["timing"]["cpu_s"],
                      maxrss_mb=row["timing"]["maxrss_mb"], n_fits=row["timing"]["n_fits"],
                      n_decisions=row["timing"]["n_decisions"], code=row["code"]["code_tree"],
                      dirty=row["code"]["dirty"])))
