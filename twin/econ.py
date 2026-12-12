"""Economics of the CNT twin: what a year of each lab costs, per tested forest and per dataset, in four categories
that are never mixed: consumables, running costs, labor, and capital (amortized, always reported apart).

    python -m twin.econ                 # both arms' steady year by category, printed
    python -m twin.econ all             # twin/econ_out/: summary.json, costs.md, lines.csv, the figure, used_trade
    python -m twin.econ figure          # the stacked-cost figure only

The API the other children use (child 6 reuses it for the comparison):

    from twin import econ
    L = econ.annual("autonomous")                 # one steady year from the operations model's counts
    L = econ.annual("conventional", econ.conventional_activity(gra_h_week=20))
    L.totals()                                    # {category: (low, mid, high)} USD for the period
    L.per_tested()                                # the same per tested forest
    L.labor_table()                               # hours and USD by role and task; L.gra_fte(), L.undergrad_hours()
    Y = econ.horizon("autonomous", years=5)       # year 1 to 5 (facility ready on day 60-100, a ramp)
    econ.dataset_cost("autonomous", n_tested=1000)
    L = econ.ledger(records, "autonomous")        # from the facility's consumption records (twin/ECON.md)

Port of byu-vcl ``vertical-lab/twin/econ.py``: items with a price, a life and a service share become the capital
and service lines; people become loaded hourly rates; the activity of a run (its event log, or yearly counts) becomes
the variable lines. What changed and why is in ``twin/PORTING.md``. Every price is a row of ``twin/prices.csv``
(``supply.price``); this file holds the structure, the quantities and their sources, never a price.

Categories and their lines:

* **consumables**: gases (C2H4, H2, process Ar, He, the 1 % O2 in Ar mix, and Ar used as purge), substrates bought
  (wafers, or coupons bought coated) and substrates made (catalyst films made in BYU's cleanroom or in the autonomous
  evaporator) as separate lines, catalyst sources, quartz (carriers and preheat tubes), indenter punches, filters,
  O-rings and gaskets, lab supplies, waste.
* **running**: electricity, cooling water, exhaust and HVAC (make-up air), cylinder rental and order fees,
  service contracts, planned-maintenance parts, spares used in repairs, calibration, software, core-facility fees.
* **labor**: graduate research assistants (stipend and tuition; reported also as GRA FTE-equivalents of a 20 h a
  week appointment), undergraduates (hours at BYU's student wage range), staff technicians, PI oversight and shop
  hours, each split by task (stocking, loading, substrate prep, maintenance, data review, decisions, hands-on steps,
  training).
* **capital**: the BOM's parts (bom/bom.csv, by module, with each module's life), the spares kit on the shelf, and
  for the conventional lab the replacement value of its furnace and gas panel; straight-line by default, or a
  capital-recovery annuity at a discount rate.
"""
from __future__ import annotations

import csv
import json
import math
import sys
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    __package__ = "twin"

from twin import supply as S  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = HERE / "econ_out"
OPS = ROOT / "operations" / "out" / "results.json"
YEAR_D = 365.0

CATEGORIES = ("consumables", "running", "labor", "capital")
ROLES = ("gra", "undergrad", "staff", "pi", "shop")
TASKS = ("stocking", "loading", "substrate_prep", "maintenance", "data_review", "decisions", "hands_on", "training")
ROLE_LABEL = {"gra": "graduate RA", "undergrad": "undergraduate", "staff": "staff technician", "pi": "PI oversight",
              "shop": "machine shop"}
ARMS = ("autonomous", "conventional")
WHICH = ("low", "value", "high")


def p(key: str, which: str = "value") -> float:
    return S.price(key, which)


# ------------------------------------------------------------------------------------------------------- people
def hourly(role: str, which: str = "value") -> float:
    """Loaded cost of an hour of each role, from twin/prices.csv.

    gra: (stipend + two semesters of graduate tuition) / the appointment's hours (20 h a week, 52 weeks; BYU
    Physics' RA stipend is for that appointment). BYU charges no fringe on student wages.
    undergrad: the student wage times (1 + the student fringe: 0 for hourly students, FICA for those subject to it).
    staff: a technician's hourly wage times (1 + BYU's staff benefit rate).
    pi: a public faculty hourly aggregate times (1 + the faculty benefit rate), as an opportunity cost (oversight is not a
    budget line). shop: the shop's hourly rate (machine and machinist together)."""
    if role == "gra":
        return (p("gra_stipend", which) + 2 * p("tuition_grad_semester", which)) / p("gra_appointment_hours", "value")
    if role == "undergrad":
        return p("ugrad_wage", which) * (1 + p("fringe_student", which))
    if role == "staff":
        return p("staff_tech_wage", which) * (1 + p("fringe_staff", which))
    if role == "pi":
        return p("faculty_hourly", which) * (1 + p("fringe_faculty", which))
    if role == "shop":
        return p("shop_rate", which)
    raise KeyError(role)


def gra_fte(hours: float) -> float:
    """GRA FTE-equivalents: hours over one full GRA appointment's hours a year (20 h a week for 52 weeks)."""
    return hours / p("gra_appointment_hours")


# ------------------------------------------------------------------------------------------------------- ledger
@dataclass
class Line:
    category: str
    sub: str
    item: str
    qty: float
    unit: str
    low: float
    mid: float
    high: float
    keys: tuple = ()
    note: str = ""
    role: str = ""
    task: str = ""
    hours: float = 0.0


@dataclass
class Ledger:
    arm: str
    days: float
    activity: dict
    lines: list = field(default_factory=list)
    meta: dict = field(default_factory=dict)

    def add(self, category, sub, item, qty, unit, unit_cost: tuple, keys=(), note="", role="", task="", hours=0.0):
        lo, mid, hi = (qty * c for c in unit_cost)
        assert category in CATEGORIES, category
        self.lines.append(Line(category, sub, item, qty, unit, lo, mid, hi, tuple(keys), note, role, task, hours))

    def totals(self, include_capital: bool = True) -> dict:
        out = {c: [0.0, 0.0, 0.0] for c in CATEGORIES}
        for ln in self.lines:
            t = out[ln.category]
            t[0] += ln.low
            t[1] += ln.mid
            t[2] += ln.high
        if not include_capital:
            out["capital"] = [0.0, 0.0, 0.0]
        return {k: tuple(v) for k, v in out.items()}

    def total(self, include_capital: bool = True) -> tuple:
        t = self.totals(include_capital)
        return tuple(sum(t[c][i] for c in CATEGORIES) for i in range(3))

    def by_sub(self) -> dict:
        out = {}
        for ln in self.lines:
            k = (ln.category, ln.sub)
            v = out.setdefault(k, [0.0, 0.0, 0.0])
            v[0] += ln.low
            v[1] += ln.mid
            v[2] += ln.high
        return {k: tuple(v) for k, v in out.items()}

    @property
    def tested(self) -> float:
        return float(self.activity.get("tested", 0.0))

    @property
    def forests(self) -> float:
        return float(self.activity.get("forests", self.tested))

    def per_tested(self, include_capital: bool = True) -> dict:
        n = max(self.tested, 1e-9)
        return {c: tuple(x / n for x in v) for c, v in self.totals(include_capital).items()}

    def labor_table(self) -> dict:
        """{role: {task: (hours, low, mid, high)}}."""
        out = {}
        for ln in self.lines:
            if ln.category != "labor":
                continue
            r = out.setdefault(ln.role, {})
            v = r.setdefault(ln.task, [0.0, 0.0, 0.0, 0.0])
            v[0] += ln.hours
            v[1] += ln.low
            v[2] += ln.mid
            v[3] += ln.high
        return {r: {t: tuple(v) for t, v in d.items()} for r, d in out.items()}

    def hours(self, role: str) -> float:
        return sum(v[0] for v in self.labor_table().get(role, {}).values())

    def gra_fte(self) -> float:
        return gra_fte(self.hours("gra")) * YEAR_D / max(self.days, 1e-9)

    def undergrad_hours(self) -> float:
        return self.hours("undergrad")

    def to_dict(self) -> dict:
        tot = self.totals()
        return dict(
            arm=self.arm, days=self.days, activity=self.activity, meta=self.meta,
            totals={c: [round(x, 2) for x in v] for c, v in tot.items()},
            total=[round(x, 2) for x in self.total()],
            total_without_capital=[round(x, 2) for x in self.total(False)],
            per_tested={c: [round(x, 3) for x in v] for c, v in self.per_tested().items()},
            per_tested_total=[round(x / max(self.tested, 1e-9), 3) for x in self.total()],
            labor={r: {t: [round(x, 2) for x in v] for t, v in d.items()} for r, d in self.labor_table().items()},
            gra_fte=round(self.gra_fte(), 3), undergrad_hours=round(self.undergrad_hours(), 1),
            lines=[dict(category=ln.category, sub=ln.sub, item=ln.item, qty=round(ln.qty, 4), unit=ln.unit,
                        low=round(ln.low, 2), mid=round(ln.mid, 2), high=round(ln.high, 2), keys=list(ln.keys),
                        role=ln.role, task=ln.task, hours=round(ln.hours, 2), note=ln.note) for ln in self.lines])


def _uc(key: str, scale: float = 1.0) -> tuple:
    return tuple(p(key, w) * scale for w in WHICH)


# ------------------------------------------------------------------------------------------------------- activity
def ops_scenario(name: str = "hotel 72, unattended") -> dict | None:
    """One scenario of the operations model (operations/out/results.json): the simulated year's counts."""
    if not OPS.exists():
        return None
    return json.load(open(OPS))["scenarios"].get(name)


# the operations model's person-hours by step, assigned to a role, a task and what drives the hours (each run, or
# the calendar). First matching rule wins; the steps' skills are in operations/data/manual_steps.csv.
STEP_RULES = [
    ("carrier prep", "undergrad", "loading", "run"),
    ("coupon making", "undergrad", "substrate_prep", "run"),
    ("coupon prep", "undergrad", "substrate_prep", "run"),
    ("restock the hotel", "undergrad", "loading", "run"),
    ("data review", "gra", "data_review", "year"),
    ("gas cylinder change", "staff", "stocking", "run"),
    ("inventory", "undergrad", "stocking", "year"),
    ("waste", "undergrad", "stocking", "year"),
    ("morning check", "undergrad", "maintenance", "year"),
    ("software update", "gra", "maintenance", "year"),
    ("quartz preheat tube", "undergrad", "maintenance", "run"),
    ("viewport", "undergrad", "maintenance", "run"),
    ("sample carriers", "undergrad", "maintenance", "run"),
    ("punch tips", "undergrad", "maintenance", "run"),
    ("thermocouple replacement", "staff", "maintenance", "run"),
    ("repair:", "staff", "maintenance", "run"),
    ("bump test", "staff", "maintenance", "year"),
    ("calibration", "staff", "maintenance", "year"),
    ("recalibration", "staff", "maintenance", "year"),
    ("drift check", "staff", "maintenance", "year"),
    ("safety controller", "staff", "maintenance", "year"),
    ("substrate heater", "staff", "maintenance", "year"),
    ("e-stops", "staff", "maintenance", "year"),
    ("closing time", "staff", "maintenance", "year"),
    ("exhaust flow", "staff", "maintenance", "year"),
    ("over-temperature", "staff", "maintenance", "year"),
    ("face velocity", "staff", "maintenance", "year"),
    ("gas cabinet", "staff", "maintenance", "year"),
    ("hygrometer", "staff", "maintenance", "year"),
    ("sensor", "staff", "maintenance", "year"),
    ("maintenance:", "undergrad", "maintenance", "year"),
]
DATA_REVIEW_DECISION_SHARE = (1 / 3, "assumed: of H02's 30 min a staffed morning, 10 min decide (approve or edit the "
                                     "queued campaign) and 20 min review the runs")
# steps the operations model lists but does not simulate (operations/model/report.py NOT_SIMULATED): H21 training,
# H22 outside users' first campaigns, H23 the EHS walk-through
NOT_SIMULATED = [("training (H21)", "undergrad", "training", 16.0), ("training (H21)", "gra", "training", 16.0),
                 ("outside users' first campaigns (H22)", "gra", "decisions", 48.0),
                 ("EHS walk-through (H23)", "staff", "maintenance", 8.0)]
NOT_SIMULATED_SRC = ("operations/README.md 'People' table: training 32 h a year (everyone; split here half undergraduate, "
                     "half GRA), outside users 48 h (researcher); H23 at 8 h is this file's assumption")
PI_DECISIONS_H_WEEK = (1.0, 0.5, 2.0, "assumed: the PI reviews the week's campaigns and approves the next envelope, "
                                      "about an hour a week (range half to two hours), 50 weeks")
SHOP_H_YEAR = {"autonomous": (20.0, 10.0, 40.0, "assumed: replacement custom parts and fixture repairs (hotel plates, "
                                                "pod fingers, indenter fixtures) at the shop; ping E's CAM work sizes "
                                                "the build, not upkeep"),
               "conventional": (8.0, 4.0, 16.0, "assumed: sample holders and furnace fittings")}


def _rule(step: str):
    s = step.lower()
    for key, role, task, drive in STEP_RULES:
        if key in s:
            return role, task, drive
    return "undergrad", "maintenance", "year"


def ops_labor(scenario: dict) -> list:
    """[(step, role, task, drive, hours)] for the operations year, with H02 split into review and decisions."""
    rows = []
    for step, h in scenario["person_h"].items():
        role, task, drive = _rule(step)
        if task == "data_review":
            d = DATA_REVIEW_DECISION_SHARE[0]
            rows.append((step + " (review)", role, "data_review", drive, h * (1 - d)))
            rows.append((step + " (decide)", role, "decisions", drive, h * d))
        else:
            rows.append((step, role, task, drive, h))
    return rows


