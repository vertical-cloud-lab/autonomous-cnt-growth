"""What one decision costs each twin arm as its data grow: the sizing of the arms too slow to run a year here.

    python -m twin.decision_cost                      # every arm of twin/bench.py TWIN_EXACT_GP + sparse, k = 300, 1000, 2500
    python -m twin.decision_cost --arms qlognei,ucb --sizes 300,1000

A one-year history of the autonomous cell (``proposed+sobol``, seed 0, child 2's truth) is made once. Each arm is
then handed the first k results and asked for a batch twice: the first call syncs the data and fits the
hyperparameters (as at a refit, every 20 % of growth for child 4's GP arms); the second, three results later, only
conditions (the steady state between refits). The CPU seconds of both calls and the arm's peak memory (each arm in
its own process) go to ``twin/out/bench/decision_cost.json``, which ``twin/sizing.py`` integrates over a campaign's
decisions: the steady cost a decision as a power of the stripes in the data, fitted through the measured sizes.
"""
from __future__ import annotations

import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from twin import repro as R  # noqa: E402

R.apply()

import json  # noqa: E402
import pickle  # noqa: E402
import resource  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402
import warnings  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = Path(os.environ.get("TWIN_BENCH_OUT", HERE / "out" / "bench"))
HIST = OUT / "tmp" / "history_proposed_sobol_s0_1y.pkl"
DEST = OUT / "decision_cost.json"
SIZES = (300, 1000, 2500)


def make_history(seed: int = 0, years: float = 1.0) -> dict:
    """The facility's history of a one-year Sobol campaign in the autonomous cell, with the budget of every decision."""
    from twin import campaign as TC
    from twin import policies as P
    from twin import truth as T
    from twin.seeding import SeedRecord
    sr = SeedRecord(seed, arm="proposed+sobol")
    pol = P.make("sobol", seed=seed, seed_record=sr)
    budgets, orig = [], pol.propose

    def propose(h, b, rng=None):
        budgets.append(dict(b, runs_done=len(h)))
        return orig(h, b, rng)
    pol.propose = propose
    t0 = time.process_time()
    s, f = TC.run_one(case="proposed", policy=pol, seed=seed, years=years, truth=T.Truth(seed=seed), score=False)
    d = dict(history=list(f.history), budgets=budgets, ready_day=s.get("ready_day"), years=years, seed=seed,
             n_decisions=len(budgets), n_results=len(f.history), cpu_s=round(time.process_time() - t0, 2))
    HIST.parent.mkdir(parents=True, exist_ok=True)
    HIST.write_bytes(pickle.dumps(d))
    return d


def measure(arm: str, sizes=SIZES, seed: int = 0) -> dict:
    """CPU seconds of a refit decision and a steady decision of ``arm`` at each size k (results in the history)."""
    from twin import policies as P
    from twin import surrogates as S
    from twin.seeding import SeedRecord
    d = pickle.loads(HIST.read_bytes())
    hist, budgets = d["history"], d["budgets"]
    out = []
    for k in sizes:
        if k + 3 > len(hist):
            continue
        sr = SeedRecord(seed, arm=f"proposed+{arm}")
        pol = P.make(arm, seed=seed, seed_record=sr)
        rng = np.random.default_rng([seed, 5])
        j = min(range(len(budgets)), key=lambda i: abs(budgets[i]["runs_done"] - k))
        b = dict(budgets[j], n=4)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            t0 = time.process_time()
            pol.propose(hist[:k], b, rng)
            c1 = time.process_time() - t0
            t0 = time.process_time()
            pol.propose(hist[:k + 3], dict(b, runs_done=k + 3), rng)
            c2 = time.process_time() - t0
        n_str = int(len(S.Data().sync(hist[:k + 3]).get("yend")))
        out.append(dict(k=k, stripes=n_str, refit_cpu_s=round(c1, 3), steady_cpu_s=round(c2, 3),
                        maxrss_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1)))
        print(f"{arm} k={k} stripes={n_str}: refit {c1:.2f} s, steady {c2:.2f} s, "
              f"peak {out[-1]['maxrss_mb']:.0f} MB", flush=True)
    return dict(arm=arm, seed=seed, sizes=out)


def main(argv=None) -> int:
    import argparse
    from twin import bench as B
    ap = argparse.ArgumentParser(prog="python -m twin.decision_cost")
    ap.add_argument("--arms", default=None)
    ap.add_argument("--sizes", default=",".join(map(str, SIZES)))
    ap.add_argument("--one", default=None, help=argparse.SUPPRESS)
    ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args(argv)
    sizes = tuple(int(x) for x in a.sizes.split(","))
    if a.one:                                           # child process: one arm, its result on stdout's last line
        print("RESULT " + json.dumps(measure(a.one, sizes)))
        return 0
    if not HIST.exists():
        d = make_history()
        print(f"history: {d['n_results']} results, {d['n_decisions']} decisions, {d['cpu_s']} CPU-s", flush=True)
    d = pickle.loads(HIST.read_bytes())
    arms = a.arms.split(",") if a.arms else [x.split("+")[1] for x in B.TWIN_EXACT_GP + B.TWIN_SPARSE]
    res = json.loads(DEST.read_text()) if DEST.exists() else {}
    res.update(note="CPU seconds of one decision by arm and data size (twin/decision_cost.py); one thread, the "
                    "portable pin; each arm in its own process.",
               history=dict(arm="proposed+sobol", seed=d["seed"], years=d["years"], n_results=d["n_results"],
                            n_decisions=d["n_decisions"], ready_day=d["ready_day"]),
               env=dict(cpu=R.fingerprint().get("cpu"), pin=os.environ.get("TWIN_PIN", R.DEFAULT_PIN)),
               code=R.code())
    res.setdefault("arms", {})
    procs = []
    todo = list(arms)
    while todo or procs:
        while todo and len(procs) < a.workers:
            arm = todo.pop(0)
            p = subprocess.Popen([sys.executable, "-m", "twin.decision_cost", "--one", arm, "--sizes", a.sizes],
                                 stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
                                 cwd=str(HERE.parent))
            procs.append((arm, p, time.time()))
        for arm, p, t0 in list(procs):
            if p.poll() is None:
                continue
            procs.remove((arm, p, t0))
            lines = (p.stdout.read() or "").splitlines()
            for ln in lines:
                if not ln.startswith("RESULT "):
                    print(ln, flush=True)
            got = [ln for ln in lines if ln.startswith("RESULT ")]
            if got:
                res["arms"][arm] = dict(json.loads(got[-1][7:]), wall_s=round(time.time() - t0, 1))
            else:
                res["arms"][arm] = dict(arm=arm, error=f"exit {p.returncode}")
            DEST.write_text(json.dumps(res, indent=1) + "\n")
        time.sleep(1.0)
    print(json.dumps({k: [(s["stripes"], s["steady_cpu_s"]) for s in v.get("sizes", [])]
                      for k, v in res["arms"].items()}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
