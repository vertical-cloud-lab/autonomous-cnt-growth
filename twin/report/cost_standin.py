"""Costs and hours by category for both labs: a stand-in until child 3's ``twin/econ.py`` lands.

Categories are Sterling's and are never mixed: **consumables** (gases, substrates bought and made as separate lines,
carriers, indenter tips, lab supplies), **running** (electricity, exhaust and make-up air, cylinder rental, maintenance
parts and service, calibration, software), **labor** (GRA, undergraduate, staff, by task) and **capital** (amortized,
reported apart). Every number is a range (low, high) in US dollars a year.

* The autonomous lab's lines are the operations run's (PR 70 ping H, ``operations/out/costs.json``, case "hotel 72,
  unattended"), each read from the page its ``source`` names there, scaled to this lab's own yearly activity by the
  line's driver (runs, coupons, forests, cylinders, kWh). Its hours are ``operations/out/people.json`` by step,
  scaled the same way, and mapped to roles and tasks below.
* The conventional lab's lines use the same unit prices (wafers, gases, cylinder fees, cleanroom time, electricity,
  wages) with per-run quantities for a hand-run hot-wall tube furnace that are **estimates** (``CONV``), marked as such
  in ``twin/report/README.md``. Its furnace, SEM and nanoindenter exist on day 0, so it carries no new capital.
* Capital: the instrument's parts total from ``bom/cost.md`` ($300,428 to $469,826), straight-line over
  ``LIFE_YEARS`` with no salvage value (an assumption; child 3 states BYU's method).

One GRA equivalent is one BYU research assistantship: 20 h a week for 52 weeks (1,040 h), the basis of BYU Physics'
PhD stipend ($29,328 to $32,084 for 2026-27, ``operations/data/labor_rates.csv``).
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OPS = ROOT / "operations" / "out"
CASE = "hotel 72, unattended"
LIFE_YEARS = 7.0
CAPITAL_PARTS = (300_428.0, 469_826.0)        # bom/cost.md, baseline parts total (2026-12-12)
GRA_HOURS_YEAR = 1040.0                       # 20 h a week x 52 weeks
TASKS = ("stocking", "loading", "maintenance", "data review", "decisions", "hands-on", "other")
ROLES = ("GRA", "undergraduate", "staff", "PI")

# the operations run's manual steps -> Sterling's tasks (operations/data/manual_steps.csv)
STEP_TASK = {"H01": "data review", "H02": "decisions", "H03": "stocking", "H04": "loading", "H05": "stocking",
             "H06": "stocking", "H07": "maintenance", "H08": "maintenance", "H09": "maintenance",
             "H10": "maintenance", "H11": "maintenance", "H12": "maintenance", "H13": "maintenance",
             "H14": "maintenance", "H15": "maintenance", "H16": "maintenance", "H17": "data review",
             "H18": "stocking", "H19": "stocking", "H20": "maintenance", "H21": "other", "H22": "other",
             "H23": "maintenance", "H24": "maintenance", "H25": "maintenance"}
SKILL_ROLE = {"operator": "undergraduate", "operator (cleanroom trained)": "undergraduate", "researcher": "GRA",
              "trained operator (gas)": "staff", "technician": "staff", "everyone (training)": "undergraduate",
              "technician (vendor service)": "service"}
# wages, $/h with fringe (operations/data/labor_rates.csv)
WAGE = {"undergraduate": (13.60, 17.75 * 1.077), "GRA": (28.20, 30.85), "staff": (29.03 * 1.485, 45.67 * 1.485)}

# The conventional lab, per run unless named otherwise: ESTIMATES (no page read for these quantities)
CONV = dict(
    t_g_min=10.0,                 # mean growth time of a hand-run sweep (BYU baseline 5 min; sweeps go longer)
    c2h4_slpm=0.70, h2_slpm=0.40, anneal_min=10.0,   # BYU's hot-wall recipe, H2/C2H4 400/700 sccm
    ar_slpm=1.0, ar_min=100.0,    # purge, heat-up and cool-down under Ar
    cyl_L=dict(H2=1699.0, C2H4=3058.0, Ar=9514.0),    # 60, 108 and 336 ft3 (operations K02 to K04)
    cylinders_on_site=4,          # H2, C2H4, Ar in use and a spare Ar
    kwh_per_run=3.0,              # about 1.5 kW for 2 h (furnace at 750 C, then cooling)
    hands_on_h=1.25,              # load, purge, heat, grow, cool, unload by hand
    height_h=0.25,                # height read after growth (optical side view or SEM)
    review_h=0.25,                # look at the data from each run
    indent_h=0.75,                # per tested forest at the shared nanoindenter, set-up included
    indent_usd_h=(25.0, 75.0),    # shared-instrument hourly rate: an ESTIMATE (no BYU rate found yet)
    plan_h_week=2.0,              # a person plans each week's sweep
    pi_h_week=1.0,                # PI oversight
    maint_h_month=2.0,            # tube cleaning, leak checks
    maint_usd_year=(300.0, 1000.0),   # quartz tubes, O-rings, a thermocouple
    mfc_cal_usd_year=(600.0, 1500.0),  # three MFCs sent for calibration once a year
    cyl_change_h=0.5,
)
AUTO_PI_H_WEEK = 1.0              # PI oversight of the autonomous lab (an estimate; ops does not list it)


def _ops_case():
    c = json.loads((OPS / "costs.json").read_text())[CASE]
    p = json.loads((OPS / "people.json").read_text())[CASE]
    return c, p


def _scale(driver: str, act: dict, ops_drv: dict) -> float:
    """Factor by which an operations line scales to this lab's activity."""
    if driver in ("year", "simulation", "person-hours"):
        return 1.0
    if driver in ("runs", "batches"):
        return act["runs"] / ops_drv["runs"]
    if driver in ("coupons", "wafers", "evap_hours"):
        return act["runs"] / ops_drv["runs"]          # one coupon a run
    if driver in ("forests",):
        return act["forests"] / ops_drv["forests"]
    if driver.startswith("cyl_") or driver in ("cylinders", "kwh"):
        return act["runs"] / ops_drv["runs"]
    if driver in ("hotel_carriers",):
        return 1.0
    return act["runs"] / ops_drv["runs"]


