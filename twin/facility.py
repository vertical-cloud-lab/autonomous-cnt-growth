"""The CNT twin's lab: a discrete-event model of the autonomous cell (and of a conventional lab for comparison).

Ported from byu-vcl's ``vertical-lab/twin/facility.py`` (stations, calendars, breakdowns, helpers booked with each
step) and, for everything specific to this instrument, built on the operations model on PR 70
(``operations/model/des.py``, ping H), whose inputs it reads as they stand: the fault modes
(``operations/data/failure_modes.csv``), planned maintenance (ping E's ``tools/maintenance.csv`` with the
operations overlay), the people's rounds, restocking, coupon making, gas cylinders and the BYU calendar. What the
twin adds to the operations model: recipes chosen by a policy (each with its own growth time, temperature and gas
use), the at-line stations as resources (indenter, layer-thickness metrology, evaporator, optional benchtop SEM),
the UR12e on its MiR250 as a shared resource with ping A's transfer times, several growth cells, multi-year runs on
BYU's holiday calendar, the facility's ready day, decision windows, and an event and consumption record for the
economics (twin/INTERFACES.md sections 4 and 5).

Time is in hours from day 0 at 00:00 (a Monday). One ``Facility`` is one replicate: build it with a ``Config``, a
master seed, a truth and a policy, then ``run()``.

Every number below carries its source; ASSUMPTION marks the ones that have none yet.
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import math
from collections import defaultdict, deque
from dataclasses import asdict, dataclass, field
from pathlib import Path

import numpy as np
import simpy

from twin import INTERFACES_VERSION
from twin import recipe as RC
from twin.calendar import H_DAY, Calendar

ROOT = Path(__file__).resolve().parents[1]
H_YEAR = 365.25 * H_DAY


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


OPS = _load("twin_ops_params", ROOT / "operations" / "model" / "params.py")   # the operations model's loader

# ---------------------------------------------------------------------------------------------- random streams
# INTERFACES.md section 6. The ids are the ones in twin/seeding.py (child 5's module, which owns the seed record);
# they are repeated here so the engine does not depend on that module's other contents.
STREAM = dict(facility=1, failures=2, readiness=3, truth=4, policy=5, supply=6, torch=7, design=8)


class Streams:
    """A replicate's generators, each built once from [master, stream id, sub ids...] and never re-seeded."""

    def __init__(self, master: int):
        self.master = int(master)
        self.rngs = {k: np.random.default_rng([self.master, v]) for k, v in STREAM.items()}

    def __getitem__(self, k) -> np.random.Generator:
        return self.rngs[k]

    def sub(self, name: str, i: int) -> np.random.Generator:
        key = f"{name}:{i}"
        if key not in self.rngs:
            self.rngs[key] = np.random.default_rng([self.master, STREAM[name], int(i)])
        return self.rngs[key]

    def fit_seed(self) -> int:
        return int(self.rngs["torch"].integers(2 ** 31))


# ---------------------------------------------------------------------------------------------- station constants
CYCLE = dict(
    load_min=2.0, purge_min=3.0, ramp_c_per_min=150.0, settle_min=1.0, reduce_min=5.0, unload_min=2.0,
    cool_ref_min=37.45, T_ref_c=750.0, T_room_c=25.0, T_pick_c=60.0, spread_frac=0.095, hot_frac=0.55,
    source="run 5's S8 cycle (claude/simulation-wave simulation/power-utilities/model/run_model.py, 'fast': load 2 "
           "min, pump-and-backfill purge 3 min, 150 C/min ramp plus 60 s settle, 5 min reduce, growth, cool, unload 2 "
           "min) with run 1's cool-down to 60 C, 37.45 min (cross-check T1; operations/data/params.yaml pick_60C = "
           "65.29 min at 750 C and 10 min growth); spread 0 to +9.5 % a run (run 5's Monte Carlo). The cool time is "
           "scaled with ln((T_s - 25)/35) from 750 C (Newton cooling; ASSUMPTION for other temperatures)")
GAS_STEPS = dict(
    heat_ar_slpm=0.5, reduce_ar_slpm=0.4, reduce_h2_slpm=0.2, cool_ar_slpm=1.0, window_ar_slpm=0.1,
    source="operations/model/params.py gas_per_run: three pump-and-backfills of the cell volume (IF-12 2.92 L and "
           "4.31 L, mean), heat in 500 sccm Ar, reduce in Ar 400 + H2 200 sccm, cool in 1 slpm Ar, two purged "
           "viewports at 50 sccm Ar each through the run (C12); the growth step uses the recipe's own flow and "
           "fractions (twin)")
ROBOT_S = dict(
    S1=122.1, S2=135.9, S3=126.5, S4=72.2, to_archive=126.5, sem_leg=126.5, metrology_detour=30.0, fetch=126.5,
    source="design/robotics/cell/out/checks.md on claude/video-v3 (ping A, results at d21dda8): S1 hotel to growth "
           "tray 122.1 s, S2 growth tray to the indenter 135.9 s, S3 indenter to the hotel 126.5 s, S4 docking to "
           "charge 72.2 s; growth tray straight to the hotel, the SEM legs and fetching a waiting forest are taken as "
           "S3 (ASSUMPTION); the metrology detour adds 30 s of driving (ASSUMPTION). The robot parks on its charger "
           "between runs (design/robotics/cell/README.md), so the battery is not modeled")
STATIONS = dict(
    indent_min=15.0, cyclic_min=6.0, metrology_s=65.0, sem_min=10.0,
    evap_batch_min=71.0, evap_batch_n=7, evap_witness=1, evap_robot_min=26.5,
    source=dict(
        indent_min="one at-line indentation with its recovery hold, 10 to 15 min (operations README; virtual_lab "
                   "OPS indent_min 15); run 5's post steps weigh 2 min + indent 7.5 min + transfer 1 + store 1.5",
        cyclic_min="POC-501 plan: 100 cycles at 1 Hz between 5 and 20 % strain on one spot (REQ-506), plus "
                   "approach and retract: 6 min (ASSUMPTION)",
        metrology_s="ping F (metrology/README.md): about 25 s of measuring, about 65 s a coupon with the robot's "
                    "place and pick (Film Sense FS-8 on a custom station; DEC-251, agent-proposed)",
        sem_min="metrology/sem-survey.md: pump-down 90 s and vent 15 s (SEC SNE-Alpha), an image in under 60 s "
                "(Phenom XL); three stripes at two magnifications, 10 min (ASSUMPTION)",
        evap="design/substrate/out/throughput.md: 8 carriers (7 coupons and a witness) in 71 min door to door; "
             "9.7 h of robot time a week for 22 batches, 26.5 min a batch (loading, unloading and flipping)"))
FILM = dict(fe_sd=0.04, al_sd=0.05, meas_fe_nm=0.01, meas_al_nm=0.05,
            source="deposition scatter: QCM, Fe 4 % and Al2O3 5 % (virtual_lab NOISE dFe, dAl; DEC-251); "
                   "ellipsometer precision about 0.01 nm Fe (ping F's model); 0.05 nm Al2O3 (ASSUMPTION)")
HE_CYLINDER = dict(content_ft3=291.0, usable_frac=0.95, connected=1, change_min=30.0,
                   source="ASSUMPTION: a size 300 helium cylinder (about 291 ft3); the operations model has no He "
                          "because the baseline recipe uses none")
GAS_KEY = dict(argon="Ar", hydrogen="H2", ethylene="C2H4", helium="He")   # INTERFACES.md section 5 names
DEFAULT_LOTS = [(fe, al) for al in (10.0, 30.0) for fe in (0.5, 1.0, 2.0, 3.0, 4.5)]
CONVENTIONAL = dict(
    load_min=15.0, heat_min=30.0, reduce_min=10.0, cool_min=60.0, unload_min=10.0, hands_on_min=60.0,
    runs_per_day_max=3, days=(0, 1, 2, 3, 4), height_min=20.0, core_sem_h=0.25,
    indent_session=(3, 9.0, 8.0), indent_h=0.75, indent_hands_on_min=60.0, review_h=13.0,
    source="Rob's group's hot-wall practice by hand, with child 3's CONV mid values (twin/econ.py on "
           "claude/twin-econ, read 2026-12-12 23:10 UTC) so the twin has one conventional lab: 3 runs a workday "
           "(Oliver et al. 2013, Rev. Sci. Instrum. 84, 115105: 2 to 4 by hand), 60 min of a person's hands-on time a "
           "run, height from a cleaved cross section or an optical side view (20 min of a person, 0.25 h of the "
           "core facility's SEM), and a shared nanoindenter at 0.75 h of instrument time and 60 min of a person a "
           "tested forest. The tube furnace's timing is an ASSUMPTION consistent with Hutchison 2008 (BYU: a 25 min "
           "ramp to 750 C in H2, then cooling under Ar for 40 to 90 min): load and purge 15 min, heat 30, reduce "
           "10, the growth, cool 60, unload 10, done by 5 pm. ASSUMPTION: the indenter is booked one day a week "
           "(Thursday from 9 am, up to 8 h, so up to 10 forests); which forests are tested is the policy's choice "
           "(child 3 assumes half)")


