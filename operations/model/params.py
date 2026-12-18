"""Load the operations model's inputs (operations/data/) into the dictionary des.py uses.

    P = load()                       # the base case
    P = load(policy="attended", **{"hotel.pockets": 96})   # overrides by dotted key

Gas use per run is computed here from the recipe's flows and the cycle's cool time, so a change to the cycle
scenario changes the argon used in the cool step.
"""
from __future__ import annotations

import copy
import csv
import math
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
FT3_L = 28.3168

# Non-cool steps of run 5's cycle (min): 41.92 - 14.08 (crosscheck.json, req310_cycle_corrected)
NONCOOL_MIN = 27.84

# Recipe flows, sccm, and step minutes. Baseline: control/recipes/baseline-grow-and-indent.yaml with REQ-310's
# 10 min growth and S8's 5 min ramp. High: BYU 2009's highest flows (design/safety/safety_calcs.py, byu2009:
# 378 sccm H2 for 30 min a run, 174 sccm C2H4 for 10 min).
CELL_VOLUME_L = (2.92, 4.31)       # IF-12 and the safety calculation (power-utilities README)
BACKFILLS = 3                      # assumption: three pump-and-backfill cycles in S8's 3 min purge
WINDOW_PURGE_SCCM = 100            # assumption: two purged viewports at 50 sccm Ar each through the run (C12)


def gas_per_run(cycle_min: float) -> dict:
    cool = max(cycle_min - NONCOOL_MIN, 0.0)
    v = sum(CELL_VOLUME_L) / 2
    ar = BACKFILLS * v + 5 * 0.5 + 5 * 0.4 + 10 * 0.4 + cool * 1.0 + cycle_min * WINDOW_PURGE_SCCM / 1000
    h2_base, h2_high = (5 + 10) * 0.2, 0.378 * 30
    c2_base, c2_high = 10 * 0.1, 0.174 * 10
    return dict(
        argon=ar,
        hydrogen=(h2_base + h2_high) / 2, hydrogen_range=(h2_base, h2_high),
        ethylene=(c2_base + c2_high) / 2, ethylene_range=(c2_base, c2_high),
        cool_min=cool,
    )


