"""The water line (issue 84, design/growth/gas-ends/water_options.md): argon split off through MFC-W, saturated with
water in a stainless saturator held at a set temperature by a thermoelectric cooler, then mixed into the process gas
150 mm before the tube's inlet. The hygrometer at the exhaust cross (Vaisala DMT153, growth G44) checks it.

Pure functions, so the supervisor, the simulator and the tests use the same model. Water is by volume (ppm, mole
fraction) in the gas entering the tube; pressures are absolute in kPa; flows are sccm (0 C, 1 atm).
"""
from __future__ import annotations

import math


def e_water_kPa(t_C: float) -> float:
    """Saturation vapor pressure over liquid water (Buck 1996), kPa."""
    return 0.61121 * math.exp((18.678 - t_C / 234.5) * (t_C / (257.14 + t_C)))


def x_sat_ppm(t_C: float, p_abs_kPa: float) -> float:
    """Water leaving a saturator at t_C and p_abs_kPa, ppm."""
    return e_water_kPa(t_C) / p_abs_kPa * 1e6


def carrier_sccm(ppm: float, q_main_sccm: float, t_C: float, p_abs_kPa: float) -> float:
    """Dry argon (what MFC-W meters) through the saturator for `ppm` in the total flow, the wet side stream included."""
    if ppm <= 0:
        return 0.0
    xs = x_sat_ppm(t_C, p_abs_kPa)
    if ppm >= xs:
        raise ValueError(f"{ppm} ppm is not reachable from a saturator at {t_C} C ({xs:.0f} ppm)")
    return ppm * (1 - xs * 1e-6) * q_main_sccm / (xs - ppm)


def delivered_ppm(q_carrier_sccm: float, q_main_sccm: float, t_C: float, p_abs_kPa: float) -> float:
    if q_carrier_sccm <= 0:
        return 0.0
    xs = x_sat_ppm(t_C, p_abs_kPa)
    # the MFC meters dry argon; the saturator adds its water, so the wet side stream is q / (1 - x_sat)
    return q_carrier_sccm * xs / ((1 - xs * 1e-6) * q_main_sccm + q_carrier_sccm)


def check(set_ppm: float, reading: dict, lim: dict) -> str | None:
    """One look at the water line. `reading` holds t_sat_C, t_set_C, computed_ppm, hygro_ppm and baseline_ppm (the
    hygrometer's dry reading before the run); `lim` holds saturator_tolerance_C, hygrometer_factor and
    hygrometer_offset_ppm. Returns what is wrong, or None. The caller decides how long it must persist."""
    if set_ppm <= 0:
        return None
    dt = reading["t_sat_C"] - reading["t_set_C"]
    if abs(dt) > lim["saturator_tolerance_C"]:
        return f"saturator at {reading['t_sat_C']:.1f} C, set {reading['t_set_C']:.1f} C"
    expect = reading["computed_ppm"] + reading["baseline_ppm"]
    f, off = lim["hygrometer_factor"], lim["hygrometer_offset_ppm"]
    h = reading["hygro_ppm"]
    if h > f * expect + off or h < expect / f - off:
        return f"hygrometer {h:.0f} ppm against {expect:.0f} ppm expected (set {set_ppm:.0f} plus a dry baseline)"
    return None
