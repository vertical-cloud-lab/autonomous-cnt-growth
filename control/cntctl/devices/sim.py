"""The simulated instrument: one world model, simulated devices that implement the interfaces, and
fault injection (instrument-control skill, section 5; DAL's SimWorld pattern).

The world models furnace lag and ramp, mass-flow-controller response, purge dilution, the
hard-wired safety chain (the same logic as interlocks.chain), the I/O node's watchdog, forest
growth from a hidden "true" kinetics model, sensor noise, the balance, the indenter and the robot.

Nothing the agent or the supervisor sees contains the truth: they get only device readings, as on
the real instrument (byu-vcl's twin rule: the view "never contains the truth").
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Callable

from .. import interlocks
from .. import water as waterlib
from .base import DeviceError, DeviceInfo, IndentCurve, Reading

K_B_EV = 8.617333e-5
AMBIENT_C = 22.0
STATIONS = ("magazine-in", "furnace-boat", "balance", "indenter", "magazine-out")
TIP_RADIUS_MM = {"flat-punch-100um": 0.050, "flat-punch-square-100um": 0.0564, "cylinder-1mm": 0.500}


# --------------------------------------------------------------------------------------------
# Clock: one time base (seconds since the run's start), anchored to UTC
# --------------------------------------------------------------------------------------------
class SimClock:
    """Simulated time. `sleep` advances the world in sub-steps of at most `max_step_s`."""

    def __init__(self, world: "SimWorld", t0_utc: str = "2026-12-09T08:00:00Z", max_step_s: float = 0.5):
        self.world = world
        self.max_step_s = max_step_s
        self.t0_epoch = datetime.fromisoformat(t0_utc.replace("Z", "+00:00")).timestamp()
        self.simulated = True

    def now(self) -> float:
        return self.world.t

    def epoch(self, t: float | None = None) -> float:
        return self.t0_epoch + (self.world.t if t is None else t)

    def utc_iso(self, t: float | None = None) -> str:
        return datetime.fromtimestamp(self.epoch(t), tz=timezone.utc).isoformat().replace("+00:00", "Z")

    def sleep(self, seconds: float) -> None:
        remaining = seconds
        while remaining > 1e-9:
            dt = min(self.max_step_s, remaining)
            self.world.step(dt)
            remaining -= dt


# --------------------------------------------------------------------------------------------
# The hidden growth model (the "truth")
# --------------------------------------------------------------------------------------------
@dataclass
class GrowthTruth:
    """Growth-decay kinetics (simulation skill, model A: H = beta*tau*(1 - exp(-t/tau))) with
    Arrhenius growth and deactivation, a catalyst onset temperature, and gas-fraction terms.
    Invented parameters chosen to give an interior optimum; not fitted to anyone's data."""
    beta0_um_per_min: float = 25.0
    Ea_eV: float = 1.2
    Ed_eV: float = 2.2
    T_ref_C: float = 750.0
    tau0_min: float = 12.0
    K_c: float = 0.10
    x_d: float = 0.60
    x_ref: float = 100.0 / 700.0
    h2_opt: float = 0.28
    h2_width: float = 0.30
    T_on_C: float = 680.0
    T_on_width_C: float = 15.0
    t_inc_s: float = 20.0
    rho0_mg_per_cm3: float = 20.0

    def rates(self, T_C: float, x_c: float, x_h: float) -> tuple[float, float, float]:
        """Return (beta um/min, tau min, forest density mg/cm3) at temperature and mole fractions."""
        T, Tr = T_C + 273.15, self.T_ref_C + 273.15
        inv = 1.0 / T - 1.0 / Tr
        onset = 1.0 / (1.0 + math.exp(-(T_C - self.T_on_C) / self.T_on_width_C))
        sat = (x_c / (x_c + self.K_c)) / (self.x_ref / (self.x_ref + self.K_c))
        beta = self.beta0_um_per_min * math.exp(-self.Ea_eV / K_B_EV * inv) * sat * onset
        h2 = math.exp(-((x_h - self.h2_opt) / self.h2_width) ** 2)
        tau = self.tau0_min * math.exp(self.Ed_eV / K_B_EV * inv) * (1 + self.x_ref / self.x_d) / (1 + x_c / self.x_d) * h2
        rho = self.rho0_mg_per_cm3 * math.sqrt(max(x_c, 1e-6) / self.x_ref) * math.exp(-(T_C - self.T_ref_C) / 150.0)
        return beta, max(tau, 1e-3), rho


