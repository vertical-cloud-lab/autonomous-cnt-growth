"""The supervisor: explicit states, the envelope check before every recipe, faults, safe stop, and
the run record (instrument-control skill, sections 2 to 4; DAL's FT-1 supervisor pattern).

Exit codes follow byu-vcl's cubxl_run.py: 0 completed, 1 ran and failed (fault, safe stop),
2 refused before anything moved (envelope, HOLD, unacknowledged fault), 3 runner error.
"""
from __future__ import annotations

import math
import subprocess
import time as _time
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Callable

import yaml

from . import __version__, analysis
from . import water as waterlib
from .devices.base import DeviceError
from .envelope import TUBE_STATION, Envelope
from .faults import TABLE, Code, Fault
from .recipe import recipe_sha256
from .record import RunRecord, sha256_file
from .steering import InsituView, NoSteering, SteerCommand


class S(str, Enum):
    IDLE = "IDLE"
    CHECK = "CHECK"
    REJECTED = "REJECTED"
    TRANSFER = "TRANSFER"
    PURGE = "PURGE"
    HEAT = "HEAT"
    STABILIZE = "STABILIZE"
    REDUCE = "REDUCE"
    GROW = "GROW"
    COOL_PURGE = "COOL_PURGE"
    SAFE_TO_OPEN = "SAFE_TO_OPEN"
    MEASURE = "MEASURE"
    DONE = "DONE"
    SAFE_STOP = "SAFE_STOP"
    STOPPED = "STOPPED"


ALLOWED: dict[S, set[S]] = {
    S.IDLE: {S.CHECK},
    S.CHECK: {S.REJECTED, S.TRANSFER, S.PURGE},
    S.REJECTED: {S.IDLE},
    S.TRANSFER: {S.TRANSFER, S.PURGE, S.MEASURE, S.DONE},
    S.PURGE: {S.PURGE, S.HEAT, S.TRANSFER},
    S.HEAT: {S.STABILIZE},
    S.STABILIZE: {S.HEAT, S.REDUCE, S.GROW, S.COOL_PURGE},
    S.REDUCE: {S.REDUCE, S.GROW, S.COOL_PURGE},
    S.GROW: {S.GROW, S.REDUCE, S.COOL_PURGE},
    S.COOL_PURGE: {S.SAFE_TO_OPEN},
    S.SAFE_TO_OPEN: {S.TRANSFER, S.PURGE, S.DONE},
    S.MEASURE: {S.MEASURE, S.TRANSFER, S.DONE},
    S.DONE: {S.IDLE},
    S.SAFE_STOP: {S.STOPPED},
    S.STOPPED: {S.IDLE},
}
for _s in S:
    if _s not in (S.SAFE_STOP, S.STOPPED):
        ALLOWED[_s] = ALLOWED[_s] | {S.SAFE_STOP}

KIND_STATE = {"load": S.TRANSFER, "unload": S.TRANSFER, "transfer": S.TRANSFER, "store": S.TRANSFER,
              "purge": S.PURGE, "heat": S.HEAT, "reduce": S.REDUCE, "grow": S.GROW, "cool": S.COOL_PURGE,
              "weigh": S.MEASURE, "indent": S.MEASURE}
TUBE_CLOSED_STATES = {S.PURGE, S.HEAT, S.STABILIZE, S.REDUCE, S.GROW, S.COOL_PURGE}
FLAM_STATES = {S.REDUCE, S.GROW}
GASES = ("ar", "h2", "c2h4")
RECORD_PERIOD_S = {S.REDUCE: 1.0, S.GROW: 1.0}       # other states: every 10 s
TICK_S = 1.0
PURGE_BYPASS_SCCM = 500.0                           # fixed orifice on the normally open purge valve


@dataclass
class RunResult:
    run_id: str
    exit_code: int
    status: str                 # completed | fault | refused | error
    final_state: str
    run_dir: Path
    violations: list = field(default_factory=list)
    fault: dict | None = None
    results: dict = field(default_factory=dict)


def git_commit(cwd: Path) -> tuple[str, bool]:
    try:
        c = subprocess.run(["git", "rev-parse", "HEAD"], cwd=cwd, capture_output=True, text=True, timeout=5)
        d = subprocess.run(["git", "status", "--porcelain", "--", "control"], cwd=cwd, capture_output=True, text=True, timeout=5)
        return (c.stdout.strip() or "unknown"), bool(d.stdout.strip())
    except Exception:  # noqa: BLE001
        return "unknown", True


