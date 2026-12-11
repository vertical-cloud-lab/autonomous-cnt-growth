"""Power, heat and utilities budget of the autonomous CNT growth instrument (simulation wave, run 5).

Questions (simulation/plan.md, run 5) and what they decide:
  1. Electrical power and heat over one run (load, purge, heat, reduce, grow, infiltrate, cool, unload,
     weigh, indent, store) and over a campaign day: peak, average, kWh. Decides the circuits (REQ-932).
  2. Load on each circuit against its breaker (NEC 210.19, 210.20, 210.23) and the plug types.
  3. Heat into the cooling water, its flow and the chiller (IF-13, REQ-912).
  4. Heat to the room, the exhaust and the water; the make-up air and HVAC load of 750 cfm in Provo
     (REQ-931).
  5. What the UPS keeps alive after a mains loss and for how long (REQ-921, REQ-932).
  6. An independent estimate of the totals.

    python simulation/power-utilities/model/run_model.py              # everything, writes out/
    python simulation/power-utilities/model/run_model.py --n 100      # fewer Monte Carlo samples

Inputs: data/devices.csv (nameplate and duty per device; idle/active values are per unit), data/options.csv,
model/stage_heater.py (stage heater), model/furnace.py (preheat furnace), the baseline recipe in
control/recipes/baseline-grow-and-indent.yaml, and data/provo_hourly_2015-2024.csv.gz (weather).
Every number is a simulation, not a measurement (simulation skill, rule 8).
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import math
import platform
import subprocess
import sys
import time
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DATA = HERE.parent / "data"
OUT = HERE.parent / "out"
sys.path.insert(0, str(HERE))
import furnace as fu  # noqa: E402
import stage_heater as sh  # noqa: E402

T0 = 273.15
CP_AIR = 1006.0          # J/kg/K
R_AIR = 287.05           # J/kg/K
V_LINE = 120.0           # V, nominal branch-circuit voltage
CFM = 0.000471947        # m3/s per cfm
STD_MOLAR = 22.414e-3    # m3/mol at 0 C, 1 atm (sccm basis; Alicat's 25 C basis is 9 % larger)

# ---------------------------------------------------------------- settings
# Supply efficiencies at light load (agent-proposed, below the makers' full-load typical values:
# HDR-150-24 89 to 90.5 %, SDR-240-24 94 %, SDR-120-24 91 %, DRC-100B 89 %, DDR-30G-5 85 %;
# data/nameplates/growth_control.csv and safety_robot_insitu_mech_options.csv)
ETA_BUS = {"G82": 0.88, "E811": 0.90, "SF11": 0.88, "SF12": 0.85, "USB": 0.85}
ETA_RANGE = {"G82": (0.85, 0.905), "E811": (0.85, 0.94), "SF11": (0.85, 0.91), "SF12": (0.80, 0.89),
             "USB": (0.80, 0.90)}
# Power factor used to turn watts into branch-circuit amperes (agent-proposed; PFC supplies near 1,
# small wall adapters and the non-PFC HDR-150 about 0.45 to 0.5; the pump uses its stated 2.0 A)
PF = {"FURN": 1.0, "STAGE": 0.98, "CHARGER": 0.98, "CHILL": 0.85, "WS": 0.95, "HEPAENC": 0.9,
      "BACKLT": 0.5, "KPS": 0.5, "LED": 0.5, "BAL": 0.5, "REEDEX": 0.6, "LIMIT": 0.5, "SUP_G82": 0.45,
      "SUP_E811": 0.9, "SUP_SF11": 0.9, "SUP_SF12": 0.5}
PUMP_AMPS = 2.0          # Agilent IDP-3, stated running current at 115 V
GROUP = {  # plotting and reporting groups
    "FURN": "Preheat furnace", "STAGE": "Stage heater supply", "PUMP": "Scroll pump",
    "CHARGER": "Robot charger", "CHILL": "Chiller", "HEPAENC": "HEPA enclosure",
    "WS": "Optics and computers", "CAM": "Optics and computers", "BACKLT": "Optics and computers",
    "KPS": "Mechanical test", "LED": "Mechanical test", "MCAM": "Mechanical test", "BAL": "Mechanical test",
    "REEDEX": "Mechanical test", "REEDRO": "Mechanical test", "LASERDISP": "Mechanical test",
}
GROUP_ORDER = ["Preheat furnace", "Stage heater supply", "Scroll pump", "Controls, gas and safety (24 V)",
               "Optics and computers", "Mechanical test", "HEPA enclosure", "Chiller", "Robot charger"]


@dataclass
class Settings:
    t_preheat_c: float = 750.0     # preheat furnace set point (REQ-302: off to 1000 C)
    t_room_c: float = 22.0
    supply: str = "20A"            # "20A": 20 V 20 A (400 W) supply recommended here; "10A": Z20-10-U in the BOM
    eta_stage: float = 0.83        # Z+ 400 W class at 100 to 120 VAC (82 % stated for the 200 W Z20-10 at 100 VAC)
    stage_standby_w: float = 18.0  # supply input with output near zero (12 to 25 W, estimate)
    f_stage: float = 1.0           # stage loss factor (lognormal, sigma 0.09, from out/stage_heater_mc.json)
    c_stage: float = 27.0          # lumped stage heat capacity, J/K (20 to 35)
    f_furnace: float = 1.0         # preheat-furnace holding-power factor (0.67 to 1.33: Carbolite's 0.20 to 0.40 of max)
    furnace_ctrl_w: float = 20.0   # furnace controller, display and fan (10 to 30 W)
    f_water: float = 0.85          # share of the stage's DC power that ends in the cooling water (0.75 to 0.95)
    chiller: str = "air"           # "air": recirculating air-cooled chiller in the room; "process": building water
    chiller_base_w: float = 150.0  # chiller pump, fans and controls (80 to 300 W)
    chiller_cop: float = 1.5       # small chiller at a 20 C set point (1.0 to 2.5)
    f_exhaust: float = 0.7         # share of the heat released inside the exhausted enclosure that leaves with its air
    q: float = 0.5                 # quantile inside each device's [lo, hi] range (0 = lo, 1 = hi)
    q_dev: dict = field(default_factory=dict)   # per-device quantiles (Monte Carlo)
    eta_bus: dict = field(default_factory=lambda: dict(ETA_BUS))
    charger_ac_w: float = 1200.0   # MiR Charge 48V on 120 V: about half its 230 V rating (1.1 to 1.3 kW in)
    charger_eta: float = 0.89      # 0.85 to 0.93
    batt_kwh: float = 1.63         # MiR250 battery (47.7 V nominal; 4.5 h at 100 to 10 %)
    soc_start: float = 0.85        # opportunity charging: dock when idle and below this
    soc_stop: float = 0.95
    hepa_hours: tuple = (8.0, 18.0)   # staffed hours when the HEPA enclosure runs (campaign day)
    dt: float = 5.0                # time step, s


# ---------------------------------------------------------------- devices
NUM = ("nameplate_va", "idle_w_lo", "idle_w_hi", "active_w_lo", "active_w_hi")


def load_devices() -> list[dict]:
    rows = list(csv.DictReader((DATA / "devices.csv").open()))
    for r in rows:
        r["qty"] = float(r["qty"])
        for k in NUM:
            r[k] = None if r[k] in ("model", "") else float(r[k])
    return rows


def load_options() -> list[dict]:
    rows = list(csv.DictReader((DATA / "options.csv").open()))
    for r in rows:
        r["qty"] = float(r["qty"])
        for k in NUM:
            r[k] = float(r[k])
    return rows


def unit_power(d: dict, active: bool, s: Settings) -> float:
    q = s.q_dev.get(d["dev"], s.q)
    lo, hi = (d["active_w_lo"], d["active_w_hi"]) if active else (d["idle_w_lo"], d["idle_w_hi"])
    if lo is None:
        return 0.0
    return lo + q * (hi - lo)


# ---------------------------------------------------------------- phases and recipes
@dataclass
class Phase:
    kind: str
    minutes: float | None = None   # fixed duration; None = until the stage condition is met
    stage: str = "off"             # off | ramp | hold | cool
    gas: str | None = "ar1000"     # gas case (stage heat loss and furnace gas load); None = no flow
    t_set: float = 25.0
    ramp: float = 0.0              # C/min
    settle_s: float = 0.0          # extra time after reaching the set point (recipe: within 3 C for 60 s)
    cool_to: float = 50.0          # C, end of a cool step (recipe: below 50 C, 10 C under the robot-pick limit)
    min_minutes: float = 0.0       # e.g. 6 tube volumes
    flows: int = 1                 # MFCs flowing (of 5)
    valves: int = 1                # pilot valves energized (of 6)
    robot: float = 0.0             # share of the step the robot moves (from its start)
    imaging: bool = False
    test: bool = False
    weigh: bool = False
    pumping: bool = False
    gate: bool = False
    reed: bool = False
    cell: bool = True              # occupies the growth cell (counts toward the cycle time)


GAS = {  # sccm; Cantera species names (stage_heater.gasprops)
    "ar2000": {"AR": 2000}, "he1000": {"HE": 1000},
    "ar1000": {"AR": 1000}, "ar500": {"AR": 500}, "ar200": {"AR": 200},
    "anneal": {"AR": 400, "H2": 200}, "grow": {"AR": 400, "H2": 200, "C2H4": 100},
    "infiltrate": {"AR": 200, "C2H4": 190},      # REQ-312
}
CELL_VOLUME_L = 2.92     # growth module with lines, docs/interfaces.md IF-12 (sizing S4 used 1.2 L for the cross alone;
                         # the safety calculation uses 4.31 L)
P_CELL = 88.0e3          # Pa (stage_heater.Params.p_pa)


def tube_volume_minutes(n: float, sccm: float, t_room_c: float = 22.0) -> float:
    q_actual = sccm * (t_room_c + T0) / T0 * 101325.0 / P_CELL        # cm3/min at the cell
    return n * CELL_VOLUME_L * 1000.0 / q_actual


def recipe(name: str, s: Settings, infiltrate_min: float = 60.0, cool_gas: str = "ar1000") -> list[Phase]:
    """Cell steps of control/recipes/baseline-grow-and-indent.yaml ("baseline"), the fast cycle of
    design/growth sizing S8 / REQ-310 ("fast"), and the baseline with REQ-312 infiltration ("infiltration").
    Post-run steps (weigh, transfer, indent, store) follow; they do not occupy the cell."""
    six = tube_volume_minutes(6, 1000.0, s.t_room_c)                      # 6 volumes at 1000 sccm
    six_cool = tube_volume_minutes(6, sum(GAS[cool_gas].values()), s.t_room_c)
    load = Phase("load", 2.0, gas="ar1000", robot=1.0, gate=True)
    unload = Phase("unload", 2.0, gas="ar1000", robot=1.0, gate=True)
    post = [Phase("weigh", 2.0, gas=None, robot=0.5, weigh=True, cell=False),
            Phase("transfer", 1.0, gas=None, robot=1.0, cell=False),
            # 3 sites x (30 s approach + 50 um at 1 um/s in and out + 20 s move) = 7.5 min
            Phase("indent", 7.5, gas=None, robot=0.2, test=True, cell=False),
            Phase("store", 1.5, gas=None, robot=1.0, cell=False)]
    if name in ("baseline", "infiltration"):
        steps = [load,
                 Phase("purge", six, gas="ar1000", flows=1, valves=1),
                 Phase("heat", None, stage="ramp", gas="ar500", t_set=750.0, ramp=20.0, settle_s=60.0, flows=1, valves=1,
                       imaging=True),
                 Phase("reduce", 5.0, stage="hold", gas="anneal", t_set=750.0, flows=2, valves=3, imaging=True),
                 Phase("grow", 15.0, stage="hold", gas="grow", t_set=750.0, flows=3, valves=4, imaging=True, reed=True)]
        if name == "infiltration":
            steps += [Phase("heat to 900", None, stage="ramp", gas="infiltrate", t_set=900.0, ramp=20.0, settle_s=60.0,
                            flows=2, valves=3, imaging=True),
                      Phase("infiltrate", infiltrate_min, stage="hold", gas="infiltrate", t_set=900.0, flows=2, valves=3,
                            imaging=True, reed=True)]
        steps += [Phase("cool", None, stage="cool", gas=cool_gas, cool_to=50.0, min_minutes=six_cool), unload]
        return steps + post
    if name == "fast":   # S8: pump-and-backfill purge, 150 C/min ramp in H2/Ar, 5 min anneal, 10 min growth
        return [load,
                Phase("purge", 3.0, gas="ar1000", pumping=True, flows=1, valves=1),
                Phase("heat", None, stage="ramp", gas="anneal", t_set=750.0, ramp=150.0, settle_s=60.0, flows=2, valves=3,
                      imaging=True),
                Phase("reduce", 5.0, stage="hold", gas="anneal", t_set=750.0, flows=2, valves=3, imaging=True),
                Phase("grow", 10.0, stage="hold", gas="grow", t_set=750.0, flows=3, valves=4, imaging=True, reed=True),
                Phase("cool", None, stage="cool", gas=cool_gas, cool_to=50.0, min_minutes=six_cool),
                unload] + post
    raise ValueError(name)


# ---------------------------------------------------------------- stage heater (lumped, from stage_heater.py)
_TABLES: dict = {}


def stage_tables(supply: str) -> dict:
    """Steady loss P_el(T) and available power P_avail(T) per gas case, nominal stage_heater.Params."""
    key = supply
    if key in _TABLES:
        return _TABLES[key]
    p = sh.Params(i_max=20.0, v_max=20.0) if supply == "20A" else sh.Params()
    grid = np.array([40.0, 60, 80, 100, 150, 200, 250, 300, 350, 400, 450, 500, 550, 600, 650, 700, 725, 750,
                     775, 800, 850, 900, 925, 950])
    tab = {"grid": grid}
    for g, flows in GAS.items():
        case = sh.GasCase(g, flows)
        rows = [sh.steady(float(t), case, p) for t in grid]
        tab[g] = (np.array([r["p_el_w"] for r in rows]), np.array([r["p_avail_w"] for r in rows]))
    _TABLES[key] = tab
    return tab


def stage_profile(phases: list[Phase], s: Settings, tab: dict | None = None, max_ramp_min: float = 90.0):
    """Integrate the lumped stage through the cell steps (ideal controller limited by the supply, as in
    stage_heater.transient). Returns per-step arrays and the resolved duration of every step."""
    tab = tab or stage_tables(s.supply)
    grid = tab["grid"]
    dt, C = s.dt, s.c_stage
    T = s.t_room_c
    e_in = e_loss = 0.0
    ts, Ts, Ps, Ls, idx = [], [], [], [], []
    durations, notes = [], []
    t = 0.0
    for k, ph in enumerate(phases):
        if not ph.cell:
            durations.append(ph.minutes * 60.0)
            continue
        loss_tab, avail_tab = tab[ph.gas] if ph.gas else tab["ar1000"]
        g2 = np.concatenate(([s.t_room_c], grid))
        l2 = np.concatenate(([0.0], loss_tab * s.f_stage))        # no loss at room temperature

        def loss(x):
            return float(np.interp(x, g2, l2))

        def avail(x):
            return float(np.interp(x, grid, avail_tab))
        t_ph, reached, T_start = 0.0, None, T
        while True:
            if ph.stage == "off":
                P = 0.0
            elif ph.stage == "cool":
                P = 0.0
            elif ph.stage == "ramp":
                tgt = min(ph.t_set, T_start + ph.ramp / 60.0 * (t_ph + dt))
                P = min(max(loss(T) + C * (tgt - T) / dt, 0.0), avail(T))
            else:  # hold
                P = min(max(loss(T) + C * (ph.t_set - T) / dt, 0.0), avail(T))
            ql = loss(T)
            T += dt * (P - ql) / C
            e_in += P * dt
            e_loss += ql * dt
            t_ph += dt
            t += dt
            ts.append(t); Ts.append(T); Ps.append(P); Ls.append(ql); idx.append(k)
            if ph.stage == "ramp":
                if reached is None and T >= ph.t_set - 3.0:
                    reached = t_ph
                if reached is not None and t_ph >= reached + ph.settle_s:
                    break
                if t_ph >= max_ramp_min * 60.0:
                    notes.append(f"{ph.kind}: set point {ph.t_set:.0f} C not reached in {max_ramp_min:.0f} min "
                                 f"(stalled at {T:.0f} C, supply limit)")
                    break
            elif ph.stage == "cool":
                if T <= ph.cool_to and t_ph >= ph.min_minutes * 60.0:
                    break
                if t_ph > 6 * 3600:
                    notes.append(f"{ph.kind}: did not cool below {ph.cool_to} C in 6 h")
                    break
            elif t_ph >= ph.minutes * 60.0 - 1e-9:
                break
        durations.append(t_ph)
    # energy balance of the explicit integrator: heat in - heat lost = C (T_end - T_start), exactly
    bal = (e_in - e_loss - C * (T - s.t_room_c)) / max(e_in, 1e-9)
    return {"t": np.array(ts), "T": np.array(Ts), "P": np.array(Ps), "L": np.array(Ls), "idx": np.array(idx),
            "durations": durations,
            "notes": notes, "energy_balance_rel_err": float(bal), "e_in_j": e_in}


# ---------------------------------------------------------------- furnace
CP_MOLAR = {"AR": 20.8, "HE": 20.8, "H2": 29.3, "C2H4": 62.0, "N2": 30.5, "O2": 31.5}  # J/mol/K, 300-1000 K means


def furnace_gas_w(gas: str | None, s: Settings) -> float:
    """Heat taken by the process gas in the preheater (flows from GAS, heated from room to the set point)."""
    if not gas:
        return 0.0
    return sum(sccm * 1e-6 / 60.0 / STD_MOLAR * CP_MOLAR[sp] for sp, sccm in GAS[gas].items()) * (s.t_preheat_c - s.t_room_c)


_FURN_CACHE: dict = {}


def furnace_hold_w(s: Settings) -> float:
    key = (s.t_preheat_c, s.t_room_c)
    if key not in _FURN_CACHE:
        _FURN_CACHE[key] = float(fu.steady_power(fu.Furnace(t_room_c=s.t_room_c), s.t_preheat_c)["p_hold_w"])
    return _FURN_CACHE[key] * s.f_furnace


def furnace_heatup(s: Settings, hours: float = 24.0, ramp: float = 10.0):
    f = fu.Furnace(t_room_c=s.t_room_c)
    sim = fu.simulate(f, [(hours * 3600.0, s.t_preheat_c, ramp)], dt=s.dt)
    return sim[:, 0], sim[:, 2] * s.f_furnace, sim[:, 1]


# ---------------------------------------------------------------- timeline -> power and heat
def build_timeline(tracks: list[tuple[float, list[Phase], dict | None]], total_s: float, s: Settings) -> dict:
    """Paint steps onto a time grid. tracks: (start s, phases with resolved durations, stage profile or None)."""
    n = int(round(total_s / s.dt))
    tl = {k: np.zeros(n) for k in ("flows", "valves", "robot", "imaging", "test", "weigh", "pumping", "gate",
                                   "reed", "stage_on", "stage_P", "stage_L", "stage_T", "gas_w", "cell")}
    tl["stage_T"][:] = s.t_room_c
    tl["phase"] = np.full(n, "", dtype=object)
    tl["t"] = (np.arange(n) + 1) * s.dt
    for start, phases, prof in tracks:
        t = start
        for k, ph in enumerate(phases):
            dur = ph.duration_s
            i0, i1 = int(round(t / s.dt)), int(round((t + dur) / s.dt))
            i0, i1 = max(i0, 0), min(i1, n)
            if i1 > i0:
                sl = slice(i0, i1)
                for key in ("flows", "valves"):
                    tl[key][sl] = np.maximum(tl[key][sl], getattr(ph, key))
                for key in ("imaging", "test", "weigh", "pumping", "gate", "reed"):
                    tl[key][sl] = np.maximum(tl[key][sl], float(getattr(ph, key)))
                if ph.robot > 0:
                    ir = min(i1, i0 + int(round(ph.robot * dur / s.dt)))
                    tl["robot"][i0:ir] = 1.0
                if ph.cell:
                    tl["cell"][sl] = 1.0
                    tl["gas_w"][sl] = furnace_gas_w(ph.gas, s)
                    tl["stage_on"][sl] = 1.0 if ph.stage in ("ramp", "hold") else 0.0
                tl["phase"][sl] = np.where(tl["phase"][sl] == "", ph.kind, tl["phase"][sl] + "+" + ph.kind)
            t += dur
        if prof is not None:
            j0 = int(round(start / s.dt))
            m = min(len(prof["P"]), n - j0)
            if m > 0:
                tl["stage_P"][j0:j0 + m] = prof["P"][:m]
                tl["stage_L"][j0:j0 + m] = prof["L"][:m]
                tl["stage_T"][j0:j0 + m] = prof["T"][:m]
                tl["stage_T"][j0 + m:] = prof["T"][m - 1]     # empty stage after unload (a later run overwrites)
    return tl


def resolve(phases: list[Phase], s: Settings, tab=None) -> tuple[list[Phase], dict]:
    prof = stage_profile(phases, s, tab)
    out = []
    for ph, d in zip(phases, prof["durations"]):
        q = replace(ph)
        q.duration_s = d
        out.append(q)
    return out, prof


Phase.duration_s = 0.0   # filled by resolve()


def device_series(tl: dict, devs: list[dict], s: Settings, furnace_P: np.ndarray | None = None,
                  hepa_on: np.ndarray | None = None, soc0: float = 0.6, robot_mode: str = "charge") -> dict:
    """AC input per device (W) on the timeline, robot battery and charger, chiller, heat split."""
    n = len(tl["t"])
    ac = {}
    bus_load = {b: np.zeros(n) for b in ("G82", "E811", "SF11", "SF12", "USB")}
    bus_circuit = {"G82": "C2", "E811": "C3", "SF11": "C3", "SF12": "C3"}
    usb_ac_by_circuit = {}
    by_dev_dc = {}
    for d in devs:
        dev, qty, bus = d["dev"], d["qty"], d["bus"]
        if dev in ("FURN", "STAGE", "CHARGER", "ROBOT", "CHILL", "CABINET") or dev.startswith("SUP_"):
            continue
        pi, pa = unit_power(d, False, s), unit_power(d, True, s)
        if dev == "MFC":
            na = np.minimum(tl["flows"], qty)
        elif dev == "PILOT":
            na = np.minimum(tl["valves"], qty)
        elif dev == "GATE":
            na = tl["gate"] * qty
        elif dev == "PISO":
            na = tl["pumping"] * qty
        elif dev == "HEATCON":   # furnace pair always held in; stage pair while the stage is heated
            na = 2.0 + 2.0 * tl["stage_on"]
        elif dev == "GASCON":
            na = np.full(n, qty)
        elif dev in ("CAM", "BACKLT"):
            na = tl["imaging"] * qty
        elif dev in ("KPS", "LED", "MCAM"):
            na = tl["test"] * qty
        elif dev in ("REEDRO", "REEDEX"):
            na = tl["reed"] * qty
        elif dev == "BAL":
            na = tl["weigh"] * qty
        elif dev == "WS":
            na = np.maximum.reduce([tl["imaging"], tl["test"]]) * qty
        elif dev == "MFCP":
            na = tl["cell"] * qty
        else:
            na = np.zeros(n)
        p = pa * na + pi * (qty - na)
        if dev == "HEPAENC" and hepa_on is not None:
            p = p * 0 + hepa_on * pa * qty
        elif dev == "HEPAENC":
            p = np.full(n, pa * qty)
        by_dev_dc[dev] = p
        if bus == "AC":
            ac[dev] = p
        elif bus in bus_load:
            bus_load[bus] += p
            if bus == "USB":
                usb_ac_by_circuit.setdefault(d["circuit"], np.zeros(n))
                usb_ac_by_circuit[d["circuit"]] += p / s.eta_bus["USB"]
    # 24 V supplies: input = load / efficiency + no-load
    for d in devs:
        if d["dev"].startswith("SUP_"):
            bus = d["dev"][4:]
            ac[d["dev"]] = bus_load[bus] / s.eta_bus[bus] + unit_power(d, False, s)
    for c, p in usb_ac_by_circuit.items():
        ac[f"USB_{c}"] = p
    # stage supply
    stage = next(d for d in devs if d["dev"] == "STAGE")
    standby = s.stage_standby_w
    ac["STAGE"] = standby + tl["stage_P"] / s.eta_stage
    # preheat furnace: hold (or heat-up curve) + gas + controller
    furn = np.full(n, furnace_hold_w(s)) if furnace_P is None else furnace_P.copy()
    furn = np.minimum(furn + tl["gas_w"], 1200.0) + s.furnace_ctrl_w
    ac["FURN"] = furn
    # chiller (input follows the water heat: the stage's heat loss, which lags its electrical input)
    q_water = s.f_water * tl["stage_L"]
    ac["CHILL"] = s.chiller_base_w + q_water / s.chiller_cop if s.chiller == "air" else np.zeros(n)
    # robot battery and charger (opportunity charging)
    robot = next(d for d in devs if d["dev"] == "ROBOT")
    charger = next(d for d in devs if d["dev"] == "CHARGER")
    p_idle, p_act = unit_power(robot, False, s), unit_power(robot, True, s)
    p_stby = unit_power(charger, False, s)
    soc = soc0
    soc_arr, ch_arr, rb_arr = np.zeros(n), np.zeros(n), np.zeros(n)
    charging = False
    E = s.batt_kwh * 3.6e6
    for i in range(n):
        busy = tl["robot"][i] > 0
        pr = p_act if busy else p_idle
        if busy:
            charging = False
        elif not charging and soc < s.soc_start:
            charging = True
        elif charging and soc >= s.soc_stop:
            charging = False
        pin = s.charger_ac_w if charging else p_stby
        pdc = (s.charger_ac_w * s.charger_eta if charging else 0.0) - pr
        soc = min(1.0, soc + pdc * s.dt / E)
        soc_arr[i], ch_arr[i], rb_arr[i] = soc, pin, pr
    # "average": the charger returns what the robot used, spread over the run (per-run energy, run plot);
    # "charge": opportunity-charging bursts at the charger's full input (campaign day, circuit peaks)
    ac["CHARGER"] = ch_arr if robot_mode == "charge" else rb_arr / s.charger_eta + p_stby
    # heat split
    total = sum(ac.values())
    enc = np.zeros(n)
    for d in devs:
        if d["in_enclosure"] == "yes" and d["dev"] in ac and d["dev"] not in ("STAGE",):
            enc += ac[d["dev"]]
    enc += (ac["STAGE"] - tl["stage_P"]) + (1.0 - s.f_water) * tl["stage_L"]   # supply loss + stage heat not in the water
    to_exhaust = s.f_exhaust * enc
    to_water = q_water
    stored = tl["stage_P"] - tl["stage_L"]                 # heat going into (or out of) the stage's own mass
    # an air-cooled chiller returns the water heat to the room; building process water takes it away
    to_room = total - to_exhaust - stored - (to_water if s.chiller == "process" else 0.0)
    return {"ac": ac, "total": total, "to_room": to_room, "to_water": to_water, "to_exhaust": to_exhaust, "stored": stored,
            "robot_batt_w": rb_arr, "soc": soc_arr, "enclosure_w": enc, "bus_load": bus_load}


def circuit_amps(ac: dict, devs: list[dict]) -> dict:
    circ = {d["dev"]: d["circuit"] for d in devs}
    out = {}
    for dev, p in ac.items():
        c = circ.get(dev) or (dev.split("_")[1] if dev.startswith("USB_") else None)
        if c is None or c == "none":
            continue
        if dev == "PUMP":
            amps = np.full_like(p, PUMP_AMPS)
        else:
            amps = p / (PF.get(dev, 0.95) * V_LINE)
        out.setdefault(c, {"amps": np.zeros_like(p), "watts": np.zeros_like(p)})
        out[c]["amps"] = out[c]["amps"] + amps
        out[c]["watts"] = out[c]["watts"] + p
    return out


def group_series(ac: dict) -> dict:
    g = {k: 0.0 for k in GROUP_ORDER}
    for dev, p in ac.items():
        name = GROUP.get(dev, "Controls, gas and safety (24 V)")
        if dev.startswith("USB_"):
            name = "Optics and computers" if dev == "USB_C5" else ("Mechanical test" if dev == "USB_C6"
                                                                    else "Controls, gas and safety (24 V)")
        g[name] = g[name] + p
    return g


# ---------------------------------------------------------------- one run and one campaign day
def simulate_run(name: str, s: Settings, devs: list[dict], tab=None, soc0: float = 0.6, infiltrate_min: float = 60.0,
                 robot_mode: str = "average", cool_gas: str = "ar1000"):
    phases, prof = resolve(recipe(name, s, infiltrate_min, cool_gas), s, tab)
    total = sum(p.duration_s for p in phases)
    tl = build_timeline([(0.0, phases, prof)], total, s)
    res = device_series(tl, devs, s, soc0=soc0, robot_mode=robot_mode)
    cell_s = sum(p.duration_s for p in phases if p.cell)
    return {"name": name, "phases": phases, "prof": prof, "tl": tl, "res": res, "cell_s": cell_s, "total_s": total}


def simulate_day(name: str, s: Settings, devs: list[dict], tab=None, heatup: bool = True, hours: float = 24.0,
                 infiltrate_min: float = 60.0):
    """Campaign day: preheater heat-up (if heatup), then back-to-back runs. The post-run steps of run k run on a
    second track while run k+1 heats (the robot loads k+1 first)."""
    phases, prof = resolve(recipe(name, s, infiltrate_min), s, tab)
    cell = [p for p in phases if p.cell]
    post = [p for p in phases if not p.cell]
    cyc = sum(p.duration_s for p in cell)
    load_s = cell[0].duration_s
    total = hours * 3600.0
    if heatup:
        tf, pf, Tf = furnace_heatup(s, hours)
        i_hot = int(np.argmax(Tf >= s.t_preheat_c - 3.0))
        t_start = float(tf[i_hot])
        furnace_P = np.interp((np.arange(int(round(total / s.dt))) + 1) * s.dt, tf, pf)
    else:
        t_start, furnace_P = 0.0, None
    tracks, t, k = [], t_start, 0
    cell_prof = {"P": prof["P"], "T": prof["T"], "L": prof["L"]}
    while t + cyc <= total + 1e-6:
        tracks.append((t, cell, cell_prof))
        k += 1
        t += cyc
    for j in range(k):  # post-run steps of run j start after run j+1's load (or right after the last unload)
        t_post = tracks[j][0] + cyc + (load_s if j + 1 < k else 0.0)
        tracks.append((t_post, post, None))
    tl = build_timeline(tracks, total, s)
    tod = (tl["t"] / 3600.0) % 24.0
    hepa_on = ((tod >= s.hepa_hours[0]) & (tod < s.hepa_hours[1])).astype(float)
    res = device_series(tl, devs, s, furnace_P=furnace_P, hepa_on=hepa_on, soc0=0.9)
    return {"name": name, "runs": k, "cycle_s": cyc, "t_start_s": t_start, "tl": tl, "res": res, "furnace_P": furnace_P}


def summarize(sim: dict, s: Settings, devs: list[dict]) -> dict:
    r, dt = sim["res"], s.dt
    hours = len(r["total"]) * dt / 3600.0
    circ = circuit_amps(r["ac"], devs)
    grp = group_series(r["ac"])
    out = {
        "duration_min": len(r["total"]) * dt / 60.0,
        "energy_kwh": float(r["total"].sum() * dt / 3.6e6),
        "mean_kw": float(r["total"].mean() / 1e3),
        "peak_kw": float(r["total"].max() / 1e3),
        "peak_kw_1min": float(np.convolve(r["total"], np.ones(int(60 / dt)) / int(60 / dt), "valid").max() / 1e3),
        "heat_room_kwh": float(r["to_room"].sum() * dt / 3.6e6),
        "heat_room_mean_kw": float(r["to_room"].mean() / 1e3),
        "heat_room_peak_kw": float(r["to_room"].max() / 1e3),
        "heat_water_kwh": float(r["to_water"].sum() * dt / 3.6e6),
        "heat_water_peak_w": float(r["to_water"].max()),
        "heat_water_mean_w": float(r["to_water"].mean()),
        "heat_exhaust_kwh": float(r["to_exhaust"].sum() * dt / 3.6e6),
        "heat_exhaust_mean_w": float(r["to_exhaust"].mean()),
        "enclosure_mean_w": float(r["enclosure_w"].mean()),
        "robot_battery_kwh": float(r["robot_batt_w"].sum() * dt / 3.6e6),
        "soc_min": float(r["soc"].min()),
        "groups_kwh": {g: float(np.sum(p) * dt / 3.6e6) if np.ndim(p) else float(p * hours / 1e3) for g, p in grp.items()},
        "groups_peak_w": {g: float(np.max(p)) if np.ndim(p) else float(p) for g, p in grp.items()},
        "circuits": {c: {"peak_a": float(v["amps"].max()), "mean_a": float(v["amps"].mean()),
                         "peak_w": float(v["watts"].max()), "mean_w": float(v["watts"].mean()),
                         "kwh": float(v["watts"].sum() * dt / 3.6e6)} for c, v in sorted(circ.items())},
    }
    # bookkeeping: the circuits and the groups must add up to the total
    e_in = r["total"].sum()
    e_circ = sum(v["watts"].sum() for v in circ.values())
    e_grp = sum(np.sum(p) if np.ndim(p) else p * len(r["total"]) for p in grp.values())
    out["circuit_sum_rel_err"] = float(abs(e_in - e_circ) / e_in)
    e_heat = r["to_room"].sum() + r["to_exhaust"].sum() + r["stored"].sum() + \
        (r["to_water"].sum() if s.chiller == "process" else 0.0)
    out["heat_balance_rel_err"] = float(abs(e_in - e_heat) / e_in)
    out["stage_stored_kwh_net"] = float(r["stored"].sum() * dt / 3.6e6)
    out["group_sum_rel_err"] = float(abs(e_in - e_grp) / e_in)
    return out


# ---------------------------------------------------------------- circuits (NEC checks)
CIRCUITS = {
    "C1": ("Preheat tube furnace G1", "single NEMA 5-20R (NEC 210.21(B)(1)); MTI lists 120 VAC 20 A, plug to confirm"),
    "C2": ("Growth module: stage supply G84, scroll pump G40, 24 V supply G82, limit controllers G83",
           "duplex NEMA 5-20R (takes the 5-15P cords of G84 and G40); G80 box hard-wired or by cord"),
    "C3": ("Control and safety panel: 24 V supplies E811, SF11, SF12 (UPS), PLC, supervisor, switch",
           "hard-wired from the lockable disconnect, or one 5-20R"),
    "C4": ("Robot charger R11 (MiR Charge 48V)", "NEMA 5-20R at 120 V (half charging power); full power needs "
           "208/240 V (L6-15P/L6-15R per the helper's notes; confirm with MiR)"),
    "C5": ("In-situ optics and computers: workstation, camera (USB), backlight supply", "duplex NEMA 5-20R"),
    "C6": ("Mechanical test station: K-Cube supplies, LED driver, camera (USB), balance, reed excitation",
           "duplex NEMA 5-20R (several wall adapters: a fused power strip listed to UL 1363)"),
    "C7": ("Recirculating chiller (no BOM line yet, IF-13)", "per chiller cord (NEMA 5-15P or 5-20P)"),
    "C8": ("Labconco HEPA enclosure SF28 (3 A at 115 V)", "general-purpose 5-20R (not dedicated)"),
}
# nameplate input current at 120 V (A): stated where the maker gives it, else nameplate VA / 120
NAMEPLATE_A = {"FURN": 10.0, "PUMP": 2.41, "CHARGER": 14.0, "HEPAENC": 3.0, "SUP_G82": 3.0, "SUP_E811": 2.5,
               "SUP_SF11": 1.8, "SUP_SF12": 2.0, "CHILL": 12.0, "WS": 2.5}
STAGE_NAMEPLATE_A = {"10A": 2.76, "20A": 5.5}   # Z20-10-U stated at 100 VAC; 400 W class estimated (x2)


def circuit_table(devs: list[dict], s: Settings, worst_day: dict) -> list[dict]:
    """Nameplate sum and simulated worst-case peak per circuit against 80 % of a 20 A breaker."""
    circ = circuit_amps(worst_day["res"]["ac"], devs)
    rows = []
    for c, (name, recept) in CIRCUITS.items():
        members = [d for d in devs if d["circuit"] == c and d["bus"] == "AC"]
        np_a = 0.0
        largest = (None, 0.0)
        for d in members:
            if d["dev"] == "STAGE":
                a = STAGE_NAMEPLATE_A[s.supply]
            else:
                a = NAMEPLATE_A.get(d["dev"], (d["nameplate_va"] or 0.0) * d["qty"] / V_LINE)
            np_a += a
            if a > largest[1]:
                largest = (d["dev"], a)
        peak = float(circ[c]["amps"].max()) if c in circ else 0.0
        mean_w = float(circ[c]["watts"].mean()) if c in circ else 0.0
        limit = 0.8 * 20.0
        rows.append({"circuit": c, "serves": name, "volts": 120, "breaker_a": 20, "nameplate_sum_a": round(np_a, 2),
                     "largest_cord_unit": largest[0], "largest_cord_unit_a": round(largest[1], 2),
                     "sim_peak_a": round(peak, 2), "sim_mean_w": round(mean_w, 1), "continuous_limit_a": limit,
                     "ok_continuous": peak <= limit and np_a <= limit, "ok_210_23": largest[1] <= limit,
                     "receptacle": recept})
    return rows


# ---------------------------------------------------------------- cooling water
def water_props(t_c: float = 20.0) -> dict:
    """Run 10's table (simulation/validation-data/thermal/materials_water.csv, 101.325 kPa)."""
    path = ROOT / "simulation" / "validation-data" / "thermal" / "materials_water.csv"
    rows = [r for r in csv.DictReader(line for line in path.open() if not line.startswith("#"))
            if abs(float(r["p_kPa"]) - 101.325) < 0.01]
    T = np.array([float(r["T_C"]) for r in rows])
    get = lambda k: float(np.interp(t_c, T, [float(r[k]) for r in rows]))
    return {"rho": get("density_kg_m3"), "cp": get("cp_J_kgK"), "mu": get("mu_Pa_s"), "source": str(path.relative_to(ROOT))}


