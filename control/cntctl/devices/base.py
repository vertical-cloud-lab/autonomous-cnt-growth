"""Small interfaces, one per device class (instrument-control skill, section 5).

The supervisor, the recipe format and the data record only ever see these interfaces, so a device
from another maker needs only a new driver that implements one of them (REQ-103). Each device also
reports a `DeviceInfo`, which goes into the run record's start document.

Units are in the method names. A reading that is not available raises `DeviceError`; a lost
signal is never returned as a number (a 4-20 mA loop below 3.6 mA is a lost signal).
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Protocol, runtime_checkable


class DeviceError(RuntimeError):
    """A device did not answer, answered out of protocol, or reported a lost signal."""


@dataclass(frozen=True)
class DeviceInfo:
    role: str                  # name by role: "mfc-c2h4", "furnace", "height-sensor", ...
    device_class: str          # interface name: "MassFlowController", ...
    maker: str
    model: str
    serial: str
    firmware: str = ""
    interface: str = ""        # documented interface the driver uses, e.g. "Modbus RTU (manual rev C, table 4)"
    calibration_date: str = ""
    country_of_manufacture: str = "unknown"   # REQ-106
    simulated: bool = False
    extra: dict = field(default_factory=dict)

    def as_dict(self) -> dict:
        return asdict(self)


@dataclass(frozen=True)
class Reading:
    value: float
    sigma: float               # one standard uncertainty, same unit; 0 if not calibrated
    t: float                   # instrument clock, seconds since run start


@runtime_checkable
class MassFlowController(Protocol):
    gas: str
    def info(self) -> DeviceInfo: ...
    def set_flow_sccm(self, value: float) -> None: ...
    def read_flow_sccm(self) -> Reading: ...


@runtime_checkable
class Furnace(Protocol):
    def info(self) -> DeviceInfo: ...
    def set_setpoint_C(self, value: float) -> None: ...
    def set_ramp_C_per_min(self, value: float) -> None: ...
    def read_temperature_C(self) -> Reading: ...          # control thermocouple
    def read_monitor_temperature_C(self) -> Reading: ...  # second thermocouple (the safety relay has its own third)


@runtime_checkable
class PressureGauge(Protocol):
    def info(self) -> DeviceInfo: ...
    def read_pressure_kPa_gauge(self) -> Reading: ...


@runtime_checkable
class HeightSensor(Protocol):
    def info(self) -> DeviceInfo: ...
    def read_height_um(self) -> Reading: ...


@runtime_checkable
class Balance(Protocol):
    def info(self) -> DeviceInfo: ...
    def read_mass_mg(self) -> Reading: ...


@dataclass(frozen=True)
class IndentCurve:
    tip: str
    site: int
    depth_um: list[float]
    force_mN: list[float]
    t_s: list[float]
    max_force_mN: float
    stopped_on_force: bool


@runtime_checkable
class Indenter(Protocol):
    def info(self) -> DeviceInfo: ...
    def indent(self, tip: str, site: int, max_depth_um: float, rate_um_per_s: float, max_force_mN: float) -> IndentCurve: ...
    def retract(self) -> None: ...


@runtime_checkable
class Robot(Protocol):
    def info(self) -> DeviceInfo: ...
    def move_sample(self, from_station: str, to_station: str) -> float: ...   # returns seconds taken
    def stop(self) -> None: ...                                               # stop where it is
    def location(self) -> str: ...


@runtime_checkable
class SafetyIO(Protocol):
    """The I/O node's view of the hard-wired chain. Software can read every input and drop its
    requests; it cannot arm the chain (there is deliberately no method for that)."""
    def info(self) -> DeviceInfo: ...
    def read_inputs(self) -> dict[str, bool]: ...
    def read_outputs(self) -> dict[str, bool]: ...
    def request(self, heat: bool, flammable: bool, purge_close: bool) -> None: ...
    def heartbeat(self) -> None: ...