SUB_AUTO = {"K01": ("consumables", "substrates bought (wafers)"), "K02": ("consumables", "gases"),
            "K03": ("consumables", "gases"), "K04": ("consumables", "gases"), "K06": ("consumables", "gases"),
            "K09": ("consumables", "quartz carriers"), "K10": ("consumables", "lab supplies"),
            "K11": ("consumables", "lab supplies"), "K12": ("consumables", "indenter tips"),
            "K20": ("consumables", "substrates made (catalyst films)"),
            "K21": ("consumables", "substrates made (catalyst films)"),
            "K22": ("consumables", "substrates made (catalyst films)"),
            "K05": ("running", "cylinder rental"), "K08": ("running", "calibration"),
            "K30": ("running", "electricity"), "K31": ("running", "exhaust and make-up air"),
            "SIM:repair": ("running", "maintenance and service"), "SIM:maint": ("running", "maintenance and service"),
            "MC:yearly": ("running", "maintenance and service"),
            "L:technician (vendor service)": ("running", "maintenance and service")}


def auto_year(act: dict) -> dict:
    """The autonomous lab's year: ``act`` has runs, forests, tested (counts in that year)."""
    c, p = _ops_case()
    drv = c["drivers"]
    lines = []
    for ln in c["lines"]:
        if ln["category"] == "labor" and ln["id"] != "L:technician (vendor service)":
            continue
        cat, sub = SUB_AUTO.get(ln["id"], ("running", ln["category"]))
        f = _scale(ln["driver"], act, drv)
        lines.append(dict(category=cat, sub=sub, low=ln["low"] * f, high=ln["high"] * f, id=ln["id"],
                          source="operations/out/costs.json " + ln["id"]))
    hours = auto_hours(act, p, drv)
    lines += labor_lines(hours)
    return dict(lines=lines, hours=hours)