def cooling_water(q_peak_w: float, q_mean_w: float) -> dict:
    w = water_props(20.0)
    d_i = (0.25 - 2 * 0.030) * 0.0254          # 1/4 in. OD x 0.030 in. wall soft copper (G50), m
    length = 2 * 10 * 0.3048                    # two 10 ft coils (G50 qty 2) in series, m
    out = {"water": w, "coil_id_mm": d_i * 1e3, "coil_length_m": length, "flows": []}
    for lpm in (0.5, 1.0, 2.0):
        vdot = lpm / 1000.0 / 60.0
        v = vdot / (math.pi / 4 * d_i**2)
        re = w["rho"] * v * d_i / w["mu"]
        f = 64.0 / re if re < 2300 else 0.316 * re**-0.25     # Hagen-Poiseuille or Blasius
        dp = f * length / d_i * w["rho"] * v**2 / 2
        out["flows"].append({"l_per_min": lpm, "dT_peak_K": q_peak_w / (w["rho"] * vdot * w["cp"]),
                             "dT_mean_K": q_mean_w / (w["rho"] * vdot * w["cp"]), "velocity_m_s": v, "Re": re,
                             "dp_straight_kPa": dp / 1e3, "dp_coiled_kPa_range": [1.3 * dp / 1e3, 2.0 * dp / 1e3]})
    return out


