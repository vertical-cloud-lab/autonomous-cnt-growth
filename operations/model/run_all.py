"""Monte Carlo over simulated years: scenarios, the hotel-size sweep and one-at-a-time sensitivities.

    python operations/model/run_all.py            # N = 200 years per case (about 2 min)
    python operations/model/run_all.py --n 20     # quick check

Writes operations/out/results.json (every case: mean and P5/P50/P95 of forests tested, runs, the cell's
time by state, person-hours by task and skill, gas, cylinders, faults, parts) and two logs of one year of
the base case (cell states and people's tasks) for the week chart.
"""
from __future__ import annotations

import argparse
import multiprocessing as mp
import os
import csv
import json
import math
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from des import CellSim  # noqa: E402
from params import load  # noqa: E402
from staffing import Staffing  # noqa: E402

OUT = HERE.parent / "out"



def design_pockets() -> int:
    """The hotel the model proposes: enough for a normal weekend (hotel.py), rounded up to whole 24-pocket plates."""
    try:
        n = json.loads((OUT / "hotel.json").read_text())["recommend"]["weekend"]["pockets"]
        return int(math.ceil(n / 24) * 24)
    except (FileNotFoundError, KeyError):
        return 72


DP = design_pockets()
# name: (slug for the logged year, overrides). Unattended runs need BYU's approval (RISK-953, RISK-801).
SCENARIOS = {
    "base: hotel 24, unattended": ("hotel24", {}),
    f"hotel {DP}, unattended": ("design", {"hotel.pockets": DP}),
    f"hotel {DP}, weeknights only": ("design_weeknights", {"hotel.pockets": DP, "policy": "weeknights"}),
    f"hotel {DP}, unattended, in-cell evaporator": ("design_evap", {"hotel.pockets": DP, "coupon_route": "evaporator"}),
    "attended hours only": ("attended", {"policy": "attended"}),
}
HOTEL_SWEEP = [12, 24, 36, 48, 60, 72, 96, 120, 144, 192, 240, 288]
# one at a time, around the proposed hotel with nights and weekends allowed
SENS_BASE = {"hotel.pockets": DP}
SENSITIVITIES = {
    "cycle: pick at 100 C (51.8 min)": {"cycle_scenario": "pick_100C"},
    "cycle: pick at 50 C (71.4 min)": {"cycle_scenario": "pick_50C"},
    "faults twice as often": {"faults_scale": 2.0},
    "faults half as often": {"faults_scale": 0.5},
    "maintenance twice as often": {"maint_scale": 2.0},
    "maintenance half as often": {"maint_scale": 0.5},
    "people respond in 5 to 15 min": {"people.response_min": [5, 15]},
    "one coupon batch a make day": {"coupons.batches_per_make_day": 1},
    "BYU 2009's highest H2 and C2H4 flows": {"gas_high": True},
    "hydrogen generator (no H2 cylinders)": {"h2_generator": True},
    "liquid argon dewar": {"argon_dewar": True},
    "no faults at all": {"faults_scale": 1e-9},
    "+10 min a run (REQ-306 leak check)": {"cycle.extra_min": 10.0},
    "faults 3 times as often (A-Lab-like)": {"faults_scale": 3.0},
    "on-call person resets faults remotely": {"people.remote_reset": True},
    "heater lasts 2,000 h hot": {"fault_set": {"F08": {"mean_between": 2000.0}}},
    "heater lasts 10,000 h hot": {"fault_set": {"F08": {"mean_between": 10000.0}}},
    "no spare heater on the shelf": {"fault_set": {"F08": {"spares": 0}}},
    "MFCs away 2 weeks a year (no loaners)": {"maint_set": {"MT-07": {"cell_min": 14 * 1440.0}}},
    "quartz tube swapped every 100 runs, not 50": {"maint_set": {"MT-13": {"interval": 100.0}}},
}


_CACHE = {}


def _one(job):
    """One simulated year in a worker process (inputs cached per case)."""
    key, seed = job
    if key not in _CACHE:
        P = load(**json.loads(key))
        _CACHE[key] = (P, Staffing(P["year"]))
    P, S = _CACHE[key]
    return CellSim(P, S, seed=seed).run()


def run_case(overrides: dict, n: int, seed0: int = 1000, record_first: bool = False):
    """n simulated years with seeds seed0 ... seed0 + n - 1 (common random numbers across cases)."""
    P = load(**overrides)
    S = Staffing(P["year"])
    res, logs = [], None
    first = 0
    if record_first:
        sim = CellSim(P, S, seed=seed0, record=True)
        res.append(sim.run())
        logs = (sim.log, sim.plog, sim.hlog)
        first = 1
    key = json.dumps(overrides, sort_keys=True)
    with mp.Pool(min(os.cpu_count() or 1, 4)) as pool:
        res += pool.map(_one, [(key, seed0 + i) for i in range(first, n)], chunksize=8)
    return P, S, res, logs


