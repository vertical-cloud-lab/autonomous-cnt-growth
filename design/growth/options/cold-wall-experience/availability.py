#!/usr/bin/env python3
"""Forests a year and cost per tested forest if today's cold-wall cell (option A) is down more often than the
operations model assumes: the sensitivity Sterling asked for after the call with Rob Davis (2026-12-28).

Rob's experience, as relayed by Sterling (a paraphrase): in other facilities, cold-wall furnaces often sat idle
much more than hot-wall ones, and his group's cold-wall systems collected deposits even on the wires. No published
uptime figure separates the two reactor types (see README.md), so this script does not claim a number. It asks
how much a given amount of extra downtime would cost.

How: the operations model (``operations/model/``: a one-year SimPy simulation of the cell on BYU's staffed calendar,
the proposed 72-pocket hotel, unattended nights and weekends) is run as it stands, then with one added failure mode
for the cold-wall cell's in-gas electrical parts, swept in rate:

    F20  carbon on the heater leads, beads, in-vacuum connector or feedthrough (a short, an open lead or an arc),
         or a sooted viewport: the run aborts, a technician vents and opens the cell, cleans or replaces the lead
         set (beads, connector, sockets kept on the shelf), closes it, and the cell pumps down, bakes and passes a
         leak test (ASSUMPTION: 2 to 6 h of work, 90 min after; parts 50 to 400 USD an event)

Its rate is counted on hours at temperature (``hot_hours``), from every 2,000 h down to every 60 h; the base year
has about 3,580 hot hours. A second set combines it with a shorter heater life (F08 every 2,000 h hot instead of
5,000, the operations model's own sensitivity). Option C has no heater wiring inside the gas, so F20 does not apply
to it; its own new failure modes (sled, transfer arms, gates; RISK-344) are not in the operations model yet.

The cost per tested forest is the operations model's yearly operating cost (``operations/model/costs.py``:
consumables, labor, maintenance parts and service, utilities) over the forests tested, and, as a second line, the
same with the baseline parts total (``bom/cost.md``) spread over five years.

    /tmp/opsvenv/bin/python design/growth/options/cold-wall-experience/availability.py --n 100 --workers 2

Writes out/availability.json and out/availability.md. Same seeds in every case (common random numbers), so the
differences between cases are the added downtime, not the draw.
"""
from __future__ import annotations

import argparse
import copy
import json
import multiprocessing as mp
import platform
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OPS = ROOT / "operations" / "model"
sys.path.insert(0, str(OPS))
from costs import cost_case  # noqa: E402
from des import CellSim  # noqa: E402
from params import load  # noqa: E402
from run_all import summarize  # noqa: E402
from staffing import Staffing  # noqa: E402

OUT = HERE / "out"
BASE_OVERRIDES = {"hotel.pockets": 72}          # operations' proposed case (its README's first row)
CAPITAL_USD = (358_976.0, 570_664.0)            # bom/cost.md, baseline parts total (2026-12-29)
CAPITAL_YEARS = 5.0
F20 = dict(
    id="F20", name="cold-wall cell: carbon on heater leads, beads, connector or feedthrough (short, open or arc), "
                    "or a sooted viewport",
    component="growth cell: heater lead set (G11b, G11c, G12a, G12d, G12n), feedthrough G12, viewports",
    basis="hot_hours", skill="technician", mean_between=None, prob=None, aborts_run=True, stops="cell",
    remote_ok=False, auto_frac=0.0, auto_min=0.0, repair_min=(120.0, 360.0), after_min=90.0, needs_part=False,
    spares=0, lead_days=(0.0, 0.0), parts_usd=(50.0, 400.0), status="assumption",
    source="ASSUMPTION for the sensitivity (issue 84, 2026-12-29): Rob's experience as relayed by Sterling; vent, "
           "open the stage flange, clean or replace beads, connector and sockets (G11c, G12a, G12d; 30 to 400 USD), "
           "close, pump, bake and leak-test (operations' 45 to 60 min after opening the cell, plus a bake)")
F20_EVERY_H = [None, 2000.0, 1000.0, 500.0, 250.0, 125.0, 60.0]   # hot hours between events; None = not added
CASES = [(f"F20 every {int(h):,} h hot" if h else "as modeled (no F20)", h, None) for h in F20_EVERY_H] + [
    (f"F20 every {int(h):,} h hot, heater every 2,000 h hot", h, 2000.0) for h in (500.0, 125.0)]


def params_for(f20_h, heater_h):
    P = load(**BASE_OVERRIDES)
    P = copy.deepcopy(P)
    if f20_h:
        m = dict(F20)
        m["mean_between"] = float(f20_h)
        P["faults"].append(m)
    if heater_h:
        next(x for x in P["faults"] if x["id"] == "F08")["mean_between"] = float(heater_h)
    return P


_CACHE = {}


