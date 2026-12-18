"""Shared definitions for the option C sweep (simulation/coupled-cht/options/sweep-c/).

A case is one setting of the five things an operator tunes on option C's hot-wall tube:

- Q_sccm: total flow, 300 to 2,000 sccm (at 0 C and 1 atm, the repo's convention);
- r: the C2H4:H2 ratio, 0.25 to 4 (BYU recipe A is 700:500 = 1.4);
- dil, inert: the inert share of the flow, 0 to 0.6, and which inert (Ar or He);
- water_ppm: water added to the feed, 0 to 300 ppm;
- Tp_C: the preheat furnace's set point, None (off) or up to 750 C (RISK-349: hotter over-cracks the feed);
- Tf_C: the growth furnace's set point, 700 to 800 C.

Everything else is option C as PR 87 modeled it (design/growth/options/params.yaml, options/README.md).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent            # options/sweep-c
OPT = HERE.parent                                 # options
ROOT = OPT.parent                                 # simulation/coupled-cht
REPO = ROOT.parents[1]
for p in (str(ROOT), str(ROOT / "cht"), str(OPT)):
    if p not in sys.path:
        sys.path.insert(0, p)

OUT = HERE / "out"
DOE = HERE / "doe"
MECH = ROOT / "chem" / "mech-cache" / "creck.yaml"
P_ATM = 101325.0

# BYU recipe A (H2/C2H4 500/700 sccm), the options study's only recipe
RECIPE_A = dict(Q_sccm=1200.0, r=1.4, dil=0.0, inert="Ar", water_ppm=0.0, Tp_C=None, Tf_C=750.0)

BOUNDS = dict(Q_sccm=(300.0, 2000.0), r=(0.25, 4.0), dil=(0.0, 0.6), water_ppm=(0.0, 300.0), Tp_C=(None, 750.0),
              Tf_C=(700.0, 800.0))

# limits the outputs are judged against
FKM_MAX_C = 204.0          # FKM (Viton) O-ring, continuous (options/README.md: the parent model's limit)
QUARTZ_TENSION_MPA = 7.0   # fused quartz design tension (Momentive's 6.8 MPa rounded, as options/README.md)
FURNACE_RATING_W = 1200.0  # MTI OTF-1200X-S, 1.2 kW at 120 V (bom.csv G1)

# species reported at the catalyst, and how they are grouped
REPORT = ("C2H4", "H2", "C2H2", "CH4", "C2H6", "C3H6", "C3H4-P", "C3H4-A", "C4H2", "C4H4", "C4H6", "C6H6", "C10H8",
          "C5H6", "FULVENE", "C3H3", "H", "CH3", "C2H3", "H2O")
# carbon in the pyrolysis products that feed growth faster than ethylene (Plata 2009, Meshot 2009: C2H2 and the C3
# and C4 unsaturates), in the soot and tar precursors (aromatics and cyclopentadiene), and in the saturates
ACTIVE = ("C2H2", "C2H3", "C3H4-P", "C3H4-A", "C3H3", "C3H2", "C4H2", "C4H3", "C4H4", "C4H5", "C4H6", "C3H6",
          "C3H5-A", "C3H5-S", "C3H5-T")
TAR = ("C6H6", "C6H5", "C10H8", "C5H6", "C5H5", "FULVENE", "MCPTD")
SATURATED = ("CH4", "C2H6", "C3H8", "NC4H10", "IC4H10")


def mixture(r: float, dil: float, inert: str, water_ppm: float = 0.0) -> dict:
    """Mole fractions of the feed: C2H4 and H2 at the ratio r share (1 - dil), the inert takes dil, water on top
    (the others scaled down by its fraction)."""
    w = water_ppm * 1e-6
    rest = (1.0 - dil) * (1.0 - w)
    X = {"C2H4": rest * r / (1.0 + r), "H2": rest / (1.0 + r)}
    if dil > 0:
        X[inert.upper()] = dil * (1.0 - w)
    if w > 0:
        X["H2O"] = w
    return X


def label(c: dict) -> str:
    """Short, file-safe case name."""
    tp = "off" if c["Tp_C"] is None or (isinstance(c["Tp_C"], float) and math.isnan(c["Tp_C"])) else f"{c['Tp_C']:.0f}"
    inert = c["inert"] if c["dil"] > 0 else "none"
    return (f"Tf{c['Tf_C']:.0f}_Q{c['Q_sccm']:.0f}_r{c['r']:.3g}_d{c['dil']:.2f}{inert}_w{c['water_ppm']:.0f}"
            f"_p{tp}")


def tp_value(v):
    """Preheat set point from a CSV cell: None for off."""
    if v is None:
        return None
    if isinstance(v, str):
        return None if v.strip().lower() in ("", "off", "none", "nan") else float(v)
    return None if (isinstance(v, float) and math.isnan(v)) else float(v)
