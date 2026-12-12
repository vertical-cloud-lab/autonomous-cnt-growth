"""Yearly operating cost by category, and per tested forest, for each simulated case.

    python operations/model/costs.py        # after run_all.py

Categories, kept apart as Sterling asked: consumables bought; consumables made in-house (catalyst coupons);
labor (person-hours from the simulation times the rates in data/labor_rates.csv); maintenance parts and
service; utilities (electricity and make-up air, which BYU may carry). Each line of data/consumables.csv
names a driver (a count from the simulation) and a quantity per driver, with a low and high unit price and
its source. Planned maintenance (intervals, person-hours, outside services, and the maintenance
consumables and spares) comes from ping E's tools/maintenance.csv and tools/bom-consumables.csv, not from a
copy here: per-task parts are priced in data/maintenance_ops.csv, the rest of ping E's consumables list is
a yearly line, and its spares are one time. Writes operations/out/costs.json and costs.md.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
DATA = HERE.parent / "data"
OUT = HERE.parent / "out"

TOOLS = HERE.parent.parent / "tools"
# ping E's maintenance consumables (tools/bom-consumables.csv), split three ways so nothing counts twice:
MC_PER_TASK = {"MC1", "MC3", "MC4", "MC5", "MC6", "MC7", "MC8", "MC9", "MC10", "MC11", "MC29"}  # in maintenance_ops.csv parts
MC_ONE_TIME = {"MC12", "MC13", "MC14", "MC15", "MC16", "MC27"}   # spares on the shelf and the multi-year wire
# every other MC line is a yearly supply, at ping E's quantities


def mc_lines():
    rows = list(csv.DictReader(open(TOOLS / "bom-consumables.csv", newline="")))
    yearly = [r for r in rows if r["id"] not in MC_PER_TASK | MC_ONE_TIME]
    once = [r for r in rows if r["id"] in MC_ONE_TIME]
    cost = lambda rs, k: sum(float(r["qty"]) * float(r[k]) for r in rs)
    return dict(yearly=(cost(yearly, "unit_low_usd"), cost(yearly, "unit_high_usd")), yearly_ids=[r["id"] for r in yearly],
                once=(cost(once, "unit_low_usd"), cost(once, "unit_high_usd")), once_items=once)


CATS = ["consumables bought", "consumables made in-house", "labor", "maintenance parts and service", "utilities"]


def drivers(case: dict, P: dict) -> dict:
    c = case["counts"]
    runs = case["runs_started"]["mean"]
    coupons = c.get("coupons_made", runs)   # made in batches; one is used a run, aborted runs too
    cyl = case["cylinders"]
    return dict(
        year=1.0, runs=runs, coupons=coupons,
        wafers=c.get("coupon_batches", 0.0) * P["coupons"]["wafers_per_batch"],
        forests=case["forests_tested"]["mean"], batches=c.get("coupon_batches", 0.0),
        evap_hours=c.get("coupon_batches", 0.0) * P["coupons"]["evaporator_hours_per_batch"],
        cyl_hydrogen=cyl.get("hydrogen", 0.0), cyl_ethylene=cyl.get("ethylene", 0.0), cyl_argon=cyl.get("argon", 0.0),
        cylinders=sum(cyl.values()),
        restocks=c.get("restocks", 0.0), carriers_broken=case["faults"].get("F16", 0.0),
        kwh=case["op_h"] * P["energy"]["power_kw_running"] + (case["year_h"] - case["op_h"]) * P["energy"]["power_kw_idle"],
        hotel_carriers=2 * P["hotel"]["pockets"] + P["hotel"]["in_process"],
    )


def load_rates():
    rates = {}
    with open(DATA / "labor_rates.csv", newline="") as f:
        for r in csv.DictReader(f):
            rates[r["skill"]] = (float(r["usd_per_h_low"]) * (1 + float(r["fringe_low"])),
                                 float(r["usd_per_h_high"]) * (1 + float(r["fringe_high"])), r)
    return rates


def cost_case(case: dict, P: dict, faults_parts: dict | None = None) -> dict:
    D = drivers(case, P)
    lines = []
    with open(DATA / "consumables.csv", newline="") as f:
        for r in csv.DictReader(f):
            if r["route"] not in ("all", P["coupons"]["route"]):
                continue
            q = D[r["driver"]] * float(r["qty_per_driver"])
            lines.append(dict(id=r["id"], item=r["item"], category=r["category"], driver=r["driver"],
                              qty=q, low=q * float(r["usd_low"]), high=q * float(r["usd_high"]),
                              source=r["source"]))
    # labor
    rates = load_rates()
    for skill, h in case["person_h_skill"].items():
        lo, hi, r = rates[skill]
        lines.append(dict(id="L:" + skill, item=f"{skill}: {h:,.0f} h", category="labor", driver="person-hours",
                          qty=h, low=h * lo, high=h * hi, source=r["source"]))
    # steps the simulation does not model (training, outside users, safety walk-through; report.py)
    from report import NOT_SIMULATED
    for sid, skill in (("H21", "operator"), ("H22", "researcher"), ("H23", "technician")):
        h, why = NOT_SIMULATED[sid]
        lo, hi, r = rates[skill]
        lines.append(dict(id="L:" + sid, item=f"{sid} ({why}), {skill} rate: {h:,.0f} h", category="labor",
                          driver="person-hours", qty=h, low=h * lo, high=h * hi, source=r["source"]))
    # parts from the simulation (faults and planned maintenance); the range is the simulation's own draw
    # Each event draws its price uniformly from the part's range, so the simulated mean sits at the middle;
    # the low and high ends are the same events priced at the range's ends.
    acc = {"repair": [0.0, 0.0], "maint": [0.0, 0.0]}
    fl = {m["id"]: m["parts_usd"] for m in P["faults"]}
    ml = {k["id"]: k["parts_usd"] for k in P["maintenance"]}
    for key, usd in case["parts_usd"].items():
        kind = "maint" if key.startswith("maint:") else "repair"
        lo, hi = ml[key[6:]] if kind == "maint" else fl[key]
        events = usd / ((lo + hi) / 2) if lo + hi > 0 else 0.0
        acc[kind][0] += events * lo
        acc[kind][1] += events * hi
    lines.append(dict(id="SIM:repair", item="parts used in repairs (simulated failures)",
                      category="maintenance parts and service", driver="simulation", qty=1,
                      low=acc["repair"][0], high=acc["repair"][1],
                      source="data/failure_modes.csv parts ranges; failure counts simulated"))
    lines.append(dict(id="SIM:maint", item="planned maintenance: parts per task and outside services (simulated counts)",
                      category="maintenance parts and service", driver="simulation", qty=1,
                      low=acc["maint"][0], high=acc["maint"][1],
                      source="tools/maintenance.csv service_usd (ping E) and data/maintenance_ops.csv parts; task counts simulated"))
    mc = mc_lines()
    lines.append(dict(id="MC:yearly", item="maintenance supplies, yearly (ping E's list: " + ", ".join(mc["yearly_ids"]) + ")",
                      category="maintenance parts and service", driver="year", qty=1, low=mc["yearly"][0],
                      high=mc["yearly"][1], source="tools/bom-consumables.csv (ping E), quantities as listed there"))
    tot = {c: [0.0, 0.0] for c in CATS}
    for ln in lines:
        tot[ln["category"]][0] += ln["low"]
        tot[ln["category"]][1] += ln["high"]
    allc = [sum(v[0] for v in tot.values()), sum(v[1] for v in tot.values())]
    no_util = [allc[0] - tot["utilities"][0], allc[1] - tot["utilities"][1]]
    F = D["forests"]
    return dict(drivers=D, lines=lines, totals=tot, total=allc, total_without_utilities=no_util,
                per_forest=[allc[0] / F, allc[1] / F], per_forest_by_cat={c: [v[0] / F, v[1] / F] for c, v in tot.items()})


def spares_kit(P: dict) -> dict:
    """One-time cost of the spares the model keeps on the shelf (failure_modes.csv spares x part price)."""
    items, lo, hi = [], 0.0, 0.0
    for m in P["faults"]:
        if m["id"] == "F09":
            continue   # thermocouple spares are ping E's MC12 to MC15 (tools/bom-consumables.csv), added below
        if m["needs_part"] and m["spares"] > 0:
            a, b = m["spares"] * m["parts_usd"][0], m["spares"] * m["parts_usd"][1]
            items.append(dict(id=m["id"], part=m["component"], spares=m["spares"], low=a, high=b))
            lo, hi = lo + a, hi + b
    mc = mc_lines()
    for r in mc["once_items"]:
        q = float(r["qty"])
        items.append(dict(id=r["id"] + " (ping E)", part=r["item"], spares=int(q),
                          low=q * float(r["unit_low_usd"]), high=q * float(r["unit_high_usd"])))
    lo, hi = lo + mc["once"][0], hi + mc["once"][1]
    return dict(items=items, low=lo, high=hi)


def main():
    from params import load
    R = json.loads((OUT / "results.json").read_text())
    out = {}
    for name, case in R["scenarios"].items():
        P = load(**{k: v for k, v in case["overrides"].items()})
        out[name] = cost_case(case, P)
    kit = spares_kit(load())
    out["_spares_kit_one_time"] = kit
    (OUT / "costs.json").write_text(json.dumps(out, indent=1))
    L = ["# Yearly operating cost by category", "",
         "Means over the simulated years; low and high use each line's low and high price. Utilities may be "
         "carried by BYU rather than the project.", ""]
    for name, c in out.items():
        if name.startswith("_"):
            continue
        F = c["drivers"]["forests"]
        L += [f"## {name}: {F:,.0f} tested forests a year", "",
              "| Category | Per year | Per tested forest |", "|---|---|---|"]
        for cat in CATS:
            lo, hi = c["totals"][cat]
            L.append(f"| {cat} | ${lo:,.0f} to ${hi:,.0f} | ${lo / F:,.2f} to ${hi / F:,.2f} |")
        L.append(f"| **total** | **${c['total'][0]:,.0f} to ${c['total'][1]:,.0f}** | "
                 f"**${c['per_forest'][0]:,.2f} to ${c['per_forest'][1]:,.2f}** |")
        L += ["", "| Line | Category | Quantity a year | Cost a year | Source |", "|---|---|---|---|---|"]
        for ln in sorted(c["lines"], key=lambda x: (CATS.index(x["category"]), -x["high"])):
            L.append(f"| {ln['item']} | {ln['category']} | {ln['qty']:,.1f} ({ln['driver']}) | "
                     f"${ln['low']:,.0f} to ${ln['high']:,.0f} | {ln['source']} |")
        L.append("")
    L += ["## One time: spares on the shelf (not in the yearly cost)", "",
          "| Fault | Part | Spares | Cost |", "|---|---|---|---|"]
    for it in kit["items"]:
        L.append(f"| {it['id']} | {it['part']} | {it['spares']} | ${it['low']:,.0f} to ${it['high']:,.0f} |")
    L.append(f"| | **total** | | **${kit['low']:,.0f} to ${kit['high']:,.0f}** |")
    L.append("")
    (OUT / "costs.md").write_text("\n".join(L))
    print("\n".join(L[:40]))


if __name__ == "__main__":
    main()