def _one(job):
    (f20_h, heater_h), seed = job
    key = (f20_h, heater_h)
    if key not in _CACHE:
        P = params_for(f20_h, heater_h)
        _CACHE[key] = (P, Staffing(P["year"]))
    P, S = _CACHE[key]
    return CellSim(P, S, seed=seed).run()


def commit():
    try:
        return subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short=12", "HEAD"], capture_output=True,
                              text=True).stdout.strip()
    except OSError:
        return None


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--n", type=int, default=100, help="simulated years per case (seeds 1000 ... 1000 + n - 1)")
    ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args()
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    with mp.Pool(a.workers) as pool:
        for name, f20_h, heater_h in CASES:
            res = pool.map(_one, [((f20_h, heater_h), 1000 + i) for i in range(a.n)], chunksize=4)
            P = params_for(f20_h, heater_h)
            s = summarize(res)
            c = cost_case(s, P)
            F = s["forests_tested"]["mean"]
            cap = [CAPITAL_USD[0] / CAPITAL_YEARS, CAPITAL_USD[1] / CAPITAL_YEARS]
            rows.append(dict(
                case=name, f20_every_hot_h=f20_h, heater_every_hot_h=heater_h or 5000.0,
                forests=s["forests_tested"], runs_aborted=s["runs_aborted"]["mean"],
                f20_events=s["faults"].get("F20", 0.0), f20_down_h=s["down_h_by_mode"].get("F20", 0.0),
                f08_events=s["faults"].get("F08", 0.0), f08_down_h=s["down_h_by_mode"].get("F08", 0.0),
                down_h_total=sum(s["down_h_by_mode"].values()), hot_h=s["hot_h"], op_h=s["op_h"],
                growth_h=s["state_h"].get("growth run", 0.0), person_h=s["person_h_total"]["mean"],
                cost_year=c["total"], cost_per_forest=c["per_forest"],
                cost_per_forest_with_capital=[(c["total"][0] + cap[0]) / F, (c["total"][1] + cap[1]) / F]))
            print(f"{name:48s} forests {F:7.0f}  F20 {rows[-1]['f20_events']:5.1f}/yr "
                  f"{rows[-1]['f20_down_h']:6.0f} h  cost/forest {c['per_forest'][0]:.1f}-{c['per_forest'][1]:.1f}",
                  flush=True)
    base = rows[0]
    for r in rows:
        r["forests_lost"] = base["forests"]["mean"] - r["forests"]["mean"]
        r["forests_lost_pct"] = 100.0 * r["forests_lost"] / base["forests"]["mean"]
        r["extra_down_h"] = r["down_h_total"] - base["down_h_total"]
        r["extra_down_pct_of_year"] = 100.0 * r["extra_down_h"] / 8784.0
    meta = dict(script="design/growth/options/cold-wall-experience/availability.py", n_years=a.n, seeds="1000..",
                base_overrides=BASE_OVERRIDES, f20=F20, capital_usd=CAPITAL_USD, capital_years=CAPITAL_YEARS,
                commit=commit(), python=platform.python_version(), numpy=np.__version__,
                seconds=round(time.time() - t0, 1))
    (OUT / "availability.json").write_text(json.dumps(dict(meta=meta, rows=rows), indent=1, default=float))
    L = ["# Forests a year and cost per tested forest against extra cold-wall downtime", "",
         f"Generated by `availability.py` ({a.n} simulated years a case, same seeds in every case; commit "
         f"{meta['commit']}). SIMULATED: the operations model with one added failure mode, F20, whose rate is an "
         "assumption swept for the sensitivity. Option A only; option C has no heater wiring in the gas.", "",
         "| Case | F20 events a year | Extra cell downtime, h (% of the year) | Tested forests a year, mean (P5 to P95) "
         "| Lost against as modeled | Operating cost per tested forest, USD | With parts spread over 5 years, USD |",
         "|---|---|---|---|---|---|---|"]
    for r in rows:
        f = r["forests"]
        L.append(f"| {r['case']} | {r['f20_events']:.1f} | {r['extra_down_h']:,.0f} ({r['extra_down_pct_of_year']:.1f} %) "
                 f"| {f['mean']:,.0f} ({f['p5']:,.0f} to {f['p95']:,.0f}) | {r['forests_lost']:,.0f} "
                 f"({r['forests_lost_pct']:.1f} %) | {r['cost_per_forest'][0]:.1f} to {r['cost_per_forest'][1]:.1f} "
                 f"| {r['cost_per_forest_with_capital'][0]:.1f} to {r['cost_per_forest_with_capital'][1]:.1f} |")
    L += ["", "F20's work: 2 to 6 h of a technician (after waiting for staffed hours), then 90 min of pump-down, bake "
          "and leak test; parts 50 to 400 USD an event. Capital line: the baseline parts total in `bom/cost.md` "
          f"(${CAPITAL_USD[0]:,.0f} to ${CAPITAL_USD[1]:,.0f}) over {CAPITAL_YEARS:.0f} years.", ""]
    (OUT / "availability.md").write_text("\n".join(L))
    print(f"done in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