class Supervisor:
    def __init__(self, instrument, envelope: Envelope, runs_dir: Path, steering=None,
                 fault_plan: list[tuple[str, str, float]] | None = None, instrument_id: str = "cnt01",
                 on_state: Callable[[S, S, str], None] | None = None):
        self.inst = instrument
        self.env = envelope
        self.runs_dir = Path(runs_dir)
        self.steering = steering or NoSteering()
        self.fault_plan = list(fault_plan or [])          # (fault name, state, seconds after entering it)
        self.instrument_id = instrument_id
        self.on_state = on_state
        self.state = S.IDLE
        self.history: list[tuple[float, str, str, str]] = []
        self.hold = False                    # HOLD lock (byu-vcl): a person sets it; no new recipe starts
        self.awaiting_ack: Fault | None = None
        self.rec: RunRecord | None = None
        self._run_counter = 0
        self.ignore_faults = False           # test hook: a crashed supervisor that acts on nothing

    # ---------------------------------------------------------------------------------------------
    # state machine
    # ---------------------------------------------------------------------------------------------
    def go(self, new: S, reason: str = "") -> None:
        if new not in ALLOWED[self.state]:
            raise RuntimeError(f"transition {self.state.value} -> {new.value} not allowed")
        old, self.state = self.state, new
        t = self.inst.clock.now()
        self.history.append((t, old.value, new.value, reason))
        if self.rec and not self.rec.closed:
            self.rec.event("states", {"from_state": old.value, "to_state": new.value, "reason": reason})
        if self.on_state:
            self.on_state(old, new, reason)
        w = getattr(self.inst, "world", None)
        if w is not None:
            from .devices.sim import FAULTS
            for name, st, delay in self.fault_plan:
                if st == new.value:
                    w.at(w.t + delay, FAULTS[name][1])
        self._state_entered = t

    # ---------------------------------------------------------------------------------------------
    # the public entry points: submit, acknowledge
    # ---------------------------------------------------------------------------------------------
    def new_run_id(self) -> str:
        """<instrument>-<UTC stamp>-<counter>: lower case, digits and hyphens, never reused."""
        stamp = self.inst.clock.utc_iso().replace("-", "").replace(":", "").split(".")[0].lower()
        while True:
            self._run_counter += 1
            run_id = f"{self.instrument_id}-{stamp}-{self._run_counter:03d}"
            if not (self.runs_dir / run_id).exists():
                return run_id

    def submit(self, recipe: dict, attended_by: str | None = None, run_id: str | None = None) -> RunResult:
        """Check the recipe against the envelope, then run it. Refusals write a record too."""
        run_id = run_id or self.new_run_id()
        run_dir = self.runs_dir / run_id
        self.rec = RunRecord(run_dir, run_id, self.inst.clock)
        self._t_run0 = self.inst.clock.now()
        self._stop_requested = None
        (run_dir / "recipe.yaml").write_text(yaml.safe_dump(recipe, sort_keys=False))
        (run_dir / "envelope.yaml").write_bytes(self.env.raw)
        commit, dirty = git_commit(Path(__file__).resolve().parents[2])
        refusal = None
        if self.awaiting_ack is not None:
            refusal = f"fault {self.awaiting_ack.code.value} {self.awaiting_ack.code.name} awaits a person's acknowledgement"
        elif self.hold:
            refusal = "HOLD is set: a person has paused the instrument"
        violations = [] if refusal else self.env.check_recipe(recipe, attended_by=attended_by)
        self.rec.start(
            plan_name="cntctl-recipe", instrument_id=self.instrument_id,
            mode="simulated" if getattr(self.inst.clock, "simulated", False) else "hardware",
            recipe_name=recipe.get("name", ""), recipe=recipe, recipe_sha256=recipe_sha256(recipe),
            envelope_version=self.env.version, envelope_status=str(self.env.data.get("status")),
            envelope_sha256=self.env.sha256, author=recipe.get("author", ""), attended_by=attended_by or "",
            hypothesis=recipe.get("hypothesis", ""), expected=recipe.get("expected", {}),
            campaign=recipe.get("campaign", {}), sample=recipe.get("sample", {}),
            software={"name": "cntctl", "version": __version__, "git_commit": commit, "git_dirty": dirty},
            devices=[d.info().as_dict() for d in self.inst.devices()],
            units_note="sccm is cm3/min at 0 Cel and 101.325 kPa (data-format.md section 2); "
                       "every *_sigma key is one standard uncertainty in the same unit",
            envelope_check={"passed": not violations and not refusal, "violations": [str(v) for v in violations],
                            "refusal": refusal or ""},
        )
        self._declare_streams()
        if self.awaiting_ack is not None:          # stay STOPPED: only a person moves it on
            self.rec.stop("abort", reason="refused before anything moved: " + refusal,
                          final_state=self.state.value, exit_code=2)
            return self._finish(run_id, 2, "refused", violations=[])
        self.go(S.CHECK, "envelope check")
        if refusal or violations:
            self.go(S.REJECTED, refusal or f"{len(violations)} envelope violation(s)")
            self.rec.stop("abort", reason="refused before anything moved: " + (refusal or "; ".join(map(str, violations))),
                          final_state=S.REJECTED.value, exit_code=2)
            self.go(S.IDLE, "refused")
            return self._finish(run_id, 2, "refused", violations=violations)
        try:
            self._run(recipe)
        except Fault as f:
            if self.ignore_faults:
                raise
            self.safe_stop(f)
            self.rec.stop("abort", reason=str(f), final_state=self.state.value, exit_code=1,
                          fault={"code": f.code.value, "name": f.code.name, "message": f.message, "t": f.t})
            return self._finish(run_id, 1, "fault", fault={"code": f.code.value, "name": f.code.name, "message": f.message})
        except Exception as e:  # noqa: BLE001 - any surprise is a fault and a safe stop
            f = Fault(Code.INTERNAL_ERROR, f"{type(e).__name__}: {e}", self._now())
            self.safe_stop(f)
            self.rec.stop("fail", reason=str(f), final_state=self.state.value, exit_code=3,
                          fault={"code": f.code.value, "name": f.code.name, "message": f.message, "t": f.t})
            return self._finish(run_id, 3, "error", fault={"code": f.code.value, "name": f.code.name, "message": f.message})
        results = self._results()
        self.go(S.DONE, "all steps done")
        self.rec.stop("success", reason="completed", final_state=S.DONE.value, exit_code=0, results=results)
        self.go(S.IDLE, "ready")
        return self._finish(run_id, 0, "completed", results=results)

    def stop_now(self, person: str) -> None:
        """A person stops the run in progress (OPERATOR_STOP, then a safe stop)."""
        self._stop_requested = person or "unnamed"

    def acknowledge(self, person: str, note: str = "") -> None:
        """A person (never an agent) acknowledges a fault after clearing its cause. The hardware
        chain still needs its own physical reset at the instrument."""
        if not person or person.startswith("agent:"):
            raise PermissionError("a fault is acknowledged by a named person, not by an agent")
        if self.awaiting_ack is None:
            return
        with (self.runs_dir / "acknowledgements.jsonl").open("a") as fh:
            import json
            fh.write(json.dumps({"utc": self.inst.clock.utc_iso(), "person": person, "fault": self.awaiting_ack.code.name,
                                 "note": note}) + "\n")
        self.awaiting_ack = None
        if self.state == S.STOPPED:
            self.state = S.IDLE

    def _finish(self, run_id, code, status, **kw) -> RunResult:
        import json
        res = RunResult(run_id=run_id, exit_code=code, status=status, final_state=self.state.value,
                        run_dir=self.rec.dir, **kw)
        recipe = yaml.safe_load((self.rec.dir / "recipe.yaml").read_text())
        summary = {"run_id": run_id, "status": status, "exit_code": code, "final_state": res.final_state,
                   "recipe_sha256": recipe_sha256(recipe), "envelope_sha256": self.env.sha256,
                   "violations": [str(v) for v in res.violations], "fault": res.fault, "results": res.results,
                   "documents": "documents.jsonl", "data_format": "cntctl-run/0.1"}
        (self.rec.dir / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
        return res

    # ---------------------------------------------------------------------------------------------
    # streams
    # ---------------------------------------------------------------------------------------------
    def _declare_streams(self) -> None:
        r = self.rec
        dev = lambda role: f"device:{role}"
        proc = {"state": {"dtype": "string", "source": "supervisor", "choices": [s.value for s in S]},
                "furnace_T_C": {"dtype": "number", "source": dev("furnace")},
                "furnace_monitor_T_C": {"dtype": "number", "source": dev("furnace")},
                "furnace_sp_C": {"dtype": "number", "source": "supervisor"},
                "tube_p_kPa": {"dtype": "number", "source": dev("pressure-tube")},
                "tube_purged_volumes": {"dtype": "number", "source": "supervisor"}}
        for g in GASES:
            proc[f"{g}_sccm"] = {"dtype": "number", "source": dev(f"mfc-{g}")}
            proc[f"{g}_sp_sccm"] = {"dtype": "number", "source": "supervisor"}
        for k in ("estop_ok", "exhaust_ok", "gas_ok", "overtemp_ok", "supply_ok", "purge_supply_ok", "tube_pressure_ok",
                  "endcap_closed", "cooling_ok", "doors_closed", "watchdog_ok",
                  "latched_next", "heater_enable", "flammable_enable", "purge_open"):
            proc[k] = {"dtype": "boolean", "source": dev("io-node")}
        if getattr(self.inst, "water", None) is not None:
            proc["water_sp_ppm"] = {"dtype": "number", "source": "supervisor", "units": "[ppm]"}
            proc["water_computed_ppm"] = {"dtype": "number", "source": dev("water-line"), "units": "[ppm]"}
            proc["water_hygro_ppm"] = {"dtype": "number", "source": dev("water-line"), "units": "[ppm]"}
            proc["saturator_T_C"] = {"dtype": "number", "source": dev("water-line")}
        r.declare("process", proc)
        r.declare("insitu", {"height_um": {"dtype": "number", "source": dev("height-sensor")}})
        r.declare("states", {k: {"dtype": "string", "source": "supervisor"} for k in ("from_state", "to_state", "reason")})
        r.declare("commands", {"device": {"dtype": "string", "source": "supervisor"},
                               "command": {"dtype": "string", "source": "supervisor"},
                               "value": {"dtype": "number", "source": "supervisor"},
                               "unit": {"dtype": "string", "source": "supervisor"},
                               "origin": {"dtype": "string", "source": "supervisor"},
                               "accepted": {"dtype": "boolean", "source": "supervisor"},
                               "reason": {"dtype": "string", "source": "supervisor"}})
        r.declare("faults", {"code": {"dtype": "string", "source": "supervisor"},
                             "name": {"dtype": "string", "source": "supervisor"},
                             "message": {"dtype": "string", "source": "supervisor"},
                             "detected_by": {"dtype": "string", "source": "supervisor"},
                             "hardware_action": {"dtype": "string", "source": "supervisor"}})
        r.declare("decisions", {"kind": {"dtype": "string", "source": "agent"},
                                "actor": {"dtype": "string", "source": "agent"},
                                "key": {"dtype": "string", "source": "agent"},
                                "value": {"dtype": "string", "source": "agent"},
                                "reason": {"dtype": "string", "source": "agent"},
                                "latency_s": {"dtype": "number", "source": "supervisor"},
                                "accepted": {"dtype": "boolean", "source": "supervisor"},
                                "verdict": {"dtype": "string", "source": "supervisor"}})
        r.declare("robot", {"from_station": {"dtype": "string", "source": "device:robot"},
                            "to_station": {"dtype": "string", "source": "device:robot"},
                            "duration_s": {"dtype": "number", "source": "device:robot", "no_sigma": True}})
        r.declare("balance", {"mass_mg": {"dtype": "number", "source": "device:balance"}})
        r.declare("indentation", {"tip": {"dtype": "string", "source": "device:indenter"},
                                  "site": {"dtype": "integer", "source": "device:indenter"},
                                  "curve_file": {"dtype": "string", "source": "device:indenter"},
                                  "curve_sha256": {"dtype": "string", "source": "device:indenter"},
                                  "max_force_mN": {"dtype": "number", "source": "device:indenter"},
                                  "stopped_on_force": {"dtype": "boolean", "source": "device:indenter"}})
        self._next_proc = 0.0
        self._insitu: list[tuple[float, float]] = []
        self._balance: tuple[float, float] | None = None
        self._curves: list = []
        self._sp = {g: 0.0 for g in GASES}
        self._furnace_sp = 25.0
        self._purged = 0.0
        self._purged_since_flam = 0.0
        self._dev_timer = {g: 0.0 for g in GASES}
        self._tc_timer = 0.0
        self._lowp_timer = 0.0        # tube pressure low while gas flows (F23's leak check)
        self._water_sp = 0.0          # water line (issue 84): set point, time since set, time out of tolerance
        self._water_since = 0.0
        self._water_timer = 0.0
        self._req = (False, False, False)
        self._last = {}

    # ---------------------------------------------------------------------------------------------
    # ticking: heartbeat, sense, check, record
    # ---------------------------------------------------------------------------------------------
    def _now(self) -> float:
        return self.inst.clock.now() - self._t_run0

    def _request(self, heat: bool, flam: bool, purge_close: bool) -> None:
        self._req = (heat, flam, purge_close)
        self._call(lambda: self.inst.io.request(heat=heat, flammable=flam, purge_close=purge_close), "io-node")

    def _call(self, fn, role: str):
        try:
            return fn()
        except DeviceError as e:
            code = Code.TC_FAULT if "thermocouple" in str(e) else Code.HEIGHT_SIGNAL_LOST if role == "height-sensor" \
                else Code.ROBOT_STOP if role == "robot" else Code.DEVICE_COMM_LOST
            raise Fault(code, str(e), self._now()) from e

    def _sense(self) -> dict:
        i = self.inst
        T = self._call(i.furnace.read_temperature_C, "furnace")
        Tm = self._call(i.furnace.read_monitor_temperature_C, "furnace")
        p = self._call(i.pressure.read_pressure_kPa_gauge, "pressure-tube")
        flows = {g: self._call(i.mfcs[g].read_flow_sccm, f"mfc-{g}") for g in GASES}
        ins = self._call(i.io.read_inputs, "io-node")
        outs = self._call(i.io.read_outputs, "io-node")
        wl = self._call(i.water.read, "water-line") if getattr(i, "water", None) is not None else None
        return {"T": T, "Tm": Tm, "p": p, "flows": flows, "in": ins, "out": outs, "water": wl}

    def _tick(self) -> dict:
        self.inst.io.heartbeat()
        self.inst.clock.sleep(TICK_S)
        if self._stop_requested:
            raise Fault(Code.OPERATOR_STOP, f"stopped by {self._stop_requested}", self._now())
        s = self._sense()
        self._last = s
        total = sum(f.value for f in s["flows"].values()) + (PURGE_BYPASS_SCCM if s["out"]["purge_open"] else 0.0)
        vols = total / 1000.0 / 60.0 * TICK_S / float(self.env.v("tube.volume_L"))
        self._purged += vols
        if not (self._sp["h2"] > 0 or self._sp["c2h4"] > 0):
            self._purged_since_flam += vols
        if not self.ignore_faults:
            self._check(s)
        if self._now() >= self._next_proc:
            self._record_process(s)
            self._next_proc = self._now() + RECORD_PERIOD_S.get(self.state, 10.0)
        return s

    def _check(self, s: dict) -> None:
        t = self._now()
        ins, outs = s["in"], s["out"]
        for key, code in (("estop_ok", Code.ESTOP), ("exhaust_ok", Code.EXHAUST_LOST), ("gas_ok", Code.GAS_ALARM),
                          ("overtemp_ok", Code.OVERTEMP_TRIP), ("cooling_ok", Code.COOLING_LOST),
                          ("tube_pressure_ok", Code.TUBE_PRESSURE_TRIP)):
            if not ins[key]:
                raise Fault(code, f"{key} is false", t)
        if self.state in TUBE_CLOSED_STATES and not ins["endcap_closed"]:
            raise Fault(Code.ENDCAP_OPEN, "the tube end-cap opened while the tube must be closed", t)
        heat, flam, _ = self._req
        if (heat or flam) and ins["endcap_closed"]:
            if not outs["latched_next"]:
                raise Fault(Code.CHAIN_OPEN, "the safety relay is not latched", t)
            if (heat and not outs["heater_enable"]) or (flam and not outs["flammable_enable"]):
                raise Fault(Code.WATCHDOG, "chain outputs dropped although requested (I/O node watchdog)", t)
        if abs(s["T"].value - s["Tm"].value) > 15.0:
            self._tc_timer += TICK_S
            if self._tc_timer >= 10.0:
                raise Fault(Code.TC_DISAGREE, f"control {s['T'].value:.1f} C vs monitor {s['Tm'].value:.1f} C", t)
        else:
            self._tc_timer = 0.0
        lo, hi = self.env.lim("tube.pressure_kPa_gauge")
        if s["p"].value > hi:
            raise Fault(Code.OVERPRESSURE, f"{s['p'].value:.2f} kPa gauge > {hi}", t)
        if self.state in TUBE_CLOSED_STATES and s["p"].value < lo:
            raise Fault(Code.UNDERPRESSURE, f"{s['p'].value:.2f} kPa gauge < {lo}", t)
        # the bubbler's back pressure (at least 0.94 kPa) doubles as a leak check: gas flowing but no back pressure means it is
        # leaving through a crack or an open joint (design/growth/gas-ends/out/failure_modes.md)
        flowing = outs.get("purge_open", False) or sum(f.value for f in s["flows"].values()) > 200.0
        pmin = float(self.env.v("tube.flowing_min_kPa_gauge"))
        if self.state in TUBE_CLOSED_STATES and flowing and s["p"].value < pmin:
            self._lowp_timer += TICK_S
            if self._lowp_timer >= float(self.env.data["tube"]["flowing_min_kPa_gauge"]["for_s"]):
                raise Fault(Code.UNDERPRESSURE, f"{s['p'].value:.2f} kPa gauge with gas flowing (< {pmin}): "
                                                "no back pressure from the bubbler, so a crack or an open joint", t)
        else:
            self._lowp_timer = 0.0
        if s.get("water") is not None:
            self._water_since += TICK_S
            lim = {k: float(self.env.v(f"water.{k}"))
                   for k in ("saturator_tolerance_C", "hygrometer_factor", "hygrometer_offset_ppm")}
            problem = waterlib.check(self._water_sp, s["water"], lim)
            if problem and problem.startswith("hygrometer") and self._water_since < float(self.env.v("water.settle_s")):
                problem = None            # the walls are still taking up water
            if problem:
                self._water_timer += TICK_S
                if self._water_timer >= float(self.env.v("water.deviation_for_s")):
                    raise Fault(Code.WATER_DEVIATION, problem, t)
            else:
                self._water_timer = 0.0
        for g in GASES:
            sp = self._sp[g]
            fs = float(self.env.lim(f"gases.{g}_sccm")[1])
            if sp > 0 and abs(s["flows"][g].value - sp) > max(0.05 * sp, 0.01 * fs) and self._since_set[g] > 10.0:
                self._dev_timer[g] += TICK_S
                if self._dev_timer[g] >= 10.0:
                    raise Fault(Code.MFC_DEVIATION, f"{g}: {s['flows'][g].value:.1f} sccm vs setpoint {sp:.1f}", t)
            else:
                self._dev_timer[g] = 0.0
            self._since_set[g] += TICK_S
        if self.state in FLAM_STATES and (self._sp["h2"] > 0 or self._sp["c2h4"] > 0):
            missing = [k for k, ok in self._flammable_conditions(s).items() if not ok]
            if missing:
                raise Fault(Code.FLAMMABLE_PRECONDITION, f"flammable gas without {missing}", t)

    def _flammable_conditions(self, s: dict) -> dict[str, bool]:
        lo, hi = self.env.lim("furnace.growth_band_C")
        tol = float(self.env.v("furnace.in_band_tolerance_C"))
        return {"purge_done": self._purged >= float(self.env.v("purge.min_tube_volumes")),
                "exhaust_ok": s["in"]["exhaust_ok"],
                "chain_closed": s["out"]["latched_next"],
                "furnace_in_band": lo <= self._furnace_sp <= hi and abs(s["T"].value - self._furnace_sp) <= tol,
                "no_gas_alarm": s["in"]["gas_ok"]}

    def _record_process(self, s: dict) -> None:
        d = {"state": self.state.value, "furnace_T_C": s["T"].value, "furnace_T_C_sigma": s["T"].sigma,
             "furnace_monitor_T_C": s["Tm"].value, "furnace_monitor_T_C_sigma": s["Tm"].sigma,
             "furnace_sp_C": self._furnace_sp, "tube_p_kPa": s["p"].value, "tube_p_kPa_sigma": s["p"].sigma,
             "tube_purged_volumes": self._purged}
        for g in GASES:
            d[f"{g}_sccm"] = s["flows"][g].value
            d[f"{g}_sccm_sigma"] = s["flows"][g].sigma
            d[f"{g}_sp_sccm"] = self._sp[g]
        for k, v in s["in"].items():
            d[k] = bool(v)
        for k, v in s["out"].items():
            d[k] = bool(v)
        if s.get("water") is not None:
            wr = s["water"]
            # sigmas: the computed water's 2 % (water_options.md W4), the hygrometer's +-2 to 3 C frost point
            # (about 30 %), the saturator thermistor's 0.2 C
            d.update(water_sp_ppm=self._water_sp, water_computed_ppm=wr["computed_ppm"],
                     water_computed_ppm_sigma=0.02 * wr["computed_ppm"], water_hygro_ppm=wr["hygro_ppm"],
                     water_hygro_ppm_sigma=0.3 * wr["hygro_ppm"], saturator_T_C=wr["t_sat_C"], saturator_T_C_sigma=0.2)
        self.rec.event("process", d)

    def _wait(self, seconds: float, until: Callable[[dict], bool] | None = None) -> bool:
        t_end = self._now() + seconds
        while self._now() < t_end - 1e-9:
            s = self._tick()
            if until is not None and until(s):
                return True
        return until is None

    # ---------------------------------------------------------------------------------------------
    # commands, each checked against the envelope as it is sent
    # ---------------------------------------------------------------------------------------------
    def _command(self, device: str, command: str, key: str, value: float, unit: str, origin: str, send) -> None:
        v = self.env.check_setpoint(key, value)
        if v is not None:
            self.rec.event("commands", {"device": device, "command": command, "value": float(value), "unit": unit,
                                        "origin": origin, "accepted": False, "reason": str(v)})
            raise Fault(Code.ENVELOPE_SETPOINT, str(v), self._now())
        self._call(send, device)
        self.rec.event("commands", {"device": device, "command": command, "value": float(value), "unit": unit,
                                    "origin": origin, "accepted": True, "reason": ""})

    def _set_gases(self, gases: dict, origin: str = "recipe") -> None:
        for g in GASES:
            val = float(gases[f"{g}_sccm"])
            self._command(f"mfc-{g}", "set_flow_sccm", f"gases.{g}_sccm", val, "cm3/min", origin,
                          lambda g=g, val=val: self.inst.mfcs[g].set_flow_sccm(val))
            if val != self._sp[g]:
                self._since_set[g] = 0.0
            self._sp[g] = val

    def _set_water(self, st: dict, origin: str = "recipe") -> None:
        """The step's water_ppm (0 when absent: VW1 and VW2 closed). Issue 84's water line."""
        wl = getattr(self.inst, "water", None)
        if wl is None:
            return
        ppm = float(st.get("water_ppm", 0.0))
        self._command("water-line", "set_water_ppm", "water.ppm", ppm, "ppm", origin,
                      lambda: wl.set_water_ppm(ppm))
        if ppm != self._water_sp:
            self._water_since = 0.0
            self._water_timer = 0.0
        self._water_sp = ppm

    # ---------------------------------------------------------------------------------------------
    # the recipe
    # ---------------------------------------------------------------------------------------------
    def _run(self, recipe: dict) -> None:
        self._since_set = {g: 0.0 for g in GASES}
        self._tick()
        steps = recipe["steps"]
        for idx, st in enumerate(steps):
            nxt = steps[idx + 1]["kind"] if idx + 1 < len(steps) else None
            getattr(self, f"_step_{st['kind']}")(st, idx, nxt)

    def _enter(self, kind: str, idx: int) -> None:
        self.go(KIND_STATE[kind], f"step {idx}: {kind}")

    def _robot_move(self, st: dict, idx: int, nxt) -> None:
        self._enter(st["kind"], idx)
        frm, to = st["from"], st["to"]
        s = self._tick()                              # a fresh reading before anything opens
        if TUBE_STATION in (frm, to):
            if s["T"].value > float(self.env.v("handling.open_below_C")):
                raise Fault(Code.TOO_HOT_TO_OPEN, f"furnace at {s['T'].value:.0f} C", self._now())
            if self._sp["h2"] > 0 or self._sp["c2h4"] > 0:
                raise Fault(Code.FLAMMABLE_PRECONDITION, "tube opened with flammable setpoints", self._now())
        if frm == TUBE_STATION and s["T"].value > float(self.env.v("handling.robot_pick_below_C")):
            raise Fault(Code.TOO_HOT_TO_OPEN, f"sample at {s['T'].value:.0f} C is too hot to pick", self._now())
        self._request(False, False, False)          # tube open: no heat, no flammable, bypass purge on
        dur = self._call(lambda: self.inst.robot.move_sample(frm, to), "robot")
        self._wait(dur)
        if TUBE_STATION in (frm, to):
            self._purged = 0.0                       # air came in
            self._purged_since_flam = 0.0
        self.rec.event("robot", {"from_station": frm, "to_station": to, "duration_s": float(dur)})

    _step_load = _step_unload = _step_transfer = _step_store = _robot_move

    def _step_purge(self, st, idx, nxt) -> None:
        self._enter("purge", idx)
        self._request(False, False, True)
        self._set_gases(st["gases"])
        self._set_water(st)
        target = float(st["until"]["tube_volumes"])
        flow = sum(st["gases"].values()) / 1000.0
        limit = 3.0 * target * float(self.env.v("tube.volume_L")) / max(flow, 1e-6) * 60.0 + 120.0
        start = self._purged
        if not self._wait(limit, until=lambda s: self._purged - start >= target):
            raise Fault(Code.STEP_TIMEOUT, f"purge did not reach {target} tube volumes", self._now())

    def _step_heat(self, st, idx, nxt) -> None:
        self._enter("heat", idx)
        sp, ramp = float(st["setpoint_C"]), float(st["ramp_C_per_min"])
        self._request(True, False, True)
        self._set_gases(st["gases"])
        self._set_water(st)
        self._command("furnace", "set_ramp_C_per_min", "furnace.ramp_C_per_min", ramp, "Cel/min", "recipe",
                      lambda: self.inst.furnace.set_ramp_C_per_min(ramp))
        self._command("furnace", "set_setpoint_C", "furnace.setpoint_C", sp, "Cel", "recipe",
                      lambda: self.inst.furnace.set_setpoint_C(sp))
        self._furnace_sp = sp
        within, hold = float(st["until"]["within_C"]), float(st["until"]["for_s"])
        limit = abs(sp - self._last["T"].value) / ramp * 60.0 * 1.5 + 900.0
        t_start = self._now()
        if not self._wait(limit, until=lambda s: abs(s["T"].value - sp) <= within):
            raise Fault(Code.STEP_TIMEOUT, f"furnace did not reach {sp} C", self._now())
        self.go(S.STABILIZE, f"within {within} C")
        t_in = self._now()
        while self._now() - t_in < hold:
            s = self._tick()
            if abs(s["T"].value - sp) > within:
                t_in = self._now()
            if self._now() - t_start > 2 * limit:
                raise Fault(Code.STEP_TIMEOUT, "furnace did not stabilize", self._now())

    def _flammable_step(self, st, idx, nxt) -> None:
        kind = st["kind"]
        self._enter(kind, idx)
        missing = [k for k, ok in self._flammable_conditions(self._last).items() if not ok]
        flam = any(float(st["gases"][f"{g}_sccm"]) > 0 for g in ("h2", "c2h4"))
        if flam and missing:
            raise Fault(Code.FLAMMABLE_PRECONDITION, f"cannot start {kind}: {missing} not met", self._now())
        self._request(True, flam, True)
        self._set_gases(st["gases"])
        self._set_water(st)
        dur = float(st["duration_min"]) * 60.0
        t0 = self._now()
        adjustable = st.get("adjustable", {})
        every = float(st.get("record", {}).get("height_every_s", 1.0))
        next_h = t0
        ended = False
        while self._now() - t0 < dur and not ended:
            self._tick()
            if kind != "grow" or self._now() < next_h:
                continue
            h = self._call(self.inst.height.read_height_um, "height-sensor")
            self.rec.event("insitu", {"height_um": h.value, "height_um_sigma": h.sigma})
            self._insitu.append((self._now(), h.value))
            next_h = self._now() + every
            view = InsituView(t=self._now(), step_started=t0, heights=list(self._insitu),
                              setpoints=dict(self._sp), adjustable=adjustable)
            for cmd in self.steering.on_insitu(view):
                if self._apply_steer(cmd, st, adjustable):
                    ended = True                       # end_step_early accepted
                    break
        if nxt not in ("reduce", "grow"):
            self._set_gases({"ar_sccm": max(self._sp["ar"], 500.0), "h2_sccm": 0.0, "c2h4_sccm": 0.0}, origin="supervisor")
            self._request(True, False, True)

    _step_reduce = _step_grow = _flammable_step

    def _apply_steer(self, cmd: SteerCommand, st: dict, adjustable: dict) -> bool:
        """Validate and apply one in-run command. Returns True if it ends the step."""
        latency = self._now() - cmd.measured_at
        max_lat = float(self.env.v("steering.max_latency_s"))
        verdict, ends = "accepted", False
        if cmd.key not in adjustable:
            verdict = f"refused: {cmd.key!r} is not adjustable in this step"
        elif latency > max_lat:
            verdict = f"refused: stale ({latency:.1f} s > {max_lat:g} s)"
        elif cmd.key == "end_step_early":
            ends = bool(cmd.value) and bool(adjustable.get("end_step_early"))
            verdict = "accepted" if ends else "refused: end_step_early not allowed"
        else:
            lo, hi = adjustable[cmd.key]
            val = float(cmd.value)
            if not lo <= val <= hi:
                verdict = f"refused: {val} outside the recipe's range {lo}-{hi}"
            else:
                new = {f"{g}_sccm": self._sp[g] for g in GASES}
                new[cmd.key] = val
                flam = new["h2_sccm"] + new["c2h4_sccm"]
                if flam > self.env.v("gases.flammable_total_sccm")["max"]:
                    verdict = "refused: flammable total above the envelope"
                else:
                    self._set_gases(new, origin=f"steer:{cmd.actor}")
        accepted = verdict == "accepted"
        self.rec.event("decisions", {"kind": "steer", "actor": cmd.actor, "key": cmd.key, "value": str(cmd.value),
                                     "reason": cmd.reason, "latency_s": float(latency), "accepted": accepted,
                                     "verdict": verdict})
        return accepted and ends

    def _step_cool(self, st, idx, nxt) -> None:
        self._enter("cool", idx)
        self._set_gases(st["gases"])
        self._set_water(st)
        sp = float(st["setpoint_C"])
        self._command("furnace", "set_setpoint_C", "furnace.setpoint_C", sp, "Cel", "recipe",
                      lambda: self.inst.furnace.set_setpoint_C(sp))
        self._furnace_sp = sp
        self._request(False, False, True)
        below, vols = float(st["until"]["below_C"]), float(st["until"]["tube_volumes"])
        start = self._purged_since_flam
        if not self._wait(4 * 3600.0, until=lambda s: s["T"].value <= below and self._purged_since_flam - start >= vols):
            raise Fault(Code.STEP_TIMEOUT, f"furnace did not cool below {below} C", self._now())
        self.go(S.SAFE_TO_OPEN, f"below {below} C and {vols:g} tube volumes purged")

    def _step_weigh(self, st, idx, nxt) -> None:
        self._enter("weigh", idx)
        self._wait(10.0)
        m = self._call(self.inst.balance.read_mass_mg, "balance")
        self._balance = (m.value, m.sigma)
        self.rec.event("balance", {"mass_mg": m.value, "mass_mg_sigma": m.sigma})

    def _step_indent(self, st, idx, nxt) -> None:
        self._enter("indent", idx)
        fmax_env = float(self.env.lim("indenter.force_mN")[1])
        fmax = min(float(st.get("max_force_mN", fmax_env)), fmax_env)
        for site in range(1, int(st["sites"]) + 1):
            c = self._call(lambda: self.inst.indenter.indent(st["tip"], site, float(st["max_depth_um"]),
                                                             float(st["rate_um_per_s"]), fmax), "indenter")
            rel, sha = self.rec.write_array_csv(f"indent-site{site:02d}",
                                                {"t_s": c.t_s, "depth_um": c.depth_um, "force_mN": c.force_mN})
            self.rec.event("indentation", {"tip": c.tip, "site": site, "curve_file": rel, "curve_sha256": sha,
                                           "max_force_mN": c.max_force_mN, "max_force_mN_sigma": 0.005,
                                           "stopped_on_force": c.stopped_on_force})
            self._curves.append(c)
            if c.max_force_mN > fmax_env:
                self._call(self.inst.indenter.retract, "indenter")
                raise Fault(Code.INDENTER_OVERLOAD, f"{c.max_force_mN:.1f} mN > {fmax_env} mN", self._now())
            self._wait(max(c.t_s[-1], 1.0) + 10.0)

    # ---------------------------------------------------------------------------------------------
    # safe stop and results
    # ---------------------------------------------------------------------------------------------
    def safe_stop(self, fault: Fault) -> None:
        """Written order (instrument-control skill, section 4.3). Each step is wrapped so a failure
        is logged and the rest still run (DAL)."""
        d, _, hw = TABLE[fault.code]
        self.awaiting_ack = fault
        if self.rec and not self.rec.closed:
            self.rec.event("faults", {"code": fault.code.value, "name": fault.code.name, "message": fault.message,
                                      "detected_by": d, "hardware_action": hw})
        steps = [("flammable and heater requests off, purge valve open",
                  lambda: self.inst.io.request(heat=False, flammable=False, purge_close=False)),
                 ("hydrogen setpoint 0", lambda: self.inst.mfcs["h2"].set_flow_sccm(0.0)),
                 ("ethylene setpoint 0", lambda: self.inst.mfcs["c2h4"].set_flow_sccm(0.0)),
                 ("argon purge 1000 sccm", lambda: self.inst.mfcs["ar"].set_flow_sccm(1000.0)),
                 ("water line closed", lambda: self.inst.water.set_water_ppm(0.0)
                  if getattr(self.inst, "water", None) is not None else None),
                 ("furnace setpoint to ambient", lambda: self.inst.furnace.set_setpoint_C(25.0)),
                 ("robot stop where it is", self.inst.robot.stop),
                 ("indenter retract", self.inst.indenter.retract)]
        self._req = (False, False, False)
        for name, fn in steps:
            try:
                fn()
            except Exception as e:  # noqa: BLE001
                if self.rec and not self.rec.closed:
                    self.rec.event("faults", {"code": "SS", "name": "SAFE_STOP_STEP", "message": f"{name}: {e}",
                                              "detected_by": "safe stop", "hardware_action": "-"})
        self._sp = {"ar": 1000.0, "h2": 0.0, "c2h4": 0.0}
        self._water_sp = 0.0
        if self.state != S.SAFE_STOP:
            self.go(S.SAFE_STOP, f"{fault.code.value} {fault.code.name}")
        # keep recording for 30 s so the record shows what the hardware did after the stop
        for _ in range(30):
            try:
                self.inst.io.heartbeat()
                self.inst.clock.sleep(TICK_S)
                s = self._sense()
                self._record_process(s)
            except Exception:  # noqa: BLE001
                self.inst.clock.sleep(TICK_S)
        self.go(S.STOPPED, "waiting for a person to acknowledge")

    def _results(self) -> dict:
        out: dict = {}
        if self._insitu:
            t = [x[0] / 60.0 for x in self._insitu]
            h = [x[1] for x in self._insitu]
            out["final_height_um"] = sum(h[-10:]) / len(h[-10:])
            out["final_height_um_sigma"] = 1.0 / math.sqrt(len(h[-10:]))
            fit = analysis.fit_growth(t, h)
            if fit.get("ok"):
                out.update(beta_um_per_min=fit["beta_um_per_min"], tau_min=fit["tau_min"], fit_rmse_um=fit["rmse_um"],
                           tau_resolved=fit["tau_resolved"])
            out["growth_min"] = (self._insitu[-1][0] - self._insitu[0][0]) / 60.0
        if self._balance and "final_height_um" in out:
            w = getattr(self.inst, "world", None)
            sub = w.sample.substrate_mass_mg if w else float("nan")
            out.update(analysis.density_and_porosity(self._balance[0], self._balance[1], sub, 0.002, 1.0,
                                                     out["final_height_um"], out["final_height_um_sigma"]))
        if self._curves:
            ks = [analysis.unloading_stiffness(c.depth_um, c.force_mN) for c in self._curves]
            m, sd = analysis.mean_sd(ks)
            out["stiffness_mN_per_um"], out["stiffness_mN_per_um_sigma"] = m, sd
        return {k: (round(v, 6) if isinstance(v, float) else v) for k, v in out.items()}


def sha256_of(p: Path) -> str:
    return sha256_file(p)