@dataclass
class SampleState:
    substrate_id: str = "SUB-0001"
    substrate_mass_mg: float = 116.500        # from the substrate library (sim: exact)
    area_cm2: float = 1.0
    location: str = "magazine-in"
    height_um: float = 0.0
    activity: float = 1.0
    reduced_min: float = 0.0
    c2h4_exposure_s: float = 0.0
    areal_mass_mg_per_cm2: float = 0.0
    temperature_C: float = AMBIENT_C


# --------------------------------------------------------------------------------------------
# The world
# --------------------------------------------------------------------------------------------
@dataclass
class SimWorld:
    seed: int = 0
    truth: GrowthTruth = field(default_factory=GrowthTruth)
    tube_volume_L: float = 1.66
    watchdog_s: float = 5.0
    overtemp_trip_C: float = 900.0
    purge_bypass_sccm: float = 500.0      # fixed orifice on the normally open inert purge valve

    def __post_init__(self):
        self.rng = random.Random(self.seed)
        self.t = 0.0
        self.inputs = {"estop_ok": True, "exhaust_ok": True, "gas_ok": True, "overtemp_ok": True, "supply_ok": True,
                       "purge_supply_ok": True, "tube_pressure_ok": True, "endcap_closed": True, "cooling_ok": True,
                       "doors_closed": True}
        self.latched = False
        self.reset_pressed = False
        self.req = {"heat": False, "flam": False, "purge_close": False}
        self.last_heartbeat = 0.0
        self.heartbeats_dropped = False       # fault: the supervisor hangs (seen by the I/O node)
        self.outputs = {"latched_next": False, "heater_enable": False, "flammable_enable": False, "purge_open": True}
        self.T = AMBIENT_C
        self.T_sp = AMBIENT_C
        self.sp_eff = AMBIENT_C
        self.ramp_C_per_min = 10.0
        self.flow = {"ar": 0.0, "h2": 0.0, "c2h4": 0.0}
        self.flow_sp = {"ar": 0.0, "h2": 0.0, "c2h4": 0.0}
        self.flammable = {"ar": False, "h2": True, "c2h4": True}
        self.air_fraction = 1.0
        self.sample = SampleState()
        self.scheduled: list[tuple[float, Callable[["SimWorld"], None]]] = []
        # fault switches
        self.tc_open = False
        self.tc_offset_C = 0.0
        self.mfc_stuck: set[str] = set()
        self.comm_lost: set[str] = set()
        self.pressure_offset_kPa = 0.0
        self.ps1_trip_kPa = 4.5               # pressure switch PS-1 on the exhaust cross (issue 84)
        self.tube_cracked = False
        # water line (issue 84): saturator, MFC-W and the hygrometer at the cross
        self.site_p_kPa = 85.6                # BYU, about 1,400 m (design/growth/gas-ends/params.yaml)
        self.water_sp_ppm = 0.0
        self.sat_T = 10.0
        self.sat_T_set = 10.0
        self.water_baseline_ppm = 5.0         # dry gas and walls (REQ-305 asks for under 10 ppm)
        self.hygro_ppm = self.water_baseline_ppm
        self.cooler_failed = False
        self.saturator_dry = False
        self.height_lost = False
        self.robot_fault = False
        self.indenter_overshoot = False
        self.heater_weak = False
        self.update_chain()

    # -- scheduling and the person at the instrument ---------------------------------------------
    def at(self, t: float, fn: Callable[["SimWorld"], None]) -> None:
        self.scheduled.append((t, fn))
        self.scheduled.sort(key=lambda x: x[0])

    def new_substrate(self, substrate_id: str) -> None:
        """A fresh catalyst substrate waits in the input magazine (loaded by a person or the robot)."""
        self.sample = SampleState(substrate_id=substrate_id)

    def person_presses_reset(self) -> None:
        """Only a person at the instrument does this (no software path reaches it)."""
        self.reset_pressed = True
        self.update_chain()
        self.reset_pressed = False

    def update_chain(self) -> None:
        i = dict(self.inputs)
        i.update(watchdog_ok=(self.t - self.last_heartbeat) <= self.watchdog_s, reset=self.reset_pressed,
                 latched=self.latched, heat_req=self.req["heat"], flam_req=self.req["flam"],
                 purge_close_req=self.req["purge_close"])
        self.outputs = interlocks.chain(i)
        self.latched = self.outputs["latched_next"]

    # -- physics -----------------------------------------------------------------------------
    def step(self, dt: float) -> None:
        self.t += dt
        while self.scheduled and self.scheduled[0][0] <= self.t:
            _, fn = self.scheduled.pop(0)
            fn(self)
        if self.T > self.overtemp_trip_C:
            self.inputs["overtemp_ok"] = False        # the independent relay latches on its own
        self.update_chain()

        # furnace: ramp-limited setpoint, first-order lag; passive cooling when not driven
        if self.outputs["heater_enable"]:
            step_C = self.ramp_C_per_min / 60.0 * dt
            self.sp_eff += max(-step_C, min(step_C, self.T_sp - self.sp_eff))
            if self.heater_weak:
                self.sp_eff = min(self.sp_eff, 600.0)
        else:
            self.sp_eff = min(self.sp_eff, self.T)
        drive = (self.sp_eff - self.T) / 60.0 if self.outputs["heater_enable"] and self.sp_eff > self.T else -1e9
        passive = (AMBIENT_C - self.T) / 900.0
        self.T += max(drive, passive) * dt

        # gas: flammable valves are physically closed unless the chain enables them
        for gas in self.flow:
            target = self.flow_sp[gas]
            if self.flammable[gas] and not self.outputs["flammable_enable"]:
                target = 0.0
            if gas in self.mfc_stuck:
                target = self.flow[gas]
            self.flow[gas] += (target - self.flow[gas]) * min(1.0, dt / 1.0)
        bypass = self.purge_bypass_sccm if self.outputs["purge_open"] else 0.0
        total_sccm = sum(self.flow.values()) + bypass
        volumes = total_sccm / 1000.0 / 60.0 * dt / self.tube_volume_L
        if self.inputs["endcap_closed"]:
            self.air_fraction *= math.exp(-volumes)
        else:
            self.air_fraction = 1.0

        # exhaust cross: PS-1 opens on high pressure (a switch, not latched; the safety relay latches)
        self.inputs["tube_pressure_ok"] = self.pressure_kPa_gauge() < self.ps1_trip_kPa

        # water line: the controller recomputes MFC-W from the measured process flow each tick
        if self.cooler_failed:
            self.sat_T += (22.0 - self.sat_T) * min(1.0, dt / 600.0)
        q_main = sum(self.flow.values())
        actual = 0.0
        if self.water_sp_ppm > 0 and q_main > 1.0 and not self.saturator_dry:
            p_abs = self.site_p_kPa + 1.5
            qc = waterlib.carrier_sccm(self.water_sp_ppm, q_main, self.sat_T_set, p_abs)
            actual = waterlib.delivered_ppm(min(qc, 50.0), q_main, self.sat_T, p_abs)
        target = self.water_baseline_ppm + actual
        self.hygro_ppm += (target - self.hygro_ppm) * min(1.0, dt / 300.0)    # walls: minutes

        # the sample: temperature follows the furnace while inside, growth while gas flows
        s = self.sample
        if s.location == "furnace-boat":
            s.temperature_C = self.T
            total = max(total_sccm, 1e-9)
            x_c = self.flow["c2h4"] / total
            x_h = self.flow["h2"] / total
            if self.flow["h2"] > 1.0 and self.T > 600.0:
                s.reduced_min += dt / 60.0
            if x_c > 1e-4 and self.T > 600.0 and self.air_fraction < 0.05:
                s.c2h4_exposure_s += dt
                if s.c2h4_exposure_s > self.truth.t_inc_s:
                    beta, tau, rho = self.truth.rates(self.T, x_c, x_h)
                    f_red = 1.0 - math.exp(-s.reduced_min / 2.0)
                    dh = beta * s.activity * f_red * dt / 60.0
                    s.height_um += dh
                    s.areal_mass_mg_per_cm2 += rho * dh * 1e-4
                    s.activity *= math.exp(-dt / 60.0 / tau)
        else:
            s.temperature_C = AMBIENT_C

    def pressure_kPa_gauge(self) -> float:
        """Exhaust cross: the check valve's 7 mbar and 25 mm of oil while gas leaves through the bubbler, plus the
        flashback arrestor's drop, linear in flow; nothing when nothing flows, or through a crack
        (design/growth/gas-ends/out/sizing.md S2)."""
        q = (sum(self.flow.values()) + (self.purge_bypass_sccm if self.outputs["purge_open"] else 0.0)) / 1000.0
        if self.tube_cracked:
            return 0.02 * q + self.pressure_offset_kPa
        return (0.947 + 0.25 * q if q > 0.01 else 0.0) + self.pressure_offset_kPa

    def noise(self, sigma: float) -> float:
        return self.rng.gauss(0.0, sigma)