@dataclass
class Activity:
    """What a lab did in a period. Every count is for the period (``days`` long)."""
    arm: str
    days: float = YEAR_D
    runs: float = 0.0                 # growth runs started (each uses a coupon)
    forests: float = 0.0              # runs that gave a forest
    tested: float = 0.0               # forests with a mechanical test
    route: str = "cleanroom"          # coupons: 'cleanroom' (people, BYU IML), 'evaporator' (in-cell), 'bought'
    gas_sl: dict = field(default_factory=dict)       # standard liters by gas: C2H4, H2, Ar, He, O2Ar, purge
    kwh: float = 0.0
    op_h: float = 0.0                 # hours the cell ran (cooling water)
    labor: list = field(default_factory=list)        # [(item, role, task, hours)]
    parts: dict = field(default_factory=dict)        # maintenance task (MT-, P-) or failure mode (F) id -> count
    carriers_worn: float = 0.0        # quartz carriers retired by wear (breakage is failure mode F16, in parts)
    mfc_recals: float = 0.0           # MFC units recalibrated outside task MT-07 (the conventional furnaces)
    sem_h: float = 0.0                # core-facility SEM hours (conventional heights, autonomous spot checks)
    indent_h: float = 0.0             # shared-instrument indentation hours (conventional)
    indentations: float = 0.0         # mechanical tests run (the punch wears per test); 0 means one a tested forest
    substrate: dict = field(default_factory=dict)    # the facility's coupon ledger; empty: derived from runs
    cylinders_on_site: float = 0.0    # average cylinders on site (rental)
    pi_included: bool = False         # the PI's hours are already in labor (the facility model)
    cells: int = 1                    # growth cells (each has its own growth and in-situ modules)
    indenters: int = 1                # indenter stations (mechanical module)
    notes: list = field(default_factory=list)

    def as_dict(self) -> dict:
        d = dict(self.__dict__)
        d["labor"] = [list(x) for x in self.labor]
        return d


_PARTS: dict = {}


def part_table() -> dict:
    """Every maintenance task (MT-, P-) and failure mode (F) of the operations model: its part (and outside
    service) price range in USD, its name, and whether it is driven by the work done ('run': runs, transfers,
    operating hours) or by the calendar ('cal')."""
    if _PARTS:
        return _PARTS
    sys.path.insert(0, str(ROOT / "operations" / "model"))
    try:
        import params as OP   # operations/model/params.py
        P = OP.load()
    finally:
        sys.path.pop(0)
    for m in P["maintenance"]:
        _PARTS[m["id"]] = dict(usd=tuple(m["parts_usd"]), name=m["task"], kind="maint",
                               drive="cal" if m["basis"] == "days" else "run")
    for f in P["faults"]:
        _PARTS[f["id"]] = dict(usd=tuple(f["parts_usd"]), name=f["name"], kind="fault",
                               drive="cal" if f["basis"] == "cal_hours" else "run")
    return _PARTS


# The parts of these tasks are the consumables and calibrations the request names, so they are itemized under
# those (with this repo's prices) rather than lumped into maintenance parts: id -> (category, subcategory, label,
# (price key, units a task) or None for the operations model's own range). The rest of the MT- and P- tasks are
# running / maintenance_parts and the F modes running / spares, each at the operations model's range.
PART_LINE = {
    "MT-02": ("consumables", "orings_gaskets", "KF and ISO centering rings, the yearly set", None),
    "MT-03": ("consumables", "filters", "inline gas filters, 7 um, the set of five", ("filter_inline", 5.0)),
    "MT-15": ("consumables", "orings_gaskets", "4.5 in. CF copper gasket, one a viewport swap", ("cf_gasket_450_pack", 0.1)),
    "MT-19": ("consumables", "orings_gaskets", "4.5 in. CF copper gasket, one a heater service", ("cf_gasket_450_pack", 0.1)),
    "MT-16": ("consumables", "orings_gaskets", "2.75 in. CF annealed gaskets, two a window swap", ("cf_gasket_275_pack", 0.4)),
    "MT-13": ("consumables", "quartz", "preheat tube swaps: one tube in ten retired, and the coupling O-ring",
              ("quartz_preheat_tube", 0.1)),
    "MT-07": ("running", "calibration", "MFC recalibration, six units a visit", ("cal_mfc", 6.0)),
    "MT-08": ("running", "calibration", "hygrometer calibration", None),
    "MT-56": ("running", "calibration", "torque screwdriver and wrench calibration", None),
    "MT-57": ("running", "calibration", "thermocouple calibrator certificate", None),
    "F16": ("consumables", "quartz", "carriers broken at a transfer", ("quartz_carrier", 1.0)),
}


def _ops_parts(scenario: dict) -> dict:
    """Counts of every maintenance task and of every failure that used a part in the operations year. Failures
    are counted as operations/model/costs.py priced them (dollars over the range's middle)."""
    T = part_table()
    n = {k: float(v) for k, v in scenario.get("maintenance", {}).items()}
    for key, usd in scenario["parts_usd"].items():
        if key.startswith("maint:"):
            continue
        lo, hi = T[key]["usd"]
        if lo + hi > 0:
            n[key] = usd / ((lo + hi) / 2)
    return n


def _add_parts(L, a: "Activity") -> None:
    """One line for each task or failure mode with a priced part (PART_LINE for the itemized ones)."""
    T = part_table()
    for pid, cnt in sorted(a.parts.items()):
        if cnt <= 0 or pid not in T:
            continue
        t = T[pid]
        lo, hi = t["usd"]
        if pid in PART_LINE:
            cat, sub, label, spec = PART_LINE[pid]
            if spec:
                key, k = spec
                uc = _uc(key, k)
                if pid == "MT-13":       # the coupling O-ring, at the operations model's range
                    uc = (uc[0] + lo, uc[1] + (lo + hi) / 2, uc[2] + hi)
                L.add(cat, sub, f"{label} ({pid}): {cnt:,.1f}", cnt, "task" if t["kind"] == "maint" else "event",
                      uc, (key,), f"operations task {pid}; count from the simulated year")
                continue
        else:
            if lo + hi <= 0:
                continue
            cat, sub = ("running", "maintenance_parts") if t["kind"] == "maint" else ("running", "spares")
            label = t["name"].split(" (MT-")[0]
        L.add(cat, sub, f"{label} ({pid}): {cnt:,.1f}", cnt, "task" if t["kind"] == "maint" else "event",
              (lo, (lo + hi) / 2, hi), (), "operations/data/maintenance_ops.csv, tools/maintenance.csv and "
              "operations/data/failure_modes.csv (parts and outside services a task)")


CARRIER_WEAR = (0.05 * 146 / 5752.0, "5 % of the 146-carrier set retired a year (operations K09) at the operations "
                "model's 5,752 runs a year: one carrier per 788 uses (assumed); breakage is failure mode F16")


def autonomous_activity(route: str = "cleanroom", scenario: dict | None = None, recipe_gas: dict | None = None) -> Activity:
    """A steady year of the autonomous cell from the operations model (72-pocket hotel, nights and weekends
    unattended): runs, forests, tests, gas, energy, person-hours and parts. ``route`` 'evaporator' uses its
    in-cell evaporator scenario. ``recipe_gas`` (standard liters a run by gas) replaces the per-run gas of the
    operations model's baseline recipe, for a campaign whose recipes differ (twin/ECON.md)."""
    name = "hotel 72, unattended, in-cell evaporator" if route == "evaporator" else "hotel 72, unattended"
    sc = scenario or ops_scenario(name)
    if sc is None:
        raise FileNotFoundError(f"{OPS} (the operations model's results) is needed for the autonomous defaults")
    runs = sc["runs_started"]["mean"]
    tested = sc["forests_tested"]["mean"]
    g = sc["gas_L"]
    ar_proc = 4.0 * runs          # the growth step's inert balance (10 min at 0.4 slm, operations/model/params.py)
    gas = {"C2H4": g.get("ethylene", 0.0), "H2": g.get("hydrogen", 0.0), "Ar": ar_proc,
           "purge": g.get("argon", 0.0) - ar_proc, "He": 0.0, "O2Ar": 0.0}
    if recipe_gas:
        gas = {k: recipe_gas.get(k, 0.0) * runs for k in ("C2H4", "H2", "Ar", "He", "O2Ar", "purge")}
    P = _ops_energy()
    kwh = sc["op_h"] * P[0] + (sc["year_h"] - sc["op_h"]) * P[1]
    labor = [(s, r, t, h) for (s, r, t, d, h) in ops_labor(sc)]
    labor += [(i, r, t, h) for (i, r, t, h) in NOT_SIMULATED]
    scale = YEAR_D / (sc["year_h"] / 24.0)          # the operations year is 2028 (366 days)
    parts = {k: v * scale for k, v in _ops_parts(sc).items()}
    a = Activity("autonomous", YEAR_D, runs * scale, sc["runs_completed"]["mean"] * scale, tested * scale, route,
                 {k: v * scale for k, v in gas.items()}, kwh * scale, sc["op_h"] * scale,
                 [(i, r, t, h * scale) for (i, r, t, h) in labor], parts=parts,
                 carriers_worn=CARRIER_WEAR[0] * runs * scale, sem_h=0.0, indent_h=0.0,
                 cylinders_on_site=7.0 + (2.0 if gas.get("He", 0.0) > 0 else 0.0))
    a.notes += [f"operations/out/results.json scenario '{name}' (mean of {sc['n']} simulated years), scaled from "
                f"366 to 365 days", "carriers worn: " + CARRIER_WEAR[1], "cylinders on site: operations K05's seven, plus a helium cylinder and its spare when the "
                "campaign uses helium"]
    return a


def _ops_energy() -> tuple:
    """(kW while running, kW idle): simulation/power-utilities (run 5) as the operations model reads it."""
    try:
        import yaml
        P = yaml.safe_load(open(ROOT / "operations" / "data" / "params.yaml"))
        return float(P["energy"]["power_kw_running"]), float(P["energy"]["power_kw_idle"])
    except Exception:   # noqa: BLE001
        return 1.20, 0.60


# The conventional lab: Rob Davis's group's hot-wall practice, by hand. Each value: (mid, low, high, source).
CONV = dict(
    runs_per_day_max=(3.0, 2.0, 4.0, "Oliver et al. 2013 (Rev. Sci. Instrum. 84, 115105; design/growth/analysis/out/"
                                     "sizing.md): 2-4 runs a workday by hand"),
    staffed_days=(248.0, 248.0, 248.0, "operations/model/staffing.py: 248 staffed days in 2028 (BYU holidays)"),
    grow_hands_on_min=(60.0, 45.0, 90.0, "assumed: load the coupon, purge, start the ramp, switch gases at "
                                          "temperature, start the cool, unload; the furnace's hold and cool run "
                                          "unattended"),
    height_min=(20.0, 10.0, 30.0, "assumed: cleave and mount a cross section for the SEM, or an optical side view"),
    sem_h_per_forest=(0.25, 0.15, 0.5, "assumed: SEM time per forest at BYU's Electron Microscopy Facility, imaged "
                                        "in sessions of several forests"),
    indent_min=(60.0, 45.0, 90.0, "assumed: mount, align and run a flat-punch compression series, reduce the data "
                                   "(the at-line indenter does this unattended in the autonomous lab)"),
    indent_instrument_h=(0.75, 0.5, 1.0, "assumed: instrument hours per tested forest on a shared indenter"),
    review_min=(15.0, 10.0, 30.0, "assumed: log the run, read the height and the test, update the plan"),
    decide_h_week=(1.0, 0.5, 2.0, "assumed: the GRA plans the next week's recipes (the group meeting is not counted)"),
    tested_frac=(0.5, 0.3, 0.8, "assumed: share of grown forests that get a mechanical test by hand"),
    furnace_kwh_run=(1.5, 1.0, 2.5, "assumed: a 1.2 kW 1 in. tube furnace (BOM G1 rating) ramped to 750 C, held, "
                                      "cooled with the lid closed: about 1.5 kWh a run"),
    hood_cfm_share=(250.0, 100.0, 500.0, "assumed: the share of a fume hood's exhaust the furnace's vent and work use"),
    maint_h_week=(1.0, 0.5, 2.0, "assumed: bake out the tube, check fittings, clean (undergraduate)"),
    stock_h_week=(0.5, 0.25, 1.0, "assumed: supplies and gas orders; cylinder changes are counted per cylinder"),
)
CONV_GAS = {   # standard liters a run, the group's hot-wall recipe (design/growth/analysis/out/sizing.md S1)
    "H2": (14.5, 13.7, 15.5, "Hutchison 2008 (BYU): 500 sccm H2 for a 25 min ramp to 750 C; growth 6 min (Wood "
                             "2011) at 500 sccm (Hutchison) or 193 sccm (Wood)"),
    "C2H4": (2.5, 0.8, 4.2, "700 sccm (Hutchison 2008) or 129 sccm (Wood 2011) for 6 min"),
    "purge": (26.0, 18.0, 37.0, "assumed: 5 min of Ar at 1,000 sccm before the ramp, then Ar 350 sccm while cooling to "
                                "200 C (Hutchison 2008) for 40-90 min"),
}


def _c(key: str, i: int = 0) -> float:
    return CONV[key][i]