def auto_hours(act, p=None, drv=None) -> dict:
    """Hours a year by role and task, from the operations run's steps scaled by runs."""
    if p is None:
        c, p = _ops_case()
        drv = c["drivers"]
    f = act["runs"] / drv["runs"]
    import csv
    skill = {r["id"]: r["skill"] for r in csv.DictReader((ROOT / "operations/data/manual_steps.csv").open())}
    fixed = {"H01", "H02", "H09", "H10", "H12", "H13", "H14", "H17", "H19", "H20", "H21", "H22", "H23", "H24", "H25"}
    out = {r: {t: 0.0 for t in TASKS} for r in ROLES}
    for step, h in p["by_step"].items():
        sk = skill.get(step, "operator").split(" (MT")[0].replace("operator or trained operator", "operator")
        sk = "operator" if sk.startswith("operator or") else sk
        sk = "technician" if sk.startswith("technician") and "vendor" not in sk else sk
        role = SKILL_ROLE.get(sk, "undergraduate")
        if step == "H21":
            role = "undergraduate"
        if role == "service":
            continue
        out[role][STEP_TASK[step]] += h * (1.0 if step in fixed else f)
    out["PI"]["decisions"] += AUTO_PI_H_WEEK * 52
    return out


def conv_hours(act: dict) -> dict:
    """The hand-run furnace's hours a year by role and task (ESTIMATES, ``CONV``)."""
    k = CONV
    out = {r: {t: 0.0 for t in TASKS} for r in ROLES}
    runs, tested = act["runs"], act["tested"]
    out["GRA"]["hands-on"] += runs * (k["hands_on_h"] + k["height_h"]) + tested * k["indent_h"]
    out["GRA"]["data review"] += runs * k["review_h"]
    out["GRA"]["decisions"] += k["plan_h_week"] * 52
    out["PI"]["decisions"] += k["pi_h_week"] * 52
    out["GRA"]["maintenance"] += k["maint_h_month"] * 12
    cyl = _conv_cylinders(act)
    out["GRA"]["stocking"] += sum(cyl.values()) * k["cyl_change_h"]
    # coupons from the cleanroom at the operations run's hours a coupon (H05: 302.9 h for 5,816 coupons)
    out["undergraduate"]["stocking"] += runs * 302.9375 / 5816.4
    return out


def _conv_cylinders(act):
    k = CONV
    use = dict(C2H4=k["c2h4_slpm"] * k["t_g_min"], H2=k["h2_slpm"] * (k["t_g_min"] + k["anneal_min"]),
               Ar=k["ar_slpm"] * k["ar_min"])
    return {g: act["runs"] * v / k["cyl_L"][g] for g, v in use.items()}


