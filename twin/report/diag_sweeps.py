"""Child 4's sweeps in the cell, with each sweep's runs found by what it asked for (a diagnostic, not a result).

In the cell child 4's hand-run policy (``twin/policies.py``, ``Conventional``) never adopts a sweep's result: its run
table records each run's Fe and AlOx as the at-line ellipsometer measured them (``entry`` in ``twin/surrogates.py``),
and ``_close_sweep`` matches runs to the sweep's levels and baseline exactly. This reruns both sweep arms
(``proposed+conventional``, the cell, and ``conventional+conventional``, the hand-run furnace) through child 5's bench
(``twin.bench._run``) under its portable pin with one change: each planned run's ``why`` gets a tag naming its sweep and level
(``[sweep k, level i]``), and ``_close_sweep`` finds a sweep's runs by that tag in the history's requests rather
than by the recorded recipe, then adopts the level with the tallest mean final height, as the class's docstring
describes. (The cell also replaces a request's Fe with its coupon lot's, so even the requested recipe doesn't
match the plan.) Every close is logged (factor, runs matched, adopted or not), so the furnace's rows show whether
the change touches the arm the comparison uses.

    PYTHONHASHSEED=0 python twin/report/diag_sweeps.py --repro <checkout of claude/twin-repro at db56787> \\
        --out twin/report/out/twin/diag_sweeps --seeds 0-11
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--repro", required=True, help="a checkout of claude/twin-repro (db56787)")
ap.add_argument("--out", required=True, help="folder for rows.jsonl and closes.jsonl")
ap.add_argument("--seeds", default="0-11")
ap.add_argument("--years", type=float, default=1.0)
ap.add_argument("--workers", type=int, default=2)
a = ap.parse_args()
sys.path.insert(0, a.repro)
import twin.repro as R  # noqa: E402

R.apply()                                     # before numpy and torch load
import numpy as np  # noqa: E402

from twin import bench as B  # noqa: E402
from twin import policies as P  # noqa: E402

S = P.S
OUT = Path(a.out)
OUT.mkdir(parents=True, exist_ok=True)
CLOSES = OUT / "closes.jsonl"
LABEL = {"arm": None}
orig_propose = P.Conventional.propose


def propose(self, history, budget, rng=None):
    self._hist = history                      # the entries, with what each run requested
    return orig_propose(self, history, budget, rng)


orig_plan = P.Conventional._plan_sweep


def plan_tagged(self):
    orig_plan(self)
    self._sweep_k = getattr(self, "_sweep_k", -1) + 1
    n = int(self.sweep["n_runs"])
    tagged = [(u, ind, f"{why} [sweep {self._sweep_k}, level {k // self.REPS}]")
              for k, (u, ind, why) in enumerate(self.pending[-n:])]
    self.pending[-n:] = tagged
    self.sweep["k"] = self._sweep_k


def close_by_tag(self):
    sw = self.sweep
    j = P.NAMES.index(sw["factor"])
    tag = f"[sweep {sw['k']}, level "
    ys = {i: [] for i in range(len(sw["levels"]))}
    n_match = 0
    for e in self._hist:
        why = (e.get("request") or {}).get("why", "") if isinstance(e, dict) else ""
        if tag not in why:
            continue
        n_match += 1
        i = int(why.rsplit(tag, 1)[1].rstrip("]"))
        _, rec = S.entry(e)
        if rec is None:                      # a lost run
            continue
        Hf = np.asarray(rec["H_obs"], float)[:, -1]
        if np.isfinite(Hf).any():
            ys[i].append(float(np.mean(np.log(np.clip(Hf[np.isfinite(Hf)], 0, None) + 1.0))))
    best, best_v = None, -np.inf
    for i, lv in enumerate(sw["levels"]):
        if ys[i]:
            v = float(np.mean(ys[i]))
            if v > best_v:
                best, best_v = lv, v
    with open(CLOSES, "a") as f:
        f.write(json.dumps(dict(arm=LABEL["arm"], seed=self.seed, sweep=sw["k"], factor=sw["factor"], round=self.round,
                                runs_matched=n_match, runs_planned=int(sw["n_runs"]), adopted=best is not None,
                                moved=bool(best is not None and not np.isclose(best, sw["base"][j])))) + "\n")
    if best is not None:
        self.base = sw["base"].copy()
        self.base[j] = best
    self.sweep = None
    self.factor_i += 1
    if self.factor_i == len(self.FACTORS):
        self.factor_i, self.round = 0, self.round + 1


P.Conventional.propose = propose
P.Conventional._plan_sweep = plan_tagged
P.Conventional._close_sweep = close_by_tag
lo, _, hi = a.seeds.partition("-")
seeds = range(int(lo), int(hi or lo) + 1)
t0 = time.time()
res = {}
for arm in ("proposed+conventional", "conventional+conventional"):
    LABEL["arm"] = arm                        # set before the pool forks, so its workers log the arm
    res[arm] = B._run([B.cfg("twin", arm, s, a.years) for s in seeds], a.workers, lambda c: OUT / "rows.jsonl")
print(json.dumps(dict(res, seconds=round(time.time() - t0))))