# --------------------------------------------------------------------------------------------
# Simulated devices (each implements an interface in base.py)
# --------------------------------------------------------------------------------------------
def _info(role, cls, model, serial, interface, **kw) -> DeviceInfo:
    return DeviceInfo(role=role, device_class=cls, maker="simulated", model=model, serial=serial,
                      firmware="sim-0.1", interface=interface, calibration_date="", simulated=True, **kw)


class _Dev:
    role = ""

    def __init__(self, world: SimWorld):
        self.w = world

    def _check_comm(self) -> None:
        if self.role in self.w.comm_lost:
            raise DeviceError(f"{self.role}: no answer")


class SimMFC(_Dev):
    """Maker A: speaks sccm (0 C, 101.325 kPa reference) natively."""

    def __init__(self, world: SimWorld, gas: str, full_scale_sccm: float):
        super().__init__(world)
        self.gas, self.full_scale_sccm, self.role = gas, full_scale_sccm, f"mfc-{gas}"

    def info(self) -> DeviceInfo:
        return _info(self.role, "MassFlowController", f"sim-mfc-a-{int(self.full_scale_sccm)}",
                     f"SIM-A-{self.gas}", "simulated (maker A: native sccm)",
                     extra={"gas": self.gas, "full_scale_sccm": self.full_scale_sccm, "standard": "0 C, 101.325 kPa"})

    def set_flow_sccm(self, value: float) -> None:
        self._check_comm()
        if not 0.0 <= value <= self.full_scale_sccm:
            raise DeviceError(f"{self.role}: {value} sccm outside 0..{self.full_scale_sccm}")
        self.w.flow_sp[self.gas] = float(value)

    def read_flow_sccm(self) -> Reading:
        self._check_comm()
        sigma = 0.002 * self.full_scale_sccm
        return Reading(max(0.0, self.w.flow[self.gas] + self.w.noise(sigma)), sigma, self.w.t)