def conventional_activity(gra_h_week: float = 20.0, ugrad_h_week: float = 10.0, which: int = 0,
                          n_tested: float | None = None) -> Activity:
    """A steady year of the conventional lab.

    Sized by its people (default): the undergraduate grows forests by hand, measures their heights and makes the
    coupons; the GRA runs the mechanical tests, reviews each run and plans the next recipes. Each person's hours a
    week cap the forests a year; so does the furnace (runs a workday x staffed days). The tightest cap sets the year.
    Sized by its output (``n_tested``): the people and furnaces it takes to test that many forests a year by hand;
    the hours then exceed one person's and are reported as GRA FTE-equivalents and undergraduate hours.
    ``which`` picks the CONV values: 0 middle, 1 low, 2 high."""
    i = which
    days = _c("staffed_days", i)
    weeks = days / 5.0
    f_test = _c("tested_frac", i)
    coupon_min = 150.0 / 48.0         # operations' H05: 150 person-min a batch of 48 coupons (cleanroom route)
    ug_min_per_forest = (_c("grow_hands_on_min", i) + coupon_min) / 0.97 + _c("height_min", i)
    gra_min_per_forest = f_test * _c("indent_min", i) + _c("review_min", i)
    ug_week = _c("maint_h_week", i) + _c("stock_h_week", i)
    gra_week = _c("decide_h_week", i)
    furnaces = 1
    ug_avail = max(ugrad_h_week - ug_week, 0.0) * weeks * 60.0        # minutes a year for forest work
    gra_avail = max(gra_h_week - gra_week, 0.0) * weeks * 60.0
    if n_tested is None:
        # the GRA's own tasks come first from the GRA's hours; the rest of the GRA's hours and all the
        # undergraduate's go to growing (the GRA grows when the undergraduate's hours run out)
        f_pool = (ug_avail + gra_avail) / (ug_min_per_forest + gra_min_per_forest)
        f_gra = gra_avail / gra_min_per_forest
        f_furn = _c("runs_per_day_max", i) * days * 0.97
        forests = min(f_pool, f_gra, f_furn)
        bind = {f_pool: "people's hours", f_gra: "GRA hours", f_furn: "the furnace"}[forests]
        note = (f"people-limited year: {gra_h_week:g} GRA and {ugrad_h_week:g} undergraduate hours a week give "
                f"{f_pool:,.0f} forests; the furnace {f_furn:,.0f}; {bind} binds")
        grow_ug_share = min(1.0, ug_avail / max(ug_min_per_forest * forests, 1e-9))
    else:
        forests = n_tested / f_test
        furnaces = max(1, math.ceil(forests / 0.97 / (_c("runs_per_day_max", i) * days)))
        note = (f"output-sized year: {n_tested:,.0f} tested forests by hand take {forests:,.0f} grown forests and "
                f"{furnaces} furnace(s) at {_c('runs_per_day_max', i):g} runs a workday")
        grow_ug_share = 1.0
    runs = forests / 0.97             # a few runs give no usable forest (assumed 3 %)
    tested = forests * f_test
    gas = {k: v[i] * runs for k, v in CONV_GAS.items()}
    gas.update(Ar=0.0, He=0.0, O2Ar=0.0)
    grow_h = runs * _c("grow_hands_on_min", i) / 60.0
    height_h = forests * _c("height_min", i) / 60.0
    coupon_h = runs * coupon_min / 60.0
    u = grow_ug_share
    labor = [
        ("grow a forest by hand (load, purge, ramp, gas switch, cool, unload)", "undergrad", "hands_on", u * grow_h),
        ("measure height (SEM cross section or optical)", "undergrad", "hands_on", u * height_h),
        ("make catalyst coupons in BYU's cleanroom (H05)", "undergrad", "substrate_prep", u * coupon_h),
        ("grow a forest by hand (GRA's share)", "gra", "hands_on", (1 - u) * grow_h),
        ("measure height (GRA's share)", "gra", "hands_on", (1 - u) * height_h),
        ("make catalyst coupons (GRA's share)", "gra", "substrate_prep", (1 - u) * coupon_h),
        ("furnace and gas-line upkeep", "undergrad", "maintenance", _c("maint_h_week", i) * weeks * furnaces),
        ("supplies and gas orders", "undergrad", "stocking", _c("stock_h_week", i) * weeks),
        ("mechanical test by hand", "gra", "hands_on", tested * _c("indent_min", i) / 60.0),
        ("log and review each run", "gra", "data_review", forests * _c("review_min", i) / 60.0),
        ("plan the next recipes", "gra", "decisions", _c("decide_h_week", i) * weeks),
        ("training (H21)", "gra", "training", 16.0),
        ("training (H21)", "undergrad", "training", 16.0),
    ]
    # cylinder changes by a trained person, about an hour each (operations H06: 45-75 min)
    cyl = sum(gas[g] * S.ITEMS[k].per for g, k in (("H2", "cyl_h2"), ("C2H4", "cyl_c2h4")))
    cyl += (gas["purge"] + gas["Ar"]) * S.ITEMS["cyl_ar"].per
    labor.append(("gas cylinder changes (H06)", "staff", "stocking", cyl * 1.0))
    a = Activity("conventional", YEAR_D, runs, forests, tested, "cleanroom", gas,
                 runs * _c("furnace_kwh_run", i), runs * 2.0, labor, sem_h=forests * _c("sem_h_per_forest", i),
                 indent_h=tested * _c("indent_instrument_h", i), mfc_recals=3.0 * furnaces,
                 cylinders_on_site=4.0 * furnaces, carriers_worn=0.0)
    a.notes += [note, "conventional assumptions: twin/econ.py CONV and CONV_GAS (each with its source or 'assumed')"]
    a.furnaces = furnaces
    return a


def conventional_for(n_tested: float, which: int = 0) -> Activity:
    """The conventional lab sized to test ``n_tested`` forests a year by hand (the equal-output comparison)."""
    return conventional_activity(which=which, n_tested=n_tested)


def activity(arm: str, **kw) -> Activity:
    return autonomous_activity(**kw) if arm == "autonomous" else conventional_activity(**kw)


# ------------------------------------------------------------------------------- the facility's ledger (child 1)
# twin/INTERFACES.md section 5 (child 1, version 0.2): per-day sums of flat ``group.item`` keys, read through
# ``Facility.summary()["windows"]["<y>y"]["use"]`` (cumulative from day 0 to year y).
INTERFACES = "0.2"
H_YEAR = 365.25 * 24.0
SKILL_ROLE = {"operator": "undergrad", "operator (cleanroom trained)": "undergrad", "trained operator (gas)": "staff",
              "technician": "staff", "technician (vendor service)": "vendor", "researcher": "gra", "PI": "pi"}
SKILL_ROLE_SRC = "operations/data/labor_rates.csv (the skill's role and rate)"
CAT_TASK = {"stock": "stocking", "load": "loading", "prep": "substrate_prep", "maintain": "maintenance",
            "repair": "repair", "review": "data_review", "decide": "decisions", "handson": "hands_on",
            "training": "training"}
# Which skill does which kind of step in the facility model (its _ptask calls): the pattern for the proportional
# fit used only when neither the ledger nor an event record splits the minutes by skill and category.
SKILL_CATS = {"operator": ("stock", "load", "maintain", "repair", "review", "prep"),
              "operator (cleanroom trained)": ("prep",),
              "trained operator (gas)": ("maintain", "repair"),
              "technician": ("maintain", "repair"),
              "technician (vendor service)": ("maintain", "repair"),
              "researcher": ("decide", "maintain", "repair", "review", "handson"),
              "PI": ("decide",)}
STANDBY_SRC = ("the facility ledger's energy is the runs, self-tests, indenter, SEM and evaporator; the cell's "
               "standby draw while ready and not running (operations' power_kw_idle) is added here")


def _years_of(window: str | None) -> float:
    return 0.0 if not window else float(window.rstrip("y"))


def _ipf(skill_h: dict, cat_h: dict, iters: int = 200) -> dict:
    """Fit hours by (skill, category) to row totals ``skill_h`` and column totals ``cat_h`` (iterative
    proportional fitting from SKILL_CATS' pattern). Columns come out exact; rows as close as the pattern allows."""
    skills = [k for k, v in skill_h.items() if v > 0]
    cats = [k for k, v in cat_h.items() if v > 0]
    if not skills or not cats:
        return {}
    M = np.array([[1.0 if c in SKILL_CATS.get(s, ()) else 0.0 for c in cats] for s in skills])
    for j in range(len(cats)):
        if M[:, j].sum() == 0:
            M[:, j] = 1.0
    col = np.array([cat_h[c] for c in cats])
    row = np.array([skill_h[s] for s in skills], float)
    row = row / row.sum() * col.sum()
    for _ in range(iters):
        M *= (row / np.maximum(M.sum(1), 1e-12))[:, None]
        M *= (col / np.maximum(M.sum(0), 1e-12))[None, :]
    return {(s, c): float(M[i, j]) for i, s in enumerate(skills) for j, c in enumerate(cats) if M[i, j] > 1e-9}


