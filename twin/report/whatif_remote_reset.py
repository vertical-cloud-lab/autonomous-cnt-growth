"""What if a person on call resets faults remotely? A what-if on child 1's facility, not a result of the comparison.

After its ready day the cell's largest loss is waiting for a person after a fault (hours.png). Child 1's facility has a
switch for remote resets (``Config.remote_reset``, the operations model's ``people.remote_reset``), off in every row of
the comparison. ``run`` registers a case ``remote_reset``, the proposed facility with the switch on, and runs it with the
Sobol policy (no model fits, so a year takes about 1.5 minutes) through child 5's bench (``twin.bench._run``: its process
pool, row format and row hash) under its portable pin. ``--check SEED`` also reruns that seed's ``proposed+sobol`` row,
to show this path reproduces the CLI's rows. ``summary`` compares the what-if with the comparison's ``proposed+sobol``
rows, seed by seed.

    PYTHONHASHSEED=0 python twin/report/whatif_remote_reset.py run --repro <checkout of claude/twin-repro at db56787> \\
        --rows twin/report/out/twin/whatif/remote_reset.jsonl --seeds 0-11 --check 0
    python twin/report/whatif_remote_reset.py summary --rows twin/report/out/twin/whatif/remote_reset.jsonl \\
        --baseline twin/report/out/twin/rows/initial_twin.slice-child6c.jsonl --out twin/report/out/twin/whatif_remote_reset.json
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path


def run(a) -> None:
    from dataclasses import replace

    sys.path.insert(0, a.repro)
    import twin.repro as R

    R.apply()                                          # before numpy and torch load
    from twin import bench as B
    from twin import campaign as TC

    TC.CASES["remote_reset"] = replace(TC.CASES["proposed"], remote_reset=True)
    TC.CASE_NOTES["remote_reset"] = TC.CASE_NOTES["proposed"] + "; an on-call person resets faults remotely (what-if)"
    lo, _, hi = a.seeds.partition("-")
    todo = [B.cfg("twin", f"remote_reset+{a.policy}", s, a.years) for s in range(int(lo), int(hi or lo) + 1)]
    if a.check is not None:
        todo.append(B.cfg("twin", f"proposed+{a.policy}", a.check, a.years))
    out = Path(a.rows)
    out.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    res = B._run(todo, a.workers, lambda c: out)       # the forked workers inherit the registered case
    print(json.dumps(dict(res, seconds=round(time.time() - t0))))


def _rows(path, arm):
    out = {}
    for line in Path(path).read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            if r.get("cfg", {}).get("arm") == arm:
                out[r["cfg"]["seed"]] = r
    return out


def summary(a) -> None:
    import numpy as np

    import compare as C

    what = _rows(a.rows, f"remote_reset+{a.policy}")
    base = _rows(a.baseline, f"proposed+{a.policy}")
    check = _rows(a.rows, f"proposed+{a.policy}")
    seeds = sorted(set(what) & set(base))

    def one(r):
        st = C.state_hours(r)
        g = {}
        for k, v in st.items():
            g[C.STATE_GROUP.get(k, k)] = g.get(C.STATE_GROUP.get(k, k), 0.0) + v
        w = r["result"]["windows"]
        last = sorted(w, key=lambda k: float(k[:-1]))[-1]
        return dict(groups=g, states=st, tested=w[last]["forests_tested"], grown=w[last]["forests_grown"],
                    results=w[last]["results"], ready_day=r["result"].get("ready_day"))

    W = {s: one(what[s]) for s in seeds}
    Bs = {s: one(base[s]) for s in seeds}

    def med(xs):
        return float(np.median(xs))

    groups = [g for g in C.GROUP_ORDER if any(g in W[s]["groups"] or g in Bs[s]["groups"] for s in seeds)]
    rep = dict(policy=a.policy, seeds=seeds, n=len(seeds),
               note="what-if, not in the comparison: child 1's Config.remote_reset on, the Sobol policy",
               baseline=str(a.baseline), rows=str(a.rows),
               hours_median={g: dict(baseline=med([Bs[s]["groups"].get(g, 0.0) for s in seeds]),
                                     remote_reset=med([W[s]["groups"].get(g, 0.0) for s in seeds]),
                                     paired_change=med([W[s]["groups"].get(g, 0.0) - Bs[s]["groups"].get(g, 0.0)
                                                        for s in seeds]))
                             for g in groups},
               tested_median=dict(baseline=med([Bs[s]["tested"] for s in seeds]),
                                  remote_reset=med([W[s]["tested"] for s in seeds])),
               tested_paired_ratio=dict(median=med([W[s]["tested"] / Bs[s]["tested"] for s in seeds]),
                                        min=min(W[s]["tested"] / Bs[s]["tested"] for s in seeds),
                                        max=max(W[s]["tested"] / Bs[s]["tested"] for s in seeds)),
               ready_day_same=all(W[s]["ready_day"] == Bs[s]["ready_day"] for s in seeds),
               per_seed={s: dict(tested=[Bs[s]["tested"], W[s]["tested"]],
                                 growing_h=[Bs[s]["groups"].get("growing forests", 0.0),
                                            W[s]["groups"].get("growing forests", 0.0)],
                                 fault_wait_h=[Bs[s]["groups"].get("waiting for a person after a fault", 0.0),
                                               W[s]["groups"].get("waiting for a person after a fault", 0.0)])
                         for s in seeds})
    if check:                                          # this path against the CLI's row for the same seed
        rep["check"] = {s: dict(tested=[one(base[s])["tested"], one(r)["tested"]],
                                best_curve_end=[(base[s].get("best_curve") or [None])[-1],
                                                (r.get("best_curve") or [None])[-1]],
                                cell_state_h_equal=base[s]["result"].get("cell_state_h") == r["result"].get("cell_state_h"))
                        for s, r in check.items() if s in base}
    Path(a.out).write_text(json.dumps(rep, indent=1) + "\n")
    print(json.dumps({k: rep[k] for k in ("n", "tested_median", "tested_paired_ratio", "ready_day_same")}))
    for g, v in rep["hours_median"].items():
        print(f"{g:45s} {v['baseline']:8.0f} {v['remote_reset']:8.0f} {v['paired_change']:+8.0f}")
    if "check" in rep:
        print("check", json.dumps(rep["check"]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--repro", required=True, help="a checkout of claude/twin-repro (db56787)")
    r.add_argument("--rows", required=True, help="jsonl the rows are appended to")
    r.add_argument("--seeds", default="0-11")
    r.add_argument("--policy", default="sobol")
    r.add_argument("--years", type=float, default=1.0)
    r.add_argument("--workers", type=int, default=2)
    r.add_argument("--check", type=int, default=None, help="also rerun proposed+<policy> for this seed")
    s = sub.add_parser("summary")
    s.add_argument("--rows", required=True)
    s.add_argument("--baseline", required=True, help="the comparison's rows with proposed+<policy>")
    s.add_argument("--policy", default="sobol")
    s.add_argument("--out", required=True)
    a = ap.parse_args()
    {"run": run, "summary": summary}[a.cmd](a)
