"""Fault codes: how each is detected, what the supervisor does, what acts without the supervisor.

Same shape as DAL's fault table (`TABLE = {Code: (detected_by, supervisor_action, hardware_action)}`).
Every code has a test that injects it into the simulated instrument and ends in a safe stop
(tests/test_faults.py). `python -m cntctl faults --csv` regenerates control/faults.csv.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class Code(str, Enum):
    ESTOP = "F01"
    EXHAUST_LOST = "F02"
    GAS_ALARM = "F03"
    OVERTEMP_TRIP = "F04"
    ENDCAP_OPEN = "F05"
    WATCHDOG = "F06"
    TC_FAULT = "F07"
    TC_DISAGREE = "F08"
    MFC_DEVIATION = "F09"
    OVERPRESSURE = "F10"
    DEVICE_COMM_LOST = "F11"
    ENVELOPE_SETPOINT = "F12"
    FLAMMABLE_PRECONDITION = "F13"
    HEIGHT_SIGNAL_LOST = "F14"
    ROBOT_STOP = "F15"
    INDENTER_OVERLOAD = "F16"
    STEP_TIMEOUT = "F17"
    TOO_HOT_TO_OPEN = "F18"
    CHAIN_OPEN = "F19"
    INTERNAL_ERROR = "F20"
    OPERATOR_STOP = "F21"
    COOLING_LOST = "F22"


SAFE_STOP_ACTION = "safe stop (flammable requests off, heater request off, inert purge on, robot and indenter stopped where they are)"

TABLE: dict[Code, tuple[str, str, str]] = {
    Code.ESTOP: ("I/O node input estop_ok false", SAFE_STOP_ACTION,
                 "E-stop opens the safety relay: heater contactors drop, flammable valves close, purge valve opens"),
    Code.EXHAUST_LOST: ("I/O node input exhaust_ok false", SAFE_STOP_ACTION,
                        "exhaust flow switch opens the safety relay (same as E-stop)"),
    Code.GAS_ALARM: ("I/O node input gas_ok false", SAFE_STOP_ACTION + "; alarm; people leave the room",
                     "gas detector relay opens the safety relay: flammable valves close, heaters drop"),
    Code.OVERTEMP_TRIP: ("I/O node input overtemp_ok false", SAFE_STOP_ACTION,
                         "independent thermocouple and latching limit relay open the safety relay"),
    Code.ENDCAP_OPEN: ("end-cap switch open while the tube must be closed", SAFE_STOP_ACTION,
                       "end-cap switch in series with the heater and flammable outputs"),
    Code.WATCHDOG: ("chain outputs dropped although requested and every trip input healthy", SAFE_STOP_ACTION,
                    "the I/O node drops heater and flammable requests after 5 s without a heartbeat"),
    Code.TC_FAULT: ("control thermocouple reads open or the furnace controller reports a sensor break", SAFE_STOP_ACTION,
                    "furnace controller's own sensor-break action; independent limit relay"),
    Code.TC_DISAGREE: ("control and monitor thermocouples differ by more than 15 C for 10 s", SAFE_STOP_ACTION,
                       "independent limit relay (third thermocouple)"),
    Code.MFC_DEVIATION: ("flow differs from setpoint by more than 5 % of setpoint (or 1 % of full scale) for 10 s",
                         SAFE_STOP_ACTION, "-"),
    Code.OVERPRESSURE: ("tube pressure above the envelope maximum", SAFE_STOP_ACTION,
                        "relief valve or oil bubbler on the tube"),
    Code.DEVICE_COMM_LOST: ("a device does not answer (driver raises DeviceError)", SAFE_STOP_ACTION,
                            "I/O node watchdog if the I/O link itself is lost"),
    Code.ENVELOPE_SETPOINT: ("a setpoint outside the envelope is about to be sent", "refuse it; " + SAFE_STOP_ACTION, "-"),
    Code.FLAMMABLE_PRECONDITION: ("a flammable step starts or continues without every flammable_requires condition",
                                  SAFE_STOP_ACTION, "safety relay conditions (exhaust, gas, chain) act regardless"),
    Code.HEIGHT_SIGNAL_LOST: ("in-situ height sensor raises or returns no reading during growth", SAFE_STOP_ACTION, "-"),
    Code.ROBOT_STOP: ("robot reports a protective stop or does not finish a move", SAFE_STOP_ACTION,
                      "the robot's own safety system (stop category per its configuration)"),
    Code.INDENTER_OVERLOAD: ("indentation force above the envelope maximum", "retract; " + SAFE_STOP_ACTION,
                             "indenter's own overload stop"),
    Code.STEP_TIMEOUT: ("a step's end condition is not met within its time limit", SAFE_STOP_ACTION, "-"),
    Code.TOO_HOT_TO_OPEN: ("tube to be opened or sample to be picked above the envelope temperature",
                           "refuse the move; " + SAFE_STOP_ACTION, "-"),
    Code.CHAIN_OPEN: ("the safety relay is not latched when a heated or flammable step needs it", SAFE_STOP_ACTION,
                      "outputs are already off; a person must clear the cause and press reset"),
    Code.INTERNAL_ERROR: ("any unexpected exception in the supervisor", SAFE_STOP_ACTION,
                          "I/O node watchdog if the supervisor dies"),
    Code.OPERATOR_STOP: ("a person stops the run (command or Ctrl-C)", SAFE_STOP_ACTION, "-"),
    Code.COOLING_LOST: ("I/O node input cooling_ok false (the cell coil's flow switch, growth G51, below 0.57 L/min)",
                        SAFE_STOP_ACTION,
                        "flow switch opens a safety-controller input: latching trip of the heater contactor only "
                        "(flammable valves and purge follow the supervisor's safe stop)"),
}


@dataclass
class Fault(Exception):
    code: Code
    message: str
    t: float = 0.0
    data: dict = field(default_factory=dict)

    def __str__(self) -> str:
        return f"{self.code.value} {self.code.name}: {self.message}"


def table_csv() -> str:
    rows = ["code,name,detected_by,supervisor_action,acts_without_supervisor,test"]
    for c in Code:
        d, s, h = TABLE[c]
        q = lambda x: '"' + x.replace('"', '""') + '"'
        rows.append(f"{c.value},{c.name},{q(d)},{q(s)},{q(h)},tests/test_faults.py::test_fault[{c.name}]")
    return "\n".join(rows) + "\n"
