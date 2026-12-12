#!/usr/bin/env python3
"""Throughput of the catalyst library evaporator against the growth cell's demand, and its cost against buying.

Every number has a source or is marked "assumption" (agent-proposed; the first build measures them). Inputs:

- demand: one coupon per growth run (the IF-01 format proposal, README section 6); the growth cell's cycle is
  65.29 min a run when the carrier is picked at 60 C (operations/data/params.yaml, cycle.scenarios.pick_60C,
  from the simulation wave's cross-check), so at most 22 runs a day, 154 a week, running around the clock;
- the batch: 8 deposition carriers on the tray (design/substrate/cad/model.py, n_pockets), one Si witness
  among them (assumption), Al2O3 then Fe in one pump-down, coupons stepped one at a time over the source;
- buying: the vendor survey's routes per 15 x 15 mm coupon (research/vendor_survey_raw.md, section (c));
- the evaporator's parts: design/substrate/bom.csv (the lines marked as the evaporator option).

Writes out/throughput.json and out/throughput.md.

    python design/substrate/throughput.py
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"

DEMAND = dict(
    cycle_min=(65.29, "operations/data/params.yaml cycle.scenarios.pick_60C (REQ-705's 60 C pick)"),
    coupons_per_run=(1, "IF-01 format proposal: one 15 x 15 mm coupon a run (README section 6)"),
    hours_per_week=(168.0, "unattended around the clock (operations/data/params.yaml policy: unattended)"),
)

BATCH = dict(  # minutes unless noted; all assumptions unless a source is named
    carriers=(8, "tray pockets, design/substrate/cad/model.py P['n_pockets']"),
    witness=(1, "assumption: one bare Si witness a batch for ellipsometry or an AFM step (Rob's call)"),
    robot_load_min_per_carrier=(1.0, "assumption; ping A's S1 to S4 take 6.0 min of robot time a run "
                                     "(design/robotics/cell/out/checks.md)"),
    rough_min=(3.0, "assumption: 2 L load lock (430 x 110 x 40 mm inside) to 0.05 Torr on a dry pump, valves"),
    gate_pump_min=(12.0, "assumption: gate open, main chamber back below 5e-6 Torr (first build measures it)"),
    transfer_min=(1.0, "914 mm arm stroke at about 20 mm/s (agent-proposed)"),
    ramp_min=(3.0, "assumption: source to rate behind its shutter, each material"),
    al2o3_nm=(30.0, "BYU's barrier, 30 to 40 nm (simulation/literature/references.md item 9; theses in "
                    "research/literature_raw.md)"),
    al2o3_rate_nm_s=(0.5, "assumption: 5 A/s; BYU's theses report e-beam Al2O3 at 60 to 90 nm/min"),
    fe_nm=(1.0, "the ping's range is 0.5 to 2 nm; BYU uses 4 nm (literature_raw.md)"),
    fe_rate_nm_s=(0.01, "assumption: 0.1 A/s, so 100 s a coupon and a 0.1 s shutter error is 0.1 %"),
    step_s=(15.0, "assumption: tray step of 48 mm and settle"),
    cool_min=(5.0, "assumption: source power off before the gate closes"),
    vent_min=(2.0, "assumption: load lock vented with dry N2"),
    robot_unload_min_per_carrier=(1.0, "as loading"),
    flip_min_per_coupon=(1.5, "assumption: robot sandwich flip into a growth carrier at the flipper station "
                              "(off the evaporator's critical path)"),
)

BUY = {  # $ per 15 x 15 mm coupon, research/vendor_survey_raw.md section (c), estimates from published rates
    "A. Self-run e-beam at a university nanofab (Utah), scribe and cleave in own lab": (2.8, 4.0),
    "B. Self-run e-beam and dicing saw at Utah": (4.3, 6.4),
    "C. Mail-in (staff-run) e-beam and dicing at Utah": (9.0, 12.0),
}
# in-house running cost per coupon (assumptions and sources):
BARE_SI_PER_COUPON = (23.0 / 21, 23.0 / 21)  # RVM W100S-1 $23 a wafer (lot of 25), 21 coupons of 15 mm a wafer
# scribe and break by hand (Ted Pella LatticeScriber kit, one-time, research/vendor_survey_raw.md) to a shared
# dicing saw (Utah Nanofab $104.72/h, 20 to 30 min a wafer)
DICING_PER_COUPON = (0.0, 104.72 * 30 / 60 / 21)
SOURCES_PER_COUPON = (0.10, 0.40)  # assumption: Al2O3 and Fe charge, liners, QCM crystals, filaments a coupon
CLEANROOM_PERSON_MIN_PER_COUPON = 150 / (4 * 21)  # operations/data/params.yaml: 150 person-min for 4 wafers
# operations' simulated year with labor and consumables (ping H, operations/out/summary.json at 6da39f9; it reads
# this script's earlier output for its "in-cell evaporator" coupon route)
OPS = dict(source="operations/out/summary.json at 6da39f9, scenarios 'hotel 72, unattended' and "
                  "'hotel 72, unattended, in-cell evaporator'",
           forests_year=5854, cost_per_forest_base=(12.05, 23.59), cost_per_forest_evap=(8.47, 17.24),
           cost_year_base=(70540, 138135), cost_year_evap=(49598, 100951), person_h_base=1104, person_h_evap=911)


def v(d, k):
    return d[k][0]


def batch_minutes() -> dict:
    b = BATCH
    n = v(b, "carriers")
    al = v(b, "al2o3_nm") / v(b, "al2o3_rate_nm_s") + v(b, "step_s")
    fe = v(b, "fe_nm") / v(b, "fe_rate_nm_s") + v(b, "step_s")
    steps = {
        "robot loads the carriers": n * v(b, "robot_load_min_per_carrier"),
        "rough the load lock": v(b, "rough_min"),
        "gate open, pump down": v(b, "gate_pump_min"),
        "tray in": v(b, "transfer_min"),
        "Al2O3 source to rate": v(b, "ramp_min"),
        f"Al2O3, {n} coupons": n * al / 60,
        "Fe source to rate": v(b, "ramp_min"),
        f"Fe, {n} coupons": n * fe / 60,
        "source cools": v(b, "cool_min"),
        "tray out": v(b, "transfer_min"),
        "vent the load lock": v(b, "vent_min"),
        "robot unloads the carriers": n * v(b, "robot_unload_min_per_carrier"),
    }
    return steps


def bom_capital():
    p = HERE / "bom.csv"
    if not p.exists():
        return None
    lo = hi = 0.0
    with open(p, newline="") as fh:
        for r in csv.DictReader(fh):
            opt = "evaporator option" in r["notes"].lower()
            q = float(r["qty"] or 0) or (1.0 if opt else 0.0)
            if not opt and float(r["qty"] or 0) == 0:
                continue
            lo += q * float(r["unit_low_usd"] or 0)
            hi += q * float(r["unit_high_usd"] or 0)
    return lo, hi


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    steps = batch_minutes()
    t_batch = sum(steps.values())
    usable = v(BATCH, "carriers") - v(BATCH, "witness")
    batches_week_max = v(DEMAND, "hours_per_week") * 60 / t_batch
    supply_week = usable * batches_week_max
    runs_day = 24 * 60 / v(DEMAND, "cycle_min")
    demand_week = runs_day * 7 * v(DEMAND, "coupons_per_run")
    batches_needed = demand_week / usable
    evap_hours = batches_needed * t_batch / 60
    robot_min_batch = v(BATCH, "carriers") * (v(BATCH, "robot_load_min_per_carrier")
                                               + v(BATCH, "robot_unload_min_per_carrier")) \
        + usable * v(BATCH, "flip_min_per_coupon")
    robot_hours = batches_needed * robot_min_batch / 60
    in_house = tuple(a + b + c for a, b, c in zip(BARE_SI_PER_COUPON, DICING_PER_COUPON, SOURCES_PER_COUPON))
    year = demand_week * 52
    cap = bom_capital()
    rows = []
    for name, (lo, hi) in BUY.items():
        saving = ((lo - in_house[1]) * year, (hi - in_house[0]) * year)
        pay = None
        if cap and saving[1] > 0:
            pay = (cap[0] / saving[1], cap[1] / saving[0]) if saving[0] > 0 else (cap[0] / saving[1], None)
        rows.append(dict(route=name, usd_per_coupon=(lo, hi), usd_per_year=(lo * year, hi * year),
                         in_house_saving_per_year=saving, payback_years=pay))
    out = dict(
        demand=dict(runs_per_day=round(runs_day, 2), coupons_per_week=round(demand_week, 1),
                    coupons_per_year=round(year), inputs={k: list(x) for k, x in DEMAND.items()}),
        batch=dict(steps_min={k: round(x, 2) for k, x in steps.items()}, minutes=round(t_batch, 1),
                   usable_coupons=usable, inputs={k: list(x) for k, x in BATCH.items()}),
        supply=dict(batches_per_week_max=round(batches_week_max, 1), coupons_per_week_max=round(supply_week),
                    margin_over_demand=round(supply_week / demand_week, 1),
                    batches_per_week_needed=round(batches_needed, 1),
                    evaporator_hours_per_week=round(evap_hours, 1),
                    robot_hours_per_week=round(robot_hours, 1),
                    cleanroom_person_hours_per_week_replaced=round(
                        demand_week * CLEANROOM_PERSON_MIN_PER_COUPON / 60, 1)),
        cost=dict(in_house_usd_per_coupon=[round(x, 2) for x in in_house],
                  in_house_parts=dict(bare_si=BARE_SI_PER_COUPON, dicing=DICING_PER_COUPON,
                                      sources=SOURCES_PER_COUPON),
                  evaporator_capital_usd=cap, routes=rows),
        operations=OPS,
    )
    (OUT / "throughput.json").write_text(json.dumps(out, indent=1) + "\n")

    def m(x):
        return f"${x:,.0f}" if x >= 0 else f"-${-x:,.0f}"

    md = ["# Evaporator throughput and cost against buying", "",
          "Written by `design/substrate/throughput.py`. Assumptions are marked in the script; the first build "
          "measures the batch steps.", "",
          f"**Demand:** {runs_day:.1f} runs a day at {v(DEMAND, 'cycle_min')} min a run, one coupon a run, "
          f"so {demand_week:.0f} coupons a week at most ({year:,.0f} a year).", "",
          f"**Batch:** {v(BATCH, 'carriers')} carriers ({usable} coupons and {v(BATCH, 'witness')} witness), "
          f"{t_batch:.0f} min door to door:", "",
          "| Step | Minutes |", "|---|---|"]
    md += [f"| {k} | {x:.1f} |" for k, x in steps.items()]
    md += ["", f"**Supply:** {supply_week:.0f} coupons a week if it ran around the clock, "
               f"{supply_week / demand_week:.1f} times the demand. Meeting the demand takes "
               f"{batches_needed:.0f} batches and {evap_hours:.0f} h of evaporator time a week, and "
               f"{robot_hours:.1f} h of robot time (loading, unloading and flipping). It replaces about "
               f"{demand_week * CLEANROOM_PERSON_MIN_PER_COUPON / 60:.1f} person-hours a week of cleanroom work "
               "(operations' H05 at 15 mm coupons).", "",
           f"**Cost per coupon in house:** ${in_house[0]:.2f} to ${in_house[1]:.2f} (bare prime Si, cut by hand or at a shared "
           "dicing saw, source material and crystals), before the evaporator's capital"
           + (f" of {m(cap[0])} to {m(cap[1])} (design/substrate/bom.csv)." if cap else "."), "",
           "| Route (15 x 15 mm coupon) | $ a coupon | $ a year at the demand | In-house saving a year | Payback (years) |",
           "|---|---|---|---|---|"]
    for r in rows:
        lo, hi = r["usd_per_coupon"]
        ylo, yhi = r["usd_per_year"]
        slo, shi = r["in_house_saving_per_year"]
        pb = r["payback_years"]
        pbs = "BOM not written" if not cap else "never on parts alone" if not pb else (f"{pb[0]:.1f} to {pb[1]:.1f}" if pb[1] else f"{pb[0]:.1f} or more")
        md.append(f"| {r['route']} | ${lo:.2f} to ${hi:.2f} | {m(ylo)} to {m(yhi)} | {m(slo)} to {m(shi)} | {pbs} |")
    sav = (OPS["cost_year_base"][0] - OPS["cost_year_evap"][0], OPS["cost_year_base"][1] - OPS["cost_year_evap"][1])
    md += ["", "Labor, travel and the evaporator's own upkeep are left out of this table; the bought routes also fix "
               "each wafer's Fe thickness weeks ahead, which is the reason to build (README section 1).", "",
           f"**With labor (operations' simulated year, {OPS['source']}):** {OPS['forests_year']:,} tested forests a "
           f"year ({OPS['forests_year'] / 52:.0f} a week). Running cost a tested forest ${OPS['cost_per_forest_evap'][0]:.2f} "
           f"to ${OPS['cost_per_forest_evap'][1]:.2f} with the evaporator against ${OPS['cost_per_forest_base'][0]:.2f} to "
           f"${OPS['cost_per_forest_base'][1]:.2f} with cleanroom coupons: {m(sav[0])} to {m(sav[1])} a year less, and "
           f"{OPS['person_h_base'] - OPS['person_h_evap']} person-hours a year less ({OPS['person_h_base']:,} to "
           f"{OPS['person_h_evap']:,})."
           + (f" Against the evaporator's parts ({m(cap[0])} to {m(cap[1])}) that is a payback of "
              f"{cap[0] / sav[1]:.1f} to {cap[1] / sav[0]:.1f} years." if cap else "")]
    (OUT / "throughput.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
