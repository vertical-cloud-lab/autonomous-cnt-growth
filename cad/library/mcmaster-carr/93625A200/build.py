"""McMaster-Carr 93625A200: 18-8 stainless steel nylon-insert locknut, M5 x 0.8 mm. Drawn from the standard (ISO 10511
M5: 8 mm across flats, 5 mm high); McMaster's STEP (cached privately) is used only to check it.

Part frame: +Z along the thread axis from the bearing face (z = 0) to the nylon-insert end (z = H).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

D, AF, H, BORE = 5.0, 8.0, 5.0, 4.134      # thread, across flats, height, minor diameter (ISO 965 M5 x 0.8)
DATUMS = {"bearing_face": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0)},
          "top": {"origin": (0.0, 0.0, H), "normal": (0.0, 0.0, 1.0)},
          "axis": {"origin": (0.0, 0.0, 0.0), "axis": (0.0, 0.0, 1.0), "thread": "M5 x 0.8"}}


def drawing():
    hexa = cq.Workplane("XY").polygon(6, AF / math.cos(math.pi / 6)).extrude(H)
    return hexa.cut(L.cyl(BORE / 2, -0.1, H + 0.1))


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
