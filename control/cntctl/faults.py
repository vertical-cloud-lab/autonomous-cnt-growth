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
    COOLING_LOST = "F22"  # PR 86 (issue 84 child 2): the cell coil's flow switch
    # the gas ends (issue 84, option C) start at F23
    UNDERPRESSURE = "F23"
    TUBE_PRESSURE_TRIP = "F24"
    WATER_DEVIATION = "F25"


SAFE_STOP_ACTION = "safe stop (flammable requests off, heater request off, inert purge on, water line closed, robot and indenter stopped where they are)"
# The gas ends' pressure ladder, kPa gauge at the exhaust cross (design/growth/gas-ends/out/sizing.md S1): normal 1.2 to 1.4,
# F10 at 2.5, relief RV-1 opens at 3.45, pressure switch PS-1 trips at 4.5, the quartz tube's rating is 20.7 (3 psig).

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
    Code.OVERPRESSURE: ("tube pressure at the exhaust cross (PT-1) above the envelope maximum, 2.5 kPa gauge: the "
                        "outlet through the trap, arrestor, check valve and bubbler is restricted or blocked "
                        "(normal is 1.2 to 1.4)", SAFE_STOP_ACTION + "; the purge leaves through the relief if the "
                        "outlet is blocked",
                        "relief valve RV-1 (0.5 psig) on its own line to the exhaust collar, with no valve in its "
                        "path; then pressure switch PS-1 at 4.5 kPa (F24)"),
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
    Code.UNDERPRESSURE: ("tube pressure below the envelope minimum, -1.0 kPa gauge, while the tube is closed (the "
                         "inflow stopped while the tube cooled, the pump valve opened, or the exhaust duct sucks "
                         "on the outlet); or below 0.5 kPa for 10 s while gas flows (no back pressure from the "
                         "bubbler: a cracked tube or an open joint)", SAFE_STOP_ACTION + " (the purge refills the tube)",
                         "check valve CV-E1 (7 mbar) and the bubbler's float check keep air and oil out of the tube"),
    Code.TUBE_PRESSURE_TRIP: ("I/O node input tube_pressure_ok false: pressure switch PS-1 at 4.5 kPa gauge, so the "
                              "main outlet and the relief are both blocked",
                              SAFE_STOP_ACTION.replace("inert purge on", "inert purge stopped by the chain while "
                                                       "PS-1 is tripped"),
                              "PS-1 opens the safety relay: flammable valves close, heaters drop, and the purge "
                              "stop valve V6 closes until the pressure falls below PS-1's reset"),
    Code.WATER_DEVIATION: ("water line: saturator more than 1 C from its setpoint, or the hygrometer (G44) outside "
                           "half to twice the computed water plus the dry baseline (+-20 ppm) for 60 s after the "
                           "walls have settled", "water valves VW1 and VW2 closed, MFC-W to 0; " + SAFE_STOP_ACTION,
                           "- (argon and water only: not a safety function; the run is flagged)"),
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
