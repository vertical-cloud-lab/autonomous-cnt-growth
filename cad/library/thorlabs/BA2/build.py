"""Thorlabs BA2, mounting base, 2 in. x 3 in. x 3/8 in., aluminum.

Part frame: origin at the center of the bottom face, +Z up, the 3 in. length along X. From Thorlabs
drawing BA2 (rev I): 76.2 x 50.8 x 9.5; three 1/4 in. (M6) counterbored holes on the center line,
12.7 apart; two clearance slots for 1/4 in. cap screws at x = +/-25.4, 31.8 long. Counterbore
diameter and depth are standard for 1/4-20 socket heads (agent-assumed: 11.1 dia x 6.4).
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

LX, LY, T = 76.2, 50.8, 9.5

DATUMS = {
    "bottom": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0),
               "slots": "two 1/4-20 cap-screw slots at x = +/-25.4, y from -15.9 to 15.9"},
    "top": {"origin": (0.0, 0.0, T), "normal": (0.0, 0.0, 1.0),
            "holes": "1/4 in. counterbored thru at y = 0, +/-12.7 (x = 0), screws go up into the post holder"},
}


def drawing():
    b = L.box(-LX / 2, LX / 2, -LY / 2, LY / 2, 0.0, T)
    for y in (-12.7, 0.0, 12.7):
        b = b.cut(L.cyl(6.6 / 2, -1, T + 1, 0.0, y)).cut(L.cyl(11.1 / 2, -1, 6.4, 0.0, y))
    for x in (-25.4, 25.4):
        b = b.cut(cq.Workplane("XY").slot2D(31.8 + 6.6, 6.6, angle=90).extrude(T + 2).translate((x, 0, -1)))
    for x in (-12.7, 12.7):
        b = b.cut(L.box(x - 0.6, x + 0.6, -LY / 2 - 1, LY / 2 + 1, T - 0.6, T + 1))   # the two grooves (drawing)
    return b


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
