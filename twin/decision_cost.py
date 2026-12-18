"""What one decision costs each twin arm as its data grow: the sizing of the arms too slow to run a year here.

    python -m twin.decision_cost                      # every arm of twin/bench.py TWIN_EXACT_GP + sparse, k = 300, 1000, 2500
    python -m twin.decision_cost --arms qlognei,ucb --sizes 300,1000
    python -m twin.decision_cost --arms qnipv,ucb --window 24 --timeout-min 40   # child 4's decision window

With ``--window H`` the arm is made with child 4's decision window (``window_h=H``, ``plan_runs``, default 16): the
first ask in a window plans ``plan_runs`` runs, later asks inside it are served from the plan. The two timed calls
are then two plans (the second one window later), and ``decisions_a_year`` counts the plans the recorded year of asks
would make (``count_decisions``, the policy's rule replayed on the facility's budgets). Results are keyed
``<arm>-w<H>``.

A one-year history of the autonomous cell (``proposed+sobol``, seed 0, child 2's truth) is made once
(``--history-years 10``: a ten-year one, so the sizes reach a decade's data, about 50,000 results, and the decade
rows' decisions are measured rather than extrapolated past the first year's data). Each arm is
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


def hist_path(years: float = 1.0) -> Path:
    """The pickled history of a ``years``-long Sobol campaign (seed 0): the one-year file keeps its old name."""
    return OUT / "tmp" / f"history_proposed_sobol_s0_{years:g}y.pkl"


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
    hp = hist_path(years)
    hp.parent.mkdir(parents=True, exist_ok=True)
    hp.write_bytes(pickle.dumps(d))
    return d


def _ctx(b: dict):
    """The plan context child 4's window compares (twin/policies.py Policy.propose): the approved box, the catalyst
    lots in the hotel and the fidelities."""
    box = b.get("approved_box")
    box = None if box is None else (tuple(np.round(np.asarray(box[0], float), 9)),
                                    tuple(np.round(np.asarray(box[1], float), 9)))
    lots = b.get("catalyst_lots")
    if b.get("coupon_route", "cleanroom") == "cleanroom" and lots:
        lots = tuple((float(x["Fe"]), float(x["AlOx"])) for x in lots if x.get("n_hotel", 1) > 0) or None
    else:
        lots = None
    return box, lots, tuple(b.get("fidelities") or ())


def count_decisions(budgets: list, window_h: float | None = None, plan_runs: int = 16) -> dict:
    """How many asks of the recorded year become decisions (a fit and an acquisition): every ask without a window;
    with one, the asks the plan cannot serve (window closed, context changed, plan used up), as the policy decides."""
    asks = [b for b in budgets if int(b.get("n", b.get("runs", 0))) > 0]
    if not window_h:
        return dict(decisions=len(asks), asks=len(asks), why={})
    left, t0, c0, dec, why = 0, None, None, 0, {}
    for b in asks:
        n, t, c = int(b.get("n", b.get("runs", 0))), float(b["t_now_h"]), _ctx(b)
        if t0 is not None and left >= n and c == c0 and t < t0 + float(window_h):
            left -= n
            continue
        k = ("first" if t0 is None else "window closed" if t >= t0 + float(window_h)
             else "context changed" if c != c0 else "plan used up")
        why[k] = why.get(k, 0) + 1
        dec, t0, c0, left = dec + 1, t, c, max(n, int(plan_runs)) - n
    return dict(decisions=dec, asks=len(asks), why=why)


def measure(arm: str, sizes=SIZES, seed: int = 0, window_h: float | None = None, plan_runs: int = 16,
            history_years: float = 1.0) -> dict:
    """CPU seconds of a refit decision and a steady decision of ``arm`` at each size k (results in the history);
    with ``window_h``, of a plan of ``plan_runs`` runs and the next window's plan."""
    from twin import policies as P
    from twin import surrogates as S
    from twin.seeding import SeedRecord
    d = pickle.loads(hist_path(history_years).read_bytes())
    hist, budgets = d["history"], d["budgets"]
    out = []
    for k in sizes:
        if k + 3 > len(hist):
            continue
        sr = SeedRecord(seed, arm=f"proposed+{arm}")
        kw = dict(window_h=float(window_h), plan_runs=int(plan_runs)) if window_h else {}
        pol = P.make(arm, seed=seed, seed_record=sr, **kw)
        rng = np.random.default_rng([seed, 5])
        j = min(range(len(budgets)), key=lambda i: abs(budgets[i]["runs_done"] - k))
        b = dict(budgets[j], n=4)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            t0 = time.process_time()
            pol.propose(hist[:k], b, rng)
            c1 = time.process_time() - t0
            t0 = time.process_time()
            b2 = dict(b, runs_done=k + 3)
            if window_h:                                    # the next window: a new plan on the steady path
                b2["t_now_h"] = float(b["t_now_h"]) + float(window_h) + 0.5
            pol.propose(hist[:k + 3], b2, rng)
            c2 = time.process_time() - t0
        n_str = int(len(S.Data().sync(hist[:k + 3]).get("yend")))
        out.append(dict(k=k, stripes=n_str, refit_cpu_s=round(c1, 3), steady_cpu_s=round(c2, 3),
                        maxrss_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1)))
        print(f"{arm} k={k} stripes={n_str}: refit {c1:.2f} s, steady {c2:.2f} s, "
              f"peak {out[-1]['maxrss_mb']:.0f} MB", flush=True)
        print("PARTIAL " + json.dumps(dict(arm=arm, seed=seed, sizes=out, window_h=window_h)), flush=True)
    return dict(arm=arm, seed=seed, sizes=out, window_h=window_h, plan_runs=int(plan_runs) if window_h else None,
                decisions_a_year=count_decisions(budgets, window_h, plan_runs))