def coupons_per_wafer(wafer_mm=100.0, edge_mm=3.0, side_mm=20.0, kerf_mm=0.0) -> int:
    """Most whole squares of one grid (best of a few offsets) inside the wafer's usable circle."""
    r = wafer_mm / 2 - edge_mm
    best = 0
    p = side_mm + kerf_mm
    for ox in (0.0, p / 2):
        for oy in (0.0, p / 2):
            n = 0
            k = int(r // p) + 2
            for i in range(-k, k):
                for j in range(-k, k):
                    x0, y0 = i * p + ox, j * p + oy
                    corners = [(x0, y0), (x0 + side_mm, y0), (x0, y0 + side_mm), (x0 + side_mm, y0 + side_mm)]
                    if all(math.hypot(x, y) <= r for x, y in corners):
                        n += 1
            best = max(best, n)
    return best


def _num(x):
    if x is None or x == "":
        return None
    try:
        return float(x)
    except ValueError:
        return x


def load_faults(path=DATA / "failure_modes.csv"):
    out = []
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            out.append(dict(
                id=r["id"], name=r["name"], component=r["component"], basis=r["basis"], skill=r["skill"],
                mean_between=_num(r["mean_between_h"]), prob=_num(r["prob"]),
                aborts_run=r["aborts_run"] == "1", stops=r["stops"], remote_ok=r["remote_ok"] == "1",
                auto_frac=float(r["auto_frac"]), auto_min=float(r["auto_min"]),
                repair_min=(float(r["repair_min_low"]), float(r["repair_min_high"])),
                after_min=float(r["after_min"]), needs_part=r["needs_part"] == "1",
                spares=int(float(r["spares"])), lead_days=(float(r["lead_days_low"]), float(r["lead_days_high"])),
                parts_usd=(float(r["parts_usd_low"]), float(r["parts_usd_high"])),
                status=r["status"], source=r["source"],
            ))
    return out


TOOLS = HERE.parent.parent / "tools"          # ping E's maintenance schedule (the source; not copied here)
_UNIT_DAYS = {"day": 1.0, "week": 7.0, "month": 365.25 / 12, "year": 365.25}


def _usd_range(txt):
    """'1500-2400' -> (1500.0, 2400.0); '' -> (0, 0)."""
    txt = (txt or "").strip()
    if not txt:
        return 0.0, 0.0
    a, _, b = txt.partition("-")
    return float(a), float(b or a)


def load_maintenance(schedule=TOOLS / "maintenance.csv", overlay=DATA / "maintenance_ops.csv"):
    """Planned maintenance as the simulation sees it.

    Intervals, person-hours and outside-service prices come from ping E's tools/maintenance.csv
    (MT-01 on). data/maintenance_ops.csv adds what only operations decides: whether the task stops the
    cell and for how long, the skill, the manual-step id, per-task parts, and any interval it overrides
    (with the reason). Rows marked skip or event are not scheduled here (see the overlay's why column).
    Rows with a P id are operations-only tasks that ping E's schedule does not cover.
    """
    E = {r["task_id"]: r for r in csv.DictReader(open(schedule, newline=""))}
    out = []
    for o in csv.DictReader(open(overlay, newline="")):
        if o["cell"] in ("skip", "event"):
            continue
        e = E.get(o["id"])
        if e is None and not o["id"].startswith("P"):
            raise KeyError(f"{o['id']} is in maintenance_ops.csv but not in tools/maintenance.csv")
        if o["basis"]:
            basis, interval = o["basis"], float(o["interval"])
        else:
            n, unit = float(e["interval_n"]), e["interval_unit"]
            if unit in _UNIT_DAYS:
                basis, interval = "days", n * _UNIT_DAYS[unit]
            elif unit == "run":
                basis, interval = "runs", n
            else:
                raise ValueError(f"{o['id']}: unit {unit} needs an interval in maintenance_ops.csv")
        person_min = float(o["person_min"]) if o["person_min"] else 60.0 * float(e["person_hours"])
        svc = _usd_range(e["service_usd"]) if e else (0.0, 0.0)
        parts = (float(o["parts_usd_low"] or 0) + svc[0], float(o["parts_usd_high"] or 0) + svc[1])
        if e:
            item = e["item"].split(" [")[0]
            task = f"{item} ({o['id']})"
            source = f"tools/maintenance.csv {o['id']}: {e['interval_source']}"
        else:
            task, source = o["task"], "operations/data/maintenance_ops.csv"
        out.append(dict(
            id=o["id"], task=task, basis=basis, interval=interval, person_min=person_min,
            cell_min=float(o["cell_min"]) if o["cell"] == "stop" else 0.0,
            blocks="cell" if o["cell"] == "stop" else "none", skill=o["skill"], step=o["step"],
            parts_usd=parts, leaktest_after=o["leaktest_after"] == "1",
            status="ping E schedule" if e else "operations", source=source, why=o["why"],
        ))
    return out


def gas_change_minutes(schedule=TOOLS / "maintenance.csv"):
    """Person minutes per cylinder change: MT-40 (flammable) plus MT-31 (low-pressure switch test)."""
    E = {r["task_id"]: r for r in csv.DictReader(open(schedule, newline=""))}
    return 60.0 * float(E["MT-40"]["person_hours"]), 60.0 * float(E["MT-31"]["person_hours"])


def _set(d, dotted, value):
    keys = dotted.split(".")
    for k in keys[:-1]:
        d = d[k]
    d[keys[-1]] = value


def load(**overrides) -> dict:
    y = yaml.safe_load(open(DATA / "params.yaml"))
    P = copy.deepcopy(y)
    for k, v in overrides.items():
        if k in ("faults_scale", "maint_scale", "maint_set", "cycle_scenario", "gas_high", "h2_generator", "argon_dewar", "fault_set",
                 "coupon_route"):
            continue
        _set(P, k.replace("__", "."), v)
    sc = overrides.get("cycle_scenario", P["cycle"]["base"])
    P["cycle"]["scenario"] = sc
    P["cycle"]["base_min"] = float(P["cycle"]["scenarios"][sc])
    g = gas_per_run(P["cycle"]["base_min"] + P["cycle"].get("extra_min", 0.0))
    gas = {}
    for name in ("hydrogen", "ethylene", "argon"):
        v = dict(P["gas"][name])
        v["usable_L"] = v["content_ft3"] * FT3_L * v["usable_frac"]
        v["per_run_L"] = g[name]
        if overrides.get("gas_high") and name in ("hydrogen", "ethylene"):
            v["per_run_L"] = g[name + "_range"][1]
        gas[name] = v
    if overrides.get("h2_generator"):
        gas["hydrogen"]["usable_L"] = 1e12      # on-site generator: never runs out (safety option C)
    if overrides.get("argon_dewar"):
        # assumption: a 230 L liquid argon dewar holds about 4,500 ft3 of gas; a person swaps it like a cylinder
        gas["argon"].update(usable_L=4500 * FT3_L * 0.85, connected=1, change_min=30, cylinder="230 L liquid dewar")
    P["gas"] = gas
    P["gas_detail"] = g
    c = P["coupons"]
    route = overrides.get("coupon_route", c.get("route", "cleanroom"))
    if route != "cleanroom":
        alt = dict(P["coupon_routes"][route])
        P["coupons_cost"]["evaporator_hours_per_batch"] = alt.pop("evaporator_hours_per_batch")
        c.update(alt)
        c["route"] = route
    c["coupons_per_batch"] = int(c["wafers_per_batch"] * c["coupons_per_wafer"])
    c["evaporator_hours_per_batch"] = P["coupons_cost"]["evaporator_hours_per_batch"]
    faults = load_faults()
    fs = overrides.get("faults_scale", 1.0)
    for m in faults:
        if m["mean_between"]:
            m["mean_between"] /= fs
        if m["prob"]:
            m["prob"] = min(m["prob"] * fs, 1.0)
    for fid, fields in (overrides.get("fault_set") or {}).items():   # e.g. {"F08": {"mean_between": 2000}}
        m = next(x for x in faults if x["id"] == fid)
        m.update(fields)
    P["faults"] = faults
    maint = load_maintenance()
    ms = overrides.get("maint_scale", 1.0)
    for k in maint:
        k["interval"] /= ms
    for mid, fields in (overrides.get("maint_set") or {}).items():   # e.g. {"MT-07": {"cell_min": 21600}}
        k = next(x for x in maint if x["id"] == mid)
        k.update(fields)
    P["maintenance"] = maint
    change, switch_test = gas_change_minutes()
    for g, v in P["gas"].items():
        # hydrogen and ethylene: ping E's MT-40 change-out; argon (inert) keeps its own time; MT-31 rides on all
        v["change_min"] = (change if g in ("hydrogen", "ethylene") else v["change_min"]) + switch_test
    return P


if __name__ == "__main__":
    P = load()
    print("cycle", P["cycle"]["base_min"], "gas per run (L):", {k: round(v["per_run_L"], 2) for k, v in P["gas"].items()})
    print("usable L per supply:", {k: round(v["usable_L"] * v["connected"]) for k, v in P["gas"].items()})
    print("coupons per 100 mm wafer (20 mm squares):", coupons_per_wafer())
    print(len(P["faults"]), "fault modes,", len(P["maintenance"]), "maintenance tasks")