# ---------------------------------------------------------------- UPS
# two Power-Sonic PS-1270 in series, constant power to 1.75 V/cell (helper's 12 x W/cell table) and the
# 20 h rating (0.35 A to 10.5 V per block; about 24.5 V mean): (W, h)
UPS_TABLE = [(8.6, 20.0), (57.0, 2.0), (94.0, 1.0), (148.0, 0.5)]
UPS_FACTOR = {"aging": 1.25, "temperature_21C": 1.04, "margin": 1.10}   # IEEE 485 via TSEWG TP-4


def ups_runtime_h(p_w: float) -> float:
    lp = np.log([w for w, _ in UPS_TABLE])
    lt = np.log([h for _, h in UPS_TABLE])
    x = math.log(max(p_w, 1e-3))
    if x <= lp[0]:      # below the 20 h point: extrapolate on the first segment's slope
        k = (lt[1] - lt[0]) / (lp[1] - lp[0])
        return float(math.exp(lt[0] + k * (x - lp[0])))
    if x >= lp[-1]:
        k = (lt[-1] - lt[-2]) / (lp[-1] - lp[-2])
        return float(math.exp(lt[-1] + k * (x - lp[-1])))
    return float(math.exp(np.interp(x, lp, lt)))


def ups(devs: list[dict], s: Settings) -> dict:
    by = {d["dev"]: d for d in devs}
    fac = math.prod(UPS_FACTOR.values())
    module_w = 1.5                       # DRC-100B own draw in battery mode (estimate, 1 to 2 W)
    base = [d for d in devs if d["ups"] == "yes" and not d["dev"].startswith("SUP_")]
    normal = sum(unit_power(d, False, s) * d["qty"] for d in base)
    alarm = sum(d["active_w_hi"] * d["qty"] for d in base)
    sup_extra = (by["SUPERV"]["active_w_hi"] + by["SWITCH"]["active_w_hi"])  # Pi 5 + SSD via DDR-30G-5, and the switch
    plc_extra = by["PLC"]["active_w_hi"]
    cases = {"safety loads as in the BOM (alarm state)": alarm + module_w,
             "safety loads, normal standby": normal + module_w,
             "plus supervisor Pi, SSD and network switch (log the outage, then shut down cleanly)": alarm + module_w + sup_extra,
             "plus supervisor, switch and PLC": alarm + module_w + sup_extra + plc_extra}
    out = {"factor": fac, "factors": UPS_FACTOR, "table_w_h": UPS_TABLE, "required_h": 0.5, "cases": []}
    for k, p in cases.items():
        h_new = ups_runtime_h(p)
        h_design = ups_runtime_h(p * fac)
        out["cases"].append({"case": k, "load_w": round(p, 1), "runtime_new_h": round(h_new, 2),
                             "runtime_end_of_life_with_margin_h": round(h_design, 2), "meets_30_min": h_design >= 0.5})
    out["recharge_h"] = round(7.0 * 1.2 / 1.25, 1)      # 7 Ah x 1.2 (charge factor) at the DRC-100B's 1.25 A
    out["devices"] = [d["dev"] for d in base]
    return out