def _cpu_s(pid: int) -> float | None:
    """User plus system CPU seconds of a running process (Linux /proc), read before it is stopped."""
    try:
        f = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()
        return round((int(f[11]) + int(f[12])) / os.sysconf("SC_CLK_TCK"), 1)
    except (OSError, IndexError, ValueError):
        return None


def main(argv=None) -> int:
    import argparse
    from twin import bench as B
    ap = argparse.ArgumentParser(prog="python -m twin.decision_cost")
    ap.add_argument("--arms", default=None)
    ap.add_argument("--sizes", default=",".join(map(str, SIZES)))
    ap.add_argument("--one", default=None, help=argparse.SUPPRESS)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--window", type=float, default=None, help="child 4's decision window, hours")
    ap.add_argument("--plan-runs", type=int, default=16)
    ap.add_argument("--timeout-min", type=float, default=None, help="stop an arm after this many wall minutes")
    ap.add_argument("--part", default=None, help="write decision_cost_<part>.json (parallel runs; sizing merges them)")
    ap.add_argument("--history-years", type=float, default=1.0,
                    help="length of the Sobol history the sizes are cut from (10: a decade's data)")
    a = ap.parse_args(argv)
    sizes = tuple(int(x) for x in a.sizes.split(","))
    hy = float(a.history_years)
    if a.one:                                           # child process: one arm, its result on stdout's last line
        print("RESULT " + json.dumps(measure(a.one, sizes, window_h=a.window, plan_runs=a.plan_runs,
                                             history_years=hy)))
        return 0
    if not hist_path(hy).exists():
        d = make_history(years=hy)
        print(f"history: {d['n_results']} results, {d['n_decisions']} decisions, {d['cpu_s']} CPU-s", flush=True)
    d = pickle.loads(hist_path(hy).read_bytes())
    arms = a.arms.split(",") if a.arms else [x.split("+")[1] for x in B.TWIN_EXACT_GP + B.TWIN_SPARSE]
    global DEST
    if a.part:
        DEST = OUT / f"decision_cost_{a.part}.json"
    res = json.loads(DEST.read_text()) if DEST.exists() else {}
    res.update(note="CPU seconds of one decision by arm and data size (twin/decision_cost.py); one thread, the "
                    "portable pin; each arm in its own process.",
               history=dict(arm="proposed+sobol", seed=d["seed"], years=d["years"], n_results=d["n_results"],
                            n_decisions=d["n_decisions"], ready_day=d["ready_day"]),
               env=dict(cpu=R.fingerprint().get("cpu"), pin=os.environ.get("TWIN_PIN", R.DEFAULT_PIN)),
               code=R.code(),
               windows={f"{w}h/{p}": count_decisions(d["budgets"], w, p) for w, p in ((None, 16), (24, 16), (24, 32),
                                                                                       (12, 16))})
    res.setdefault("arms", {})
    procs = []
    todo = list(arms)
    while todo or procs:
        while todo and len(procs) < a.workers:
            arm = todo.pop(0)
            extra = ["--window", str(a.window), "--plan-runs", str(a.plan_runs)] if a.window else []
            extra += ["--history-years", f"{hy:g}"]
            p = subprocess.Popen([sys.executable, "-m", "twin.decision_cost", "--one", arm, "--sizes", a.sizes] + extra,
                                 stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
                                 cwd=str(HERE.parent))
            procs.append((arm, p, time.time()))
        for arm, p, t0 in list(procs):
            key = f"{arm}-w{a.window:g}" if a.window else arm
            if p.poll() is None:
                if a.timeout_min and time.time() - t0 > 60 * a.timeout_min:
                    cpu = _cpu_s(p.pid)
                    p.kill()
                    p.wait()
                    procs.remove((arm, p, t0))
                    lines = (p.stdout.read() or "").splitlines()
                    part = [json.loads(ln[8:]) for ln in lines if ln.startswith("PARTIAL ")]
                    res["arms"][key] = dict(part[-1] if part else dict(arm=arm, window_h=a.window),
                                            code=res["code"], stopped=f"after {a.timeout_min:g} wall-min",
                                            cpu_s_before_stop=cpu, sizes_asked=list(sizes))
                    if not part:
                        res["arms"][key]["error"] = "no size finished"
                    if a.window and part:
                        hist_d = pickle.loads(hist_path(hy).read_bytes())
                        res["arms"][key]["decisions_a_year"] = count_decisions(hist_d["budgets"], a.window,
                                                                               a.plan_runs)
                    DEST.write_text(json.dumps(res, indent=1) + "\n")
                continue
            procs.remove((arm, p, t0))
            lines = (p.stdout.read() or "").splitlines()
            for ln in lines:
                if not ln.startswith(("RESULT ", "PARTIAL ")):
                    print(ln, flush=True)
            got = [ln for ln in lines if ln.startswith("RESULT ")]
            if got:
                res["arms"][key] = dict(json.loads(got[-1][7:]), wall_s=round(time.time() - t0, 1), code=res["code"])
            else:
                res["arms"][key] = dict(arm=arm, error=f"exit {p.returncode}", code=res["code"])
            DEST.write_text(json.dumps(res, indent=1) + "\n")
        time.sleep(1.0)
    print(json.dumps({k: [(s["stripes"], s["steady_cpu_s"]) for s in v.get("sizes", [])]
                      for k, v in res["arms"].items()}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