def person_hours(summary: dict, window: str = "1y", since: str | None = None, events: list | None = None) -> tuple:
    """Person-hours by (skill, category) in a window of the facility's run, and how they were found:
    'ledger' (``person_min_by.<skill>|<category>`` keys, if the facility adds them), 'events' (the event record,
    ``record_events=True``), or 'fit' (the summary's hours by skill, for the whole run, fitted to the window's
    minutes by category)."""
    w1 = summary["windows"][window]
    w0 = summary["windows"][since] if since else None
    use = {k: v - (w0["use"].get(k, 0.0) if w0 else 0.0) for k, v in w1["use"].items()}
    by = {k[len("person_min_by."):]: v for k, v in use.items() if k.startswith("person_min_by.")}
    if by:
        out = {}
        for k, v in by.items():
            sk, _, c = k.replace("/", "|").rpartition("|")
            out[(sk, c)] = out.get((sk, c), 0.0) + v / 60.0
        return out, "ledger"
    if events is not None:
        d0, d1 = int(_years_of(since) * H_YEAR // 24), math.ceil(_years_of(window) * H_YEAR / 24)
        out = {}
        for e in events:
            if e.get("station") != "person" or not (d0 <= int(e["t0_h"] // 24) < d1):
                continue
            ps = e.get("person") or {}
            key = (ps.get("skill"), ps.get("task"))
            out[key] = out.get(key, 0.0) + float(ps.get("minutes", 0.0)) / 60.0
        return out, "events"
    cats = {k[len("person_min."):]: v / 60.0 for k, v in use.items() if k.startswith("person_min.") and v > 0}
    return _ipf(summary.get("person_h_skill") or {}, cats), "fit"


def facility_activity(summary: dict, window: str = "1y", since: str | None = None, events: list | None = None,
                      arm: str | None = None) -> Activity:
    """What the facility did between window ``since`` (None: day 0) and window ``window`` ('1y', '2y', '5y', '10y'),
    as an Activity for build(). ``summary`` is ``Facility.summary()`` (or campaign.run_one's first return), JSON or
    not; ``events`` (optional) the facility's event list, for the exact person-hours by skill and task."""
    if str(summary.get("interfaces", INTERFACES)) != INTERFACES:
        raise ValueError(f"facility summary is INTERFACES {summary.get('interfaces')}; this econ reads {INTERFACES}")
    W = summary["windows"]
    w1, w0 = W[window], (W[since] if since else None)
    y0, y1 = _years_of(since), _years_of(window)
    t0_h, t1_h = y0 * H_YEAR, y1 * H_YEAR
    days = (y1 - y0) * 365.25

    def delta(sub):
        return {k: float(v) - (float(w0.get(sub, {}).get(k, 0.0)) if w0 else 0.0) for k, v in w1.get(sub, {}).items()}

    use, counts, busy = delta("use"), delta("counts"), delta("busy_h")
    cfg = summary.get("config", {})
    arm = arm or ("conventional" if cfg.get("kind") == "conventional" else "autonomous")
    tested = w1["forests_tested"] - (w0["forests_tested"] if w0 else 0)
    grown = w1["forests_grown"] - (w0["forests_grown"] if w0 else 0)
    runs = use.get("carrier", 0.0) or float(w1.get("results", 0) - (w0.get("results", 0) if w0 else 0))
    evap = use.get("coupons.made_evaporator", 0.0) > use.get("coupons.made_cleanroom", 0.0)
    route = "evaporator" if evap else "cleanroom"
    gas = {"Ar_all": use.get("gas_sL.Ar", 0.0), "H2": use.get("gas_sL.H2", 0.0),
           "C2H4": use.get("gas_sL.C2H4", 0.0), "He": use.get("gas_sL.He", 0.0)}
    kwh = use.get("energy_kWh", 0.0)
    notes = [f"facility summary (INTERFACES {INTERFACES}), case '{summary.get('case', '?')}', seed "
             f"{summary.get('seed', '?')}, window {since or '0'} to {window}"]
    if arm == "autonomous":
        ready_h = float(summary.get("ready_day", 0.0)) * 24.0
        open_h = max(0.0, t1_h - max(t0_h, ready_h)) * float(cfg.get("n_cells", 1))
        standby_h = max(0.0, open_h - busy.get("growth", 0.0))
        kwh += standby_h * _ops_energy()[1]
        notes.append(f"standby: {standby_h:,.0f} cell-hours at {_ops_energy()[1]} kW; " + STANDBY_SRC)
    cross, how = person_hours(summary, window, since, events)
    labor = [(f"{sk}: {c} (facility model, {how})", SKILL_ROLE.get(sk, "staff"), CAT_TASK.get(c, c), h)
             for (sk, c), h in sorted(cross.items(), key=lambda kv: (str(kv[0][0]), str(kv[0][1])))]
    f = days / YEAR_D
    if not any(c == "training" for (_, c) in cross):
        labor += [(i + ", not in the facility model", r, t, h * f) for (i, r, t, h) in NOT_SIMULATED
                  if t == "training"]
    parts = {k[len("parts."):]: v for k, v in use.items() if k.startswith("parts.") and v > 0}
    if counts.get("fault.F16", 0.0) > 0:
        parts.setdefault("F16", counts["fault.F16"])
    sub = dict(wafers=use.get("wafers", 0.0),
               coupons_made=use.get("coupons_produced.cleanroom", 0.0) + use.get("coupons_produced.bare", 0.0))
    if evap:
        sub["batches"] = use.get("coupons.made_evaporator_witness", 0.0)    # one witness a batch
    else:
        sub["evap_h"] = use.get("cleanroom_evaporator_h", 0.0)
    he = gas["He"] > 0
    cyl_site = (7.0 + (2.0 if he else 0.0)) if arm == "autonomous" else (3.0 + (1.0 if he else 0.0))
    a = Activity(arm, days, runs, grown, tested, route, gas, kwh, busy.get("growth", busy.get("furnace", 0.0)), labor,
                 parts=parts, carriers_worn=CARRIER_WEAR[0] * use.get("carrier", 0.0),
                 mfc_recals=3.0 * f if arm != "autonomous" else 0.0, indent_h=use.get("core_indenter_h", 0.0),
                 sem_h=use.get("core_sem_h", 0.0),
                 indentations=use.get("indenter_tip", 0.0), substrate=sub, cylinders_on_site=cyl_site,
                 pi_included=any(sk == "PI" for (sk, _) in cross), cells=int(cfg.get("n_cells", 1)),
                 indenters=int(cfg.get("indenter_units", 1)))
    a.notes += notes + [f"person-hours by skill and task: {how}", "carriers worn: " + CARRIER_WEAR[1]]
    a.cylinder_changes = {k[len("cylinders."):]: v for k, v in use.items() if k.startswith("cylinders.")}
    return a


def from_facility(summary: dict, window: str = "1y", since: str | None = None, events: list | None = None,
                  arm: str | None = None, route: str | None = None, capital: bool = True, **kw) -> Ledger:
    """Cost a window of the facility's run, line by line in the four categories. ``route`` 'bought' prices the
    same coupons as bought coated instead of made (the buy-versus-make comparison)."""
    a = facility_activity(summary, window, since, events, arm)
    if route:
        a.route = route
    L = build(a, capital=capital, frac_capital=a.days / YEAR_D, **kw)
    L.meta.update(window=window, since=since or "0", case=summary.get("case"), seed=summary.get("seed"),
                  ready_day=summary.get("ready_day"))
    return L


def facility_years(summary: dict, events: list | None = None, **kw) -> list:
    """One Ledger a year from the facility's windows: year 1 = 0-1y, year 2 = 1y-2y, years 3-5 each a third of
    2y-5y, years 6-10 each a fifth of 5y-10y (the summary keeps those windows only)."""
    have = sorted((_years_of(k), k) for k in summary["windows"])
    out, prev = [], None
    for y, k in have:
        L = from_facility(summary, k, prev, events, **kw)
        n = int(round(y - _years_of(prev)))
        for i in range(n):
            Li = L if n == 1 else _divide(L, n)
            Li.meta.update(year=int(round(_years_of(prev))) + i + 1, from_window=f"{prev or '0'}-{k}")
            out.append(Li)
        prev = k
    return out


def _divide(L: "Ledger", n: int) -> "Ledger":
    import copy
    M = copy.deepcopy(L)
    for ln in M.lines:
        ln.qty /= n
        ln.low /= n
        ln.mid /= n
        ln.high /= n
        if ln.hours:
            ln.hours /= n
    M.activity = {k: (v / n if isinstance(v, (int, float)) else v) for k, v in M.activity.items()}
    M.days = L.days / n
    return M


def cost_by_year(summaries: list, events: list | None = None, **kw) -> dict:
    """Mean and 10th-90th percentile over seeds of each year's cost by category (middle prices), tested forests
    and cost per tested forest: {year: {category or 'total' or 'tested' or 'per_tested': (mean, p10, p90)}}."""
    per = [facility_years(s, None, **kw) for s in summaries]
    out = {}
    for y in range(1, max(len(x) for x in per) + 1):
        rows = []
        for Ys in per:
            if len(Ys) >= y:
                L = Ys[y - 1]
                t = L.totals()
                r = {c: t[c][1] for c in CATEGORIES}
                r["total"] = sum(r.values())
                r["tested"] = L.tested
                r["per_tested"] = r["total"] / max(L.tested, 1e-9)
                rows.append(r)
        out[y] = {k: (float(np.mean([r[k] for r in rows])), float(np.percentile([r[k] for r in rows], 10)),
                      float(np.percentile([r[k] for r in rows], 90))) for k in rows[0]}
    return out


# ------------------------------------------------------------------------------- cost of one run (for policies)
VARIABLE_SUBS = ("gas_", "substrates_bought", "substrates_made", "catalyst_sources", "indenter_tips", "lab_supplies",
                 "electricity", "gas_fees", "quartz_wear")   # what run_cost prices per run; the rest is in its time cost


def unit_costs(route: str = "cleanroom", which: str = "value") -> dict:
    """USD for each thing a run uses: a standard liter of each gas, one coupon by route, one carrier use (wear),
    one indentation (punch wear), a kWh, the supplies a forest, and the order fee a liter of gas (by cylinder)."""
    gas = {}
    for g, k in (("H2", "cyl_h2"), ("C2H4", "cyl_c2h4"), ("Ar", "cyl_ar"), ("He", "cyl_he"), ("O2Ar", "cyl_o2ar")):
        it = S.ITEMS[k]
        gas[g] = (p(it.price_key, which) + p("chem_stores_fee", which)) * it.per
    if route == "cleanroom":
        coupon = (p("wafer_100_oxide", which) / 12.0 + 3.0 * p("iml_evaporator_hour", which) / 48.0
                  + p("cleanroom_sources_per_batch", which) / 48.0)
    elif route == "evaporator":
        coupon = (p("wafer_100_bare", which) / 21.0 + p("coupon_cutting", which)
                  + sum(S.ITEMS[k].per * p(S.ITEMS[k].price_key, which) for k in EVAP_ITEMS) / 7.0)
    else:
        coupon = p("coupon_bought_coated", which)
    return dict(gas_per_sl=gas, coupon=coupon, carrier_use=CARRIER_WEAR[0] * p("quartz_carrier", which),
                indentation=S.ITEMS["indenter_tip"].per * p("indenter_tip", which), kwh=p("elec_kwh", which),
                supplies=p("lab_supplies_per_forest", which), sem_core_h=p("emf_sem_hour", which),
                indenter_core_h=p("indenter_recharge_hour", which))


def cell_minute_cost(arm: str = "autonomous", route: str = "cleanroom", which: int = 1) -> float:
    """The fixed cost of a minute of the growth cell's running time: everything in a steady year that does not scale
    with runs (capital, labor, running costs other than electricity and gas fees) over the minutes the cell ran.
    ``which``: 0 low, 1 middle, 2 high prices."""
    a = activity(arm) if arm == "conventional" else autonomous_activity(route)
    L = build(a)
    fixed = sum((ln.low, ln.mid, ln.high)[which] for ln in L.lines if not ln.sub.startswith(VARIABLE_SUBS))
    return fixed / max(a.op_h * 60.0, 1e-9)


_CELL_MIN: dict = {}
CLEANROOM_15MM_PER_WAFER = 21      # design/substrate coupon trade (DEC-201): 15 mm coupons, 21 a 100 mm wafer


# What each fidelity adds a run, by lab: the facility's names (twin/INTERFACES.md section 3). A fidelity a lab does not
# offer maps as the facility maps it: 'insitu' (grow only) is 'final' in the conventional lab and 'final' is 'insitu'
# in the autonomous one; anything else becomes 'indent'. 'height' is accepted for 'insitu'.
FIDELITY_OFFERED = {"autonomous": ("insitu", "indent", "indent_cyclic", "sem"), "conventional": ("final", "indent")}


def fidelity_for(arm: str, fidelity: str) -> str:
    f = {"height": "insitu"}.get(fidelity, fidelity)
    lab = "conventional" if arm == "conventional" else "autonomous"
    if f not in FIDELITY_OFFERED[lab]:
        f = {"insitu": "final", "final": "insitu"}.get(f, "indent")
        if f not in FIDELITY_OFFERED[lab]:
            f = "indent"
    return f


def measurement(arm: str, fidelity: str, which: str = "value") -> dict:
    """What a run's measurement adds at ``fidelity``: punch wear, core-facility hours (USD) and a person's minutes.
    In the autonomous lab the at-line indenter and benchtop SEM are in house (time only); 'indent_cyclic' and 'sem'
    wear the punch as two indentations. In the conventional lab every forest gets an ex-situ height (core SEM) and
    'indent' adds the shared indenter (CONV values, which child 1's facility uses)."""
    f = fidelity_for(arm, fidelity)
    u = unit_costs("cleanroom", which)
    if arm == "conventional":      # the CONV middle values, as child 1's facility uses them
        sem_h = _c("sem_h_per_forest", 0)
        ind_h = _c("indent_instrument_h", 0) if f == "indent" else 0.0
        mins = _c("height_min", 0) + (_c("indent_min", 0) if f == "indent" else 0.0)
        return dict(fidelity=f, usd=sem_h * u["sem_core_h"] + ind_h * u["indenter_core_h"], person_min=mins,
                    core_sem_h=sem_h, core_indenter_h=ind_h)
    wear = {"insitu": 0.0, "indent": 1.0, "indent_cyclic": 2.0, "sem": 2.0}[f]
    return dict(fidelity=f, usd=wear * u["indentation"], person_min=0.0, core_sem_h=0.0, core_indenter_h=0.0)


def run_cost(gas_sl: dict | None = None, cell_min: float | None = None, fidelity: str = "indent",
             route: str = "cleanroom", arm: str = "autonomous", kw_running: float | None = None,
             which: str = "value") -> dict:
    """The cost of one growth run and its measurement, in USD, for a cost-aware policy (child 4).

    ``gas_sl``: standard liters by gas for the run ('Ar', 'H2', 'C2H4', 'He', 'O2Ar'; 'argon', 'hydrogen', 'ethylene'
    and 'helium' as the facility's gas_use returns them are read too); None takes the operations model's average run.
    ``cell_min``: minutes the cell is busy with the run; None takes the operations model's average.
    ``fidelity``: the facility's names (INTERFACES section 3): 'insitu', 'indent', 'indent_cyclic', 'sem' in the
    autonomous lab, 'final' and 'indent' in the conventional one ('height' means 'insitu'); others map as the facility
    maps them (``fidelity_for``). The measurement part is what the fidelity adds outside the cell: punch wear and, in
    the conventional lab, core-facility hours (``measurement``).
    Returns variable (what the run uses), time (the cell's fixed cost a minute times its minutes) and their total.
    People's time is inside ``time`` on average; ``person_min`` gives the minutes the fidelity adds, for comparing
    fidelities in the conventional lab (its cost is not added again)."""
    A = autonomous_activity(route if route != "bought" else "cleanroom")
    alias = {"argon": "Ar", "hydrogen": "H2", "ethylene": "C2H4", "helium": "He", "purge": "Ar", "Ar_all": "Ar"}
    if gas_sl is None:
        gas_sl = {k: v / A.runs for k, v in A.gas_sl.items()}
    g = {}
    for k, v in gas_sl.items():
        k2 = alias.get(k, k)
        g[k2] = g.get(k2, 0.0) + float(v)
    if cell_min is None:
        cell_min = A.op_h * 60.0 / A.runs
    u = unit_costs(route, which)
    kwr = _ops_energy()[0] if kw_running is None else kw_running
    m = measurement(arm, fidelity, which)
    parts = dict(gas=sum(u["gas_per_sl"].get(k, 0.0) * v for k, v in g.items()), coupon=u["coupon"],
                 carrier=u["carrier_use"], supplies=u["supplies"], electricity=kwr * cell_min / 60.0 * u["kwh"],
                 measurement=m["usd"])
    key = (arm, route if route != "bought" else "cleanroom", which)
    if key not in _CELL_MIN:
        _CELL_MIN[key] = cell_minute_cost(arm, key[1], WHICH.index(which))
    var = sum(parts.values())
    t = _CELL_MIN[key] * cell_min
    return dict(variable=var, time=t, total=var + t, per_cell_minute=_CELL_MIN[key], fidelity=m["fidelity"],
                person_min=m["person_min"], parts=parts)


# ------------------------------------------------------------------------------------------------------- capital
# Life of each BOM module (years, straight line by default). BYU capitalizes equipment over 3-10 years
# (prices.csv byu_capitalization); the choices within that range are ours.
LIFE = {"growth": 7, "in-situ": 7, "mechanical": 7, "robotics": 7, "control": 5, "safety": 10, "metrology": 7,
        "lab-layout": 10, "substrate": 10, "spares": 5}
LIFE_SRC = ("assumed within BYU's 3-10 year range for equipment: 7 years for the instrument's modules (byu-vcl used 7 "
            "for scientific equipment, after Dartmouth's schedule), 5 for computers and the spares kit, 10 for the "
            "safety enclosures, benches and the evaporator's vacuum hardware")


def crf(life: float, discount: float = 0.0) -> float:
    """Capital recovery factor: the annuity that repays 1 over ``life`` years at ``discount`` (0: straight line)."""
    if discount <= 0:
        return 1.0 / life
    return discount / (1.0 - (1.0 + discount) ** -life)


def bom_capital(scenario: str = "Baseline") -> dict:
    """{module: (low, high)} parts cost from bom/bom.csv: qty > 0 lines, plus a bom/budget.yaml scenario's option
    lines at qty 1 (its 'add' list)."""
    import yaml
    rows = list(csv.DictReader(open(ROOT / "bom" / "bom.csv", newline="")))
    add = set()
    for sc in yaml.safe_load(open(ROOT / "bom" / "budget.yaml"))["scenarios"]:
        if sc["name"] == scenario:
            add = set(sc.get("add", []))
    out = {}
    for r in rows:
        q = S._num(r["qty"], 0.0) or 0.0
        if q <= 0 and r["id"] in add:
            q = 1.0
        if q <= 0:
            continue
        lo, hi = S._num(r["unit_low_usd"], 0.0), S._num(r["unit_high_usd"], 0.0)
        m = out.setdefault(r["module"], [0.0, 0.0])
        m[0] += q * lo
        m[1] += q * hi
    return {k: tuple(v) for k, v in out.items()}


def _spares_kit() -> tuple:
    """The spares on the shelf, one time: operations/model/costs.py's spares_kit (failure_modes.csv spares x part
    price, and ping E's one-time spares)."""
    sys.path.insert(0, str(ROOT / "operations" / "model"))
    try:
        import costs as OC
        import params as OP
        k = OC.spares_kit(OP.load())
        return float(k["low"]), float(k["high"])
    except Exception:   # noqa: BLE001
        return 6025.0, 9361.0
    finally:
        sys.path.pop(0)


# modules bought once per growth cell or per indenter station (the rest are shared: robot, metrology, control,
# safety, layout, the evaporator); an assumption for the facility's multi-cell cases
PER_UNIT_MODULES = {"growth": "cells", "in-situ": "cells", "mechanical": "indenters"}


def add_capital(L: Ledger, arm: str, route: str = "cleanroom", discount: float = 0.0, bom_scenario: str | None = None,
                frac_year: float = 1.0):
    """Capital lines, amortized: ``frac_year`` of a year's charge (a period shorter than a year)."""
    if arm == "autonomous":
        scen = bom_scenario or ("Science case + catalyst evaporator" if route == "evaporator" else "Baseline")
        cap = dict(bom_capital(scen))
        n_of = {m: int(L.meta.get(k, 1)) for m, k in PER_UNIT_MODULES.items()}
        for mod in list(cap):
            if n_of.get(mod, 1) > 1:
                cap[mod] = tuple(x * n_of[mod] for x in cap[mod])
        for mod, (lo, hi) in sorted(cap.items()):
            life = LIFE.get(mod, 7)
            f = crf(life, discount) * frac_year
            sub = "evaporator" if mod == "substrate" else "instrument"
            q = n_of.get(mod, 1)
            L.add("capital", sub, f"{mod} module parts (bom/bom.csv, '{scen}')" + (f" x {q}" if q > 1 else "") +
                  f", {life} years", 1, "module", (lo * f, (lo + hi) / 2 * f, hi * f), (),
                  f"{LIFE_SRC}; {'discount ' + str(discount) if discount else 'straight line'}")
        lo, hi = _spares_kit()
        f = crf(LIFE["spares"], discount) * frac_year
        L.add("capital", "spares_kit", "spares kit on the shelf (operations/model/costs.py spares_kit), 5 years", 1,
              "kit", (lo * f, (lo + hi) / 2 * f, hi * f), (), "one time, amortized like equipment")
        L.meta["capex"] = dict(scenario=scen, modules={k: list(v) for k, v in cap.items()},
                               total=[sum(v[0] for v in cap.values()), sum(v[1] for v in cap.values())],
                               spares_kit=[lo, hi])
    else:
        # the conventional lab's own equipment at replacement value; shared instruments are paid by the hour
        nf = int(L.meta.get("furnaces", 1))
        items = [("conv_furnace", "1 in. tube furnace (BOM G1 equivalent)", nf),
                 ("conv_gas_panel", "three MFCs, regulators and a manual gas panel", nf),
                 ("conv_hood_share", "a share of a fume hood (exhaust for the furnace)", nf)]
        tot = [0.0, 0.0, 0.0]
        for key, name, q in items:
            f = crf(LIFE["growth"], discount) * frac_year
            uc = tuple(p(key, w) * f for w in WHICH)
            L.add("capital", "conventional_equipment", f"{name}, {LIFE['growth']} years", q, "each", uc, (key,),
                  LIFE_SRC)
            for j, w in enumerate(WHICH):
                tot[j] += q * p(key, w)
        L.meta["capex"] = dict(total=[tot[0], tot[2]])


# ------------------------------------------------------------------------------------------------------- the ledger
GAS_ITEM = {"C2H4": "cyl_c2h4", "H2": "cyl_h2", "Ar": "cyl_ar", "He": "cyl_he", "O2Ar": "cyl_o2ar", "purge": "cyl_ar",
            "Ar_all": "cyl_ar"}
EVAP_ITEMS = ("fe_source", "al2o3_source", "liner_fe", "liner_al2o3", "qcm_crystal")
GAS_LABEL = {"C2H4": "ethylene", "H2": "hydrogen", "Ar": "argon (growth step)", "He": "helium",
             "O2Ar": "1 % O2 in Ar (water source)", "purge": "argon used as purge (backfills, window purge, cool)",
             "Ar_all": "argon (growth, purges, cool-down)"}


def build(a: Activity, capital: bool = True, discount: float = 0.0, bom_scenario: str | None = None,
          frac_capital: float | None = None) -> Ledger:
    """Cost the activity ``a`` line by line."""
    L = Ledger(a.arm, a.days, dict(runs=a.runs, forests=a.forests, tested=a.tested, route=a.route),
               meta=dict(furnaces=getattr(a, "furnaces", 1), cells=a.cells, indenters=a.indenters))
    yr = a.days / YEAR_D
    # ---- consumables: gas
    cyl_count = 0.0
    for g, sl in a.gas_sl.items():
        if sl <= 0:
            continue
        it = S.ITEMS[GAS_ITEM[g]]
        n = sl * it.per
        cyl_count += n
        L.add("consumables", "gas_" + g, f"{GAS_LABEL[g]}: {sl:,.0f} standard L, {n:,.1f} cylinders ({it.name})", n,
              "cylinder", _uc(it.price_key), (it.price_key,), S.CYL[S.CYL_OF[it.key]]["src"])
    # ---- consumables: substrates (bought and made as separate lines)
    runs = a.runs
    sb = a.substrate or {}
    if a.route == "cleanroom":
        wafers = sb.get("wafers", runs / 12.0)
        L.add("consumables", "substrates_bought", f"Si wafers with 100 nm oxide: {wafers:,.0f} (12 coupons of 20 mm a "
              "wafer, operations/data/params.yaml)", wafers, "wafer", _uc("wafer_100_oxide"), ("wafer_100_oxide",))
        evap_h = sb.get("evap_h", runs / 48.0 * 3.0)
        batches = evap_h / 3.0
        L.add("consumables", "substrates_made", f"catalyst films made in BYU's cleanroom: {batches:,.0f} batches of "
              "four wafers, 3 h of evaporator time each", evap_h, "evaporator h", _uc("iml_evaporator_hour"),
              ("iml_evaporator_hour",), "BYU's IML publishes no rate; an estimate")
        L.add("consumables", "catalyst_sources", "Fe and Al2O3 sources for the cleanroom batches", batches, "batch",
              _uc("cleanroom_sources_per_batch"), ("cleanroom_sources_per_batch",))
    elif a.route == "evaporator":
        wafers = sb.get("wafers", runs / 21.0)
        L.add("consumables", "substrates_bought", f"bare Si wafers: {wafers:,.0f} (21 coupons of 15 mm a wafer, "
              "design/substrate/throughput.py)", wafers, "wafer", _uc("wafer_100_bare"), ("wafer_100_bare",))
        made = sb.get("coupons_made", runs)
        L.add("consumables", "substrates_made", f"coupons cut for the autonomous evaporator: {made:,.0f} (hand scribe, "
              "or a shared dicing saw)", made, "coupon", _uc("coupon_cutting"), ("coupon_cutting",))
        batches = sb.get("batches", runs / 7.0)     # design: 7 coupons and a witness a batch (out/throughput.md)
        for k in EVAP_ITEMS:
            it = S.ITEMS[k]
            n = batches * it.per
            L.add("consumables", "catalyst_sources", f"{it.name}: {n:,.2f} for {batches:,.0f} batches ({it.note})", n,
                  it.unit, _uc(it.price_key), (it.price_key,))
    elif a.route == "bought":
        L.add("consumables", "substrates_bought", f"coupons bought coated (mail-in e-beam and dicing): {runs:,.0f}",
              runs, "coupon", _uc("coupon_bought_coated"), ("coupon_bought_coated",))
    # ---- consumables: quartz, tips, supplies, waste (filters, gaskets, rings, tubes come with their tasks below)
    if a.carriers_worn:
        L.add("consumables", "quartz_wear", f"quartz carriers retired by wear: {a.carriers_worn:,.1f}", a.carriers_worn,
              "each", _uc("quartz_carrier"), ("quartz_carrier",), CARRIER_WEAR[1])
    n_ind = a.indentations or a.tested
    n = n_ind * S.ITEMS["indenter_tip"].per
    L.add("consumables", "indenter_tips", f"indenter punches: {n:,.1f} for {n_ind:,.0f} tests", n, "each",
          _uc("indenter_tip"), ("indenter_tip",))
    if a.arm != "autonomous":
        L.add("consumables", "orings_gaskets", "tube-end O-rings and fittings for the furnace", yr, "year",
              _uc("conv_orings_year"), ("conv_orings_year",))
    L.add("consumables", "lab_supplies", f"gloves, wipes, IPA, archive boxes: {a.forests:,.0f} forests", a.forests,
          "forest", _uc("lab_supplies_per_forest"), ("lab_supplies_per_forest",))
    L.add("consumables", "waste", "CNT waste bags and sealed containers", yr, "year", _uc("waste_year"),
          ("waste_year",))
    # ---- parts of planned maintenance and repairs (itemized consumables, calibration, maintenance parts, spares)
    _add_parts(L, a)
    # ---- running costs
    L.add("running", "electricity", f"electricity: {a.kwh:,.0f} kWh", a.kwh, "kWh", _uc("elec_kwh"), ("elec_kwh",))
    if a.arm == "autonomous":
        gal = a.op_h * 60.0 * p("cooling_water_lpm") / 3.78541
        L.add("running", "cooling_water", f"cooling water if once-through: {gal / 1000:,.0f} kgal ({p('cooling_water_lpm')}"
              " L/min while running)", gal / 1000.0, "kgal", _uc("water_sewer_kgal"), ("water_sewer_kgal",
              "cooling_water_lpm"), "zero with a closed-loop chiller, whose power is in the electricity line")
        L.add("running", "exhaust_hvac", "make-up air for the enclosure's 750 cfm exhaust", 750.0 * yr, "cfm-year",
              _uc("makeup_air_cfm_year"), ("makeup_air_cfm_year",))
    else:
        cfm = _c("hood_cfm_share")
        L.add("running", "exhaust_hvac", f"make-up air for the furnace's share of a fume hood ({cfm:.0f} cfm)", cfm * yr,
              "cfm-year", _uc("makeup_air_cfm_year"), ("makeup_air_cfm_year",), CONV["hood_cfm_share"][3])
    L.add("running", "cylinder_rental", f"cylinder rental: {a.cylinders_on_site:.0f} cylinders on site", a.cylinders_on_site
          * a.days, "cylinder-day", _uc("cyl_rent_day"), ("cyl_rent_day",))
    L.add("running", "gas_fees", f"order fees: {cyl_count:,.0f} cylinders", cyl_count, "cylinder", _uc("chem_stores_fee"),
          ("chem_stores_fee",))
    if a.arm == "autonomous":
        lo, hi = _mc_yearly()
        L.add("running", "maintenance_parts", "maintenance supplies, yearly (ping E's list, tools/bom-consumables.csv)",
              yr, "year", (lo, (lo + hi) / 2, hi), ())
        L.add("running", "service_contracts", "robot care plan: MiR Care for the MiR250 (published); none (low) or the "
              "same again for the UR12e (high; UR's is quote-only)", yr, "year", _uc("svc_robot_care_year"),
              ("svc_robot_care_year",))
        L.add("running", "calibration", "indenter load cells: an outside certificate a year", 2 * yr, "each",
              _uc("cal_loadcell"), ("cal_loadcell",))
    else:
        L.add("running", "maintenance_parts", "furnace upkeep: element, thermocouple and tube replacements", yr, "year",
              _uc("conv_maint_year"), ("conv_maint_year",))
    if a.mfc_recals:
        L.add("running", "calibration", f"MFC recalibration: {a.mfc_recals:.0f} units", a.mfc_recals, "unit",
              _uc("cal_mfc"), ("cal_mfc",))
    L.add("running", "software", "software (control stack is open source; BYU Box and ORC carry no charge)", yr,
          "year", _uc("software_year"), ("software_year",))
    if a.sem_h:
        L.add("running", "core_facility_fees", f"SEM at BYU's Electron Microscopy Facility: {a.sem_h:,.0f} h", a.sem_h,
              "h", _uc("emf_sem_hour"), ("emf_sem_hour",))
    if a.indent_h:
        L.add("running", "core_facility_fees", f"shared indenter time: {a.indent_h:,.0f} h", a.indent_h, "h",
              _uc("indenter_recharge_hour"), ("indenter_recharge_hour",))
    # ---- labor (a vendor's field service is bought, so it is a running cost)
    for item, role, task, h in a.labor:
        if h <= 0 or (a.route == "bought" and task == "substrate_prep"):
            continue                    # bought coupons come coated and cut
        if role == "vendor":
            L.add("running", "service_contracts", f"vendor field service: {item}: {h:,.1f} h", h, "h",
                  _uc("vendor_service_hour"), ("vendor_service_hour",))
            continue
        uc = tuple(hourly(role, w) for w in WHICH)
        L.add("labor", role, f"{item}: {h:,.1f} h", h, "h", uc, (), "", role, task, h)
    if not a.pi_included:
        pi = PI_DECISIONS_H_WEEK
        h = pi[0] * 50 * yr
        L.add("labor", "pi", f"PI oversight of the campaigns: {h:,.0f} h (opportunity cost)", h, "h",
              tuple(hourly("pi", w) for w in WHICH), (), pi[3], "pi", "decisions", h)
    sh = SHOP_H_YEAR[a.arm]
    h = sh[0] * yr
    L.add("labor", "shop", f"machine shop: {h:,.0f} h", h, "h", tuple(hourly("shop", w) for w in WHICH), (), sh[3],
          "shop", "maintenance", h)
    # ---- capital
    if capital:
        add_capital(L, a.arm, a.route, discount, bom_scenario, frac_year=yr if frac_capital is None else frac_capital)
    L.meta["notes"] = list(a.notes)
    return L


def _mc_yearly() -> tuple:
    sys.path.insert(0, str(ROOT / "operations" / "model"))
    try:
        import costs as OC
        return tuple(OC.mc_lines()["yearly"])
    except Exception:   # noqa: BLE001
        return (793.0, 1268.0)
    finally:
        sys.path.pop(0)


def annual(arm: str = "autonomous", act: Activity | None = None, **kw) -> Ledger:
    """A steady year: ``act`` from a run of the twin, or the defaults (operations model; CONV)."""
    route = kw.pop("route", "cleanroom")
    a = act or (autonomous_activity(route=route) if arm == "autonomous" else conventional_activity())
    return build(a, **kw)


# ------------------------------------------------------------------------------------------------------- horizon
READY = dict(low=60.0, mid=80.0, high=100.0, src="the twin standard: facility ready between day 60 and day 100 "
                                                  "(child 1 draws it; 80 is the middle)")
RAMP = dict(days=60.0, frac=0.5, src="assumed: half the steady throughput for the first 60 days after the facility "
                                     "is ready (commissioning campaigns, first faults)")


def year_fraction(year: int, ready_day: float = READY["mid"]) -> float:
    """Productive fraction of each year of the autonomous lab: nothing before ``ready_day``, half for ``RAMP``."""
    d0, d1 = (year - 1) * YEAR_D, year * YEAR_D
    full = max(0.0, d1 - max(d0, ready_day + RAMP["days"]))
    ramp = max(0.0, min(d1, ready_day + RAMP["days"]) - max(d0, ready_day))
    return (full + RAMP["frac"] * ramp) / YEAR_D


def scale(a: Activity, f: float, days: float = YEAR_D, fixed_f: float | None = None) -> Activity:
    """Scale an activity's counts by ``f`` (variable work) and its calendar-driven parts by ``fixed_f``."""
    import copy
    b = copy.deepcopy(a)
    ff = f if fixed_f is None else fixed_f
    for k in ("runs", "forests", "tested", "kwh", "op_h", "carriers_worn", "sem_h", "indent_h", "indentations"):
        setattr(b, k, getattr(a, k) * f)
    b.gas_sl = {k: v * f for k, v in a.gas_sl.items()}
    b.substrate = {k: v * f for k, v in a.substrate.items()}
    T = part_table()
    b.parts = {k: v * (ff if T.get(k, {}).get("drive") == "cal" else f) for k, v in a.parts.items()}
    b.mfc_recals = a.mfc_recals * ff
    lab = []
    for item, role, task, h in a.labor:
        drive = _rule(item)[2] if a.arm == "autonomous" else ("year" if task in ("decisions", "maintenance",
                                                                                   "stocking", "training") else "run")
        lab.append((item, role, task, h * (f if drive == "run" else ff)))
    b.labor = lab
    b.days = days
    b.cylinders_on_site = a.cylinders_on_site * (ff if ff < 1 else 1.0)
    return b


def horizon(arm: str, years: int = 5, ready_day: float | None = None, act: Activity | None = None,
            discount: float = 0.0, **kw) -> list:
    """Year 1 to ``years`` of one arm: the autonomous lab is ready on ``ready_day`` (default the middle of 60-100)
    and ramps for 60 days; the conventional lab runs from day 0. Capital is charged every year (straight line)."""
    a = act or activity(arm, **kw)
    out = []
    rd = READY["mid"] if ready_day is None else ready_day
    for y in range(1, years + 1):
        if arm == "autonomous":
            f = year_fraction(y, rd)
            ff = max(0.0, min(1.0, (y * YEAR_D - max((y - 1) * YEAR_D, rd)) / YEAR_D))
        else:
            f = ff = 1.0
        L = build(scale(a, f, YEAR_D, ff), discount=discount, frac_capital=1.0)
        L.meta.update(year=y, productive_fraction=round(f, 4), ready_day=rd if arm == "autonomous" else 0.0)
        out.append(L)
    return out


def dataset_cost(arm: str, n_tested: float = 1000.0, years: int = 10, ready_day: float | None = None,
                 include_capital: bool = True, **kw) -> dict:
    """Days and money until the lab has ``n_tested`` tested forests (a dataset), from day 0 (the award or the
    start of the comparison), by category. Within a year, cost and tests accrue evenly over its productive days."""
    Y = horizon(arm, years, ready_day, **kw)
    got, cost = 0.0, {c: [0.0, 0.0, 0.0] for c in CATEGORIES}
    rd = (READY["mid"] if ready_day is None else ready_day) if arm == "autonomous" else 0.0
    for L in Y:
        t = L.tested
        tot = L.totals(include_capital)
        if got + t >= n_tested and t > 0:
            share = (n_tested - got) / t
            y0 = (L.meta["year"] - 1) * YEAR_D
            start = max(y0, rd) if L.meta["year"] == math.ceil(max(rd, 1) / YEAR_D) else y0
            day = start + share * (L.meta["year"] * YEAR_D - start)
            for c in CATEGORIES:
                for i in range(3):
                    cost[c][i] += share * tot[c][i]
            total = [sum(cost[c][i] for c in CATEGORIES) for i in range(3)]
            return dict(arm=arm, n_tested=n_tested, day=round(day, 1), cost={c: [round(x) for x in v] for c, v in
                                                                              cost.items()},
                        total=[round(x) for x in total], per_tested=[round(x / n_tested, 2) for x in total])
        got += t
        for c in CATEGORIES:
            for i in range(3):
                cost[c][i] += tot[c][i]
    return dict(arm=arm, n_tested=n_tested, day=None, cost=None, total=None,
                note=f"fewer than {n_tested:.0f} tested forests in {years} years ({got:,.0f})")


# ------------------------------------------------------------------------------------------------------- stock
COVER_DAYS = {"gas": 14.0, "default": 30.0, "slow": 90.0}
COVER_SRC = ("assumed: gas ordered for two weeks at a time (Chemistry Stores' cylinder deliveries), most items for a "
             "month, slow movers (filters, gaskets, rings, tubes) for a quarter; whole packs, at least one")


def daily_use(a: Activity) -> dict:
    """Mean units a day of every stocked item (twin/supply.py ITEMS) for an activity."""
    d = max(a.days, 1e-9)
    g = a.gas_sl
    it = S.ITEMS
    sb = a.substrate or {}
    pt = a.parts
    ar = g.get("Ar", 0.0) + g.get("purge", 0.0) + g.get("Ar_all", 0.0)
    use = {
        "cyl_h2": g.get("H2", 0.0) * it["cyl_h2"].per / d,
        "cyl_c2h4": g.get("C2H4", 0.0) * it["cyl_c2h4"].per / d,
        "cyl_ar": ar * it["cyl_ar"].per / d,
        "cyl_he": g.get("He", 0.0) * it["cyl_he"].per / d,
        "cyl_o2ar": g.get("O2Ar", 0.0) * it["cyl_o2ar"].per / d,
        "wafer_oxide": (sb.get("wafers", a.runs / 12.0) if a.route == "cleanroom" else 0.0) / d,
        "wafer_bare": (sb.get("wafers", a.runs / 21.0) if a.route == "evaporator" else 0.0) / d,
        "quartz_carrier": (a.carriers_worn + pt.get("F16", 0.0)) / d,
        "preheat_tube": pt.get("MT-13", 0.0) * it["preheat_tube"].per / d,
        "indenter_tip": (a.indentations or a.tested) * it["indenter_tip"].per / d,
        "lab_supplies": a.forests / d,
        "filter_inline": pt.get("MT-03", 0.0) * 5.0 / d,
        "kf_ring": pt.get("MT-02", 0.0) * 18.0 / d,
        "cf_gasket": (pt.get("MT-15", 0.0) + pt.get("MT-19", 0.0)) * it["cf_gasket"].per / d,
        "cf_gasket_275": pt.get("MT-16", 0.0) * 2 * it["cf_gasket_275"].per / d,
    }
    if a.route == "evaporator":
        b = sb.get("batches", a.runs / 7.0)
        for k in EVAP_ITEMS:
            use[k] = b * it[k].per / d
    return {k: v for k, v in use.items() if v > 0}


def stock_rules(a: Activity, seed: int = 0) -> dict:
    work_frac = 1.0 if a.arm == "autonomous" else 5.0 / 7.0
    rules = {}
    for k, u in daily_use(a).items():
        it = S.ITEMS[k]
        cover = COVER_DAYS["gas"] if it.subcategory == "gas" else (
            COVER_DAYS["slow"] if k in ("filter_inline", "kf_ring", "cf_gasket", "cf_gasket_275", "preheat_tube",
                                         "fe_source", "al2o3_source", "liner_fe", "liner_al2o3")
            else COVER_DAYS["default"])
        rules[k] = S.reorder_rule(it, u, cover_days=cover, seed=seed, work_frac=work_frac)
    return rules


def stock_report(arm: str = "autonomous", seeds: int = 16, years: int = 5, scenario: str = "historical",
                 act: Activity | None = None) -> dict:
    """Reorder points for every stocked item and a day-by-day replay of ``years`` with ``seeds`` seeded markets:
    daily use is Poisson about the mean on working days (every day for the autonomous cell, which runs nights and
    weekends; weekdays for the conventional lab), so the rule meets real bunching. Returns the rules and, per item,
    orders a year, days short summed over seeds, and spend a year."""
    import numpy as np
    a = act or activity(arm)
    rules = stock_rules(a)
    days = int(years * YEAR_D)
    res = {k: dict(orders=[], short_days=[], spend=[]) for k in rules}
    for sd in range(seeds):
        rng = np.random.default_rng(60_000 + sd)
        m = S.Market(scenario, seed=sd, days=days + 1)
        work = np.ones(days) if arm == "autonomous" else np.array([1.0 if (d % 7) < 5 else 0.0 for d in range(days)])
        scale_w = days / max(work.sum(), 1.0)
        dem = {}
        for k, r in rules.items():
            lam = r.daily_use * scale_w * work
            unit = S.ITEMS[k]
            if unit.subcategory == "gas":
                dem[k] = lam * rng.gamma(4.0, 0.25, days)     # gas: continuous, +-50 % day to day
            elif unit.set_size:                               # a full set at a yearly task, on a random day
                dem[k] = np.zeros(days)
                for y in range(years):
                    dem[k][int(y * YEAR_D + rng.uniform(0, YEAR_D - 1))] = unit.set_size
            else:
                dem[k] = rng.poisson(lam).astype(float)
        out = S.simulate_stock(rules, dem, days, m, arm)
        for k, v in out.items():
            res[k]["orders"].append(v["orders"] / years)
            res[k]["short_days"].append(v["short_days"])
            res[k]["spend"].append(v["spend"] / years)
    table = []
    for k, r in rules.items():
        v = res[k]
        table.append(dict(item=k, name=S.ITEMS[k].name, daily_use=round(r.daily_use, 4),
                          lead_q99_days=round(r.lead_q99_days, 1), reorder_point=r.rop, order_qty=r.order_qty,
                          opening_stock=r.opening, orders_per_year=round(float(np.mean(v["orders"])), 1),
                          short_days_all_seeds=int(np.sum(v["short_days"])),
                          seeds_with_a_shortage=int(sum(1 for x in v["short_days"] if x > 0)),
                          spend_per_year=round(float(np.mean(v["spend"])), 0)))
    return dict(arm=arm, seeds=seeds, years=years, scenario=scenario, cover=COVER_DAYS, cover_src=COVER_SRC,
                rule=("ROP = max(ceil(1.5 x mean daily use x the 99th-percentile lead), the Poisson 99th percentile "
                      "of that lead's demand for counted items) + cylinders on the manifold + a yearly set; order whole "
                      "packs covering the cover days"),
                seed_streams=dict(demand="60000 + s", market_index="30000 + s", market_leads="40000 + s",
                           lead_quantiles=50_000, s=f"0 to {seeds - 1}"),
                items=table)


# ------------------------------------------------------------------------------------------------------- event log
def ledger(records: list, arm: str, days: float | None = None, capital: bool = True, route: str | None = None) -> Ledger:
    """Cost a list of per-event consumption records (twin/ECON.md; child 1's ``twin.records.econ_records``), dicts or
    objects with those fields. Labor minutes come in as {role: {task: minutes}}; gas in standard liters; coupons as
    counts ('made' in the in-cell evaporator, 'cleanroom' or 'bought'); items by name: child 1's ``carrier_use``,
    ``indenter_tip_use``, ``part_<MT or F id>``, ``wafers``, ``coupons_produced_*``, ``cleanroom_evaporator_h``,
    ``coupons_made_evaporator_witness``, ``core_indenter_h``, ``core_sem_h``, or a supply.py item key. What the records
    do not carry (parts, carriers) comes from the operations model's year scaled to the records' runs."""
    def g(r, k, d=None):
        return r.get(k, d) if isinstance(r, dict) else getattr(r, k, d)

    if days is None:
        t1 = max((g(r, "t_end_h", 0.0) or 0.0) for r in records) if records else 0.0
        days = max(t1 / 24.0, 1.0)
    gas, lab, items = {}, {}, {}
    runs = forests = tested = kwh = op_h = 0.0
    first_run_h = None
    breaks = 0.0
    sub = {"bought": 0.0, "made": 0.0}
    for r in records:
        ev = g(r, "event", "")
        if ev == "growth_run":
            runs += 1
            t0 = g(r, "t_start_h", 0.0) or 0.0
            first_run_h = t0 if first_run_h is None else min(first_run_h, t0)
            op_h += max((g(r, "t_end_h", 0.0) or 0.0) - t0, 0.0)
            if g(r, "outcome", "ok") == "ok":
                forests += 1
        if g(r, "tested", False):       # a shared-instrument session tests several forests: tested_n, or its hours
            n = g(r, "tested_n", None)
            if n is None and g(r, "forest_id", None) is None:
                ih = float((g(r, "items", {}) or {}).get("core_indenter_h", 0.0) or 0.0)
                n = round(ih / _c("indent_instrument_h", 0)) if ih > 0 else 1
            tested += float(n or 1)
        if ev == "fault" and str(g(r, "fault", "") or "").startswith("F16"):
            breaks += 1
        for k, v in (g(r, "gas_sl", {}) or {}).items():
            gas[k] = gas.get(k, 0.0) + float(v)
        for k, v in (g(r, "substrates", {}) or {}).items():
            sub[k] = sub.get(k, 0.0) + float(v)
        for k, v in (g(r, "items", {}) or {}).items():
            items[k] = items.get(k, 0.0) + float(v)
        kwh += float(g(r, "energy_kwh", 0.0) or 0.0)
        for role, tasks in (g(r, "labor_min", {}) or {}).items():
            for task, m in tasks.items():
                lab[(role, task)] = lab.get((role, task), 0.0) + float(m) / 60.0
    rt = route or ("evaporator" if sub.get("made", 0) > max(sub.get("bought", 0), sub.get("cleanroom", 0)) else
                   "cleanroom")
    base = autonomous_activity(route=rt if rt != "bought" else "cleanroom") if arm == "autonomous" else \
        conventional_activity()
    f = days / YEAR_D
    a = scale(base, (runs / base.runs) if base.runs else 0.0, days, f)
    a.route = rt
    a.runs, a.forests, a.tested = runs, forests, tested
    if gas:
        if "purge" not in gas and "Ar" in gas:          # child 1's argon is every step's
            gas["Ar_all"] = gas.pop("Ar")
        a.gas_sl = {GAS_ALIAS.get(k, k): v for k, v in gas.items()}
    if op_h:
        a.op_h = op_h
    if kwh:
        a.kwh = kwh
        if arm == "autonomous":                         # the cell's standby draw from its first run, as in from_facility
            a.kwh += max(0.0, days * 24.0 - (first_run_h or 0.0) - op_h) * _ops_energy()[1]
    he = a.gas_sl.get("He", 0.0) > 0
    a.cylinders_on_site = (7.0 + (2.0 if he else 0.0)) if arm == "autonomous" else (3.0 + (1.0 if he else 0.0))
    if lab:
        a.labor = [(f"{task} (event records)", role, task, h) for (role, task), h in lab.items()]
        a.pi_included = any(role == "pi" for (role, _) in lab)
        if not any(t == "training" for (_, t) in lab):
            a.labor += [(i + ", not in the records", r, t, h * f) for (i, r, t, h) in NOT_SIMULATED if t == "training"]
    parts = {k[5:]: v for k, v in items.items() if k.startswith("part_")}
    if parts:
        if breaks:
            parts.setdefault("F16", breaks)
        a.parts = parts
    if "carrier_use" in items:
        a.carriers_worn = CARRIER_WEAR[0] * items["carrier_use"]
    if "quartz_carrier" in items:
        a.carriers_worn = items["quartz_carrier"]
    if "indenter_tip_use" in items:
        a.indentations = items["indenter_tip_use"]
    sb = {}
    if "wafers" in items:
        sb["wafers"] = items["wafers"]
    made = sum(v for k, v in items.items() if k.startswith("coupons_produced_"))
    if made:
        sb["coupons_made"] = made
    if "cleanroom_evaporator_h" in items:
        sb["evap_h"] = items["cleanroom_evaporator_h"]
    if "coupons_made_evaporator_witness" in items:
        sb["batches"] = items["coupons_made_evaporator_witness"]
    if sb:
        a.substrate = sb
    if "core_indenter_h" in items:
        a.indent_h = items["core_indenter_h"]
    if "core_sem_h" in items:
        a.sem_h = items["core_sem_h"]
    a.notes.append(f"costed from {len(records)} consumption records over {days:.1f} days")
    return build(a, capital=capital, frac_capital=f)


GAS_ALIAS = {"argon": "Ar", "hydrogen": "H2", "ethylene": "C2H4", "helium": "He"}


# ------------------------------------------------------------------------------------------------------- report
def fa_on(L: Ledger) -> tuple:
    """BYU's F&A (prices.csv fa_rate) that a grant would add on this ledger's modified total direct costs: the
    consumables, the running costs except cylinder rental, and the wages (GRA stipend share, undergraduate, staff,
    shop), but not GRA tuition, the PI's unbudgeted time or equipment of $5,000 or more (capital). (low, mid, high)"""
    rate = p("fa_rate")
    base = [0.0, 0.0, 0.0]
    for ln in L.lines:
        if ln.category in ("consumables",) or (ln.category == "running" and ln.sub != "cylinder_rental"):
            add = (ln.low, ln.mid, ln.high)
        elif ln.category == "labor" and ln.role in ("undergrad", "staff", "shop"):
            add = (ln.low, ln.mid, ln.high)
        elif ln.category == "labor" and ln.role == "gra":
            share = [p("gra_stipend", w) / (p("gra_stipend", w) + 2 * p("tuition_grad_semester", w)) for w in WHICH]
            add = tuple(x * f for x, f in zip((ln.low, ln.mid, ln.high), share))
        else:
            continue
        for i in range(3):
            base[i] += add[i]
    return tuple(rate * x for x in base)


FIXTURES = HERE / "tests" / "fixtures"


CONV_LABEL = {"runs_per_day_max": "runs a workday, at most", "staffed_days": "staffed days a year",
              "grow_hands_on_min": "a person's minutes a growth run", "height_min": "a person's minutes to measure a height",
              "sem_h_per_forest": "core SEM hours a forest", "indent_min": "a person's minutes a mechanical test",
              "indent_instrument_h": "shared-indenter hours a test", "review_min": "a person's minutes to review a run",
              "decide_h_week": "GRA planning hours a week", "tested_frac": "share of forests tested",
              "furnace_kwh_run": "furnace kWh a run", "hood_cfm_share": "the furnace's share of a hood's exhaust",
              "maint_h_week": "maintenance hours a week", "stock_h_week": "stocking hours a week"}
GROUP_KIND = {"capital": "BOM price range", "maintenance_parts": "operations model's parts range",
              "spares": "operations model's parts range"}


def sensitivity(arm: str = "autonomous", route: str = "cleanroom") -> dict:
    """Which numbers move a steady year's cost per tested forest most: each one alone at its low and its high end,
    everything else at the middle. Covers every price in prices.csv with a range; the cost lines that carry no price key
    (BOM capital ranges, the operations model's parts ranges), by subcategory; and, for the conventional lab, each
    CONV value (which also changes how many forests it tests). Returns {base, rows} with rows sorted by swing."""
    import dataclasses

    def act():
        return autonomous_activity(route) if arm == "autonomous" else conventional_activity()

    def per(L):
        return L.total()[1] / max(L.tested, 1e-9)

    L0 = build(act())
    base = per(L0)
    rows = []
    P = S.prices()
    for key in list(P):
        pr = P[key]
        if pr.low == pr.high:
            continue
        out = []
        for w in ("low", "high"):
            P[key] = dataclasses.replace(pr, value=getattr(pr, w))
            try:
                out.append(per(build(act())))
            finally:
                P[key] = pr
        rows.append(dict(key=key, what=pr.item, kind="price", estimate=bool(pr.estimate), at_low=out[0], at_high=out[1]))
    groups = {}
    for ln in L0.lines:
        if not ln.keys and ln.high != ln.low and ln.category != "labor":   # labor varies through its rates' prices
            g = groups.setdefault((ln.category, ln.sub), [0.0, 0.0])
            g[0] += ln.low - ln.mid
            g[1] += ln.high - ln.mid
    for (cat, sub), (dlo, dhi) in groups.items():
        rows.append(dict(key=f"{cat}/{sub}", what=(f"the {sub.replace('_', ' ')} modules' BOM total" if cat == "capital"
                                                  else f"{sub.replace('_', ' ')}, the lines' own range"),
                         kind=GROUP_KIND.get(cat if cat == "capital" else sub, "range in the code"), estimate=True,
                         at_low=base + dlo / max(L0.tested, 1e-9), at_high=base + dhi / max(L0.tested, 1e-9)))
    if arm == "conventional":
        for key, v in list(CONV.items()):
            mid, lo, hi, src = v
            if lo == hi:
                continue
            out = []
            for x in (lo, hi):
                CONV[key] = (x, lo, hi, src)
                try:
                    out.append(per(build(act())))
                finally:
                    CONV[key] = v
            rows.append(dict(key=f"CONV/{key}", what=CONV_LABEL.get(key, key.replace("_", " ")), kind="CONV value",
                             estimate=src.startswith("assumed"), at_low=out[0], at_high=out[1]))
    for r in rows:
        r["swing"] = abs(r["at_high"] - r["at_low"])
    rows.sort(key=lambda r: -r["swing"])
    return dict(arm=arm, route=route, base=base, rows=rows)


def summary(discount: float = 0.0, stock_seeds: int = 16, facility: dict | None = None) -> dict:
    """Everything the report needs. ``facility`` maps a name to a facility summary (child 1's engine); by default the
    test fixtures (child 1's engine, seed 0, two years) are costed."""
    out = {"generated_by": "python -m twin.econ all", "prices": str(S.PRICES.relative_to(ROOT)),
           "interfaces": INTERFACES, "arms": {}}
    acts = {"autonomous": autonomous_activity("cleanroom"), "autonomous_evaporator": autonomous_activity("evaporator"),
            "conventional": conventional_activity()}
    for arm, act in acts.items():
        base = "autonomous" if arm.startswith("autonomous") else "conventional"
        L = build(act, discount=discount)
        d = L.to_dict()
        d["fa_if_grant"] = [round(x) for x in fa_on(L)]
        H = horizon(base, 10, act=act, discount=discount)
        d["horizon"] = [dict(year=Y.meta["year"], tested=round(Y.tested), productive_fraction=Y.meta.get(
            "productive_fraction", 1.0), totals={c: [round(x) for x in v] for c, v in Y.totals().items()}) for Y in H]
        d["cumulative"] = {f"{n}y": dict(tested=round(sum(Y.tested for Y in H[:n])),
                                          totals={c: [round(sum(Y.totals()[c][i] for Y in H[:n])) for i in range(3)]
                                                  for c in CATEGORIES}) for n in (1, 2, 5, 10)}
        d["dataset_1000"] = dataset_cost(base, 1000, act=act)
        out["arms"][arm] = d
    # the conventional lab sized to the autonomous lab's output
    n = acts["autonomous"].tested
    Lc = build(conventional_for(n))
    out["conventional_equal_output"] = dict(tested=round(Lc.tested), furnaces=Lc.meta.get("furnaces"),
                                            totals={c: [round(x) for x in v] for c, v in Lc.totals().items()},
                                            per_tested_total=[round(x / max(Lc.tested, 1), 2) for x in Lc.total()],
                                            gra_fte=round(Lc.gra_fte(), 2), undergrad_hours=round(Lc.undergrad_hours()))
    # substrates bought versus made, the autonomous lab's year; 'cleanroom, 15 mm' is the cleanroom route with the one
    # 15 mm coupon format of DEC-201 (agent-proposed): 21 coupons a wafer and 84 a four-wafer batch instead of 12 and 48
    rows = []
    for route in ("cleanroom", "cleanroom, 15 mm", "evaporator", "bought"):
        a = autonomous_activity("evaporator" if route == "evaporator" else "cleanroom")
        a.route = "cleanroom" if route.startswith("cleanroom") else route
        if route == "cleanroom, 15 mm":
            k = 48.0 / (4 * CLEANROOM_15MM_PER_WAFER)
            a.substrate = dict(wafers=a.runs / CLEANROOM_15MM_PER_WAFER, evap_h=a.runs / 48.0 * 3.0 * k)
            a.labor = [(i, r, t, h * k if t == "substrate_prep" else h) for i, r, t, h in a.labor]
        L = build(a)
        subs = [ln for ln in L.lines if ln.sub in ("substrates_bought", "substrates_made", "catalyst_sources")]
        lo, mid, hi = (sum(getattr(ln, k) for ln in subs) for k in ("low", "mid", "high"))
        labor_h = sum(ln.hours for ln in L.lines if ln.category == "labor" and ln.task == "substrate_prep")
        labor_usd = sum(ln.mid for ln in L.lines if ln.category == "labor" and ln.task == "substrate_prep")
        cap = sum(ln.mid for ln in L.lines if ln.category == "capital" and ln.sub == "evaporator")
        rows.append(dict(route=route, coupons=round(a.runs), consumables=[round(lo), round(mid), round(hi)],
                         per_coupon=[round(x / max(a.runs, 1), 2) for x in (lo, mid, hi)],
                         labor_h=round(labor_h), labor_usd=round(labor_usd), evaporator_capital_per_year=round(cap),
                         total_mid=round(mid + labor_usd + cap),
                         per_coupon_all_in=round((mid + labor_usd + cap) / max(a.runs, 1), 2)))
    out["substrates"] = rows
    out["sensitivity"] = {}
    for arm in ARMS:
        r = sensitivity(arm)
        out["sensitivity"][arm] = dict(base=round(r["base"], 2), rows=[
            dict(key=x["key"], what=x["what"], kind=x["kind"], estimate=x["estimate"], at_low=round(x["at_low"], 2),
                 at_high=round(x["at_high"], 2), swing=round(x["swing"], 2)) for x in r["rows"][:15]])
    out["stock"] = {arm: stock_report(arm, seeds=stock_seeds, years=5) for arm in ARMS}
    used = S.used_verdicts()
    out["used"] = dict(rule=dict(S.TRADE), judged=len(used),
                       buy_used=[r["bom_id"] for r in used if str(r["verdict"]).startswith("buy used")],
                       buy_used_in_baseline=[r["bom_id"] for r in used if str(r["verdict"]).startswith("buy used")
                                             and r["in_baseline"] == "yes"],
                       expected_saving_baseline_usd=round(sum(r["expected_saving_usd"] for r in used
                                                              if str(r["verdict"]).startswith("buy used")
                                                              and r["in_baseline"] == "yes")))
    fac = facility
    if fac is None:
        fac = {}
        for f in sorted(FIXTURES.glob("facility_*_seed0_2y.json")):
            fac[f.stem[len("facility_"):]] = json.load(open(f))
    out["facility"] = {}
    for name, sm in fac.items():
        Y = facility_years(sm)
        out["facility"][name] = dict(
            case=sm.get("case"), seed=sm.get("seed"), ready_day=sm.get("ready_day"),
            years=[dict(year=L.meta["year"], tested=round(L.tested), totals={c: [round(x) for x in v]
                                                                              for c, v in L.totals().items()},
                        per_tested_total=round(L.total()[1] / max(L.tested, 1), 2), gra_fte=round(L.gra_fte(), 2),
                        undergrad_hours=round(L.undergrad_hours()),
                        labor={r: {t: [round(x, 1) for x in v] for t, v in d.items()} for r, d in
                               L.labor_table().items()}) for L in Y])
    return out


def _fmt(x: float) -> str:
    return f"${x:,.0f}"


def _rng(v) -> str:
    return f"{_fmt(v[1])} ({_fmt(v[0])} to {_fmt(v[2])})"


ARM_LABEL = {"autonomous": "autonomous, cleanroom coupons", "autonomous_evaporator": "autonomous, in-cell evaporator",
             "conventional": "conventional (by hand)"}


def costs_md(S_: dict) -> str:
    A = S_["arms"]
    L_ = ["# Cost by category: the autonomous lab against the conventional one", "",
          "Generated by `python -m twin.econ all` from [`prices.csv`](../prices.csv) (every price with its source and "
          "read time, or marked an estimate); do not edit by hand. Each figure is the middle price with the low and high "
          "ends in brackets. Capital is amortized straight line over each module's life and kept apart from the other "
          "three categories. The steady year is the operations model's simulated year (`operations/`); the facility "
          "section costs child 1's engine through `econ.from_facility` (twin/INTERFACES.md section 5).", ""]
    L_ += ["## A steady year", "", "| | " + " | ".join(ARM_LABEL[k] for k in A) + " |", "|---|" + "---|" * len(A)]
    for c in CATEGORIES:
        L_.append(f"| {c} | " + " | ".join(_rng(d["totals"][c]) for d in A.values()) + " |")
    L_.append("| **total** | " + " | ".join(_rng(d["total"]) for d in A.values()) + " |")
    L_.append("| tested forests a year | " + " | ".join(f"{d['activity']['tested']:,.0f}" for d in A.values()) + " |")
    L_.append("| **per tested forest** | " + " | ".join(_rng(d["per_tested_total"]) for d in A.values()) + " |")
    for c in CATEGORIES:
        L_.append(f"| per tested forest, {c} | " + " | ".join(_fmt(d["per_tested"][c][1]) for d in A.values()) + " |")
    L_.append("| GRA FTE-equivalents | " + " | ".join(f"{d['gra_fte']:.2f}" for d in A.values()) + " |")
    L_.append("| undergraduate hours a year | " + " | ".join(f"{d['undergrad_hours']:,.0f}" for d in A.values()) + " |")
    L_.append("| F&A a grant would add (not in the totals) | " + " | ".join(_rng(d["fa_if_grant"]) for d in A.values())
              + " |")
    L_ += ["", "F&A: BYU's 51.5 % of modified total direct costs (consumables, running costs except rental, wages; not "
           "tuition, the PI's unbudgeted time or equipment of $5,000 or more), `prices.csv` fa_rate.", ""]
    # labor by role and task
    L_ += ["## Labor by role and task (hours a year, middle cost)", ""]
    for arm, d in A.items():
        L_ += [f"**{ARM_LABEL[arm]}**", "", "| Role | Task | Hours | Cost |", "|---|---|---|---|"]
        for role, tasks in d["labor"].items():
            for task, v in sorted(tasks.items(), key=lambda kv: -kv[1][2]):
                L_.append(f"| {ROLE_LABEL.get(role, role)} | {task.replace('_', ' ')} | {v[0]:,.0f} | {_fmt(v[2])} |")
        L_.append("")
    # horizon
    L_ += ["## Years 1, 2, 5 and 10", "", "The autonomous lab is ready on day 80 (the middle of 60 to 100) and runs at half "
           "rate for 60 days; the conventional lab runs from day 0. Capital is charged every year.", "",
           "| Arm | Year | Tested | Consumables | Running | Labor | Capital | Total | Per tested |", "|---|---|---|---|---|---|---|---|---|"]
    for arm, d in A.items():
        for Y in d["horizon"]:
            if Y["year"] in (1, 2, 5, 10):
                t = Y["totals"]
                tot = sum(t[c][1] for c in CATEGORIES)
                L_.append(f"| {ARM_LABEL[arm]} | {Y['year']} | {Y['tested']:,} | " + " | ".join(_fmt(t[c][1]) for c in
                          CATEGORIES) + f" | {_fmt(tot)} | {_fmt(tot / max(Y['tested'], 1))} |")
    L_ += ["", "| Arm | Over | Tested | Total (middle) | Per tested |", "|---|---|---|---|---|"]
    for arm, d in A.items():
        for k, v in d["cumulative"].items():
            tot = sum(v["totals"][c][1] for c in CATEGORIES)
            L_.append(f"| {ARM_LABEL[arm]} | {k} | {v['tested']:,} | {_fmt(tot)} | {_fmt(tot / max(v['tested'], 1))} |")
    # dataset
    L_ += ["", "## A dataset of 1,000 tested forests", "", "| Arm | Day reached | Cost (middle, all four categories) | "
           "Per tested |", "|---|---|---|---|"]
    for arm, d in A.items():
        x = d["dataset_1000"]
        if x.get("day") is None:
            L_.append(f"| {ARM_LABEL[arm]} | not reached | | {x.get('note', '')} |")
        else:
            L_.append(f"| {ARM_LABEL[arm]} | {x['day']:,.0f} | {_rng(x['total'])} | {_rng(x['per_tested'])} |")
    e = S_["conventional_equal_output"]
    L_ += ["", f"**The conventional lab at the autonomous lab's output** ({e['tested']:,} tested forests a year, by hand): "
           f"{e['furnaces']} furnaces, {e['gra_fte']} GRA FTE-equivalents and {e['undergrad_hours']:,} undergraduate "
           f"hours; " + ", ".join(f"{c} {_fmt(e['totals'][c][1])}" for c in CATEGORIES) + f"; "
           f"{_fmt(e['per_tested_total'][1])} a tested forest ({_fmt(e['per_tested_total'][0])} to "
           f"{_fmt(e['per_tested_total'][2])}). Its running costs are mostly core-facility SEM and indenter hours.", ""]
    # substrates
    L_ += ["## Substrates: bought or made", "", "The autonomous lab's year of coupons by each route (consumables: wafers, "
           "evaporator time, sources and cutting; labor: coupon making; capital: the in-cell evaporator, amortized). "
           "The cleanroom route follows the operations model: 20 mm coupons, 12 a wafer, four wafers a batch. "
           "'cleanroom, 15 mm' is the same route with DEC-201's one 15 mm format (agent-proposed): 21 coupons a wafer, "
           "84 a batch, and the coupon-making hours scaled by batches (an estimate). With that format the cleanroom "
           "route costs less than the in-cell evaporator, whose case then rests on the science (recipe-specific films "
           "made in the cell) rather than on cost.", "",
           "| Route | Coupons | Consumables | A coupon | Labor h | Labor | Evaporator capital a year | All-in a coupon |",
           "|---|---|---|---|---|---|---|---|"]
    for r in S_["substrates"]:
        L_.append(f"| {r['route']} | {r['coupons']:,} | {_rng(r['consumables'])} | ${r['per_coupon'][1]:.2f} "
                  f"(${r['per_coupon'][0]:.2f} to ${r['per_coupon'][2]:.2f}) | {r['labor_h']:,} | {_fmt(r['labor_usd'])} | "
                  f"{_fmt(r['evaporator_capital_per_year'])} | ${r['per_coupon_all_in']:.2f} |")
    # which numbers matter
    if S_.get("sensitivity"):
        L_ += ["", "## Which numbers matter most", "",
               "Each number alone at its low and its high end, everything else at the middle: the steady year's cost per "
               "tested forest (`econ.sensitivity`). Prices are rows of `prices.csv`; ranges are cost lines with no price "
               "key (BOM capital, the operations model's parts); CONV values are the conventional lab's assumptions, "
               "which also change how many forests it tests. Estimates near the top are the ones worth a quote or a "
               "measurement first.", ""]
        for arm, sv in S_["sensitivity"].items():
            L_ += [f"**{ARM_LABEL.get(arm, arm)}** (middle: ${sv['base']:.2f} a tested forest)", "",
                   "| Number | Kind | Estimate | At its low end | At its high end |", "|---|---|---|---|---|"]
            for x in sv["rows"][:10]:
                L_.append(f"| `{x['key']}` ({x['what']}) | {x['kind']} | {'yes' if x['estimate'] else 'no'} | "
                          f"${x['at_low']:,.2f} | ${x['at_high']:,.2f} |")
            L_.append("")
    # stock
    L_ += ["", "## Reorder points", ""]
    for arm, st in S_["stock"].items():
        L_ += [f"**{arm}**: {st['seeds']} seeds x {st['years']} years of the '{st['scenario']}' market; {st['rule']}. "
               f"Seeds: {st['seed_streams']}.", "",
               "| Item | Use a day | Lead, 99th pct (days) | Reorder at | Order | Orders a year | Days short (all seeds) | "
               "Spend a year |", "|---|---|---|---|---|---|---|---|"]
        for i in st["items"]:
            L_.append(f"| {i['name']} | {i['daily_use']:g} | {i['lead_q99_days']} | {i['reorder_point']:g} | "
                      f"{i['order_qty']:g} | {i['orders_per_year']} | {i['short_days_all_seeds']} | "
                      f"{_fmt(i['spend_per_year'])} |")
        L_.append("")
    u = S_["used"]
    L_ += ["## Used equipment", "", f"Rule (byu-vcl round 6): buy used when s/{u['rule']['s_ref']:g} + d/{u['rule']['d_ref']:g} "
           f">= {u['rule']['score']:g} and it is at most {u['rule']['max_late_d']:g} days later, with s the expected saving "
           "and d the expected days sooner after a dud's risk. "
           f"{u['judged']} BOM lines have a used candidate; {len(u['buy_used'])} pass, {len(u['buy_used_in_baseline'])} "
           f"of them in the baseline ({', '.join(u['buy_used_in_baseline'])}), an expected saving of "
           f"{_fmt(u['expected_saving_baseline_usd'])}. Every line: [`used_trade.csv`](used_trade.csv).", ""]
    # facility
    if S_.get("facility"):
        L_ += ["## Costed from the facility engine (child 1)", "", "Child 1's discrete-event facility "
               "(twin/facility.py, the commit in each fixture's `_provenance`) with the stub truth and a random policy, "
               "seed 0, two years; the ready day is drawn (60 to 100). Fixtures in `twin/tests/fixtures/`. Sixteen "
               "seeds over ten years: [`facility_cost_by_year.md`](facility_cost_by_year.md).", "",
               "| Case | Year | Tested | Consumables | Running | Labor | Capital | Per tested | GRA FTE | Undergraduate h |",
               "|---|---|---|---|---|---|---|---|---|---|"]
        for name, f in S_["facility"].items():
            for Y in f["years"]:
                L_.append(f"| {f['case']} (ready day {f['ready_day']:.0f}) | {Y['year']} | {Y['tested']:,} | " +
                          " | ".join(_fmt(Y["totals"][c][1]) for c in CATEGORIES) +
                          f" | {_fmt(Y['per_tested_total'])} | {Y['gra_fte']} | {Y['undergrad_hours']:,} |")
        L_.append("")
    for arm, d in A.items():
        L_ += [f"## {ARM_LABEL[arm]}: every line", "", "| Category | Line | Low | Middle | High | Prices |",
               "|---|---|---|---|---|---|"]
        for ln in d["lines"]:
            L_.append(f"| {ln['category']} / {ln['sub']} | {ln['item']} | {_fmt(ln['low'])} | {_fmt(ln['mid'])} | "
                      f"{_fmt(ln['high'])} | {', '.join(ln['keys'])} |")
        L_.append("")
    return "\n".join(L_) + "\n"


def write_all():
    OUT.mkdir(parents=True, exist_ok=True)
    Sm = summary()
    (OUT / "summary.json").write_text(json.dumps(Sm, indent=1) + "\n")
    (OUT / "costs.md").write_text(costs_md(Sm))
    with open(OUT / "lines.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["arm", "category", "sub", "item", "qty", "unit", "low", "mid", "high", "keys", "role", "task",
                    "hours"])
        for arm, d in Sm["arms"].items():
            for ln in d["lines"]:
                w.writerow([arm, ln["category"], ln["sub"], ln["item"], ln["qty"], ln["unit"], ln["low"], ln["mid"],
                            ln["high"], ";".join(ln["keys"]), ln["role"], ln["task"], ln["hours"]])
    S.write_used()
    with open(OUT / "reorder_points.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["arm", "item", "name", "daily_use", "lead_q99_days", "reorder_point", "order_qty", "opening_stock",
                    "orders_per_year", "short_days_all_seeds", "seeds_with_a_shortage", "spend_per_year"])
        for arm, st in Sm["stock"].items():
            for i in st["items"]:
                w.writerow([arm] + [i[k] for k in ("item", "name", "daily_use", "lead_q99_days", "reorder_point",
                                                   "order_qty", "opening_stock", "orders_per_year",
                                                   "short_days_all_seeds", "seeds_with_a_shortage", "spend_per_year")])
    return Sm


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "all":
        Sm = write_all()
        from twin import econ_figures
        econ_figures.main(Sm)
        print("wrote", OUT)
    elif cmd == "figure":
        from twin import econ_figures
        econ_figures.main(json.load(open(OUT / "summary.json")))
    else:
        for arm in ARMS:
            L = annual(arm)
            t = L.totals()
            print(f"{arm}: {L.tested:,.0f} tested forests a year")
            for c in CATEGORIES:
                print(f"  {c:12s} {_fmt(t[c][1]):>12s}  ({_fmt(t[c][0])} to {_fmt(t[c][2])})  "
                      f"{_fmt(t[c][1] / max(L.tested, 1)):>8s} a tested forest")
            print(f"  GRA FTE {L.gra_fte():.2f}, undergraduate hours {L.undergrad_hours():,.0f}")