def outage_thermal(s: Settings) -> dict:
    """Stage cool-down with the heater off: after a mains loss in the flow-limited inert purge (REQ-921, assumed
    200 sccm Ar), and in the recipe's 1000 sccm Ar, 2000 sccm Ar (G26's full scale) or 1000 sccm He (G27)."""
    p = sh.Params(i_max=20.0, v_max=20.0)
    out = {}
    for t_from in (750.0, 900.0):
        for g in ("ar200", "ar1000", "ar2000", "he1000"):
            case = sh.GasCase(g, GAS[g])
            grid = np.array([40.0, 60, 80, 100, 150, 200, 300, 400, 500, 600, 700, 800, 900, 950])
            loss = np.array([sh.steady(float(t), case, p)["p_el_w"] for t in grid])
            g2, l2 = np.concatenate(([s.t_room_c], grid)), np.concatenate(([0.0], loss))
            T, t = t_from, 0.0
            marks = {}
            while T > 50.0 and t < 4 * 3600:
                T -= s.dt * float(np.interp(T, g2, l2)) / s.c_stage
                t += s.dt
                for thr in (150.0, 100.0, 60.0):
                    if thr not in marks and T <= thr:
                        marks[thr] = t / 60.0
            marks[50.0] = t / 60.0
            out[f"stage_{t_from:.0f}C_{g}"] = {f"to_{k:.0f}C_min": round(v, 1) for k, v in marks.items()}
    return out