class SimFurnace(_Dev):
    role = "furnace"

    def info(self) -> DeviceInfo:
        return _info("furnace", "Furnace", "sim-split-tube-1zone", "SIM-FURN-1", "simulated")

    def set_setpoint_C(self, value: float) -> None:
        self._check_comm()
        self.w.T_sp = float(value)

    def set_ramp_C_per_min(self, value: float) -> None:
        self._check_comm()
        self.w.ramp_C_per_min = float(value)

    def read_temperature_C(self) -> Reading:
        self._check_comm()
        if self.w.tc_open:
            raise DeviceError("furnace: control thermocouple open")
        return Reading(self.w.T + self.w.tc_offset_C + self.w.noise(0.3), 1.5, self.w.t)

    def read_monitor_temperature_C(self) -> Reading:
        self._check_comm()
        return Reading(self.w.T + self.w.noise(0.3), 2.2, self.w.t)


class SimPressure(_Dev):
    role = "pressure-tube"

    def info(self) -> DeviceInfo:
        return _info(self.role, "PressureGauge", "sim-gauge", "SIM-P-1", "simulated (4-20 mA)")

    def read_pressure_kPa_gauge(self) -> Reading:
        self._check_comm()
        return Reading(self.w.pressure_kPa_gauge() + self.w.noise(0.02), 0.05, self.w.t)


