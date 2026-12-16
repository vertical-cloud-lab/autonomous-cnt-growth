#!/usr/bin/env python3
"""A family of furnace wall profiles for option C's two MTI furnaces, to replace the one agent-proposed profile.

../../c_gas1d.py models each furnace's channel wall as flat at the set point over the 200 mm heated length (half-length
a = 100 mm), then a cos^2 fall to room temperature at the insulated body's end (half-length b = 220 mm). Nobody has
measured it. The family here keeps the body's end and varies three things:

- a, the flat zone's half-length (mm): 30 to 150. MTI's OTF-1200X-S page gives a 60 mm zone within +/-2 C at 600 C
  ("Constant temperature zone: 2.3" (60mm) (+/-2 C) @ 600 C"), which points to the short end of this range;
- the taper from a to b: cos^2 (the model's), linear, or exponential (decay length (b - a)/3, rescaled so that it
  reaches room temperature at b, like the others);
- dT, a channel offset (K): the channel runs dT hotter than the controller's set point all along (the controller's
  thermocouple sits by the heater coil, not at the tube). It applies to a furnace that is on, not to one that is off.

    import family as F
    G1.furnace_profile = F.make(a_mm=50, shape="linear", dT=-5)   # then c_gas1d.solve(...) or run1d.run_case(...)
"""
from __future__ import annotations

import numpy as np

T_ROOM = 295.15
SHAPES = ("cos2", "linear", "exp")
A_GRID = (30.0, 50.0, 75.0, 100.0, 125.0, 150.0)
MODELED = dict(a_mm=100.0, shape="cos2", dT=0.0)


def taper(u: np.ndarray, shape: str) -> np.ndarray:
    """Fraction of (T_set - T_room) left at u = (s - a)/(b - a) in [0, 1]; 1 at u = 0, 0 at u = 1."""
    if shape == "cos2":
        return np.cos(0.5 * np.pi * u) ** 2
    if shape == "linear":
        return 1.0 - u
    if shape == "exp":
        e3 = np.exp(-3.0)
        return (np.exp(-3.0 * u) - e3) / (1.0 - e3)
    raise ValueError(shape)


def make(a_mm: float = 100.0, shape: str = "cos2", dT: float = 0.0):
    """A replacement for c_gas1d.furnace_profile(x_mm, xc, heated, body, t_set_K) with flat half-length a_mm (the
    heated length passed in is ignored), the given taper, and the channel offset dT (K) for a furnace that is on."""
    def profile(x_mm, xc, heated, body, t_set_K):
        s = np.abs(np.asarray(x_mm, float) - xc)
        b = body / 2.0
        a = min(float(a_mm), b - 1.0)
        on = t_set_K > T_ROOM + 1.0
        Tset = t_set_K + (dT if on else 0.0)
        T = np.full(s.shape, np.nan)
        T[s <= a] = Tset
        m = (s > a) & (s <= b)
        T[m] = T_ROOM + (Tset - T_ROOM) * taper((s[m] - a) / (b - a), shape)
        return T
    profile.params = dict(a_mm=float(a_mm), shape=shape, dT=float(dT))
    return profile


def label(a_mm: float, shape: str, dT: float) -> str:
    return f"a{a_mm:.0f}_{shape}_dT{dT:+.0f}"