# ---------------------------------------------------------------- HVAC and make-up air (Provo, hourly 2015-2024)
def load_weather() -> dict:
    with gzip.open(DATA / "provo_hourly_2015-2024.csv.gz", "rt") as f:
        lines = [ln for ln in f if not ln.startswith("#")]
    r = list(csv.DictReader(lines))
    keep = [x for x in r if x["t_c"] not in ("", "None") and x["td_c"] not in ("", "None") and x["p_hpa"] not in ("", "None")]
    return {"time": [x["time_local"] for x in keep], "t": np.array([float(x["t_c"]) for x in keep]),
            "td": np.array([float(x["td_c"]) for x in keep]), "p": np.array([float(x["p_hpa"]) * 100 for x in keep]),
            "n_missing": len(r) - len(keep)}


def p_sat(t_c):
    return 610.94 * np.exp(17.625 * np.asarray(t_c) / (np.asarray(t_c) + 243.04))   # Magnus (Alduchov and Eskridge 1996)


NOAA_MEAN_F = 54.6     # Provo BYU (USC00427064) 1991-2020 normal annual mean (literature/sources.md, 7.1)


def hvac(q_room_w: float, wx: dict, s: Settings, cfm: float = 750.0, t_disch: float = 12.8, td_max: float = 12.8,
         t_shift: float = 0.0) -> dict:
    """Make-up air for the instrument's exhaust, hour by hour. t_shift moves every hourly temperature (and dew
    point) so the record's mean matches NOAA's station normal (ERA5 runs cold at this valley grid point)."""
    t, td, p = wx["t"] + t_shift, wx["td"] + t_shift, wx["p"]
    years = len(t) / 8766.0
    rho = p / (R_AIR * (s.t_room_c + T0))         # exhaust measured at room conditions (actual cfm)
    mdot = rho * cfm * CFM
    res = {}
    for label, q in (("with_instrument", q_room_w), ("no_instrument", 0.0)):
        ts = s.t_room_c - q / (mdot * CP_AIR)     # supply temperature that absorbs the instrument's heat
        heat_a = mdot * CP_AIR * np.maximum(0.0, ts - t)
        cool_a = mdot * CP_AIR * np.maximum(0.0, t - ts)
        # B: fixed 12.8 C (55 F) discharge with reheat (typical constant-volume lab air handler)
        heat_b = mdot * CP_AIR * (np.maximum(0.0, t_disch - t) + np.maximum(0.0, ts - np.maximum(t, t_disch)))
        cool_b = mdot * CP_AIR * np.maximum(0.0, t - t_disch)
        w_out = 0.622 * p_sat(td) / (p - p_sat(td))
        w_max = 0.622 * p_sat(td_max) / (p - p_sat(td_max))
        latent = mdot * 2.45e6 * np.maximum(0.0, w_out - w_max) * (t > t_disch)
        res[label] = {"supply_c_mean": float(np.mean(ts)),
                      "heat_kwh_yr": {"A": float(heat_a.sum() / 1e3 / years), "B": float(heat_b.sum() / 1e3 / years)},
                      "cool_sens_kwh_yr": {"A": float(cool_a.sum() / 1e3 / years), "B": float(cool_b.sum() / 1e3 / years)},
                      "cool_latent_kwh_yr": float(latent.sum() / 1e3 / years),
                      "hours_latent": float((latent > 0).sum() / years)}
    # design conditions from the hourly record, against NOAA's Engineering Weather Data (5 F, 95 F)
    t996, t004 = float(np.percentile(t, 0.4)), float(np.percentile(t, 99.6))
    mdot_m = float(np.mean(mdot))
    days = {}
    for ti, x in zip(wx["time"], t):
        days.setdefault(ti[:10], []).append(x)
    dmean = np.array([np.mean(v) for v in days.values() if len(v) >= 20])
    nyears = len(dmean) / 365.25
    hdd65 = float(np.sum(np.maximum(0.0, 65.0 - (dmean * 9 / 5 + 32))) / nyears)
    cdd65 = float(np.sum(np.maximum(0.0, (dmean * 9 / 5 + 32) - 65.0)) / nyears)
    fan = {k: cfm * k * 8766 / 1e3 for k in (0.6, 1.2, 2.0)}   # W per exhausted cfm with matched supply (PG&E 2011)
    price = {"elec_usd_kwh": 0.1057, "gas_usd_therm": (0.80, 1.10), "boiler_eff": 0.80, "chiller_cop": 3.52}
    wi = res["with_instrument"]
    cost = {}
    for v in ("A", "B"):
        therm = wi["heat_kwh_yr"][v] / price["boiler_eff"] / 29.3071
        cool_el = (wi["cool_sens_kwh_yr"][v] + wi["cool_latent_kwh_yr"]) / price["chiller_cop"]
        lo = therm * price["gas_usd_therm"][0] + (cool_el + fan[0.6]) * price["elec_usd_kwh"]
        hi = therm * price["gas_usd_therm"][1] + (cool_el + fan[2.0]) * price["elec_usd_kwh"]
        cost[v] = {"gas_therm_yr": therm, "cooling_elec_kwh_yr": cool_el, "usd_yr_low": lo, "usd_yr_high": hi,
                   "usd_per_cfm_yr": [lo / cfm, hi / cfm]}
    return {"cfm": cfm, "t_shift_c": t_shift, "mean_c": float(np.mean(t)), "noaa_mean_c": (NOAA_MEAN_F - 32) * 5 / 9,
            "years": years, "n_hours": len(t), "n_missing": wx["n_missing"], "mdot_kg_s_mean": mdot_m,
            "rho_mean": float(np.mean(rho)), "p_mean_kpa": float(np.mean(p) / 1e3),
            "design_heating_c_99_6": t996, "design_cooling_c_0_4": t004,
            "noaa_design_c": {"heating_99_6": (5 - 32) * 5 / 9, "cooling_0_4": (95 - 32) * 5 / 9},
            "hdd65_f": hdd65, "cdd65_f": cdd65, "noaa_normals_f": {"hdd65": 4968, "cdd65": 1205},
            "peak_heating_kw": mdot_m * CP_AIR * (s.t_room_c - t996) / 1e3,
            "peak_cooling_sens_kw": mdot_m * CP_AIR * (t004 - t_disch) / 1e3,
            "room_absorb_capacity_kw": mdot_m * CP_AIR * (s.t_room_c - t_disch) / 1e3,
            "ua_w_per_k": mdot_m * CP_AIR, "loads": res, "fan_kwh_yr": fan, "prices": price, "cost": cost,
            "scfm_note": {"acfm_per_scfm_at_room": float(101325.0 / np.mean(p) * (s.t_room_c + T0) / (21.1 + T0))}}