# ---------------------------------------------------------------------------------------------- configuration
@dataclass
class Config:
    kind: str = "autonomous"            # autonomous | conventional
    n_cells: int = 1
    hotel_pockets: int = 72             # DEC-960 and DEC-964 (agent-proposed): three 24-pocket plates
    in_process: int = 2                 # operations: carriers out at the growth tray and the indenter
    coupon_route: str = "cleanroom"     # cleanroom (DEC-304) | evaporator (design/substrate, agent-proposed)
    metrology: bool = True              # ping F's at-line ellipsometer (DEC-251, agent-proposed)
    sem: bool = False                   # optional benchtop SEM (metrology/sem-survey.md; not in the BOM)
    indenter_units: int = 1             # DEC-524: the custom at-line indenter
    run_policy: str = "unattended"      # operations: unattended | weeknights | attended (RISK-953)
    readiness_days: tuple = (60.0, 80.0, 100.0)   # triangular (low, mode, high): the lab's twin standard
    start_date: str = "2028-01-03"      # day 0 (a Monday)
    faults_scale: float = 1.0
    remote_reset: bool = False
    decision: str = "nominal"           # decision windows: none | nominal | slow
    approved_box: tuple | None = None   # (lo, hi) arrays in physical units; None: the whole recipe box
    queue_target: int | None = None     # requests the facility keeps queued (default: 2 per cell, 8 with the evaporator)
    tg_cap_min: float | None = None     # optional cap on growth time (operations' sensitivity)
    ops_overrides: dict = field(default_factory=dict)
    record_events: bool = False         # keep every Event (large); the Ledger is always kept

    def to_dict(self):
        d = asdict(self)
        d["approved_box"] = None if self.approved_box is None else [list(map(float, b)) for b in self.approved_box]
        return d


DECISIONS = {
    "none": None,
    "nominal": dict(review_h=8.5, review_min=30.0, signoff_lag_h=2.0, meeting=(4, 13.0, 30.0),
                    conv_review=(13.0, (0, 1, 2, 3, 4))),
    "slow": dict(review_h=8.5, review_min=30.0, signoff_lag_h=26.0, meeting=(0, 9.0, 60.0),
                 conv_review=(13.0, (1, 3))),
    "source": "byu-vcl round 5 DECISIONS (vertical-lab/twin/round5.py): reviews on working days, a weekly meeting, "
              "a sign-off window for steps outside what a person approved. CNT case: the staffed-morning review of "
              "the night's runs and the queue (operations H02, 8:30, 30 min, REQ-104 and REQ-920); requests outside "
              "the approved envelope wait for the next review at least 2 h later; weekly meeting Friday 13:00 "
              "(nominal) or Monday 09:00 (slow); the conventional lab picks recipes at a 13:00 review",
}


