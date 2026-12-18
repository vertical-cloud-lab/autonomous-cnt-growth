"""Shared definitions for option C's transients (simulation/coupled-cht/options/transient-c/, issue 84).

The points come from PR 89's steady sweep (../sweep-c/README.md), which put option C's operating window at preheat
off (or at most 650 C), growth furnace 725 to 775 C and 1,000 to 1,700 sccm at recipe A's ratio (C2H4:H2 1.4):

- center: PR 89's starting recipe, 1,500 sccm (875 C2H4, 625 H2), 750 C, preheat off, dry. Its height moves 5 % or
  less with the furnace profile, so the transients are not swamped by that unknown.
- low: the low-flow corner, 1,000 sccm with the preheat at 650 C (the most PR 89 allows), 750 C. The edge that rests on
  the unmeasured wall profile and where the two growth links disagree most; the gas stays hot longest.
- high725, high775: the high-flow corners, 1,700 sccm (the 1 slm controllers' cap at recipe A's ratio) at 725 and
  775 C. Fast gas cools the coupon most; 775 C gives the hottest window and seals and the most breakdown in the growth
  zone itself.

Water levels 0, 50, 100 and 200 ppm are run at the center (water moves height most in PR 89).

The run sequence (recipe steps, option C with its load lock; design/growth/options/cycle-time.md and
control/recipes/baseline-grow-and-indent.yaml): the furnaces stay hot between runs; the robot places the carrier, the
load lock is purged, the x arm pushes the sled into the hot zone, the coupon heats, the catalyst is reduced in the
pre-growth gas, growth gas is switched on, then the sled is pulled back into the load lock to cool. The pre-growth gas
here keeps the total flow and the H2 flow of the growth recipe and puts argon where the ethylene will be, so the
switch changes only the gas's make-up (the BYU-style alternative, H2 alone and then ethylene added on top, is a
sensitivity case).
"""
from __future__ import annotations

P_ATM = 101325.0
T_ROOM_K = 295.15

R_A = 1.4                     # recipe A's C2H4:H2 (700:500)


def recipe_flows(Q_sccm: float, r: float = R_A) -> dict:
    """sccm of C2H4 and H2 at total Q and ratio r (no dilution)."""
    c2h4 = Q_sccm * r / (1.0 + r)
    return {"C2H4": c2h4, "H2": Q_sccm - c2h4}


POINTS = {
    "center": dict(Q_sccm=1500.0, Tf_C=750.0, Tp_C=None, why="PR 89's starting recipe; least sensitive to the wall profile"),
    "low": dict(Q_sccm=1000.0, Tf_C=750.0, Tp_C=650.0, why="low-flow edge with the 650 C preheat; profile- and link-sensitive"),
    "high725": dict(Q_sccm=1700.0, Tf_C=725.0, Tp_C=None, why="high-flow corner, cool end; most gas cooling of the coupon"),
    "high775": dict(Q_sccm=1700.0, Tf_C=775.0, Tp_C=None, why="high-flow corner, hot end; hottest window, seals and growth-zone breakdown"),
}
for _k, _p in POINTS.items():
    _p["growth_sccm"] = recipe_flows(_p["Q_sccm"])
    _p["pregrowth_sccm"] = {"AR": _p["growth_sccm"]["C2H4"], "H2": _p["growth_sccm"]["H2"]}
    _p["byu_style_pregrowth_sccm"] = {"H2": _p["growth_sccm"]["H2"]}

WATER_PPM = (0.0, 50.0, 100.0, 200.0)

# recipe timing for option C (minutes; cycle-time.md's ranges, mid values where one number is needed)
TIMING_MIN = dict(load_stroke=1.5, heat=3.5, reduce=5.0, grow=10.0, unload_stroke=1.5)
HEAT_RAMP_C_PER_MIN = 20.0    # control/recipes/baseline-grow-and-indent.yaml, heat step
TRANSFER_SPEED_MM_S = (10.0, 15.0)   # x arm (cycle-time.md)