def room_response(q_room: np.ndarray, s: Settings, ua: float, volume_m3: float = 126.0, mass_factor=(1.0, 5.0)) -> dict:
    """Open-loop room air temperature (supply temperature fixed at the day's mean balance): the upper bound of
    the swing the instrument's own load changes cause before the thermostat acts."""
    out = {}
    for k in mass_factor:
        C = 1.03 * volume_m3 * CP_AIR * k
        T = 0.0
        q0 = float(np.mean(q_room))
        Ts = np.zeros_like(q_room)
        for i, q in enumerate(q_room):
            T += s.dt * ((q - q0) - ua * T) / C
            Ts[i] = T
        rate = np.diff(Ts) / s.dt * 60.0
        out[f"mass_factor_{k:g}"] = {"tau_min": C / ua / 60.0, "swing_pp_K": float(Ts.max() - Ts.min()),
                                     "max_rate_K_per_min": float(np.abs(rate).max())}
    return out


# ---------------------------------------------------------------- independent estimate (top-down)
def independent(devs: list[dict], s: Settings, day: dict, wx_area_ft2: float = 452.0) -> dict:
    """Totals from a route that does not use the run model: nameplates x diversity, W/ft2 benchmarks,
    Carbolite's holding ratio, HeatWave's vacuum rating x a gas factor, MiR's runtime rating."""
    np_va = 0.0
    for d in devs:
        if d["bus"] == "AC" or d["dev"].startswith("SUP_"):
            if d["dev"] == "STAGE":
                np_va += 560.0 if s.supply == "20A" else 275.0
            else:
                np_va += (d["nameplate_va"] or 0.0) * (d["qty"] if not d["dev"].startswith("SUP_") else 1)
    day_mean = float(day["res"]["total"].mean())
    room_mean = float(day["res"]["to_room"].mean())
    room_peak15 = float(np.convolve(day["res"]["to_room"], np.ones(int(900 / s.dt)) / int(900 / s.dt), "valid").max())
    hw = np.interp(850.0, [v[0] for v in sh.VENDOR], [v[3] for v in sh.VENDOR])   # HeatWave vacuum W at ~850 C button
    furnace_ratio = (0.20, 0.40)
    scale = (s.t_preheat_c - s.t_room_c) / (1100.0 - s.t_room_c)
    top_down_day = {  # kWh per day, (low, high)
        "preheat furnace (Carbolite 0.20-0.40 x 1.2 kW at 1100 C, scaled by temperature rise)":
            (furnace_ratio[0] * 1200 * scale * 24 / 1e3, furnace_ratio[1] * 1200 * scale * 24 / 1e3),
        "scroll pump (2.0 A at 115 V, PF 0.6-0.8)": (2.0 * 115 * 0.6 * 24 / 1e3, 2.0 * 115 * 0.8 * 24 / 1e3),
        "robot (MiR: 4.5 h on 1.63 kWh is 330 W when busy; 25-100 % of that, / 0.89)":
            (0.25 * 330 * 24 / 0.89 / 1e3, 330 * 24 / 0.89 / 1e3),
        "chiller (small lab chiller 0.1-0.5 kW)": (0.1 * 24, 0.5 * 24),
        "controls, 24 V (100-150 W)": (2.4, 3.6),
        "computers and optics (60-150 W)": (1.4, 3.6),
        "stage heater (HeatWave vacuum x 1.5-2.0 in gas, 25-60 % duty)":
            (hw * 1.5 * 0.25 / 0.83 * 24 / 1e3, hw * 2.0 * 0.60 / 0.83 * 24 / 1e3),
        "HEPA enclosure (0.1 kW, 10 h)": (1.0, 1.0),
    }
    lo = sum(v[0] for v in top_down_day.values())
    hi = sum(v[1] for v in top_down_day.values())
    return {
        "nameplate_sum_va": np_va,
        "nameplate_x_diversity_kw": [0.25 * np_va / 1e3, 0.5 * np_va / 1e3],
        "model_day_mean_kw": day_mean / 1e3,
        "model_ratio_mean_to_nameplate": day_mean / np_va,
        "room_heat_w_per_ft2": {"mean": room_mean / wx_area_ft2, "peak_15min": room_peak15 / wx_area_ft2,
                                "benchmarks": {"measured_15min_peaks": [3.75, 6.0], "design_allowance": [10, 12],
                                               "ashrae_range": [5, 25]}, "floor_ft2": wx_area_ft2},
        "top_down_day_kwh": {k: [round(a, 2), round(b, 2)] for k, (a, b) in top_down_day.items()},
        "top_down_day_kwh_total": [lo, hi],
        "model_day_kwh": float(day["res"]["total"].sum() * s.dt / 3.6e6),
        "furnace_hold_750_w_model": furnace_hold_w(replace(s, f_furnace=1.0)),
        "furnace_hold_750_w_carbolite": [furnace_ratio[0] * 1200 * scale, furnace_ratio[1] * 1200 * scale],
        "stage_hold_w_heatwave_x_gas": [hw * 1.5, hw * 2.0],
    }


# ---------------------------------------------------------------- Monte Carlo (Latin hypercube)
MC_RANGES = {  # name: (low, high, kind)
    "f_stage": (0.0, 0.09, "lognormal"),        # sigma of ln; from out/stage_heater_mc.json (P5-P95 0.86-1.16)
    "c_stage": (20.0, 35.0, "uniform"),
    "f_furnace": (0.67, 1.33, "uniform"),
    "furnace_ctrl_w": (10.0, 30.0, "uniform"),
    "eta_stage": (0.78, 0.86, "uniform"),
    "stage_standby_w": (12.0, 25.0, "uniform"),
    "f_water": (0.75, 0.95, "uniform"),
    "chiller_base_w": (80.0, 300.0, "uniform"),
    "chiller_cop": (1.0, 2.5, "uniform"),
    "f_exhaust": (0.5, 0.9, "uniform"),
    "charger_ac_w": (1100.0, 1300.0, "uniform"),
    "charger_eta": (0.85, 0.93, "uniform"),
}


def lhs(n: int, d: int, rng) -> np.ndarray:
    u = (rng.permuted(np.tile(np.arange(n), (d, 1)), axis=1).T + rng.random((n, d))) / n
    return u