class SimHeightSensor(_Dev):
    """In-situ forest height (for example laser triangulation or a side camera through the tube)."""
    role = "height-sensor"

    def info(self) -> DeviceInfo:
        return _info(self.role, "HeightSensor", "sim-height", "SIM-H-1", "simulated (lab JSON-lines protocol)")

    def read_height_um(self) -> Reading:
        self._check_comm()
        if self.w.height_lost:
            raise DeviceError("height-sensor: signal lost")
        if self.w.sample.location != "furnace-boat":
            raise DeviceError("height-sensor: no sample in view")
        return Reading(max(0.0, self.w.sample.height_um + self.w.noise(1.0)), 1.0, self.w.t)


class SimBalance(_Dev):
    role = "balance"

    def info(self) -> DeviceInfo:
        return _info(self.role, "Balance", "sim-microbalance", "SIM-B-1", "simulated (serial, SBI-like)")

    def read_mass_mg(self) -> Reading:
        self._check_comm()
        if self.w.sample.location != "balance":
            raise DeviceError("balance: no sample")
        s = self.w.sample
        m = s.substrate_mass_mg + s.areal_mass_mg_per_cm2 * s.area_cm2
        return Reading(m + self.w.noise(0.002), 0.002, self.w.t)


class SimIndenter(_Dev):
    """Flat-punch indentation of a forest: elastic loading up to a buckling plateau, then slow
    hardening; elastic unloading. E ~ density^2, plateau stress ~ density^1.5 (toy scalings)."""
    role = "indenter"

    def info(self) -> DeviceInfo:
        return _info(self.role, "Indenter", "sim-indenter", "SIM-I-1", "simulated")

    def indent(self, tip: str, site: int, max_depth_um: float, rate_um_per_s: float, max_force_mN: float) -> IndentCurve:
        self._check_comm()
        s = self.w.sample
        if s.location != "indenter":
            raise DeviceError("indenter: no sample on the stage")
        rho = s.areal_mass_mg_per_cm2 / max(s.height_um * 1e-4, 1e-9)
        a = TIP_RADIUS_MM.get(tip, 0.05)
        E = 50.0 * (rho / 20.0) ** 2                        # MPa
        sig_p = 1.0 * (rho / 20.0) ** 1.5                   # MPa
        S = 2.0 * E * a                                      # N/mm = mN/um
        F_p = sig_p * math.pi * a * a * 1000.0               # mN
        d_b = F_p / max(S, 1e-9)
        depth, force, ts = [], [], []
        n = 60
        fmax, stopped, d_reached = 0.0, False, max_depth_um
        for k in range(n + 1):
            d = max_depth_um * k / n
            f = S * d if d < d_b else F_p + 0.03 * S * (d - d_b)
            if s.height_um <= 0:
                f = 0.0
            if self.w.indenter_overshoot:
                f *= 20.0
            f += self.w.noise(0.005)
            depth.append(round(d, 4)); force.append(round(f, 5)); ts.append(round(d / rate_um_per_s, 3))
            fmax = max(fmax, f)
            if f >= max_force_mN:
                stopped, d_reached = True, d
                break
        t_top = d_reached / rate_um_per_s
        d_rec = min(d_reached, 1.2 * fmax / max(S, 1e-9))      # elastic recovery, sampled densely
        for k in range(1, n + 1):
            d = d_reached - d_rec * k / n
            f = max(0.0, fmax - S * (d_reached - d)) + self.w.noise(0.005)
            depth.append(round(d, 4)); force.append(round(f, 5)); ts.append(round(t_top + (d_reached - d) / rate_um_per_s, 3))
        for k in range(1, 6):                                      # retract clear of the surface
            d = (d_reached - d_rec) * (1 - k / 5)
            depth.append(round(d, 4)); force.append(round(self.w.noise(0.005), 5)); ts.append(round(t_top + (d_reached - d) / rate_um_per_s, 3))
        return IndentCurve(tip, site, depth, force, ts, round(fmax, 5), stopped)

    def retract(self) -> None:
        return None


