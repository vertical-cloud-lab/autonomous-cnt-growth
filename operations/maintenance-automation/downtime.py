"""Annual person hours and instrument downtime of the maintenance tasks in tasks.csv, for three cases:

  as_drawn     people do every task as it comes due (as operations/model does), leak checks run by hand
  recommended  the built-in items this study recommends (rec_* columns; items B01 to B17), automated leak
               checks, and maintenance windows: tasks marked rec_batch go into the next tube swap's window
  automated    the recommended items plus every automation the study found feasible (auto_* columns, items A01
               to A06, B10)

Maintenance study for Sterling's idea on issue 119 (exploratory, agent-proposed). Basis, all read from the repo:
  pace         40 runs a day on the fast tube (option A's basis: design/substrate/sputter-module/README.md and
               out/load_lock_options.md; the shared lock, DEC-214's option B, makes 34 to 38)
  calendar     the operations model's year (operations/out/summary.json: 8,784 h, 2,241 staffed hours)
  faults       the operations model's unplanned downtime in its proposed case (waiting for a person 1,150 h and
               for parts 375 h a year; cold-wall cell, taken as it stands)
  labor        operations/data/labor_rates.csv
  cylinders    operations/out/summary.json per run (hydrogen, ethylene); argon from tasks.csv MA-25's estimate
Runs a year = pace x (year hours - fault downtime - this study's planned downtime), solved by iteration.

Run: python3 operations/maintenance-automation/downtime.py   (writes out/downtime.md, .json, _tasks.csv)
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = HERE / "out"

SUMMARY = json.loads((ROOT / "operations/out/summary.json").read_text())
PROP = SUMMARY["scenarios"]["hotel 72, unattended"]
YEAR_H = SUMMARY["calendar"]["year_hours"]              # 8,784
STAFFED_H = SUMMARY["calendar"]["staffed_hours"]        # 2,241
FAULT_H = PROP["waiting_person_h"] + PROP["waiting_part_h"]   # 1,150 + 375
OPS_RUNS = PROP["runs_started"]                         # 5,752
CYL_PER_RUN = {"h2_cyl": PROP["cylinders"]["hydrogen"] / OPS_RUNS, "c2h4_cyl": PROP["cylinders"]["ethylene"] / OPS_RUNS}
PACE_PER_DAY = 40.0
DAYS = YEAR_H / 24.0                                    # 366 (2028)

AR_L_PER_RUN = 100.0          # estimate (tasks.csv MA-25): tube 63 L (operations model) + lock about 28 L + bakes about 11 L
AR_USABLE_L = 336 * 28.317 * 0.95   # size 300 cylinder, 336 ft3, 95 % usable (operations/data/params.yaml)
PROCESS_MIN_PER_RUN = 21.5    # heat 6.5 (DEC-342) + reduce 5 + grow 10 (design/growth/options/cycle-time.md)
STROKES_PER_RUN = 5.0         # lift strokes a run (estimate from CONCEPT.md steps 1 to 5)
CYCLES_PER_RUN = 2.0          # gate and lid cycles a run (CONCEPT.md: two openings of each a run)

# Leak checks (minutes): person, downtime. By hand: the person pumps, watches the gauge and decides (estimate).
# Automated (item B04): the supervisor pumps the tube side through G39 with the inner gate shut, logs a tube-side gauge
# over two holds and decides; its two pump-and-fill cycles also replace the flow purge (README section 3.5).
LEAK = {"as_drawn": {"tube": (30, 45), "lock": (10, 20), "gas": (5, 15)},
        "auto": {"tube": (2, 45), "lock": (0, 10), "gas": (0, 15)}}
# Cool, heat and bake for tasks that need the furnaces cold (minutes): cool 750 C to about 150 C with the lids
# shut (estimate, 180 to 300; to be measured at commissioning), heat at about 10 C/min and settle (estimate), one
# DEC-343 bake. The automated case cracks the lids with actuators at a safe temperature (estimate 120 min to cool).
COOL = {"as_drawn": 240.0, "recommended": 240.0, "automated": 120.0}
HEAT_BAKE = 75 + 36.5
COLD = {c: COOL[c] + HEAT_BAKE for c in COOL}
WAIT_FOR_PERSON_MIN = 14.5 * 60   # out/swap_checks.md: mean wait from a random hour on the staffed calendar

ITEMS = {  # id: (name, low, high, basis)
    "B01": ("tube cartridge: second pair of KF50 tube couplings, bench leak-test fixture, flats-indexing jig and carry cradle", 1028, 1578, "GC04 $338.86 x 2 (BOM); fixture $150 to $400 and jig and cradle $200 to $500 (estimates)"),
    "B02": ("camera slide-back mount with a kinematic stop (the lid meets the lens at 69 deg)", 300, 900, "estimate"),
    "B03": ("short flexible inlet line so the inlet cap backs off 10 mm", 150, 350, "estimate (Swagelok prices need a login)"),
    "B04": ("automated tube-side leak check: a convection gauge on the tube side; an isolation valve with position switch for PT-1 and PS-1 if their ratings need it", 598, 1500, "G43 $573 (BOM) plus ring and clamp; valve $0 to $900 (estimate)"),
    "B05": ("second soot trap and screen behind a three-way L-port valve that cannot close both paths", 707, 1307, "GE03 $349 and GE02 $57.70 (BOM); valve $200 to $600 and fittings $100 to $300 (estimates)"),
    "B06": ("hydrogen automatic changeover and a second cylinder position", 1500, 4000, "estimate; needs the safety task's inventory check"),
    "B07": ("lock catch tray, pump-port screen ring, lift bellows skirt", 208, 558, "QF40-SRV-SM $57.70 (as GE02); tray $100 to $300 and skirt $50 to $200 (estimates)"),
    "B08": ("lid insert ring with the O-ring facing down in a dovetail groove, and a pre-fitted spare ring", 200, 500, "estimate (shop)"),
    "B09": ("software: sled baked with the tube, bakes overlapped with the lock's exchange, trends (lock pump-down, PT-1, valves, gauges), aluminum-point check, robot idle-window scheduling, maintenance windows, the leak-check sequence", 0, 0, "no parts; 40 to 80 h of engineering (estimate)"),
    "B11": ("gripper cleaning pad and brush station", 200, 600, "estimate"),
    "B12": ("balance check weight in a carrier-format holder", 200, 600, "estimate"),
    "B13": ("bubbler camera or optical bubble sensor", 50, 300, "estimate (a Raspberry Pi camera is $50 to $60, MTR10)"),
    "B14": ("liquid argon: economizer regulator and standby manifold to the cylinders (dewar rented)", 500, 1500, "estimate"),
    "B17": ("border mask carried on the sputter sled (design-time change)", 0, 500, "estimate"),
    "B10": ("spare lock pump on quick KF40 hose ends", 3609, 3718, "G40 (IDP-3) price as the proxy (BOM)"),
    "A01": ("robot tube swap: lid actuators, motorized camera slide, toggle clamps, tube cradle tool, cartridge magazine, a robot door in the enclosure", 15000, 40000, "estimate; plus a safety case"),
    "A02": ("remote bump stations at the three gas detectors and the O2 monitor", 1500, 4500, "estimate; EHS must accept"),
    "A03": ("ethylene automatic changeover", 1500, 4000, "estimate"),
    "A04": ("actuated trap diverter switched on PT-1's trend", 1000, 2000, "estimate"),
    "A05": ("robot cleaning tools: flange and prong wiper pads, tray handle", 300, 900, "estimate"),
    "A06": ("multi-crystal QCM sensor", 3000, 6000, "estimate"),
}
ENGINEERING_H = (40, 80)      # B09, at researcher rates


def num(x, default=None):
    return default if x in ("", None) else float(x)


def load_tasks() -> list[dict]:
    rows = list(csv.DictReader((HERE / "tasks.csv").open()))
    for r in rows:
        for c in ("interval_n", "person_min", "downtime_min", "parts_usd_low", "parts_usd_high", "cold_tube"):
            r[c] = num(r[c], 0.0)
        for c in ("rec_interval_factor", "auto_interval_factor"):
            r[c] = num(r[c], 1.0)
    return rows


def labor_rates() -> dict:
    out = {}
    for r in csv.DictReader((ROOT / "operations/data/labor_rates.csv").open()):
        out[r["skill"]] = (float(r["usd_per_h_low"]) * (1 + float(r["fringe_low"])),
                           float(r["usd_per_h_high"]) * (1 + float(r["fringe_high"])))
    out["technician (vendor service)"] = out["technician"]   # the lab's own time; the maker's fee is in parts
    out["none (supervisor)"] = (0.0, 0.0)
    return out


def base_rate(unit: str, runs: float) -> float | None:
    """Events of one unit a year."""
    return {"runs": runs, "days": DAYS, "weeks": DAYS / 7, "months": 12.0, "years": 1.0,
            "process_h": runs * PROCESS_MIN_PER_RUN / 60, "pump_h": YEAR_H, "cycles": runs * CYCLES_PER_RUN,
            "strokes": runs * STROKES_PER_RUN, "h2_cyl": runs * CYL_PER_RUN["h2_cyl"],
            "c2h4_cyl": runs * CYL_PER_RUN["c2h4_cyl"], "ar_cyl": runs * AR_L_PER_RUN / AR_USABLE_L,
            "per_year": 1.0}.get(unit)


def case_fields(r: dict, case: str) -> dict:
    """Person minutes, downtime minutes, interval factor and batch flag of a task in a case."""
    if case == "as_drawn":
        return dict(p=r["person_min"], d=r["downtime_min"], f=1.0, batch=False, leak=r["leak_check"])
    pre = "rec" if case == "recommended" else "auto"
    lk = r[f"{pre}_leak_check"]
    if case == "automated" and lk == "same":
        lk = r["rec_leak_check"]
    leak = "" if lk == "none" else r["leak_check"]
    p = num(r[f"{pre}_person_min"]); d = num(r[f"{pre}_downtime_min"])
    f = r[f"{pre}_interval_factor"]; batch = r[f"{pre}_batch"] == "1"
    if case == "automated":
        # the automated case starts from the recommended values where it does not set its own
        p = num(r["rec_person_min"]) if p is None else p
        d = num(r["rec_downtime_min"]) if d is None else d
        if f == 1.0:
            f = r["rec_interval_factor"]
    return dict(p=r["person_min"] if p is None else p, d=r["downtime_min"] if d is None else d, f=f, batch=batch,
                leak=leak)


def evaluate(tasks: list[dict], case: str, runs: float, over: dict | None = None) -> dict:
    """Per-task events, person and downtime minutes a year in one case at a given number of runs."""
    over = over or {}
    by_id = {r["id"]: r for r in tasks}
    leak = LEAK["as_drawn" if case == "as_drawn" else "auto"]
    res = {}

    def events(tid: str) -> float:
        if tid in res:
            return res[tid]["events"]
        r = by_id[tid]
        cf = case_fields(r, case)
        n = over.get((tid, "interval_n"), r["interval_n"])
        if r["interval_unit"].startswith("with:"):
            return events(r["interval_unit"][5:])
        if r["interval_unit"] == "per_year":
            return n / cf["f"]
        return base_rate(r["interval_unit"], runs) / n / cf["f"]

    window_ev = events("MA-01")
    window_days = DAYS / window_ev
    for r in tasks:
        tid = r["id"]
        cf = case_fields(r, case)
        ev = events(tid)
        lp, ld = leak.get(cf["leak"], (0, 0))
        d = over.get((tid, "downtime_min"), cf["d"])
        p = cf["p"]
        cold = (COOL[case] * over.get("cool_factor", 1.0) + HEAT_BAKE) if r["cold_tube"] else 0.0
        if tid == "MA-91":
            # a broken tube waits for a person (14.5 h on average); the furnaces cool meanwhile, so only the heat-up
            # and the bake come after the work
            d += WAIT_FOR_PERSON_MIN
            cold = HEAT_BAKE
        batched = False
        parent = r["interval_unit"][5:] if r["interval_unit"].startswith("with:") else None
        if case != "as_drawn" and parent and parent != "MA-01" and res.get(parent, {}).get("batched"):
            batched = True           # rides with a task that went into the window
            ev = res[parent]["events"]
        elif case != "as_drawn" and cf["batch"] and tid != "MA-01" and not parent:
            t_days = DAYS / ev if ev > 0 else math.inf
            if t_days >= window_days * 0.999:
                k = max(1, math.floor(t_days / window_days + 1e-9))
                ev = window_ev / k if math.isfinite(t_days) else ev
                batched = True
        if batched:
            down_ev, person_ev = 0.0, p            # absorbed by the window and its leak check
        else:
            down_ev, person_ev = d + ld + cold, p + lp
        if r["stops"].startswith("none"):
            down_ev = 0.0
        res[tid] = dict(events=ev, person_min_ev=person_ev, down_min_ev=down_ev, batched=batched,
                        person_h=ev * person_ev / 60, down_h=ev * down_ev / 60,
                        parts_low=ev * r["parts_usd_low"], parts_high=ev * r["parts_usd_high"])
    ride = [r["id"] for r in tasks if r["interval_unit"] == "with:MA-01"] + ["MA-01"]
    res["_window"] = dict(events=window_ev, days=window_days,
                          batched_person_min=sum(v["events"] * v["person_min_ev"] for k, v in res.items()
                                                 if not k.startswith("_") and v["batched"]) / window_ev,
                          swap_person_min=sum(res[i]["person_min_ev"] for i in ride),
                          swap_down_min=sum(res[i]["down_min_ev"] for i in ride))
    w = res["_window"]
    # one person: the window's work (the swap, its ride-along tasks and the batched tasks) cannot take less time than
    # the person needs, so any excess over the swap's downtime stretches the window (two people avoid it)
    w["one_person_stretch_min"] = max(0.0, w["swap_person_min"] + w["batched_person_min"] - w["swap_down_min"]) if case != "as_drawn" else 0.0
    w["one_person_stretch_h_year"] = w["one_person_stretch_min"] * window_ev / 60
    return res


AUTOMATED_GROUP = {"MA-02", "MA-89", "MA-90"}
GAS = {"MA-23", "MA-24", "MA-25"}   # cylinders are an operating cost (operations/out/costs.md), kept out of the parts line
UNPLANNED = {"MA-91"}


def solve(tasks: list[dict], case: str, over: dict | None = None) -> tuple[float, dict]:
    runs = PACE_PER_DAY * DAYS * 0.7
    for _ in range(60):
        res = evaluate(tasks, case, runs, over)
        down = sum(v["down_h"] for k, v in res.items() if not k.startswith("_"))
        new = PACE_PER_DAY / 24 * max(0.0, YEAR_H - FAULT_H - down)
        if abs(new - runs) < 0.5:
            runs = new
            break
        runs = 0.5 * runs + 0.5 * new
    return runs, evaluate(tasks, case, runs, over)


def items_for(tasks: list[dict], case: str) -> list[str]:
    s = set()
    for r in tasks:
        if case in ("recommended", "automated"):
            s |= {x for x in r["rec_items"].split(";") if x}
        if case == "automated":
            s |= {x for x in r["auto_items"].split(";") if x}
    return sorted(s)


def totals(tasks: list[dict], res: dict, rates: dict) -> dict:
    out = dict(person_h=0.0, down_person_tasks_h=0.0, down_automated_h=0.0, down_unplanned_h=0.0,
               labor_low=0.0, labor_high=0.0, parts_low=0.0, parts_high=0.0)
    for r in tasks:
        v = res[r["id"]]
        out["person_h"] += v["person_h"]
        key = "down_automated_h" if r["id"] in AUTOMATED_GROUP else "down_unplanned_h" if r["id"] in UNPLANNED else "down_person_tasks_h"
        out[key] += v["down_h"]
        lo, hi = rates.get(r["skill"], rates["operator"])
        out["labor_low"] += v["person_h"] * lo
        out["labor_high"] += v["person_h"] * hi
        if r["id"] not in GAS:
            out["parts_low"] += v["parts_low"]
            out["parts_high"] += v["parts_high"]
    out["down_total_h"] = out["down_person_tasks_h"] + out["down_automated_h"] + out["down_unplanned_h"]
    return out


def money(x: float) -> str:
    return f"${x:,.0f}"


def main() -> None:
    OUT.mkdir(exist_ok=True)
    tasks = load_tasks()
    rates = labor_rates()
    cases = ["as_drawn", "recommended", "automated"]
    names = {"as_drawn": "As drawn (people do everything)", "recommended": "Recommended built-in items",
             "automated": "Fully automated where feasible"}
    R, RES, TOT, CAP = {}, {}, {}, {}
    for c in cases:
        R[c], RES[c] = solve(tasks, c)
        TOT[c] = totals(tasks, RES[c], rates)
        its = items_for(tasks, c)
        CAP[c] = (sum(ITEMS[i][1] for i in its), sum(ITEMS[i][2] for i in its), its)
    eng_low = ENGINEERING_H[0] * rates["researcher"][0]
    eng_high = ENGINEERING_H[1] * rates["researcher"][1]

    # ---------------- sensitivities (recommended and as drawn)
    sens = []
    for label, over in [("tube swap every 300 runs", {("MA-01", "interval_n"): 300}),
                        ("tube swap every 3,000 runs", {("MA-01", "interval_n"): 3000}),
                        ("bake every run (DEC-343 high deposition)", {("MA-02", "interval_n"): 1}),
                        ("bake every 8 runs (DEC-343 low deposition)", {("MA-02", "interval_n"): 8}),
                        ("cool-down 180 min instead of 240", {"cool_factor": 180 / 240}),
                        ("cool-down 300 min instead of 240", {"cool_factor": 300 / 240}),
                        ("trap element lasts 150 h", {("MA-13", "interval_n"): 150}),
                        ("trap element lasts 1,500 h", {("MA-13", "interval_n"): 1500}),
                        ("broken tube once per 2,000 runs", {("MA-91", "interval_n"): 2000}),
                        ("target lasts 900 runs (8 nm films)", {("MA-43", "interval_n"): 900})]:
        row = [label]
        for c in ("as_drawn", "recommended"):
            rr, res = solve(tasks, c, over)
            t = totals(tasks, res, rates)
            row += [t["person_h"], t["down_total_h"], rr]
        sens.append(row)

    # ---------------- write per-task table
    with (OUT / "downtime_tasks.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "group", "task"] + [f"{c}_{k}" for c in cases for k in ("events", "person_h", "down_h", "batched")])
        for r in tasks:
            w.writerow([r["id"], r["group"], r["task"]] + [x for c in cases for x in (
                round(RES[c][r["id"]]["events"], 2), round(RES[c][r["id"]]["person_h"], 1),
                round(RES[c][r["id"]]["down_h"], 1), int(RES[c][r["id"]]["batched"]))])

    # ---------------- markdown
    L = ["# Maintenance: person hours and downtime a year (generated by downtime.py)", "",
         "Agent-proposed and exploratory (Sterling's idea on issue 119, not a requirement). Every input is in `tasks.csv` or the basis below; "
         "most intervals are estimates, marked so in `tasks.csv`.", "",
         "## Basis", "",
         f"- Pace: {PACE_PER_DAY:.0f} runs a day on the fast tube (option A's basis, design/substrate/sputter-module). The shared lock (DEC-214's option B) makes 34 to 38.",
         f"- Year: the operations model's {YEAR_H:,} h ({DAYS:.0f} days); people on site {STAFFED_H:,} h (8 am to 5 pm on staffed days). Planned tasks are done in staffed hours at their next due point, as the operations model does.",
         f"- Unplanned fault downtime: the operations model's proposed case, {FAULT_H:,.0f} h a year (waiting for a person {PROP['waiting_person_h']:,} h, for parts {PROP['waiting_part_h']:,} h; cold-wall cell, taken as it stands).",
         f"- Runs a year = {PACE_PER_DAY:.0f}/24 x (year hours - fault downtime - this study's downtime), solved by iteration: "
         + ", ".join(f"{names[c].split(' (')[0].lower()} {R[c]:,.0f}" for c in cases) + ".",
         "- Labor at operations/data/labor_rates.csv (low and high rate with fringe). Leak checks: by hand, tube side 30 person-min and 45 min down; automated, 2 person-min and 45 min down: a gross check, two holds and two pump-and-fill cycles (estimates; README section 3.5).",
         f"- Furnaces cold for a tube swap: cool 240 min (estimate, 180 to 300), heat 75 min, one 36.5 min bake (DEC-343): 352 min; 232 min in the automated case, whose lid actuators crack the lids to cool faster (estimate). A broken tube cools while it waits for a person, so only the heat and the bake follow its repair.",
         "- Maintenance windows (recommended and automated cases): a task marked for batching goes into the next tube swap if its interval is at least the swap interval; its downtime and leak check are then the window's.", "",
         "## The three cases", "",
         "| | " + " | ".join(names[c] for c in cases) + " |", "|---|---|---|---|"]

    def rowf(label, fn):
        L.append(f"| {label} | " + " | ".join(fn(c) for c in cases) + " |")
    rowf("Person hours a year", lambda c: f"**{TOT[c]['person_h']:,.0f}**")
    rowf("Person hours a week", lambda c: f"{TOT[c]['person_h'] / (DAYS / 7):.1f}")
    rowf("Downtime of the person tasks, h a year", lambda c: f"**{TOT[c]['down_person_tasks_h']:,.0f}**")
    rowf("Automated items already in the design (bakes, self-test, pre-campaign leak test), h a year", lambda c: f"{TOT[c]['down_automated_h']:,.0f}")
    rowf("Broken tubes (unplanned, with the wait for a person), h a year", lambda c: f"{TOT[c]['down_unplanned_h']:,.0f}")
    rowf("All maintenance downtime, h a year", lambda c: f"**{TOT[c]['down_total_h']:,.0f}**")
    rowf("Runs a year", lambda c: f"{R[c]:,.0f}")
    rowf("Labor a year", lambda c: f"{money(TOT[c]['labor_low'])} to {money(TOT[c]['labor_high'])}")
    rowf("Parts and service a year (gas cylinders not included)", lambda c: f"{money(TOT[c]['parts_low'])} to {money(TOT[c]['parts_high'])}")
    rowf("Added parts, one time", lambda c: "$0" if not CAP[c][2] else f"{money(CAP[c][0])} to {money(CAP[c][1])} ({', '.join(CAP[c][2])})")
    rowf("Tube swaps a year", lambda c: f"{RES[c]['MA-01']['events']:.1f}")
    rowf("Each tube swap: downtime, min", lambda c: f"{RES[c]['_window']['swap_down_min']:.0f}")
    rowf("Each tube swap: person time for the swap and its ride-along tasks, min", lambda c: f"{RES[c]['_window']['swap_person_min']:.0f}")
    rowf("Person time batched into each swap window on average, min", lambda c: "none" if c == "as_drawn" else f"{RES[c]['_window']['batched_person_min']:.0f}")
    rowf("Extra downtime a year if one person works each window alone (two people avoid it), h", lambda c: "none" if c == "as_drawn" else f"{RES[c]['_window']['one_person_stretch_h_year']:.0f}")
    L += ["", f"Software for the recommended case (B09): {ENGINEERING_H[0]} to {ENGINEERING_H[1]} h of engineering, {money(eng_low)} to {money(eng_high)} at researcher rates, not in the parts line.", ""]

    # top tasks
    order = sorted(tasks, key=lambda r: -RES["as_drawn"][r["id"]]["down_h"])
    L += ["## Tasks by downtime (as drawn), with the other two cases", "",
          "| Task | Events a year | Person h | Downtime h, as drawn | Recommended | Automated |", "|---|---|---|---|---|---|"]
    for r in order[:25]:
        a, b, c = (RES[x][r["id"]] for x in cases)
        L.append(f"| {r['id']} {r['task']} | {a['events']:.1f} | {a['person_h']:.0f} | {a['down_h']:.0f} | "
                 f"{b['down_h']:.0f}{' (window)' if b['batched'] else ''} | {c['down_h']:.0f}{' (window)' if c['batched'] else ''} |")
    # groups
    L += ["", "## By group", "", "| Group | Person h, as drawn | Downtime h, as drawn | Person h, recommended | Downtime h, recommended | Person h, automated | Downtime h, automated |",
          "|---|---|---|---|---|---|---|"]
    groups = []
    for r in tasks:
        if r["group"] not in groups:
            groups.append(r["group"])
    for g in groups:
        ids = [r["id"] for r in tasks if r["group"] == g]
        cells = []
        for c in cases:
            cells += [f"{sum(RES[c][i]['person_h'] for i in ids):.0f}", f"{sum(RES[c][i]['down_h'] for i in ids):.0f}"]
        L.append(f"| {g} | " + " | ".join(cells) + " |")
    # sensitivities
    L += ["", "## What moves it", "",
          "| Change | Person h, as drawn | Downtime h, as drawn | Runs, as drawn | Person h, recommended | Downtime h, recommended | Runs, recommended |",
          "|---|---|---|---|---|---|---|",
          f"| base | {TOT['as_drawn']['person_h']:,.0f} | {TOT['as_drawn']['down_total_h']:,.0f} | {R['as_drawn']:,.0f} | {TOT['recommended']['person_h']:,.0f} | {TOT['recommended']['down_total_h']:,.0f} | {R['recommended']:,.0f} |"]
    for row in sens:
        L.append(f"| {row[0]} | {row[1]:,.0f} | {row[2]:,.0f} | {row[3]:,.0f} | {row[4]:,.0f} | {row[5]:,.0f} | {row[6]:,.0f} |")
    # items
    L += ["", "## Built-in items and their costs", "", "| Item | What | Cost | Basis | In case |", "|---|---|---|---|---|"]
    for i, (name, lo, hi, basis) in ITEMS.items():
        inc = [names[c].split(" (")[0] for c in ("recommended", "automated") if i in CAP[c][2]]
        L.append(f"| {i} | {name} | {money(lo)} to {money(hi)} | {basis} | {', '.join(inc) or 'not used'} |")
    L += ["", "Per-task results for all three cases: `out/downtime_tasks.csv`.", ""]
    (OUT / "downtime.md").write_text("\n".join(L))
    summary = {c: dict(runs=round(R[c]), **{k: round(v, 1) for k, v in TOT[c].items()},
                       capital_low=CAP[c][0], capital_high=CAP[c][1], items=CAP[c][2],
                       tube_swaps=round(RES[c]["MA-01"]["events"], 1),
                       window_batched_person_min=round(RES[c]["_window"]["batched_person_min"]),
                       swap_down_min=round(RES[c]["_window"]["swap_down_min"]),
                       swap_person_min=round(RES[c]["_window"]["swap_person_min"]),
                       one_person_stretch_h_year=round(RES[c]["_window"]["one_person_stretch_h_year"]))
               for c in cases}
    summary["engineering_usd"] = [round(eng_low), round(eng_high)]
    summary["sensitivities"] = [dict(change=s[0], as_drawn=dict(person_h=round(s[1]), down_h=round(s[2]), runs=round(s[3])),
                                     recommended=dict(person_h=round(s[4]), down_h=round(s[5]), runs=round(s[6]))) for s in sens]
    (OUT / "downtime.json").write_text(json.dumps(summary, indent=1))
    for c in cases:
        t = TOT[c]
        print(f"{c:12s} runs {R[c]:7,.0f}  person {t['person_h']:6,.0f} h  down: tasks {t['down_person_tasks_h']:6,.0f}  auto {t['down_automated_h']:6,.0f}  unplanned {t['down_unplanned_h']:5,.0f}  total {t['down_total_h']:6,.0f}  capital {money(CAP[c][0])}-{money(CAP[c][1])}")


if __name__ == "__main__":
    main()