def conv_year(act: dict) -> dict:
    c, _ = _ops_case()
    by = {ln["id"]: ln for ln in c["lines"]}
    drv = c["drivers"]
    k = CONV
    per = lambda i, d: (by[i]["low"] / drv[d], by[i]["high"] / drv[d])     # unit price from the ops line
    cyl = _conv_cylinders(act)
    lines = []
    for g, i, d in (("H2", "K02", "cyl_hydrogen"), ("C2H4", "K03", "cyl_ethylene"), ("Ar", "K04", "cyl_argon")):
        lo, hi = per(i, d)
        lines.append(dict(category="consumables", sub="gases", low=cyl[g] * lo, high=cyl[g] * hi, id=i,
                          source=f"unit price from operations {i}; quantity an estimate"))
    lo, hi = per("K06", "cylinders")
    n = sum(cyl.values())
    lines.append(dict(category="consumables", sub="gases", low=n * lo, high=n * hi, id="K06", source="operations K06"))
    lo, hi = per("K01", "wafers")
    lines.append(dict(category="consumables", sub="substrates bought (wafers)", low=act["runs"] / 12 * lo,
                      high=act["runs"] / 12 * hi, id="K01", source="operations K01, 12 coupons a wafer"))
    for i in ("K20", "K21", "K22"):
        lo, hi = per(i, "coupons")
        lines.append(dict(category="consumables", sub="substrates made (catalyst films)", low=act["runs"] * lo,
                          high=act["runs"] * hi, id=i, source=f"operations {i}, per coupon"))
    lo, hi = per("K10", "forests")
    lines.append(dict(category="consumables", sub="lab supplies", low=act["forests"] * lo,
                      high=act["forests"] * hi, id="K10", source="operations K10"))
    lines.append(dict(category="consumables", sub="indenter tips", low=0.0, high=0.0, id="-",
                      source="the shared nanoindenter's tips are in its hourly rate"))
    lines.append(dict(category="running", sub="shared nanoindenter time", low=act["tested"] * k["indent_h"] *
                      k["indent_usd_h"][0], high=act["tested"] * k["indent_h"] * k["indent_usd_h"][1], id="EST",
                      source="ESTIMATE: hourly rate not found"))
    lo, hi = (by["K05"]["low"] / by["K05"]["qty"], by["K05"]["high"] / by["K05"]["qty"])
    lines.append(dict(category="running", sub="cylinder rental", low=k["cylinders_on_site"] * 365 * lo,
                      high=k["cylinders_on_site"] * 365 * hi, id="K05", source="operations K05, per cylinder-day"))
    lo, hi = per("K30", "kwh")
    kwh = act["runs"] * k["kwh_per_run"]
    lines.append(dict(category="running", sub="electricity", low=kwh * lo, high=kwh * hi, id="K30",
                      source="operations K30; kWh a run an estimate"))
    lines.append(dict(category="running", sub="maintenance and service", low=k["maint_usd_year"][0],
                      high=k["maint_usd_year"][1], id="EST", source="ESTIMATE"))
    lines.append(dict(category="running", sub="calibration", low=k["mfc_cal_usd_year"][0],
                      high=k["mfc_cal_usd_year"][1], id="EST", source="ESTIMATE"))
    hours = conv_hours(act)
    lines += labor_lines(hours)
    return dict(lines=lines, hours=hours)


def labor_lines(hours: dict) -> list:
    out = []
    for role in ("GRA", "undergraduate", "staff"):
        h = sum(hours[role].values())
        lo, hi = WAGE[role]
        out.append(dict(category="labor", sub=role, low=h * lo, high=h * hi, id=f"L:{role}",
                        source="operations/data/labor_rates.csv", hours=h))
    out.append(dict(category="labor", sub="PI (hours only, not priced)", low=0.0, high=0.0, id="L:PI",
                    source="PI time is academic-year salary; hours reported, not priced", hours=sum(hours["PI"].values())))
    return out


def capital_year(lab: str) -> tuple:
    if lab == "conventional":
        return (0.0, 0.0)
    return (CAPITAL_PARTS[0] / LIFE_YEARS, CAPITAL_PARTS[1] / LIFE_YEARS)


def year_costs(lab: str, act: dict) -> dict:
    """Costs and hours for one year of ``lab`` at activity ``act`` (runs, forests, tested in that year)."""
    y = auto_year(act) if lab == "autonomous" else conv_year(act)
    tot = {}
    for ln in y["lines"]:
        t = tot.setdefault(ln["category"], [0.0, 0.0])
        t[0] += ln["low"]
        t[1] += ln["high"]
    tot["capital (amortized)"] = list(capital_year(lab))
    h = y["hours"]
    roles = {r: sum(h[r].values()) for r in ROLES}
    tasks = {t: sum(h[r][t] for r in ROLES) for t in TASKS}
    return dict(lines=y["lines"], totals=tot, hours=h, hours_by_role=roles, hours_by_task=tasks,
                gra_equiv=roles["GRA"] / GRA_HOURS_YEAR, undergrad_hours=roles["undergraduate"],
                source="twin/report/cost_standin.py (stand-in for child 3's twin/econ.py)")