class SimRobot(_Dev):
    """Arm on a mobile base, reduced to named stations. Opening the tube end-cap is part of a move."""
    role = "robot"
    move_s = 20.0

    def info(self) -> DeviceInfo:
        return _info(self.role, "Robot", "sim-arm-on-base", "SIM-R-1", "simulated (stations only)")

    def location(self) -> str:
        return self.w.sample.location

    def move_sample(self, from_station: str, to_station: str) -> float:
        self._check_comm()
        if self.w.robot_fault:
            raise DeviceError("robot: protective stop")
        if from_station not in STATIONS or to_station not in STATIONS:
            raise DeviceError(f"robot: unknown station {from_station!r} or {to_station!r}")
        if self.w.sample.location != from_station:
            raise DeviceError(f"robot: no sample at {from_station!r}")
        if "furnace-boat" in (from_station, to_station):
            self.w.air_fraction = 1.0       # the end-cap opens for the transfer and lets air in;
                                            # the robot closes it again before the move ends
        self.w.sample.location = to_station
        return self.move_s

    def stop(self) -> None:
        return None


class SimWater(_Dev):
    """MFC-W, the saturator's cooler controller and the hygrometer, read as one line (issue 84)."""
    role = "water-line"

    def info(self) -> DeviceInfo:
        return _info(self.role, "WaterLine", "sim-water-line", "SIM-W-1", "simulated (MFC-W, TC-720, DMT153)")

    def set_water_ppm(self, ppm: float) -> None:
        self._check_comm()
        self.w.water_sp_ppm = float(ppm)

    def read(self) -> dict:
        self._check_comm()
        w = self.w
        return {"t_sat_C": w.sat_T + w.noise(0.02), "t_set_C": w.sat_T_set, "computed_ppm": w.water_sp_ppm,
                "hygro_ppm": max(0.0, w.hygro_ppm * (1.0 + w.noise(0.02))), "baseline_ppm": w.water_baseline_ppm}


class SimSafetyIO(_Dev):
    role = "io-node"

    def info(self) -> DeviceInfo:
        return _info(self.role, "SafetyIO", "sim-io-node", "SIM-IO-1", "simulated (Modbus TCP)")

    def read_inputs(self) -> dict[str, bool]:
        self._check_comm()
        i = dict(self.w.inputs)
        i["watchdog_ok"] = (self.w.t - self.w.last_heartbeat) <= self.w.watchdog_s
        return i

    def read_outputs(self) -> dict[str, bool]:
        self._check_comm()
        return dict(self.w.outputs)

    def request(self, heat: bool, flammable: bool, purge_close: bool) -> None:
        self._check_comm()
        self.w.req = {"heat": bool(heat), "flam": bool(flammable), "purge_close": bool(purge_close)}
        self.w.update_chain()

    def heartbeat(self) -> None:
        if not self.w.heartbeats_dropped:
            self.w.last_heartbeat = self.w.t


