"""A second maker's mass flow controller, to show a driver swap (REQ-103, TP-103).

Maker B is hypothetical. It differs from maker A the way real makers differ:
  - a line-based ASCII protocol over a serial port, not a Python call ("S 33.33" sets percent of full
    scale; "Q" answers "Q <flow> <status>" with the flow in standard liters per minute);
  - its "standard" is 25 C and 101.325 kPa, where this project's sccm is referenced to 0 C and
    101.325 kPa (data-format.md, section 2), so the driver converts.

`MakerBMfc` is the driver (what would run against the real device); `FakeMakerBPort` is the fake
port that answers as the manual says and is backed by the simulated world (instrument-control
skill, section 5: check each real backend against a fake that follows its manual).
"""
from __future__ import annotations

from .base import DeviceError, DeviceInfo, Reading

STD_RATIO_B_TO_PROJECT = 273.15 / 298.15     # 1 sccm at 25 C reference = 0.9161 sccm at 0 C reference


class FakeMakerBPort:
    """Answers like maker B's manual (hypothetical). Holds its flow in maker B's own units."""

    def __init__(self, world, gas: str, full_scale_slpm_b: float):
        self.w, self.gas, self.fs = world, gas, full_scale_slpm_b
        self._out: list[str] = []

    def write(self, line: str) -> None:
        cmd = line.strip().split()
        if not cmd:
            self._out.append("E 01")
            return
        if f"mfc-{self.gas}" in self.w.comm_lost:
            return                                  # silent: the driver times out
        if cmd[0] == "S" and len(cmd) == 2:
            pct = float(cmd[1])
            if not 0.0 <= pct <= 100.0:
                self._out.append("E 02")
                return
            slpm_b = pct / 100.0 * self.fs
            self.w.flow_sp[self.gas] = slpm_b * 1000.0 * STD_RATIO_B_TO_PROJECT
            self._out.append("A")
        elif cmd[0] == "Q":
            sccm_project = self.w.flow[self.gas]
            slpm_b = sccm_project / STD_RATIO_B_TO_PROJECT / 1000.0
            self._out.append(f"Q {slpm_b:.5f} OK")
        else:
            self._out.append("E 01")

    def readline(self) -> str:
        if not self._out:
            raise TimeoutError("no answer")
        return self._out.pop(0)


class MakerBMfc:
    """Driver for maker B, implementing MassFlowController in the project's units."""

    def __init__(self, port, gas: str, full_scale_slpm_b: float, serial: str, simulated: bool = False):
        self.port, self.gas, self.fs, self.serial, self.simulated = port, gas, full_scale_slpm_b, serial, simulated
        self.role = f"mfc-{gas}"

    def info(self) -> DeviceInfo:
        return DeviceInfo(role=self.role, device_class="MassFlowController", maker="maker-b (hypothetical)",
                          model=f"B-{self.fs:g}SLPM", serial=self.serial, firmware="b-2.1",
                          interface="ASCII serial: S <percent>, Q -> Q <slpm> <status> (hypothetical manual)",
                          simulated=self.simulated,
                          extra={"gas": self.gas, "full_scale_slpm_at_25C": self.fs, "standard": "25 C, 101.325 kPa",
                                 "converted_to": "sccm at 0 C, 101.325 kPa"})

    def _ask(self, line: str) -> str:
        self.port.write(line)
        try:
            return self.port.readline()
        except TimeoutError as e:
            raise DeviceError(f"{self.role}: no answer to {line!r}") from e

    def set_flow_sccm(self, value: float) -> None:
        slpm_b = float(value) / STD_RATIO_B_TO_PROJECT / 1000.0
        pct = 100.0 * slpm_b / self.fs
        if not 0.0 <= pct <= 100.0:
            raise DeviceError(f"{self.role}: {value} sccm is outside the device's range")
        ans = self._ask(f"S {pct:.4f}")
        if ans != "A":
            raise DeviceError(f"{self.role}: set refused: {ans!r}")

    def read_flow_sccm(self) -> Reading:
        ans = self._ask("Q").split()
        if len(ans) != 3 or ans[0] != "Q" or ans[2] != "OK":
            raise DeviceError(f"{self.role}: bad answer {ans!r}")
        sccm = float(ans[1]) * 1000.0 * STD_RATIO_B_TO_PROJECT
        sigma = 0.005 * self.fs * 1000.0 * STD_RATIO_B_TO_PROJECT    # 0.5 % of full scale (hypothetical spec)
        return Reading(sccm, sigma, self.port.w.t)


def make_maker_b_mfcs(world) -> dict:
    out = {}
    for gas, fs in (("ar", 2.5), ("h2", 0.6), ("c2h4", 0.35)):
        out[gas] = MakerBMfc(FakeMakerBPort(world, gas, fs), gas, fs, serial=f"SIM-B-{gas}", simulated=True)
    return out
