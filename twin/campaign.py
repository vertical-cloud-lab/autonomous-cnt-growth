"""One campaign of the CNT twin: a facility case, a truth, a policy, a master seed and a horizon.

The CNT counterpart of byu-vcl's ``vertical-lab/twin/campaign.py`` (``Twin(...).run()``): there, two alloy campaigns
share one lab and one market; here, one growth campaign runs on one instrument (or a conventional lab), and the
policy, truth and economics plug in through twin/INTERFACES.md.

    python -m twin.campaign --case proposed --policy random --seed 0 --years 1
    python -m twin.campaign --case conventional --policy random --seed 3 --years 5 --out twin/out/runs/x.json

Every random number comes from the master seed through the engine's fixed streams (facility.STREAM, the same ids as
child 5's twin/seeding.py), and the seed record is written into the result.
"""
from __future__ import annotations

import argparse
import json
import time
from dataclasses import replace
from pathlib import Path

import numpy as np

from twin import INTERFACES_VERSION
from twin import recipe as RC
from twin.facility import H_YEAR, STREAM, Config, Facility
from twin.stubs import FixedPolicy, RandomPolicy, StubTruth

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"


def ops_recipe():
    """control/recipes/baseline-grow-and-indent.yaml in the twin's terms: 750 C, Ar/H2/C2H4 400/200/100 sccm, 10 min
    of growth (REQ-310's run; the recipe file says 15), 3 nm Fe on 30 nm Al2O3 (Moulton 2010), no water added (10 ppm
    assumed), preheat off. The operations model's gas use per run comes from these flows."""
    Q = 700.0
    xc, xh = 100.0 / Q, 200.0 / Q
    return np.array([750.0, 3.0, 30.0, xc, xh / min(0.6, 1 - xc), 0.0, 10.0, Q, 25.0, 10.0])


# facility cases (the lab's twin standards: readiness between day 60 and day 100 in all but the operations check)
CASES = {
    "proposed": Config(),
    "evaporator": Config(coupon_route="evaporator"),
    "evaporator_sem": Config(coupon_route="evaporator", sem=True),
    "two_cells": Config(coupon_route="evaporator", n_cells=2),
    "two_cells_hotel144": Config(coupon_route="evaporator", n_cells=2, hotel_pockets=144),
    "hotel24": Config(hotel_pockets=24),
    "weeknights": Config(run_policy="weeknights"),
    "attended": Config(run_policy="attended"),
    "conventional": Config(kind="conventional", metrology=False),
    # the operations model's own case, to check the engine against it (no ready day, the ops recipe)
    "ops_check": Config(readiness_days=(0.0, 0.0, 0.0)),
    # decision windows: requests outside a person-approved envelope (REQ-104, REQ-920) wait for the 8:30 review
    "envelope": Config(approved_box=(RC.lows_highs()[0],
                                     np.minimum(RC.lows_highs()[1], [800.0, 9e9, 9e9, 0.4, 9e9, 9e9, 9e9, 1500.0, 9e9,
                                                                     9e9]))),
}
CASE_NOTES = {
    "proposed": "1 growth cell, 72-pocket hotel (DEC-960), cleanroom coupons (DEC-304), at-line metrology, at-line "
                "indenter (DEC-524), no SEM, unattended nights and weekends",
    "evaporator": "as proposed, with the in-cell evaporator (design/substrate, agent-proposed) making each coupon's "
                  "catalyst on demand",
    "evaporator_sem": "with the evaporator and the optional benchtop SEM on every forest",
    "two_cells": "two growth cells sharing the robot, indenter, metrology and evaporator",
    "two_cells_hotel144": "two growth cells and a 144-pocket hotel (six plates), enough bare coupons for a weekend",
    "hotel24": "the 24-pocket hotel as drawn (R9)",
    "weeknights": "unattended runs on weeknights only (RISK-953 not approved for weekends)",
    "attended": "runs only while people are there (8 am to 5 pm on staffed days)",
    "conventional": "a person runs a hot-wall tube furnace in staffed hours (3 runs a workday); heights ex situ; "
                    "the forests the policy picks are indented at a weekly session on a shared nanoindenter "
                    "(CONVENTIONAL in facility.py, child 3's mid values)",
    "ops_check": "the operations model's base case (72 pockets, unattended, ops recipe, ready on day 0)",
    "envelope": "proposed, with an approved envelope of T_s up to 800 C, ethylene fraction up to 0.4 and total flow up "
                "to 1,500 sccm (ASSUMPTION, illustrative); a request outside it waits for the 8:30 review's sign-off. "
                "The random stub ignores budget['approved_box'], so about 70 % of its requests wait",
}
POLICIES = {
    "random": lambda: RandomPolicy(fidelity="indent"),
    "random_sem": lambda: RandomPolicy(fidelity="sem"),
    "random_mixed": lambda: RandomPolicy(fidelity="indent", p_insitu=0.5),   # half tested (conventional: child 3)
    "ops_recipe": lambda: FixedPolicy(ops_recipe(), fidelity="indent"),
    "byu_baseline": lambda: FixedPolicy(None, fidelity="indent"),
}