# --------------------------------------------------------------------------------------------
# Fault injection: name -> (description, action on the world). Used as --fault NAME@STATE+SECONDS
# --------------------------------------------------------------------------------------------
FAULTS: dict[str, tuple[str, Callable[[SimWorld], None]]] = {
    "estop": ("E-stop pressed", lambda w: w.inputs.__setitem__("estop_ok", False)),
    "exhaust_lost": ("exhaust flow switch opens", lambda w: w.inputs.__setitem__("exhaust_ok", False)),
    "cooling_lost": ("cell cooling-water flow switch opens (chiller stopped or a hose kinked)",
                     lambda w: w.inputs.__setitem__("cooling_ok", False)),
    "gas_alarm": ("gas detector alarm relay opens", lambda w: w.inputs.__setitem__("gas_ok", False)),
    "overtemp": ("independent over-temperature relay trips", lambda w: w.inputs.__setitem__("overtemp_ok", False)),
    "endcap_open": ("tube end-cap clamp opens", lambda w: w.inputs.__setitem__("endcap_closed", False)),
    "supervisor_hang": ("the supervisor stops sending heartbeats", lambda w: setattr(w, "heartbeats_dropped", True)),
    "tc_open": ("control thermocouple reads open", lambda w: setattr(w, "tc_open", True)),
    "tc_disagree": ("control thermocouple drifts 40 C high", lambda w: setattr(w, "tc_offset_C", 40.0)),
    "mfc_stuck": ("ethylene MFC valve stuck", lambda w: w.mfc_stuck.add("c2h4")),
    "overpressure": ("main outlet blocked (trap or bubbler): relief RV-1 holds the tube near 3.5 kPa",
                     lambda w: setattr(w, "pressure_offset_kPa", 2.6)),
    "outlets_blocked": ("main outlet and relief both blocked: the pressure passes PS-1's 4.5 kPa",
                        lambda w: setattr(w, "pressure_offset_kPa", 5.0)),
    "underpressure": ("the tube is drawn below the room (pump valve opened, or no inflow while it cools)",
                      lambda w: setattr(w, "pressure_offset_kPa", -3.0)),
    "tube_cracked": ("the quartz tube cracks: the gas leaves through the crack, not the bubbler",
                     lambda w: setattr(w, "tube_cracked", True)),
    "cooler_failed": ("the saturator's cooler stops: the saturator warms toward the room",
                      lambda w: setattr(w, "cooler_failed", True)),
    "saturator_dry": ("the saturator has run dry: no water reaches the tube", lambda w: setattr(w, "saturator_dry", True)),
    "comm_lost": ("hydrogen MFC stops answering", lambda w: w.comm_lost.add("mfc-h2")),
    "height_lost": ("in-situ height signal lost", lambda w: setattr(w, "height_lost", True)),
    "robot_stop": ("robot protective stop", lambda w: setattr(w, "robot_fault", True)),
    "indenter_overload": ("indenter force far above the forest model (wrong tip or hard object)", lambda w: setattr(w, "indenter_overshoot", True)),
    "heater_weak": ("a heater element fails: the furnace cannot pass 600 C", lambda w: setattr(w, "heater_weak", True)),
    "reheat": ("the furnace is found at 150 C when the tube is about to open", lambda w: setattr(w, "T", 150.0)),
}


@dataclass
class Instrument:
    """Everything the supervisor commands, by role. Real and simulated instruments look the same."""
    clock: object
    furnace: object
    mfcs: dict
    pressure: object
    height: object
    balance: object
    indenter: object
    robot: object
    io: object
    world: SimWorld | None = None
    water: object | None = None      # the water line (issue 84); None on an instrument without one

    def devices(self) -> list:
        extra = [self.water] if self.water is not None else []
        return [self.furnace, *self.mfcs.values(), self.pressure, self.height, self.balance, self.indenter, self.robot,
                self.io, *extra]


def make_sim_instrument(seed: int = 0, truth: GrowthTruth | None = None, mfc_maker: str = "A",
                        t0_utc: str = "2026-12-09T08:00:00Z", tube_volume_L: float = 1.66) -> Instrument:
    w = SimWorld(seed=seed, truth=truth or GrowthTruth(), tube_volume_L=tube_volume_L)
    clock = SimClock(w, t0_utc=t0_utc)
    if mfc_maker == "A":
        mfcs = {"ar": SimMFC(w, "ar", 2000), "h2": SimMFC(w, "h2", 500), "c2h4": SimMFC(w, "c2h4", 300)}
    elif mfc_maker == "B":
        from .sim_maker_b import make_maker_b_mfcs
        mfcs = make_maker_b_mfcs(w)
    else:
        raise ValueError(f"unknown MFC maker {mfc_maker!r}")
    return Instrument(clock=clock, furnace=SimFurnace(w), mfcs=mfcs, pressure=SimPressure(w),
                      height=SimHeightSensor(w), balance=SimBalance(w), indenter=SimIndenter(w),
                      robot=SimRobot(w), io=SimSafetyIO(w), world=w, water=SimWater(w))
