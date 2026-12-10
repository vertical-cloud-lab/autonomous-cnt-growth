"""Thorlabs PH6, 1/2 in. post holder, spring-loaded hex-locking thumbscrew, L = 6 in.

Part frame: +Z up along the bore; origin on the axis at the bottom face; thumbscrew toward +X. From
Thorlabs drawing PH6 (rev E): body 25.0 dia x 152.4, bore 12.8 dia x 145.5 deep, 1/4-20 tapped
through hole in the bottom, thumbscrew 14.5 dia x 7.9 at 139.7 from the bottom; its
stand-off (10.4 overall from the body) measured on the Thorlabs STEP.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

D, H, BORE, BORE_DEPTH, KNOB_D, KNOB_Z = 25.0, 152.4, 12.8, 145.5, 14.5, 139.7
KNOB_LEN = 7.9            # drawing: 0.31 in. knob
KNOB_OUT = 10.41          # knob face from the body surface, measured on the Thorlabs STEP (neck not dimensioned)

DATUMS = {
    "bottom": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0), "thread": "1/4-20 tapped thru"},
    "bore": {"origin": (0.0, 0.0, H), "normal": (0.0, 0.0, 1.0), "diameter": BORE, "depth": BORE_DEPTH,
             "note": "TR posts slide in; bore bottom at z = H - depth"},
    "thumbscrew": {"origin": (D / 2, 0.0, KNOB_Z), "normal": (1.0, 0.0, 0.0), "note": "3/16 in. hex"},
}


def drawing():
    body = L.cyl(D / 2, 0.0, H).cut(L.cyl(BORE / 2, H - BORE_DEPTH, H + 1)).cut(L.cyl(5.1 / 2, -1.0, H - BORE_DEPTH + 0.5))
    knob = cq.Workplane("YZ").circle(KNOB_D / 2).extrude(KNOB_LEN).translate((D / 2 + KNOB_OUT - KNOB_LEN, 0, KNOB_Z))
    neck = cq.Workplane("YZ").circle(3.0).extrude(KNOB_OUT - KNOB_LEN + 0.5).translate((D / 2 - 0.5, 0, KNOB_Z))
    return body.union(neck).union(knob)


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