def seed_record(master: int, extra: dict | None = None) -> dict:
    """The seed record written into every result (INTERFACES.md section 6). Child 5's twin/seeding.py SeedRecord is
    the full version (per-fit torch seeds); the engine itself draws only numpy streams."""
    import platform
    import subprocess
    import simpy
    try:
        commit = subprocess.run(["git", "-C", str(HERE), "rev-parse", "--short=7", "HEAD"], capture_output=True,
                                text=True, timeout=10).stdout.strip() or None
        # the code and inputs a result depends on; uncommitted edits there make the commit alone not enough
        dirty = subprocess.run(["git", "-C", str(HERE.parent), "status", "--porcelain", "--", ":(glob)twin/*.py",
                                "simulation/campaign", "operations/model", "operations/data"],
                               capture_output=True, text=True, timeout=10).stdout.strip()
        if commit and dirty:
            commit += "+uncommitted"
    except Exception:
        commit = None
    rec = dict(master=int(master), streams=dict(STREAM), numpy=np.__version__, simpy=simpy.__version__,
               python=platform.python_version(), commit=commit, interfaces=INTERFACES_VERSION,
               rule="np.random.default_rng([master, stream id, sub ids...]); each built once, never re-seeded")
    rec.update(extra or {})
    return rec


def best_so_far(history, truth, objective="H"):
    """The true value (noise-free, middle stripe) of the best recipe tested so far, at each result time. Scoring
    only: the policy never sees it. Returns [(t_h, best)]."""
    if not hasattr(truth, "expected"):
        return []
    out, best = [], -np.inf
    for h in sorted(history, key=lambda r: r["t_result_h"]):
        if not h["obs"].get("ok", True):
            continue
        v = float(truth.expected(h["recipe_actual"])[objective])
        if v > best:
            best = v
            out.append((round(h["t_result_h"], 3), round(best, 4)))
    return out


def run_one(case="proposed", policy="random", seed=0, years=1.0, truth=None, record_events=False, cfg=None,
            score=False, hook=None):
    """One campaign. ``hook(facility)``, if given, sees the facility before it runs (twin/checkpoint.py binds its
    journal to the lab's clock and streams this way); it must not change it."""
    cfg = cfg or CASES[case]
    if record_events:
        cfg = replace(cfg, record_events=True)
    pol = POLICIES[policy]() if isinstance(policy, str) else policy
    truth = truth or StubTruth()
    t0 = time.time()
    f = Facility(cfg, seed, truth, pol, years * 365.25)
    if hook is not None:
        hook(f)
    f = f.run()
    wall = time.time() - t0
    ys = [y for y in (1, 2, 5, 10) if y <= years + 1e-9]
    s = f.summary(years=ys)
    s.update(case=case, case_note=CASE_NOTES.get(case, ""), policy=policy if isinstance(policy, str) else
             type(policy).__name__, years=years, wall_s=round(wall, 2),
             seed_record=seed_record(seed, extra=dict(case=case, policy=str(policy))))
    if score:
        s["best_so_far_H_um"] = best_so_far(f.history, truth)
    return s, f


def _json(o):
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    if isinstance(o, (np.bool_,)):
        return bool(o)
    return str(o)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--case", default="proposed", choices=sorted(CASES))
    ap.add_argument("--policy", default="random", choices=sorted(POLICIES))
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--years", type=float, default=1.0)
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    s, f = run_one(a.case, a.policy, a.seed, a.years, score=True)
    txt = json.dumps(s, indent=1, default=_json)
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(txt)
    w = s["windows"]
    print(f"{a.case} / {a.policy} / seed {a.seed}: ready day {s['ready_day']:.0f}; "
          + "; ".join(f"{k}: {v['forests_tested']} tested of {v['forests_grown']} grown" for k, v in w.items())
          + f"; bottleneck {s['bottleneck']}; {s['wall_s']} s; interfaces {INTERFACES_VERSION}")
    return s


if __name__ == "__main__":
    main()