# ---------------------------------------------------------------------------------------------- the ledger
class Ledger:
    """Per-day sums of every consumption key (INTERFACES.md section 5) and of busy hours by station."""

    def __init__(self, n_days: int):
        self.n = n_days
        self.use = defaultdict(lambda: np.zeros(n_days))
        self.busy = defaultdict(lambda: np.zeros(n_days))
        self.count = defaultdict(lambda: np.zeros(n_days))

    def _d(self, t):
        return min(max(int(t // H_DAY), 0), self.n - 1)

    def add(self, t, use: dict):
        d = self._d(t)
        for k, v in use.items():
            if isinstance(v, dict):
                for k2, v2 in v.items():
                    self.use[f"{k}.{k2}"][d] += v2
            elif isinstance(v, list):
                for part, q in v:
                    self.use[f"parts.{part}"][d] += q
            else:
                self.use[k][d] += v

    def busy_add(self, station, t0, t1):
        """Spread busy hours over the days they fall in."""
        t = t0
        while t < t1 - 1e-12:
            d = self._d(t)
            e = min(t1, (int(t // H_DAY) + 1) * H_DAY)
            self.busy[station][d] += e - t
            t = e

    def tick(self, key, t, n=1.0):
        self.count[key][self._d(t)] += n

    def window(self, arr, t0_h, t1_h):
        a, b = self._d(t0_h), min(self.n, int(math.ceil(t1_h / H_DAY)))
        return float(arr[a:b].sum())

    def to_dict(self, t0_h, t1_h):
        return dict(use={k: self.window(v, t0_h, t1_h) for k, v in sorted(self.use.items())},
                    busy_h={k: self.window(v, t0_h, t1_h) for k, v in sorted(self.busy.items())},
                    counts={k: self.window(v, t0_h, t1_h) for k, v in sorted(self.count.items())})


# ---------------------------------------------------------------------------------------------- the facility
class Facility:
    def __init__(self, cfg: Config, master_seed: int, truth, policy, horizon_days: float):
        self.cfg = cfg
        self.seed = int(master_seed)
        self.S = Streams(self.seed)
        self.truth, self.policy = truth, policy
        self.horizon_h = float(horizon_days) * H_DAY
        self.start = dt.date.fromisoformat(cfg.start_date)
        self.cal = Calendar(self.start, int(math.ceil(horizon_days)) + 2)
        self.env = simpy.Environment()
        self.ledger = Ledger(int(math.ceil(horizon_days)) + 2)
        self.events = [] if cfg.record_events else None
        # the operations model's inputs, as they stand on PR 70
        ov = dict({"hotel.pockets": cfg.hotel_pockets, "hotel.in_process": cfg.in_process,
                   "policy": cfg.run_policy, "people.remote_reset": cfg.remote_reset,
                   "faults_scale": cfg.faults_scale}, **cfg.ops_overrides)
        if cfg.coupon_route == "evaporator":
            ov["coupon_route"] = "evaporator"
        self.P = OPS.load(**ov)
        self.dec = DECISIONS.get(cfg.decision)
        # the ready day: triangular on [60, 100] days with mode 80 (readiness stream)
        lo, mode, hi = cfg.readiness_days
        self.ready_day = float(self.S["readiness"].triangular(lo, mode, hi)) if hi > lo else float(lo)
        self.ready_h = self.ready_day * H_DAY
        self.r_fac = self.S["facility"]
        self.r_truth = self.S["truth"]
        self.r_policy = self.S["policy"]
        # resources
        env = self.env
        self.robot = simpy.PriorityResource(env, capacity=1)
        self.indenter = simpy.Resource(env, capacity=cfg.indenter_units)
        self.sem = simpy.Resource(env, capacity=1) if cfg.sem else None
        self.metro = simpy.Resource(env, capacity=1) if cfg.metrology else None
        self.evap = simpy.Resource(env, capacity=1) if cfg.coupon_route == "evaporator" else None
        # people (counted, not limited: operations' approach, with the response-time model for calls)
        self.person = defaultdict(float)          # hours by task category
        self.person_skill = defaultdict(float)
        self.person_detail = defaultdict(float)
        # hotel and coupons
        hp = self.P["hotel"]
        self.fresh_max = hp["pockets"] - hp["in_process"]
        self.hotel_fresh = []                     # coupon dicts in fresh pockets (unassigned)
        self.hotel_ready = []                     # coated or assigned coupons, ready to grow (evaporator route)
        self.archive = 0                          # tested carriers waiting for the swap
        self.waiting_test = deque()               # forests in pockets waiting for the indenter
        self.waiting_sem = deque()
        self.cabinet = defaultdict(int)           # lot id -> coupons in stock (cleanroom) or 'bare'
        self.lots = {}                            # lot id -> dict(Fe, AlOx, Fe_act, AlOx_act)
        self.n_lot = 0
        c = self.P["coupons"]
        if cfg.coupon_route == "cleanroom":
            per = c["start_stock"] // len(DEFAULT_LOTS)
            for fe, al in DEFAULT_LOTS:
                self.cabinet[self._new_lot(fe, al)] += per
        else:
            self.cabinet["bare"] += c["start_stock"]
        # gas
        self.gas = {k: dict(v) for k, v in self.P["gas"].items()}
        he = dict(HE_CYLINDER)
        he["usable_L"] = he["content_ft3"] * OPS.FT3_L * he["usable_frac"]
        self.gas["helium"] = he
        self.gas_left = {g: v["usable_L"] * v["connected"] for g, v in self.gas.items()}
        self.cylinders = defaultdict(float)
        self.pending_gas = set()
        # queue of requests and results
        self.queue = deque()
        self.hold = []                            # requests waiting for a sign-off window
        self.history = []
        self.inflight = 0
        self.open_req = {}                        # req_id -> None: requests accepted and not yet reported back
        self.run_id = 0
        self.kick = env.event()
        self.last_ask_h = -1e9
        self.ask_blocked = False
        self.n = defaultdict(int)
        self.state_h = [defaultdict(float) for _ in range(cfg.n_cells)]
        self.faults = defaultdict(int)
        self.down_by_mode = defaultdict(float)
        self.maint = defaultdict(int)
        self.parts_usd = defaultdict(float)
        self.waits = defaultdict(float)           # hours requests waited for decision windows
        # requests kept ahead of the cells: 2 a cell; with the evaporator, a full batch of 7 on top of a low mark of 2
        # coated coupons a cell (a batch takes about 98 min with the robot's loading, under 2 runs) on each side
        self.evap_low = 2 * cfg.n_cells
        self.qt = cfg.queue_target or (STATIONS["evap_batch_n"] + 2 * self.evap_low if cfg.coupon_route == "evaporator"
                                       else 2 * cfg.n_cells)
        # failure modes per cell (cell-level parts) and shared (robot, software, safety, power, gas panel)
        self.cells = []
        for k in range(cfg.n_cells):
            self.cells.append(dict(k=k, op_h=0.0, hot_h=0.0, runs=0, next_fail={}, mstate={}, hold_until=0.0,
                                   last_selftest=0.0, last_leaktest=0.0, need_leaktest=False))
        self.shared_hold_until = 0.0
        self.indenter_down_until = 0.0
        self.spares = {m["id"]: m["spares"] for m in self.P["faults"]}
        self.spare_back = defaultdict(list)
        for c_ in self.cells:
            for i, m in enumerate(self.P["faults"]):
                self._draw_next(c_, m, first=True)
            for j, k in enumerate(self.P["maintenance"]):
                ph = self.S.sub("failures", 900 + j).uniform(0, 1) * k["interval"]
                c_["mstate"][k["id"]] = dict(last_runs=-ph if k["basis"] == "runs" else 0,
                                             last_op=-ph if k["basis"] == "op_hours" else 0.0,
                                             last_hot=-ph if k["basis"] == "hot_hours" else 0.0,
                                             last_t=-ph * H_DAY if k["basis"] == "days" else 0.0)

    # ------------------------------------------------------------------------------------------ helpers
    def _new_lot(self, fe, al, rng=None):
        rng = rng or self.S.sub("facility", 7)
        self.n_lot += 1
        lid = f"L{self.n_lot:04d}"
        self.lots[lid] = dict(Fe=float(fe), AlOx=float(al), Fe_act=float(fe * math.exp(rng.normal(0, FILM["fe_sd"]))),
                              AlOx_act=float(al * math.exp(rng.normal(0, FILM["al_sd"]))))
        return lid

    def _shared(self, m) -> bool:
        comp = m["component"].lower()
        return any(s in comp for s in ("robot", "supervisor", "safety", "building", "gas panel", "wrist", "raspberry"))

    def _modes(self, c_):
        """Fault modes a cell's runs draw: its own parts, plus the shared ones on cell 0 (an approximation for
        several cells: a shared fault holds every cell but does not abort the other cells' runs)."""
        return [m for m in self.P["faults"] if m["stops"] == "indenter" or not self._shared(m) or c_["k"] == 0]

    def _rmode(self, c_, m):
        return self.S.sub("failures", 100 * (c_["k"] + 1) + self.P["faults"].index(m))

    def _draw_next(self, c_, m, first=False):
        b = m["basis"]
        if b in ("op_hours", "hot_hours", "cal_hours"):
            x = self._rmode(c_, m).exponential(m["mean_between"])
            base = {"op_hours": c_["op_h"], "hot_hours": c_["hot_h"], "cal_hours": self.env.now}[b]
            c_["next_fail"][m["id"]] = base + x
        else:
            c_["next_fail"][m["id"]] = None

    def _event(self, t0, t1, station, what, run_id=None, unit=0, person=None, wait_h=0.0, fault=None, use=None,
               busy=True):
        """Every booking and every consumption goes through here: the ledger always, the event list if recorded.
        ``busy=False`` for summary records (a whole run, a fault, a delivery) whose time is not a station's work."""
        if use:
            self.ledger.add(t0, use)
        if busy and station not in ("person",):
            self.ledger.busy_add(station, t0, t1)
        if self.events is not None:
            self.events.append(dict(t0_h=round(t0, 4), t1_h=round(t1, 4), station=station, unit=unit, what=what,
                                    run_id=run_id, person=person, wait_h=round(wait_h, 4), fault=fault, use=use))

    def _ptask(self, t0, minutes, task, skill, category, t_end=None, run_id=None):
        if t0 >= self.horizon_h:
            return
        h = minutes / 60.0
        self.person[category] += h
        self.person_skill[skill] += h
        self.person_detail[task] += h
        self._event(t0, t_end if t_end is not None else t0 + h, "person", task, run_id=run_id,
                    person=dict(skill=skill, task=category, minutes=minutes), use={"person_min": {category: minutes}})

    def _state(self, k, t0, t1, st):
        t1c = min(t1, self.horizon_h)
        if t1c > t0:
            self.state_h[k][st] += t1c - t0

    def _kick(self):
        if not self.kick.triggered:
            self.kick.succeed()
        self.kick = self.env.event()

    def response(self, t):
        """When a person arrives for an unplanned call made at t (operations' model)."""
        lo, hi = self.P["people"]["response_min"]
        r = self.r_fac
        s = self.cal.next_staffed(t)
        if s == t:
            arr = t + r.uniform(lo, hi) / 60.0
            return arr if self.cal.is_staffed(arr) else self.cal.next_staffed(arr)
        return s + r.uniform(0, self.P["people"]["morning_find_min"]) / 60.0

    def allowed(self, t, need_h):
        pol = self.P["policy"]
        cal = self.cal
        if pol == "unattended":
            return True, t
        if cal.is_staffed(t):
            if pol == "attended" and cal.window_end(t) - t < need_h:
                return False, cal.next_staffed(cal.window_end(t) + 1e-6)
            return True, t
        if pol == "attended":
            return False, cal.next_staffed(t)
        if pol == "weeknights":
            nxt = cal.next_staffed(t)
            gap = nxt - cal.last_window_end(t)
            return (True, t) if gap <= self.P["weeknight_max_gap_h"] else (False, nxt)
        raise ValueError(pol)

    # ------------------------------------------------------------------------------------------ recipes
    def cycle_parts(self, x, rng):
        """Cell minutes by step for physical recipe x (10 values), with the run's spread."""
        T_s, t_g = float(x[0]), float(x[RC.I_TG])
        if self.cfg.tg_cap_min:
            t_g = min(t_g, self.cfg.tg_cap_min)
        c = CYCLE
        heat = (T_s - c["T_room_c"]) / c["ramp_c_per_min"] + c["settle_min"]
        cool = c["cool_ref_min"] * math.log((T_s - c["T_room_c"]) / (c["T_pick_c"] - c["T_room_c"])) / math.log(
            (c["T_ref_c"] - c["T_room_c"]) / (c["T_pick_c"] - c["T_room_c"]))
        u = rng.uniform(1.0, 1.0 + c["spread_frac"])
        parts = dict(load=c["load_min"], purge=c["purge_min"], heat=heat, reduce=c["reduce_min"], grow=t_g,
                     cool=cool, unload=c["unload_min"])
        for k in ("purge", "heat", "reduce", "cool"):
            parts[k] *= u
        parts["cool"] += self.P["cycle"].get("extra_min", 0.0)
        return parts

    def gas_use(self, x, parts):
        """Standard liters by gas for one run (recipe flows in the growth step, operations' flows elsewhere)."""
        g = GAS_STEPS
        xc, xh, xhe, xar = (float(v[0]) for v in RC.gas(np.atleast_2d(x)))
        Q = float(x[7]) / 1000.0                     # slpm
        tg = parts["grow"]
        total = sum(parts.values())
        v = sum(OPS.CELL_VOLUME_L) / 2
        ar = (OPS.BACKFILLS * v + parts["heat"] * g["heat_ar_slpm"] + parts["reduce"] * g["reduce_ar_slpm"]
              + parts["cool"] * g["cool_ar_slpm"] + total * g["window_ar_slpm"] + Q * xar * tg)
        return dict(argon=ar, hydrogen=parts["reduce"] * g["reduce_h2_slpm"] + Q * xh * tg,
                    ethylene=Q * xc * tg, helium=Q * xhe * tg)

    def in_box(self, x):
        b = self.cfg.approved_box
        if b is None:
            return True
        lo, hi = (np.asarray(v, float) for v in b)
        return bool(np.all(x >= lo - 1e-9) and np.all(x <= hi + 1e-9))

    # ------------------------------------------------------------------------------------------ the policy
    def fidelities(self):
        if self.cfg.kind == "conventional":
            return ["final", "indent"]
        f = ["insitu", "indent", "indent_cyclic"]
        return f + (["sem"] if self.cfg.sem else [])

    def budget(self, n):
        t = self.env.now
        lots = None
        if self.cfg.coupon_route == "cleanroom":
            cnt = defaultdict(int)
            for cp in self.hotel_fresh:
                cnt[cp["lot"]] += 1
            lots = [dict(lot=k, Fe=self.lots[k]["Fe"], AlOx=self.lots[k]["AlOx"], n_hotel=v,
                         n_cabinet=self.cabinet.get(k, 0)) for k, v in sorted(cnt.items())]
        return dict(n=int(n), t_now_h=t, horizon_h=self.horizon_h, runs_done=len(self.history),
                    runs_inflight=self.inflight, open_requests=list(self.open_req),
                    fidelities=self.fidelities(), approved_box=self.cfg.approved_box,
                    coupon_route=self.cfg.coupon_route, catalyst_lots=lots, ready_h=self.ready_h,
                    staffed_now=self.cal.is_staffed(t), interfaces=INTERFACES_VERSION)

    def ask(self, force=False):
        """Ask the policy for requests to fill the queue up to the target, as far as coupons allow."""
        t = self.env.now
        if t < self.ready_h - 2.0 or t >= self.horizon_h:
            return 0
        if self.ask_blocked and not force and t - self.last_ask_h < 24.0:
            return 0
        if self.cfg.kind == "conventional" and not force:
            return 0
        room = self.qt - len(self.queue) - len(self.hold)
        if self.cfg.coupon_route == "cleanroom":
            room = min(room, len(self.hotel_fresh) - len(self.queue))
        else:   # coated coupons count against the target; uncoated requests need a bare coupon each
            room = min(room - len(self.hotel_ready),
                       len(self.hotel_fresh) - sum(1 for r in self.queue if not r.get("_coating")))
        if room <= 0:
            return 0
        reqs = self.policy.propose(self.history, self.budget(room), self.r_policy) or []
        self.last_ask_h = t
        self.ask_blocked = len(reqs) == 0
        n = 0
        for r in reqs[:room]:
            r = dict(r)
            r["recipe"] = RC.as_array(r["recipe"])
            lo, hi = RC.lows_highs()
            r["recipe"] = np.clip(r["recipe"], lo, hi)
            r.setdefault("fidelity", "indent")
            if r["fidelity"] not in self.fidelities():   # grow-only means the same in both labs; else indent
                r["fidelity"] = {"insitu": "final", "final": "insitu"}.get(r["fidelity"], "indent")
                if r["fidelity"] not in self.fidelities():
                    r["fidelity"] = "indent"
            r["t_proposed_h"] = t
            if r.get("req_id") is not None:            # the policy hears back on it (a result, or its absence here)
                self.open_req[r["req_id"]] = None
            if self.dec and not self.in_box(r["recipe"]):
                self.hold.append(r)
                self.n["signoff_requests"] += 1
            else:
                self.queue.append(r)
            n += 1
        if n:
            self._kick()
        return n

    def _signoff(self, t):
        """A review: approve held requests proposed at least the sign-off lag ago."""
        lag = self.dec["signoff_lag_h"]
        keep = []
        for r in self.hold:
            if t - r["t_proposed_h"] >= lag:
                self.waits["signoff"] += t - r["t_proposed_h"]
                self.queue.append(r)
                self._ptask(t, 2.0, "sign off a request outside the approved envelope", "researcher", "decide")
                self.n["signoffs"] += 1
            else:
                keep.append(r)
        if len(keep) != len(self.hold):
            self.hold = keep
            self._kick()

    # ------------------------------------------------------------------------------------------ people's routine
    def daily(self):
        env, cal, P = self.env, self.cal, self.P
        rounds = P["people"]["rounds"]
        for d in range(int(self.horizon_h // H_DAY) + 1):
            if not cal.staffed_day[d]:
                continue
            for hhmm, kind in rounds:
                t = d * H_DAY + hhmm / 60.0
                if t < env.now:
                    continue
                yield env.timeout(t - env.now)
                if t >= self.horizon_h:
                    return
                if kind == "morning":
                    self._ptask(t, P["people"]["morning_round_min"], "morning check (alarms, log, gauges)",
                                "operator", "review")
                    if t >= self.ready_h:
                        self._ptask(t, P["people"]["data_review_min"], "data review and next campaign (H02)",
                                    "researcher", "review")
                        if self.dec:
                            self._signoff(t)
                    self.make_coupons(t, d)
                    self.gas_check(t)
                self.restock(t, scheduled=True)
                self.ask()
            if self.dec and t >= self.ready_h:
                wd, hh, mins = self.dec["meeting"]
                if (self.start + dt.timedelta(days=d)).weekday() == wd:
                    tm = d * H_DAY + hh
                    if tm > env.now:
                        yield env.timeout(tm - env.now)
                    self._ptask(tm, mins, "weekly decision meeting (PI and researcher)", "researcher", "decide")
                    self._ptask(tm, mins, "weekly decision meeting (PI and researcher)", "PI", "decide")

    def make_coupons(self, t, d):
        c = self.P["coupons"]
        wd = (self.start + dt.timedelta(days=d)).weekday()
        if wd not in c["make_days"]:
            return
        stock = sum(self.cabinet.values())
        if stock >= c["target_stock"]:
            return
        for _ in range(c["batches_per_make_day"]):
            if sum(self.cabinet.values()) >= c["target_stock"]:
                break
            nb = c["coupons_per_batch"]
            if self.cfg.coupon_route == "cleanroom":
                fe, al = self._choose_lot()
                self.cabinet[self._new_lot(fe, al)] += nb
                use = dict(wafers=c["wafers_per_batch"], coupons_produced=dict(cleanroom=nb),
                           cleanroom_evaporator_h=c["evaporator_hours_per_batch"])
            else:
                self.cabinet["bare"] += nb
                use = dict(wafers=c["wafers_per_batch"], coupons_produced=dict(bare=nb))
            self._ptask(t, c["person_min_per_batch"], c["task"], c["skill"], "prep")
            self._event(t, t, "cleanroom" if self.cfg.coupon_route == "cleanroom" else "bench", "make_coupons",
                        use=use, busy=False)
            self.n["coupon_batches"] += 1
            self.n["coupons_made"] += nb

    def _choose_lot(self):
        """The catalyst for a cleanroom batch: the policy's choice if it has ``catalyst_lots``, else the most-requested
        (Fe, Al2O3) of the queue and the last 50 requests that is farthest (in log space) from every lot in stock, else
        the next rung of a default ladder."""
        f = getattr(self.policy, "catalyst_lots", None)
        if f is not None:
            out = f(self.history, self.budget(1), self.r_policy)
            if out:
                return float(out[0][0]), float(out[0][1])
        want = [r["recipe"] for r in list(self.queue)[-50:]] + [h["request"]["recipe"] for h in self.history[-50:]]
        have = [(self.lots[k]["Fe"], self.lots[k]["AlOx"]) for k, v in self.cabinet.items() if v > 0 and k != "bare"]
        if want:
            best, bd = None, -1.0
            for x in want:
                fe, al = float(x[RC.I_FE]), float(x[2])
                d = min((abs(math.log(fe / a)) + abs(math.log(al / b)) for a, b in have), default=9.0)
                if d > bd:
                    best, bd = (fe, al), d
            if bd > 0.15:
                return best
        i = self.n["ladder"] % len(DEFAULT_LOTS)
        self.n["ladder"] += 1
        return DEFAULT_LOTS[i]

    def restock(self, t, scheduled):
        """Swap tested forests out of the hotel and load fresh carriers (operations' H03 and H04)."""
        hp = self.P["hotel"]
        if t < self.ready_h - 24.0:
            return
        # untested forests (waiting for the indenter) leave the hotel at the swap for a side rack, as in the
        # operations model, where they don't hold pockets; the robot fetches them from there (ROBOT_S fetch)
        occupied = len(self.hotel_fresh) + len(self.hotel_ready)
        room = self.fresh_max - occupied
        n_out = self.archive
        stock = sum(self.cabinet.values())
        n_in = int(max(0, min(room + 0, stock)))
        if n_out == 0 and n_in == 0:
            return
        if scheduled and n_out == 0 and n_in == 0:
            return
        self.archive = 0
        for _ in range(n_in):
            self.hotel_fresh.append(self._take_coupon())
        if self.cfg.kind != "conventional":     # by hand, this is inside the run's 60 min of hands-on time
            minutes = hp["swap_fixed_min"] + hp["swap_min_per_carrier"] * (n_out + n_in)
            self._ptask(t, minutes, "restock the hotel (swap carriers, H03)", "operator", "stock")
            self._ptask(t, hp["prep_min_per_carrier"] * max(n_out, n_in),
                        "carrier prep (forest to archive, clean carrier, load coupon, H04)", "operator", "load")
        self.n["restocks"] += 1
        self.n["forests_out"] += n_out
        if n_in:
            self.ask_blocked = False
            self._kick()

    def _take_coupon(self):
        if self.cfg.coupon_route != "cleanroom":
            self.cabinet["bare"] -= 1
            return dict(lot="bare")
        # the lot most wanted (nearest to queued requests) that the hotel has least of
        lots = [k for k, v in self.cabinet.items() if v > 0]
        demand = defaultdict(float)
        for r in list(self.queue) + [h["request"] for h in self.history[-30:]]:
            demand[self._nearest_lot(r["recipe"], lots)] += 1.0
        have = defaultdict(int)
        for cp in self.hotel_fresh:
            have[cp["lot"]] += 1
        k = max(lots, key=lambda L: (demand.get(L, 0.0) + 0.5) / (have.get(L, 0) + 1.0))
        self.cabinet[k] -= 1
        if self.cabinet[k] <= 0:
            del self.cabinet[k]
        return dict(lot=k)

    def _nearest_lot(self, x, lots):
        fe, al = float(x[RC.I_FE]), float(x[2])
        return min(lots, key=lambda L: abs(math.log(fe / self.lots[L]["Fe"])) + abs(math.log(al / self.lots[L]["AlOx"])))

    def gas_check(self, t):
        """Morning check: change any cylinder that won't last to the next staffed morning (operations)."""
        nxt = self.cal.next_staffed(self.cal.window_end(t) + 1e-6)
        hours = nxt + (self.cal.end_h - self.cal.start_h) - t
        recent = self.history[-20:]
        per_run = defaultdict(float)
        if recent:
            for h in recent:
                for g, v in h.get("gas_sL", {}).items():
                    per_run[g] += v / len(recent)
        else:
            per_run.update({g: v["per_run_L"] for g, v in self.P["gas"].items()})
        runs = hours / (65.3 / 60.0) * self.cfg.n_cells
        for g in self.gas:
            if self.gas_left[g] < runs * per_run.get(g, 0.0) * self.P["people"]["gas_margin"]:
                self.pending_gas.add(g)

    def change_cylinder(self, g, t):
        v = self.gas[g]
        self.cylinders[g] += 1
        self.gas_left[g] = min(self.gas_left[g] + v["usable_L"], v["usable_L"] * v["connected"])
        self._ptask(t, v["change_min"], f"gas cylinder change ({g})", "trained operator (gas)", "maintain")
        self._event(t, t, "gas", "cylinder_change", use=dict(cylinders={g: 1.0}), busy=False)
        for c_ in self.cells:
            c_["need_leaktest"] = True

    # ------------------------------------------------------------------------------------------ the cell
    def next_job(self, c_):
        """Pop the next request that can start now, with its coupon. On the evaporator route the coated coupons in
        the hotel already carry their requests, so they run even when the queue of uncoated requests is empty."""
        if self.cfg.coupon_route == "cleanroom":
            if not self.queue or not self.hotel_fresh:
                return None
            r = self.queue.popleft()
            lots = sorted({cp["lot"] for cp in self.hotel_fresh})
            L = self._nearest_lot(r["recipe"], lots)
            i = next(i for i, cp in enumerate(self.hotel_fresh) if cp["lot"] == L)
            cp = self.hotel_fresh.pop(i)
            lot = self.lots[L]
            x = r["recipe"].copy()
            x_act = x.copy()
            x[RC.I_FE], x[2] = lot["Fe"], lot["AlOx"]
            x_act[RC.I_FE], x_act[2] = lot["Fe_act"], lot["AlOx_act"]
            return dict(req=r, coupon=cp, x_nom=x, x_act=x_act, snapped=bool(abs(math.log(r["recipe"][RC.I_FE] /
                        lot["Fe"])) > 1e-6 or abs(math.log(r["recipe"][2] / lot["AlOx"])) > 1e-6))
        # evaporator route: the next coated coupon (the evaporator coats requests in queue order)
        if not self.hotel_ready:
            return None
        cp = self.hotel_ready.pop(0)
        return cp["job"]

    def cell_proc(self, c_):
        env, cal, P = self.env, self.cal, self.P
        k = c_["k"]
        while env.now < self.horizon_h:
            t = env.now
            if t < self.ready_h:
                self._state(k, t, self.ready_h, "before the facility is ready")
                yield env.timeout(self.ready_h - t)
                self.ask(force=True)
                continue
            hold = max(self.shared_hold_until, c_["hold_until"])
            if hold > t:
                self._state(k, t, hold, "held by a shared fault or task")
                yield env.timeout(hold - t)
                continue
            need = (65.3 * (1 + CYCLE["spread_frac"])) / 60.0
            ok, resume = self.allowed(t, need)
            if not ok:
                resume = min(resume, self.horizon_h)
                self._state(k, t, resume, "not allowed to run (policy)")
                yield env.timeout(max(resume - t, 0.01))
                continue
            yield from self.check_idle_faults(c_)
            if self.pending_gas and cal.is_staffed(env.now) and k == 0:
                for g in sorted(self.pending_gas):
                    s, fin = cal.work(env.now, self.gas[g]["change_min"] / 60.0)
                    self.change_cylinder(g, env.now)
                    self._state(k, env.now, fin, "gas cylinder change")
                    self.shared_hold_until = max(self.shared_hold_until, fin)
                    yield env.timeout(max(fin - env.now, 1e-3))
                self.pending_gas.clear()
                continue
            did = yield from self.maintenance(c_)
            if did:
                continue
            a = P["auto"]
            if env.now - c_["last_selftest"] >= a["selftest_every_h"]:
                t0 = env.now
                yield env.timeout(a["selftest_min"] / 60.0)
                self._state(k, t0, env.now, "automated self-test and leak test")
                self._event(t0, env.now, "growth", "selftest", unit=k, use=dict(energy_kWh=self.P["energy"]["power_kw_idle"] * a["selftest_min"] / 60.0))
                c_["last_selftest"] = env.now
                self.n["selftests"] += 1
                continue
            if c_["need_leaktest"] or (not cal.is_staffed(env.now) and c_["last_leaktest"] < cal.last_window_end(env.now)):
                t0 = env.now
                yield env.timeout(a["leaktest_min"] / 60.0)
                self._state(k, t0, env.now, "automated self-test and leak test")
                self._event(t0, env.now, "growth", "leaktest", unit=k)
                c_["last_leaktest"] = env.now
                c_["need_leaktest"] = False
                self.n["leaktests"] += 1
                continue
            job = self.next_job(c_)
            if job is None:
                yield from self.starved(c_)
                continue
            # gas
            parts = self.cycle_parts(job["x_act"], self.r_fac)
            gas = self.gas_use(job["x_act"], parts)
            short = [g for g, L in gas.items() if L > 0 and self.gas_left[g] < L]
            if short:
                self.queue.appendleft(job["req"]) if self.cfg.coupon_route == "cleanroom" else self.hotel_ready.insert(0, dict(job=job))
                if self.cfg.coupon_route == "cleanroom":
                    self.hotel_fresh.append(job["coupon"])
                arr = self.response(env.now)
                self._state(k, env.now, arr, "waiting for a person (gas cylinder empty)")
                yield env.timeout(max(arr - env.now, 1e-3))
                for g in short:
                    self.change_cylinder(g, env.now)
                    self.n[f"gas_out_{g}"] += 1
                    self.pending_gas.discard(g)
                s, fin = cal.work(env.now, self.gas[short[0]]["change_min"] / 60.0)
                self._state(k, env.now, fin, "gas cylinder change")
                yield env.timeout(max(fin - env.now, 1e-3))
                continue
            yield from self.one_run(c_, job, parts, gas)

    def starved(self, c_):
        env, cal = self.env, self.cal
        k = c_["k"]
        t = env.now
        if not self.queue and not self.hold:
            if self.ask() and (self.hotel_fresh if self.cfg.coupon_route == "cleanroom" else self.hotel_ready):
                return                                  # the policy answered and a coupon is there: start now
        if self.cfg.coupon_route == "cleanroom" and not self.hotel_fresh:
            why = "hotel empty, coupons in stock" if sum(self.cabinet.values()) > 0 else "hotel empty, no coupons"
            if cal.is_staffed(t) and sum(self.cabinet.values()) > 0:
                arr = self.response(t)
                self._state(k, t, arr, why)
                yield env.timeout(max(arr - t, 1e-3))
                self.n["restock_calls"] += 1
                self.restock(env.now, scheduled=False)
                return
        elif self.cfg.coupon_route == "evaporator" and not self.hotel_ready and (
                self._coating or self.evap.count or (self.queue and self.hotel_fresh)):
            why = "waiting for coated coupons"
        elif self.cfg.coupon_route == "evaporator" and not self.hotel_ready and not self.hotel_fresh:
            why = "hotel empty, coupons in stock" if self.cabinet.get("bare", 0) > 0 else "hotel empty, no coupons"
            if cal.is_staffed(t) and self.cabinet.get("bare", 0) > 0:
                arr = self.response(t)
                self._state(k, t, arr, why)
                yield env.timeout(max(arr - t, 1e-3))
                self.n["restock_calls"] += 1
                self.restock(env.now, scheduled=False)
                return
        elif self.hold and not self.queue:
            why = "waiting for a decision window (sign-off)"
        else:
            why = "no request from the policy"
        ev = self.kick
        yield ev | env.timeout(max(min(cal.next_staffed(t + 1e-6) + 0.5 - t, 6.0), 0.25))
        self._state(k, t, env.now, why)

    def one_run(self, c_, job, parts, gas):
        env, P = self.env, self.P
        k = c_["k"]
        self.run_id += 1
        rid = self.run_id
        self.inflight += 1
        req = job["req"]
        self.n["runs_started"] += 1
        T = sum(parts.values()) / 60.0
        hot = (parts["heat"] + parts["reduce"] + parts["grow"] + 0.3 * parts["cool"]) / 60.0
        for g, L in gas.items():
            self.gas_left[g] -= L
        # the first fault of this run (operations' rule), over the cell time T
        first = None
        for m in self._modes(c_):
            b = m["basis"]
            nf = c_["next_fail"].get(m["id"])
            if b == "op_hours":
                dt_ = nf - c_["op_h"]
            elif b == "hot_hours":
                dt_ = (nf - c_["hot_h"]) * T / max(hot, 1e-6)
            elif b == "cal_hours":
                dt_ = nf - env.now
            elif b == "per_transfer":
                rr = self._rmode(c_, m)
                n_tr = P["transfers_per_run"]
                dt_ = rr.uniform(0, T) if rr.binomial(n_tr, m["prob"]) else None
            elif b == "per_run":
                rr = self._rmode(c_, m)
                dt_ = rr.uniform(0, T) if rr.random() < m["prob"] else None
            else:
                dt_ = None
            if dt_ is not None and dt_ < T and (first is None or dt_ < first[0]):
                first = (max(dt_, 0.0), m)
        rf = getattr(self.truth, "fault_prob", None)
        if first is None and rf is not None:
            p = float(rf(job["x_act"]))
            if p > 0 and self.r_fac.random() < p:
                first = (self.r_fac.uniform(0, T), dict(id="R00", name="recipe fault (truth)", aborts_run=True,
                                                         stops="cell", auto_frac=1.0, auto_min=10.0, basis="per_run"))
        t0 = env.now
        # S1: hotel (-> metrology) -> growth tray, with the robot
        w0 = env.now
        with self.robot.request(priority=0) as rq:
            yield rq
            wait_robot = env.now - w0
            s1 = ROBOT_S["S1"] / 3600.0
            film = None
            if self.metro is not None and self.cfg.coupon_route == "cleanroom":
                with self.metro.request() as mq:
                    yield mq
                    tm = env.now
                    yield env.timeout(STATIONS["metrology_s"] / 3600.0 + ROBOT_S["metrology_detour"] / 3600.0)
                    self._event(tm, env.now, "metrology", "measure_film", run_id=rid)
                film = self._measure_film(job["x_act"])
            tr = env.now
            yield env.timeout(s1)
            self._event(tr, env.now, "robot", "transfer_S1", run_id=rid, use=dict(robot_min=(env.now - tr) * 60.0))
        if wait_robot > 0:
            self._state(k, w0, w0 + wait_robot, "waiting for the robot")
        if film is None and "film" in job:
            film = job["film"]
        # the growth steps
        tg0 = env.now
        steps = ["purge", "heat", "reduce", "grow", "cool"]
        aborted = None
        elapsed = s1 + 0.0
        if first is not None and first[1].get("aborts_run", False):
            cut = first[0]
        else:
            cut = None
        for st in steps:
            d = parts[st] / 60.0
            if cut is not None and elapsed + d >= cut:
                d = max(cut - elapsed, 0.0)
                yield env.timeout(d)
                self._event(env.now - d, env.now, "growth", st, run_id=rid, unit=k)
                aborted = first[1]
                break
            yield env.timeout(d)
            self._event(env.now - d, env.now, "growth", st, run_id=rid, unit=k)
            elapsed += d
        run_h = env.now - t0
        c_["op_h"] += run_h
        c_["hot_h"] += min(hot, run_h)
        energy = self.P["energy"]["power_kw_running"] * run_h
        self._state(k, t0 + wait_robot, env.now, "growth run" if aborted is None else "growth run (aborted by a fault)")
        frac = 1.0 if aborted is None else min(1.0, run_h / max(T, 1e-6))
        route = "made_evaporator" if self.cfg.coupon_route == "evaporator" else "made_cleanroom"
        self._event(t0, env.now, "growth", "run", run_id=rid, unit=k, busy=False,
                    fault=None if aborted is None else aborted["id"],
                    use=dict(gas_sL={GAS_KEY[g]: v * frac for g, v in gas.items()}, energy_kWh=energy,
                             coupons={route: 1.0}, carrier=1.0))
        c_["runs"] += 1
        if aborted is not None:
            self.n["runs_aborted"] += 1
            self.inflight -= 1
            self.archive += 1                      # the spoiled coupon goes back to the hotel to be discarded
            self.history_fault(rid, job, t0, aborted)
            yield from self.fault(c_, aborted, env.now)
            self._kick()
            return
        # the truth: every measurement this run will get, drawn now in event order
        fid = req["fidelity"]
        obs = self.truth.sample(job["x_act"], self.r_truth, fidelity=fid)
        rec = dict(run_id=rid, request=req, recipe_nominal=job["x_nom"], recipe_actual=job["x_act"],
                   snapped=job.get("snapped", False), film_measured=film, obs=obs, t_start_h=t0, cell=k,
                   fidelity=fid, gas_sL=gas)
        self.n["runs_completed"] += 1
        # S2: unload (cell free after the pick), then to the indenter or the hotel
        w1 = env.now
        needs_test = fid in ("indent", "indent_cyclic", "sem")
        indenter_free = self.indenter.count < self.indenter.capacity and env.now >= self.indenter_down_until
        with self.robot.request(priority=0) as rq:
            yield rq
            if env.now > w1:
                self._state(k, w1, env.now, "waiting for the robot")
            tr = env.now
            if needs_test and indenter_free:
                yield env.timeout(ROBOT_S["S2"] / 3600.0)
                self._event(tr, env.now, "robot", "transfer_S2", run_id=rid, use=dict(robot_min=ROBOT_S["S2"] / 60.0))
                direct = True
            else:
                yield env.timeout(ROBOT_S["to_archive"] / 3600.0)
                self._event(tr, env.now, "robot", "transfer_to_hotel", run_id=rid,
                            use=dict(robot_min=ROBOT_S["to_archive"] / 60.0))
                direct = False
        self._state(k, w1, env.now, "unload")
        if first is not None and not first[1].get("aborts_run", False):
            m = first[1]
            if m["stops"] == "indenter":
                self.indenter_fault(c_, m, t0 + first[0])
            else:
                yield from self.fault(c_, m, env.now)
        if not needs_test:
            self.archive += 1
            self._land(rec, env.now)
            env.process(self._dock())
        elif direct:
            env.process(self.test_proc(rec, at_seat=True))
        else:
            self.waiting_test.append(rec)
            env.process(self.test_proc(rec, at_seat=False))

    def _measure_film(self, x_act):
        r = self.r_fac
        return dict(Fe_nm=float(x_act[RC.I_FE] + r.normal(0, FILM["meas_fe_nm"])),
                    AlOx_nm=float(x_act[2] + r.normal(0, FILM["meas_al_nm"])),
                    sigma=dict(Fe_nm=FILM["meas_fe_nm"], AlOx_nm=FILM["meas_al_nm"]))

    def history_fault(self, rid, job, t0, m):
        rec = dict(run_id=rid, request=job["req"], recipe_nominal=job["x_nom"], recipe_actual=job["x_act"],
                   obs=dict(ok=False), t_start_h=t0, t_result_h=self.env.now, fidelity=job["req"]["fidelity"],
                   fault=m["id"], gas_sL={})
        self.open_req.pop(job["req"].get("req_id"), None)
        self.history.append(rec)
        self.n["results"] += 1

    def _dock(self):
        with self.robot.request(priority=2) as rq:
            yield rq
            t = self.env.now
            yield self.env.timeout(ROBOT_S["S4"] / 3600.0)
            self._event(t, self.env.now, "robot", "transfer_S4", use=dict(robot_min=ROBOT_S["S4"] / 60.0))

    def test_proc(self, rec, at_seat):
        """At-line indentation (and the SEM), then back to the hotel; the result lands at the end."""
        env = self.env
        rid = rec["run_id"]
        fid = rec["fidelity"]
        while env.now < self.indenter_down_until:
            yield env.timeout(self.indenter_down_until - env.now + 1e-3)
        with self.indenter.request() as iq:
            yield iq
            while env.now < self.indenter_down_until:
                yield env.timeout(self.indenter_down_until - env.now + 1e-3)
            if not at_seat:
                if rec in self.waiting_test:
                    self.waiting_test.remove(rec)
                with self.robot.request(priority=1) as rq:
                    yield rq
                    tr = env.now
                    yield env.timeout(ROBOT_S["fetch"] / 3600.0)
                    self._event(tr, env.now, "robot", "fetch_for_test", run_id=rid,
                                use=dict(robot_min=ROBOT_S["fetch"] / 60.0))
            ti = env.now
            d = STATIONS["indent_min"] + (STATIONS["cyclic_min"] if fid in ("indent_cyclic", "sem") else 0.0)
            yield env.timeout(d / 60.0)
            self._event(ti, env.now, "indenter", "indent" if fid == "indent" else "indent+cyclic", run_id=rid,
                        use=dict(indenter_tip=1.0, energy_kWh=0.05 * d / 60.0))
            with self.robot.request(priority=1) as rq:
                yield rq
                tr = env.now
                leg = ROBOT_S["sem_leg"] if (fid == "sem" and self.sem is not None) else ROBOT_S["S3"]
                yield env.timeout(leg / 3600.0)
                self._event(tr, env.now, "robot", "transfer_S3", run_id=rid, use=dict(robot_min=leg / 60.0))
        self.n["forests_tested"] += 1
        self.ledger.tick("forests_tested", env.now)
        if fid == "sem" and self.sem is not None:
            with self.sem.request() as sq:
                yield sq
                ts = env.now
                yield env.timeout(STATIONS["sem_min"] / 60.0)
                self._event(ts, env.now, "sem", "image", run_id=rid, use=dict(energy_kWh=0.5 * STATIONS["sem_min"] / 60.0))
                with self.robot.request(priority=1) as rq:
                    yield rq
                    tr = env.now
                    yield env.timeout(ROBOT_S["sem_leg"] / 3600.0)
                    self._event(tr, env.now, "robot", "transfer_sem_to_hotel", run_id=rid,
                                use=dict(robot_min=ROBOT_S["sem_leg"] / 60.0))
            self.n["forests_imaged"] += 1
        self.archive += 1
        self._land(rec, env.now)
        env.process(self._dock())

    def _land(self, rec, t):
        rec["t_result_h"] = t
        self.inflight -= 1
        self.open_req.pop(rec["request"].get("req_id"), None)
        self.history.append(rec)
        self.n["results"] += 1
        self.ledger.tick("forests_grown", t)
        if rec["fidelity"] in ("indent", "indent_cyclic", "sem"):
            pass
        obs_cb = getattr(self.policy, "observe", None)
        if obs_cb is not None:
            obs_cb(rec)
        self.ask_blocked = False
        self.ask()

    # ------------------------------------------------------------------------------------------ the evaporator
    def evap_proc(self):
        """Coat bare coupons for queued requests in batches of up to 7 (plus a witness), then measure them. A batch
        starts when the coated coupons in the hotel fall to the low mark (2 a cell), so batches are full whenever the
        policy has 7 requests queued (design/substrate/out/throughput.md assumes full batches)."""
        env = self.env
        while env.now < self.horizon_h:
            want = [r for r in self.queue if not r.get("_coating")]
            n = min(len(want), len(self.hotel_fresh), STATIONS["evap_batch_n"])
            if env.now < self.ready_h or n <= 0 or len(self.hotel_ready) + self._coating > self.evap_low:
                ev = self.kick
                yield ev | env.timeout(1.0)
                continue
            batch = []
            for r in want[:n]:
                r["_coating"] = True
                cp = self.hotel_fresh.pop()
                batch.append((r, cp))
            self._coating += len(batch)
            with self.evap.request() as eq:
                yield eq
                with self.robot.request(priority=3) as rq:
                    yield rq
                    tr = env.now
                    yield env.timeout(STATIONS["evap_robot_min"] / 2 / 60.0)
                    self._event(tr, env.now, "robot", "evaporator_load", use=dict(robot_min=STATIONS["evap_robot_min"] / 2))
                te = env.now
                yield env.timeout(STATIONS["evap_batch_min"] / 60.0)
                n_c = len(batch) + STATIONS["evap_witness"]
                fe_nm = sum(float(r["recipe"][RC.I_FE]) for r, _ in batch)
                al_nm = sum(float(r["recipe"][2]) for r, _ in batch)
                self._event(te, env.now, "evaporator", "evaporate",
                            use=dict(target_nm=dict(Fe=fe_nm, Al2O3=al_nm), qcm_crystal=1.0 / 40.0,
                                     coupons=dict(made_evaporator_witness=float(STATIONS["evap_witness"])),
                                     energy_kWh=1.5 * STATIONS["evap_batch_min"] / 60.0))
                self.cabinet["bare"] -= STATIONS["evap_witness"] if self.cabinet.get("bare", 0) > 0 else 0
                with self.robot.request(priority=3) as rq:
                    yield rq
                    tr = env.now
                    yield env.timeout(STATIONS["evap_robot_min"] / 2 / 60.0)
                    self._event(tr, env.now, "robot", "evaporator_unload", use=dict(robot_min=STATIONS["evap_robot_min"] / 2))
            r_film = self.S.sub("facility", 8)
            for r, cp in batch:
                x = r["recipe"].copy()
                x_act = x.copy()
                x_act[RC.I_FE] = x[RC.I_FE] * math.exp(r_film.normal(0, FILM["fe_sd"]))
                x_act[2] = x[2] * math.exp(r_film.normal(0, FILM["al_sd"]))
                film = None
                if self.metro is not None:
                    with self.metro.request() as mq:
                        yield mq
                        with self.robot.request(priority=3) as rq:
                            yield rq
                            tm = env.now
                            yield env.timeout(STATIONS["metrology_s"] / 3600.0)
                            self._event(tm, env.now, "metrology", "measure_film")
                            self._event(tm, env.now, "robot", "metrology_place_pick",
                                        use=dict(robot_min=STATIONS["metrology_s"] / 60.0))
                    film = self._measure_film(x_act)
                if r in self.queue:
                    self.queue.remove(r)
                job = dict(req=r, coupon=cp, x_nom=x, x_act=x_act, snapped=False, film=film)
                self.hotel_ready.append(dict(job=job))
            self._coating -= len(batch)
            self._kick()

    # ------------------------------------------------------------------------------------------ faults
    def parts_delay(self, m, t):
        if not m.get("needs_part"):
            return t
        back = [x for x in self.spare_back[m["id"]] if x <= t]
        self.spare_back[m["id"]] = [x for x in self.spare_back[m["id"]] if x > t]
        self.spares[m["id"]] += len(back)
        lead = self.r_fac.uniform(*m["lead_days"]) * H_DAY
        if self.spares[m["id"]] > 0:
            self.spares[m["id"]] -= 1
            self.spare_back[m["id"]].append(t + lead)
            return t
        self.n["waited_for_part"] += 1
        return t + lead

    def check_idle_faults(self, c_):
        t = self.env.now
        for m in self._modes(c_):
            if m["basis"] != "cal_hours" or not m["aborts_run"]:
                continue
            tf = c_["next_fail"].get(m["id"])
            if tf is not None and tf <= t:
                yield from self.fault(c_, m, tf, idle=True)

    def indenter_fault(self, c_, m, t):
        self.faults[m["id"]] += 1
        arr = self.response(t)
        lead = self.parts_delay(m, t)
        rr = self._rmode(c_, m)
        s, fin = self.cal.work(max(arr, lead), rr.uniform(*m["repair_min"]) / 60.0)
        self._ptask(s, sum(m["repair_min"]) / 2, f"repair: {m['name']}", m["skill"], "repair")
        self.indenter_down_until = max(self.indenter_down_until, fin)
        self.parts_usd[m["id"]] += rr.uniform(*m["parts_usd"])
        self._event(t, fin, "indenter", "fault", fault=m["id"], busy=False,
                    use=dict(parts=[(m["id"], 1.0)]) if m.get("needs_part") else None)
        self._draw_next(c_, m)

    def fault(self, c_, m, tf, idle=False):
        env, cal = self.env, self.cal
        k = c_["k"]
        self.faults[m["id"]] += 1
        self.ledger.tick(f"fault.{m['id']}", env.now)
        t = env.now
        t_start = t
        shared = m["id"] != "R00" and self._shared(m)
        rr = self._rmode(c_, m) if m["id"] != "R00" else self.r_fac
        if rr.random() < m["auto_frac"]:
            end = max(tf, t) + m["auto_min"] / 60.0
            if end > t:
                self._state(k, t, end, "automatic recovery")
                yield env.timeout(end - t)
                self.down_by_mode[m["id"]] += end - t
            self.n["auto_recoveries"] += 1
            self._event(t, max(end, t), "growth", "fault", unit=k, fault=m["id"], busy=False)
            if m["id"] != "R00":
                self._draw_next(c_, m)
            return
        pp = self.P["people"]
        if pp.get("remote_reset") and m.get("remote_ok") and not m.get("needs_part"):
            arr = max(tf, t) + rr.uniform(*pp["remote_response_min"]) / 60.0
            wmin = rr.uniform(*pp["remote_work_min"])
            fin = arr + wmin / 60.0
            self._state(k, t, arr, "waiting for a person (fault)")
            self._state(k, arr, fin, "repair by a person")
            self._ptask(arr, wmin, f"remote reset: {m['name']}", m["skill"], "repair", fin)
            if shared:
                self.shared_hold_until = max(self.shared_hold_until, fin)
            yield env.timeout(max(fin - t, 1e-3))
            self.down_by_mode[m["id"]] += env.now - t_start
            self._event(t_start, env.now, "growth", "fault", unit=k, fault=m["id"], busy=False)
            self._draw_next(c_, m)
            return
        arr = self.response(tf)
        part = self.parts_delay(m, tf)
        start = max(arr, part)
        if shared:
            self.shared_hold_until = max(self.shared_hold_until, start)
        if start > t:
            if part > arr:
                self._state(k, t, max(arr, t), "waiting for a person (fault)")
                self._state(k, max(arr, t), start, "waiting for a part")
            else:
                self._state(k, t, start, "waiting for a person (fault)")
            yield env.timeout(start - t)
        if part > arr:
            s2 = self.response(env.now)
            if s2 > env.now:
                self._state(k, env.now, s2, "waiting for a person (fault)")
                yield env.timeout(s2 - env.now)
        rmin = rr.uniform(*m["repair_min"])
        s, fin = cal.work(env.now, rmin / 60.0)
        self._ptask(s, rmin, f"repair: {m['name']}", m["skill"], "repair", fin)
        if shared:
            self.shared_hold_until = max(self.shared_hold_until, fin + m["after_min"] / 60.0)
        if fin > env.now:
            self._state(k, env.now, fin, "repair by a person")
            yield env.timeout(fin - env.now)
        if m["after_min"] > 0:
            self._state(k, env.now, env.now + m["after_min"] / 60.0, "pump-down, bake and leak test after work")
            yield env.timeout(m["after_min"] / 60.0)
        self.down_by_mode[m["id"]] += env.now - t_start
        self.parts_usd[m["id"]] += rr.uniform(*m["parts_usd"])
        self._event(t_start, env.now, "growth", "fault", unit=k, fault=m["id"], busy=False,
                    use=dict(parts=[(m["id"], 1.0)]) if m.get("needs_part") else None)
        self._draw_next(c_, m)

    # ------------------------------------------------------------------------------------------ maintenance
    def _maint_shared(self, kt):
        item = kt["task"]
        return not any(tag in item for tag in ("[G", "[C", ", G", ", C"))

    def due(self, c_, kt):
        st = c_["mstate"][kt["id"]]
        b, iv = kt["basis"], kt["interval"]
        if b == "runs":
            return c_["runs"] - st["last_runs"] >= iv
        if b == "op_hours":
            return c_["op_h"] - st["last_op"] >= iv
        if b == "hot_hours":
            return c_["hot_h"] - st["last_hot"] >= iv
        if b == "days":
            return (self.env.now - st["last_t"]) / H_DAY >= iv
        raise ValueError(b)

    def maintenance(self, c_):
        env, cal = self.env, self.cal
        k = c_["k"]
        t = env.now
        for kt in self.P["maintenance"]:
            if k > 0 and self._maint_shared(kt):
                continue
            if not self.due(c_, kt):
                continue
            if kt["blocks"] == "none":
                if cal.is_staffed(t):
                    self._ptask(t, kt["person_min"], f"maintenance: {kt['task']}", kt["skill"], "maintain")
                    self._mark(c_, kt)
                continue
            if not cal.is_staffed(t):
                continue
            if cal.window_end(t) - t < min(kt["person_min"], 120) / 60.0:
                continue
            s, fin = cal.work(t, kt["person_min"] / 60.0)
            self._ptask(s, kt["person_min"], f"maintenance: {kt['task']}", kt["skill"], "maintain", fin)
            end = max(fin, t + kt["cell_min"] / 60.0)
            self._state(k, t, end, "planned maintenance")
            if self._maint_shared(kt):
                self.shared_hold_until = max(self.shared_hold_until, end)
            self._event(t, end, "growth", "maintain", unit=k, fault=kt["id"],
                        use=dict(parts=[(kt["id"], 1.0)]))
            yield env.timeout(max(end - t, 1e-3))
            self._mark(c_, kt)
            self.parts_usd["maint:" + kt["id"]] += self.S.sub("failures", 999).uniform(*kt["parts_usd"])
            if kt.get("leaktest_after"):
                c_["need_leaktest"] = True
            return True
        return False

    def _mark(self, c_, kt):
        st = c_["mstate"][kt["id"]]
        st["last_runs"] = c_["runs"]
        st["last_op"] = c_["op_h"]
        st["last_hot"] = c_["hot_h"]
        st["last_t"] = self.env.now
        self.maint[kt["id"]] += 1
        self.ledger.tick(f"maint.{kt['id']}", self.env.now)

    # ------------------------------------------------------------------------------------------ conventional lab
    def conv_proc(self):
        """A person runs a hot-wall tube furnace in staffed hours (CONVENTIONAL), measures heights ex situ, and
        indents the forests the policy picked at a weekly session on a shared nanoindenter; recipes are chosen at the
        daily 13:00 review."""
        env, cal = self.env, self.cal
        cv = CONVENTIONAL
        n_today, day_seen = 0, -1
        while env.now < self.horizon_h:
            t = env.now
            if t < self.ready_h:
                yield env.timeout(self.ready_h - t)
                continue
            d = int(t // H_DAY)
            if d != day_seen:
                day_seen, n_today = d, 0
            wd = (self.start + dt.timedelta(days=d)).weekday()
            T_est = (cv["load_min"] + cv["heat_min"] + cv["reduce_min"] + 15.0 + cv["cool_min"] + cv["unload_min"]) / 60.0
            if (not cal.is_staffed(t) or wd not in cv["days"] or n_today >= cv["runs_per_day_max"]
                    or cal.window_end(t) - t < T_est):
                nxt = cal.next_staffed(max(t + 1e-6, (d + 1) * H_DAY if (n_today >= cv["runs_per_day_max"] or cal.window_end(t) - t < T_est) else t + 1e-6))
                self._state(0, t, nxt, "closed (people's hours)")
                yield env.timeout(max(nxt - t, 1e-3))
                continue
            if not self.queue or not self.hotel_fresh:
                if not self.hotel_fresh:
                    self.restock(t, scheduled=False)
                ev = self.kick
                yield ev | env.timeout(1.0)
                self._state(0, t, env.now, "no request from the policy" if not self.queue else "no coupons")
                continue
            job = self.next_job(self.cells[0])
            x = job["x_act"]
            tg = float(x[RC.I_TG])
            parts = dict(load=cv["load_min"], purge=0.0, heat=cv["heat_min"], reduce=cv["reduce_min"], grow=tg,
                         cool=cv["cool_min"], unload=cv["unload_min"])
            T = sum(parts.values()) / 60.0
            if cal.window_end(t) - t < T:
                self.queue.appendleft(job["req"])
                self.hotel_fresh.append(job["coupon"])
                nxt = cal.next_staffed((d + 1) * H_DAY)
                yield env.timeout(max(nxt - t, 1e-3))
                continue
            gas = self.gas_use(x, dict(parts, cool=0.0))
            self.run_id += 1
            rid = self.run_id
            self.inflight += 1
            self.n["runs_started"] += 1
            t0 = env.now
            yield env.timeout(T)
            self._event(t0, env.now, "furnace", "grow", run_id=rid,
                        use=dict(gas_sL={GAS_KEY[g]: v for g, v in gas.items()}, energy_kWh=1.5 * T,
                                 coupons=dict(made_cleanroom=1.0), carrier=1.0))
            self._state(0, t0, env.now, "growth run")
            self._ptask(t0, cv["hands_on_min"], "run the furnace by hand", "researcher", "handson", run_id=rid)
            n_today += 1
            self.n["runs_completed"] += 1
            fid = job["req"]["fidelity"]
            obs = self.truth.sample(x, self.r_truth, fidelity="indent" if fid == "indent" else "insitu")
            obs = _final_only(obs)
            rec = dict(run_id=rid, request=job["req"], recipe_nominal=job["x_nom"], recipe_actual=x,
                       snapped=job.get("snapped", False), film_measured=None, obs=obs, t_start_h=t0, cell=0,
                       fidelity=fid, gas_sL=gas)
            env.process(self.conv_measure(rec))

    def conv_measure(self, rec):
        env, cal = self.env, self.cal
        cv = CONVENTIONAL
        s, fin = cal.work(env.now, cv["height_min"] / 60.0)
        if fin > env.now:
            yield env.timeout(fin - env.now)
        self._ptask(s, cv["height_min"], "measure height ex situ (cross section or side view)", "researcher", "handson",
                    run_id=rec["run_id"])
        self._event(s, fin, "bench", "measure_height", run_id=rec["run_id"], busy=False,
                    use=dict(core_sem_h=cv["core_sem_h"]))
        if rec["fidelity"] != "indent":
            self.archive += 1
            self._land(rec, env.now)
            return
        self.waiting_test.append(rec)

    def conv_indent_proc(self):
        env = self.env
        wd, hh, dur = CONVENTIONAL["indent_session"]
        per = CONVENTIONAL["indent_h"]
        for d in range(int(self.horizon_h // H_DAY) + 1):
            if (self.start + dt.timedelta(days=d)).weekday() != wd or not self.cal.staffed_day[d]:
                continue
            t = d * H_DAY + hh
            if t < env.now:
                continue
            yield env.timeout(t - env.now)
            n = min(len(self.waiting_test), int(dur / per))
            if n == 0:
                continue
            batch = [self.waiting_test.popleft() for _ in range(n)]
            yield env.timeout(n * per)
            self._event(t, env.now, "indenter", "core-facility session", use=dict(core_indenter_h=n * per))
            self._ptask(t, n * CONVENTIONAL["indent_hands_on_min"], "nanoindenter session (shared instrument)",
                        "researcher", "handson")
            for rec in batch:
                self.n["forests_tested"] += 1
                self.ledger.tick("forests_tested", env.now)
                self.archive += 1
                self._land(rec, env.now)

    def conv_review_proc(self):
        env = self.env
        hh, days = self.dec["conv_review"] if self.dec else (13.0, (0, 1, 2, 3, 4))
        for d in range(int(self.horizon_h // H_DAY) + 1):
            if (self.start + dt.timedelta(days=d)).weekday() not in days or not self.cal.staffed_day[d]:
                continue
            t = d * H_DAY + hh
            if t < env.now:
                continue
            yield env.timeout(t - env.now)
            if t < self.ready_h - 24.0:
                continue
            self._ptask(t, 20.0, "review results and pick the next recipes", "researcher", "decide")
            self.restock(t, scheduled=True)
            self.ask(force=True)

    # ------------------------------------------------------------------------------------------ run
    def run(self):
        env = self.env
        self._coating = 0
        if self.cfg.kind == "conventional":
            self.qt = self.cfg.queue_target or CONVENTIONAL["runs_per_day_max"] * 2
            env.process(self.conv_proc())
            env.process(self.conv_indent_proc())
            env.process(self.conv_review_proc())
            env.process(self.daily_conv())
        else:
            for c_ in self.cells:
                env.process(self.cell_proc(c_))
            env.process(self.daily())
            if self.evap is not None:
                env.process(self.evap_proc())
        env.run(until=self.horizon_h)
        return self

    def daily_conv(self):
        """The conventional lab's people: coupon making and restocking only (no rounds for an unattended cell)."""
        env, cal = self.env, self.cal
        for d in range(int(self.horizon_h // H_DAY) + 1):
            if not cal.staffed_day[d]:
                continue
            t = d * H_DAY + 8.5
            if t < env.now:
                continue
            yield env.timeout(t - env.now)
            self.make_coupons(t, d)
            self.restock(t, scheduled=True)

    # ------------------------------------------------------------------------------------------ report
    def summary(self, years=(1, 2, 5, 10)) -> dict:
        out = dict(config=self.cfg.to_dict(), seed=self.seed, ready_day=round(self.ready_day, 2),
                   horizon_days=self.horizon_h / H_DAY, interfaces=INTERFACES_VERSION, windows={})
        for y in years:
            t1 = y * H_YEAR
            if t1 > self.horizon_h + 1e-6:
                continue
            L = self.ledger.to_dict(0.0, t1)
            res = [h for h in self.history if h["t_result_h"] <= t1]
            tested = sum(1 for h in res if h["obs"].get("ok", True) and h["fidelity"] in ("indent", "indent_cyclic", "sem"))
            grown = sum(1 for h in res if h["obs"].get("ok", True))
            out["windows"][f"{y}y"] = dict(results=len(res), forests_grown=grown, forests_tested=tested,
                                           busy_h=L["busy_h"], use=L["use"], counts=L["counts"])
        # per-year rates over the operating time (from the ready day)
        op_h = max(self.horizon_h - self.ready_h, 1e-6)
        ok = [h for h in self.history if h["obs"].get("ok", True)]
        out["per_operating_year"] = dict(
            forests_grown=len(ok) / op_h * H_YEAR,
            forests_tested=sum(1 for h in ok if h["fidelity"] in ("indent", "indent_cyclic", "sem")) / op_h * H_YEAR,
            runs_aborted=self.n["runs_aborted"] / op_h * H_YEAR)
        L = self.ledger.to_dict(self.ready_h, self.horizon_h)
        units = dict(growth=self.cfg.n_cells, robot=1, indenter=self.cfg.indenter_units, metrology=1, sem=1,
                     evaporator=1, furnace=1)
        out["utilization"] = {k: round(v / (op_h * units.get(k, 1)), 4) for k, v in L["busy_h"].items()}
        st = defaultdict(float)
        for s in self.state_h:
            for k, v in s.items():
                st[k] += v
        out["cell_state_h"] = dict(sorted(st.items(), key=lambda kv: -kv[1]))
        out["person_h"] = dict(self.person)
        out["person_h_skill"] = dict(self.person_skill)
        out["person_h_per_week"] = sum(self.person.values()) / (self.horizon_h / (7 * H_DAY))
        out["counts"] = dict(self.n)
        out["faults"] = dict(self.faults)
        out["down_h_by_mode"] = dict(self.down_by_mode)
        out["maintenance"] = dict(self.maint)
        out["cylinders"] = dict(self.cylinders)
        out["waits_h"] = dict(self.waits)
        out["bottleneck"] = bottleneck(out)
        return out


def _final_only(obs):
    """The conventional lab measures the final height only (no in-situ curve, no termination time)."""
    o = dict(obs)
    if "H_um" in o and o["H_um"] is not None:
        H = np.array(o["H_um"], float).copy()
        H[:, :-1] = np.nan
        o["H_um"] = H
    for k in ("terminated", "t_term_min"):
        if k in o:
            o[k] = np.full(np.shape(o[k]), np.nan)
    return o


def bottleneck(s: dict) -> dict:
    """The busiest station, and what the growth cell lost the most time to."""
    util = s.get("utilization", {})
    busiest = max(util.items(), key=lambda kv: kv[1]) if util else (None, 0.0)
    lost = {k: v for k, v in s.get("cell_state_h", {}).items()
            if k not in ("growth run", "unload", "before the facility is ready")}
    worst = max(lost.items(), key=lambda kv: kv[1]) if lost else (None, 0.0)
    return dict(busiest_station=busiest[0], busiest_utilization=busiest[1], cell_lost_most_to=worst[0],
                cell_lost_h=worst[1])