def mc_settings(n: int, devs: list[dict], seed: int = 5, base: Settings | None = None) -> list[Settings]:
    from statistics import NormalDist
    rng = np.random.default_rng(seed)
    names = list(MC_RANGES) + [f"eta_{b}" for b in ETA_RANGE] + [f"q_{d['dev']}" for d in devs]
    U = lhs(n, len(names), rng)
    out = []
    for row in U:
        s = replace(base or Settings())
        s.q_dev, s.eta_bus = {}, dict(ETA_BUS)
        for name, u in zip(names, row):
            if name in MC_RANGES:
                lo, hi, kind = MC_RANGES[name]
                val = math.exp(NormalDist(0.0, hi).inv_cdf(min(max(u, 1e-9), 1 - 1e-9))) if kind == "lognormal" else lo + u * (hi - lo)
                setattr(s, name, val)
            elif name.startswith("eta_"):
                lo, hi = ETA_RANGE[name[4:]]
                s.eta_bus[name[4:]] = lo + u * (hi - lo)
            else:
                s.q_dev[name[2:]] = u
        out.append(s)
    return out


def pct(x) -> list[float]:
    return [float(v) for v in np.percentile(np.asarray(x, dtype=float), [5, 50, 95])]


def monte_carlo(n: int, devs: list[dict], wx: dict, seed: int = 5) -> dict:
    sets = mc_settings(n, devs, seed)
    keys = ("fast_cycle_min", "fast2k_cycle_min", "fast_kwh_run", "fast_peak_kw", "fast_peak_with_charger_kw", "base_cycle_min",
            "base_kwh_run", "base_peak_kw", "infil_kwh_run", "day_kwh", "day_mean_kw", "day_peak_kw", "day_runs",
            "room_mean_kw", "room_peak15_kw", "water_peak_w", "water_mean_w", "exhaust_mean_w", "stage_peak_w",
            "C1_peak_a", "C2_peak_a", "C3_peak_a", "C4_peak_a", "C5_peak_a", "C6_peak_a",
            "C7_peak_a", "C8_peak_a")
    rec = {k: [] for k in keys}
    for s in sets:
        fast = simulate_run("fast", s, devs)
        fast2k = simulate_run("fast", s, devs, cool_gas="ar2000")
        base = simulate_run("baseline", s, devs)
        infil = simulate_run("infiltration", s, devs)
        day = simulate_day("fast", s, devs, heatup=False)
        fr = fast["res"]
        rec["fast_cycle_min"].append(fast["cell_s"] / 60)
        rec["fast2k_cycle_min"].append(fast2k["cell_s"] / 60)
        rec["fast_kwh_run"].append(fr["total"].sum() * s.dt / 3.6e6)
        rec["fast_peak_kw"].append(fr["total"].max() / 1e3)
        rec["fast_peak_with_charger_kw"].append((fr["total"] - fr["ac"]["CHARGER"]).max() / 1e3 + s.charger_ac_w / 1e3)
        rec["base_cycle_min"].append(base["cell_s"] / 60)
        rec["base_kwh_run"].append(base["res"]["total"].sum() * s.dt / 3.6e6)
        rec["base_peak_kw"].append(base["res"]["total"].max() / 1e3)
        rec["infil_kwh_run"].append(infil["res"]["total"].sum() * s.dt / 3.6e6)
        dr = day["res"]
        rec["day_kwh"].append(dr["total"].sum() * s.dt / 3.6e6)
        rec["day_mean_kw"].append(dr["total"].mean() / 1e3)
        rec["day_peak_kw"].append(dr["total"].max() / 1e3)
        rec["day_runs"].append(day["runs"])
        rec["room_mean_kw"].append(dr["to_room"].mean() / 1e3)
        rec["room_peak15_kw"].append(np.convolve(dr["to_room"], np.ones(int(900 / s.dt)) / int(900 / s.dt), "valid").max() / 1e3)
        rec["water_peak_w"].append(fr["to_water"].max())
        rec["water_mean_w"].append(dr["to_water"].mean())
        rec["exhaust_mean_w"].append(dr["to_exhaust"].mean())
        rec["stage_peak_w"].append(fast["prof"]["P"].max())
        circ = circuit_amps(dr["ac"], devs)
        for c in CIRCUITS:
            rec[f"{c}_peak_a"].append(float(circ[c]["amps"].max()) if c in circ else 0.0)
    # sample-size check: percentiles from the first quarter of the samples against all of them
    m = max(n // 4, 10)
    conv = {k: {"p95_quarter": pct(v[:m])[2], "p95_all": pct(v)[2], "p5_quarter": pct(v[:m])[0], "p5_all": pct(v)[0]}
            for k, v in rec.items() if k in ("fast_cycle_min", "fast_kwh_run", "day_kwh", "room_peak15_kw", "water_peak_w",
                                             "C4_peak_a")}
    return {"n": n, "seed": seed, "ranges": {k: list(v) for k, v in MC_RANGES.items()},
            "eta_ranges": ETA_RANGE, "device_quantiles": "independent U(0,1) per device row inside [lo, hi]",
            "p5_p50_p95": {k: pct(v) for k, v in rec.items()}, "sample_size_check": conv,
            "frac_fast_cycle_over_45min": float(np.mean(np.array(rec["fast_cycle_min"]) > 45.0)),
            "frac_fast2k_cycle_over_45min": float(np.mean(np.array(rec["fast2k_cycle_min"]) > 45.0)),
            "samples": {k: [float(f"{x:.5g}") for x in v] for k, v in rec.items()}}


# ---------------------------------------------------------------- convergence and surrogate checks
def timestep_convergence(devs: list[dict]) -> list[dict]:
    rows = []
    for dt in (20.0, 10.0, 5.0, 2.0, 1.0):
        s = Settings(dt=dt)
        _TABLES.clear()
        sim = simulate_run("fast", s, devs)
        r = sim["res"]
        rows.append({"dt_s": dt, "cycle_min": sim["cell_s"] / 60, "kwh_run": float(r["total"].sum() * dt / 3.6e6),
                     "stage_wh": float(sim["prof"]["P"].sum() * dt / 3600), "stage_peak_w": float(sim["prof"]["P"].max()),
                     "cool_min": [p.duration_s / 60 for p in sim["phases"] if p.kind == "cool"][0]})
    ref = rows[-1]
    for r in rows:
        r["dev_pct"] = {k: 100 * (r[k] / ref[k] - 1) for k in ("cycle_min", "kwh_run", "stage_wh", "stage_peak_w", "cool_min")}
    return rows


def surrogate_check(devs: list[dict], n: int = 8, seed: int = 11) -> dict:
    """The Monte Carlo scales the nominal stage-loss tables by one factor; check that against recomputing the
    tables from sampled stage_heater.Params (the stage Monte Carlo's ranges) for n samples."""
    import stage_heater_mc as shm
    rng = np.random.default_rng(seed)
    nominal_tab = stage_tables("20A")
    p0 = sh.Params(i_max=20.0, v_max=20.0)
    ref750 = sh.steady(750.0, sh.GasCase("grow", GAS["grow"]), p0)["p_el_w"]
    rows = []
    for ps in shm.sample(rng, n):                 # the stage Monte Carlo's own Latin hypercube
        p = replace(ps, i_max=20.0, v_max=20.0)
        full = {"grid": nominal_tab["grid"]}
        for g, flows in GAS.items():
            case = sh.GasCase(g, flows)
            rr = [sh.steady(float(t), case, p) for t in nominal_tab["grid"]]
            full[g] = (np.array([x["p_el_w"] for x in rr]), np.array([x["p_avail_w"] for x in rr]))
        f = sh.steady(750.0, sh.GasCase("grow", GAS["grow"]), p)["p_el_w"] / ref750
        s_full = Settings(c_stage=p.heat_capacity)
        s_sur = Settings(c_stage=p.heat_capacity, f_stage=f)
        a = stage_profile(recipe("fast", s_full), s_full, full)
        b = stage_profile(recipe("fast", s_sur), s_sur, nominal_tab)
        ea, eb = a["P"].sum() * 5 / 3600, b["P"].sum() * 5 / 3600
        ca, cb = sum(a["durations"][:7]) / 60, sum(b["durations"][:7]) / 60
        rows.append({"f_stage": f, "stage_wh_full": ea, "stage_wh_surrogate": eb, "dev_pct_energy": 100 * (eb / ea - 1),
                     "cycle_min_full": ca, "cycle_min_surrogate": cb, "dev_pct_cycle": 100 * (cb / ca - 1),
                     "peak_full": float(a["P"].max()), "peak_surrogate": float(b["P"].max())})
    return {"n": n, "rows": rows, "max_abs_dev_pct_energy": max(abs(r["dev_pct_energy"]) for r in rows),
            "max_abs_dev_pct_cycle": max(abs(r["dev_pct_cycle"]) for r in rows)}


# ---------------------------------------------------------------- options
def options_table(opts: list[dict], day: dict, s: Settings) -> list[dict]:
    tl = day["tl"]
    frac = {"always": 0.0, "test": float(np.mean(tl["test"])), "run": float(np.mean(tl["cell"]))}
    rows = []
    for o in opts:
        mid_i = 0.5 * (o["idle_w_lo"] + o["idle_w_hi"])
        mid_a = 0.5 * (o["active_w_lo"] + o["active_w_hi"])
        f = frac.get(o["duty"], 0.0)
        mean = (mid_i * (1 - f) + mid_a * f) * o["qty"] if o["duty"] != "always" else mid_a * o["qty"]
        rows.append({"opt": o["opt"], "bom_id": o["bom_id"], "device": o["device"], "nameplate_va": o["nameplate_va"],
                     "mean_w": round(mean, 1), "peak_w": o["active_w_hi"] * o["qty"], "kwh_day": round(mean * 24 / 1e3, 2),
                     "circuit": o["circuit"], "connection": o["connection"], "basis": o["basis"]})
    return rows


# ---------------------------------------------------------------- outputs
def series_csv(path: Path, sim: dict, s: Settings, every_s: float) -> None:
    r, tl = sim["res"], sim["tl"]
    grp = group_series(r["ac"])
    step = max(1, int(round(every_s / s.dt)))
    cols = ["t_min", "phase", "stage_T_c", "stage_dc_w"] + [f"{g} (W)" for g in GROUP_ORDER] + \
           ["total_w", "to_room_w", "to_water_w", "to_exhaust_w", "robot_battery_w", "robot_soc"]
    n = len(tl["t"])
    with path.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for i in range(0, n, step):
            g = [grp[k][i] if np.ndim(grp[k]) else grp[k] for k in GROUP_ORDER]
            w.writerow([f"{tl['t'][i] / 60:.3f}", tl["phase"][i], f"{tl['stage_T'][i]:.1f}", f"{tl['stage_P'][i]:.1f}"] +
                       [f"{x:.1f}" for x in g] +
                       [f"{r['total'][i]:.1f}", f"{r['to_room'][i]:.1f}", f"{r['to_water'][i]:.1f}",
                        f"{r['to_exhaust'][i]:.1f}", f"{r['robot_batt_w'][i]:.1f}", f"{r['soc'][i]:.4f}"])


def sha(paths) -> str:
    h = hashlib.sha256()
    for p in paths:
        h.update(Path(p).read_bytes())
    return h.hexdigest()[:16]


def versions() -> dict:
    import scipy
    v = {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__}
    try:
        import cantera
        v["cantera"] = cantera.__version__
    except ImportError:
        pass
    try:
        v["commit"] = subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], cwd=ROOT, capture_output=True,
                                     text=True).stdout.strip()
    except OSError:
        pass
    return v


