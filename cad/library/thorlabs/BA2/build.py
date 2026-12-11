"""Thorlabs BA2, mounting base, 2 in. x 3 in. x 3/8 in., aluminum.

Part frame: origin at the center of the bottom face, +Z up, the 3 in. length along X. From Thorlabs
drawing BA2 (rev I): 76.2 x 50.8 x 9.525 (3/8 in.); three 1/4 in. (M6) holes on the center line, 12.7
apart, counterbored from the bottom; two clearance slots for 1/4 in. cap screws at x = +/-25.4. Hole,
counterbore and slot sizes and the 0.015 in. relief across the bottom's middle were measured from
Thorlabs' STEP (issue 48): through holes and slots 0.265 in. (6.731) wide, slot end centers 1.25 in.
apart, counterbores 0.406 in. (10.312) dia, 0.270 in. (6.858) deep from the bottom face, and the bottom
relieved 0.381 deep between x = +/-12.7 so the base sits on its two ends. The top face is flat (the two
lines at x = +/-12.7 on the drawing are the relief's edges, not grooves).
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

LX, LY, T = 76.2, 50.8, 9.525          # 3 x 2 x 3/8 in.
D_HOLE, D_CB, CB_DEPTH = 6.731, 10.3124, 6.858   # 0.265, 0.406 and 0.270 in. (Thorlabs' STEP, issue 48)
SLOT_W, SLOT_CC = 6.731, 31.75         # slot width and end-center spacing, 0.265 and 1.25 in.
RELIEF_X, RELIEF_D = 12.7, 0.381       # bottom relief: |x| < 12.7, 0.015 in. deep

DATUMS = {
    "bottom": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0),
               "slots": "two 1/4-20 cap-screw slots at x = +/-25.4, y from -15.9 to 15.9"},
    "top": {"origin": (0.0, 0.0, T), "normal": (0.0, 0.0, 1.0),
            "holes": "1/4 in. counterbored thru at y = 0, +/-12.7 (x = 0), screws go up into the post holder"},
}


def drawing():
    b = L.box(-LX / 2, LX / 2, -LY / 2, LY / 2, 0.0, T)
    b = b.cut(L.box(-RELIEF_X, RELIEF_X, -LY / 2 - 1, LY / 2 + 1, -1, RELIEF_D))   # relief across the bottom
    for y in (-12.7, 0.0, 12.7):
        b = b.cut(L.cyl(D_HOLE / 2, -1, T + 1, 0.0, y)).cut(L.cyl(D_CB / 2, -1, CB_DEPTH, 0.0, y))
    for x in (-25.4, 25.4):
        b = b.cut(cq.Workplane("XY").slot2D(SLOT_CC + SLOT_W, SLOT_W, angle=90).extrude(T + 2).translate((x, 0, -1)))
    return b


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
