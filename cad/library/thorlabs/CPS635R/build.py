"""Thorlabs CPS635R: collimated laser diode module, 635 nm, 1.2 mW, round beam, 11 mm housing (Class 3R).

Part frame: +Z is the beam direction; origin at the center of the front (exit) face; housing back at
z = -58.0. From Thorlabs drawing QTN010326 (housing 11.0 dia x 58.0; 457 mm cable to a 2.5 mm phono
plug, not modeled; 2.9 mm beam). Front aperture recess agent-drawn.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import libcad as L  # noqa: E402

D, LEN, BEAM_D = 11.0, 58.0, 2.9
DATUMS = {"exit": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, 1.0), "beam_d": BEAM_D, "wavelength_nm": 635},
          "barrel": {"origin": (0.0, 0.0, -LEN), "normal": (0.0, 0.0, 1.0), "diameter": D, "mates": "thorlabs/KAD11F bore"}}


def drawing():
    return L.cyl(D / 2, -LEN, 0.0).cut(L.cyl(1.75, -1.0, 0.1)).union(L.cyl(2.0, -LEN - 6.0, -LEN))   # strain relief stub


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