def pct(a, q):
    return float(np.percentile(a, q))


def summarize(res: list[dict]) -> dict:
    def dist(key):
        a = np.array([r[key] for r in res], float)
        return dict(mean=float(a.mean()), p5=pct(a, 5), p50=pct(a, 50), p95=pct(a, 95), sd=float(a.std()))

    def mean_dict(key):
        acc = defaultdict(float)
        for r in res:
            for k, v in r[key].items():
                acc[k] += v
        return {k: v / len(res) for k, v in sorted(acc.items(), key=lambda kv: -kv[1])}

    return dict(
        n=len(res), forests_tested=dist("forests_tested"), runs_started=dist("runs_started"),
        runs_completed=dist("runs_completed"), runs_aborted=dist("runs_aborted"),
        untested_backlog=dist("untested_backlog"),
        state_h=mean_dict("state_h"), person_h=mean_dict("person_h"), person_h_skill=mean_dict("person_h_skill"),
        counts=mean_dict("counts"), faults=mean_dict("faults"), maintenance=mean_dict("maintenance"),
        gas_L=mean_dict("gas_L"), cylinders=mean_dict("cylinders"), parts_usd=mean_dict("parts_usd"),
        down_h_by_mode=mean_dict("down_h_by_mode"),
        person_h_total=dist_total(res), op_h=float(np.mean([r["op_h"] for r in res])),
        year_h=float(res[0]["year_h"]),
        hot_h=float(np.mean([r["hot_h"] for r in res])),
    )


def dist_total(res):
    a = np.array([sum(r["person_h"].values()) for r in res])
    return dict(mean=float(a.mean()), p5=pct(a, 5), p95=pct(a, 95))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=200)
    a = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    t0 = time.time()
    out = dict(n=a.n, design_pockets=DP, scenarios={}, hotel_sweep={}, hotel_sweep_weeknights={}, sensitivities={})
    for name, (slug, ov) in SCENARIOS.items():
        P, S, res, logs = run_case(ov, a.n, record_first=True)
        out["scenarios"][name] = dict(overrides=ov, slug=slug, **summarize(res))
        if logs:
            with open(OUT / f"year_states_{slug}.csv", "w", newline="") as f:
                w = csv.writer(f)
                w.writerow(["t0_min", "t1_min", "state"])
                w.writerows([(round(x, 2), round(y, 2), s) for x, y, s in logs[0]])
            with open(OUT / f"year_people_{slug}.csv", "w", newline="") as f:
                w = csv.writer(f)
                w.writerow(["t0_min", "t1_min", "task", "skill"])
                w.writerows([(round(x, 2), round(y, 2), s, k) for x, y, s, k in logs[1]])
            with open(OUT / f"year_hotel_{slug}.csv", "w", newline="") as f:
                w = csv.writer(f)
                w.writerow(["t_min", "fresh_in_hotel"])
                w.writerows([(round(x, 2), n) for x, n in logs[2]])
        print(f"{name:40s} forests {out['scenarios'][name]['forests_tested']['mean']:.0f}", flush=True)
    for h in HOTEL_SWEEP:
        _, _, res, _ = run_case({"hotel.pockets": h}, a.n)
        out["hotel_sweep"][h] = summarize(res)
        _, _, res, _ = run_case({"hotel.pockets": h, "policy": "weeknights"}, max(a.n // 2, 10))
        out["hotel_sweep_weeknights"][h] = summarize(res)
        print(f"hotel {h:4d}: forests {out['hotel_sweep'][h]['forests_tested']['mean']:.0f}", flush=True)
    _, _, res, _ = run_case(SENS_BASE, a.n)
    out["sens_base"] = summarize(res)
    for name, ov in SENSITIVITIES.items():
        _, _, res, _ = run_case({**SENS_BASE, **ov}, a.n)
        out["sensitivities"][name] = dict(overrides={k: v for k, v in ov.items()}, **summarize(res))
        print(f"{name:40s} forests {out['sensitivities'][name]['forests_tested']['mean']:.0f}", flush=True)
    P = load()
    out["inputs"] = dict(cycle=P["cycle"], gas={k: {kk: vv for kk, vv in v.items()} for k, v in P["gas"].items()},
                         gas_detail=P["gas_detail"], hotel=P["hotel"], coupons=P["coupons"], people=P["people"],
                         year=P["year"], policy=P["policy"])
    S = Staffing(P["year"])
    out["calendar"] = dict(staffed_days=len(S.staffed_days()),
                           staffed_hours=len(S.staffed_days()) * (S.end - S.start) / 60,
                           year_hours=S.ndays * 24, holidays={str(k): v for k, v in S.holidays.items()
                                                              if k.year == P["year"]})
    out["seconds"] = round(time.time() - t0, 1)
    (OUT / "results.json").write_text(json.dumps(out, indent=1, default=str))
    print("wrote", OUT / "results.json", out["seconds"], "s")


if __name__ == "__main__":
    main()