def run_summary(sim: dict, s: Settings, devs: list[dict]) -> dict:
    sm = summarize(sim, s, devs)
    sm["cell_min"] = sim["cell_s"] / 60.0
    sm["phases"] = [{"step": p.kind, "minutes": round(p.duration_s / 60.0, 2), "cell": p.cell} for p in sim["phases"]]
    sm["stage_peak_dc_w"] = float(sim["prof"]["P"].max())
    sm["stage_energy_balance_rel_err"] = sim["prof"]["energy_balance_rel_err"]
    sm["notes"] = sim["prof"]["notes"]
    r = sim["res"]
    sm["peak_kw_with_charger_burst"] = float((r["total"] - r["ac"]["CHARGER"]).max() + s.charger_ac_w) / 1e3
    return sm


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=1000, help="Monte Carlo samples")
    ap.add_argument("--skip-mc", action="store_true")
    a = ap.parse_args()
    t_start = time.time()
    OUT.mkdir(exist_ok=True)
    devs, opts = load_devices(), load_options()
    s = Settings()
    res: dict = {"question": "power, heat and utilities budget (simulation, not validated by measurement)",
                 "settings_nominal": {k: v for k, v in asdict(s).items() if k not in ("q_dev",)}}
    # one run, three recipes (robot energy averaged over the run)
    runs = {}
    for name in ("baseline", "fast", "infiltration"):
        sim = simulate_run(name, s, devs)
        runs[name] = sim
        res[f"run_{name}"] = run_summary(sim, s, devs)
        series_csv(OUT / f"timeseries_run_{name}.csv", sim, s, every_s=10.0)
    # cool and purge out at 2000 sccm Ar (G26's full scale): 6 volumes take half as long
    sim2k = simulate_run("fast", s, devs, cool_gas="ar2000")
    res["run_fast_cool_ar2000"] = run_summary(sim2k, s, devs)
    # cell volume: the safety calculation's 4.31 L instead of the growth module's 2.92 L (IF-12)
    global CELL_VOLUME_L
    v0, CELL_VOLUME_L = CELL_VOLUME_L, 4.31
    res["run_fast_volume_4p31L"] = {"cell_min": simulate_run("fast", s, devs)["cell_s"] / 60.0,
                                    "cell_min_cool_ar2000": simulate_run("fast", s, devs, cool_gas="ar2000")["cell_s"] / 60.0}
    CELL_VOLUME_L = v0
    # the as-designed supply (Z20-10-U, 10 A) on the fast recipe
    s10 = replace(s, supply="10A", eta_stage=0.82, stage_standby_w=15.0)
    sim10 = simulate_run("fast", s10, devs)
    res["run_fast_with_bom_supply_10A"] = {"notes": sim10["prof"]["notes"], "cell_min": sim10["cell_s"] / 60.0,
                                           "stage_T_max_c": float(sim10["prof"]["T"].max()),
                                           "stage_peak_dc_w": float(sim10["prof"]["P"].max())}
    # campaign days: fast recipe from a cold start (day 1) and in a running campaign (preheater already hot)
    day1 = simulate_day("fast", s, devs, heatup=True)
    dayN = simulate_day("fast", s, devs, heatup=False)
    dayB = simulate_day("baseline", s, devs, heatup=False)
    for key, d in (("day1_fast", day1), ("day_fast", dayN), ("day_baseline", dayB)):
        sm = summarize(d, s, devs)
        sm.update({"runs": d["runs"], "cycle_min": d["cycle_s"] / 60.0, "first_run_starts_min": d["t_start_s"] / 60.0})
        res[key] = sm
    series_csv(OUT / "timeseries_day1_fast.csv", day1, s, every_s=30.0)
    # preheater at 1000 C (REQ-302 top) and building process water instead of a chiller
    s1000 = replace(s, t_preheat_c=1000.0)
    res["day_fast_preheat_1000C"] = summarize(simulate_day("fast", s1000, devs, heatup=False), s1000, devs)
    sproc = replace(s, chiller="process")
    res["day_fast_process_water"] = summarize(simulate_day("fast", sproc, devs, heatup=False), sproc, devs)
    # a compressor chiller with hot-gas bypass draws about its full input whatever the load (0.5 kW, estimate)
    scomp = replace(s, chiller_base_w=500.0, chiller_cop=1e9)
    res["day_fast_compressor_chiller"] = summarize(simulate_day("fast", scomp, devs, heatup=False), scomp, devs)
    # worst case for the circuits: every device at its high value, preheater at 1000 C, day 1 heat-up
    sw = replace(s, q=1.0, t_preheat_c=1000.0, f_furnace=1.33, chiller_base_w=300.0, chiller_cop=1.0,
                 charger_ac_w=1300.0, furnace_ctrl_w=30.0, stage_standby_w=25.0, eta_stage=0.78)
    worst = simulate_day("fast", sw, devs, heatup=True)
    res["circuits"] = circuit_table(devs, s, worst)
    res["day1_worst_case_peak_kw"] = float(worst["res"]["total"].max() / 1e3)
    # cooling water, UPS, outage
    res["cooling_water"] = cooling_water(max(res["run_fast"]["heat_water_peak_w"], res["run_infiltration"]["heat_water_peak_w"]),
                                         res["day_fast"]["heat_water_mean_w"])
    res["ups"] = ups(devs, s)
    res["ups_worst"] = ups(devs, sw)
    res["outage_thermal"] = outage_thermal(s)
    res["outage_thermal"]["preheat_furnace_off_from_750C_h"] = json.loads((OUT / "furnace_nominal.json").read_text())["table"] \
        if (OUT / "furnace_nominal.json").exists() else None
    # HVAC with the running-campaign room heat
    wx = load_weather()
    q_room = res["day_fast"]["heat_room_mean_kw"] * 1e3
    res["hvac"] = hvac(q_room, wx, s)
    res["hvac_noaa_mean_shift"] = hvac(q_room, wx, s, t_shift=(NOAA_MEAN_F - 32) * 5 / 9 - float(np.mean(wx["t"])))
    res["room_response_day1"] = room_response(day1["res"]["to_room"], s, res["hvac"]["ua_w_per_k"])
    res["independent"] = independent(devs, s, dayN)
    res["options"] = options_table(opts, dayN, s)
    res["timestep_convergence"] = timestep_convergence(devs)
    _TABLES.clear()
    res["surrogate_check"] = surrogate_check(devs)
    if not a.skip_mc:
        res["monte_carlo"] = monte_carlo(a.n, devs, wx)
        (OUT / "run_model_mc_samples.json").write_text(json.dumps(res["monte_carlo"].pop("samples")))
    inputs = [DATA / "devices.csv", DATA / "options.csv", HERE / "run_model.py", HERE / "stage_heater.py",
              HERE / "furnace.py", HERE / "gasprops.py", DATA / "provo_hourly_2015-2024.csv.gz"]
    try:  # True when every input file is as committed at "commit" (so the hash and the commit agree)
        clean = subprocess.run(["git", "status", "--porcelain", "--"] + [str(p) for p in inputs], cwd=ROOT,
                               capture_output=True, text=True).stdout.strip() == ""
    except OSError:
        clean = None
    res["provenance"] = {"input_sha256_16": sha(inputs), "inputs": [str(p.relative_to(ROOT)) for p in inputs],
                         "inputs_match_commit": clean,
                         "versions": versions(), "run_time_s": round(time.time() - t_start, 1),
                         "command": "python simulation/power-utilities/model/run_model.py" + (f" --n {a.n}" if a.n != 1000 else "")}
    (OUT / "run_model.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps({k: res[k] for k in ("run_fast", "day_fast")}, indent=1, default=float)[:3000])
    print("run time", res["provenance"]["run_time_s"], "s")


if __name__ == "__main__":
    main()
