"""McMaster-Carr 91828A251: 18-8 stainless hex nut, M6 x 1 mm (10 mm across flats x 5.0 mm, as McMaster's STEP and DIN 934;
the earlier ISO 4032 5.2 mm was 4 % thick, found by the PR 40 vendor-CAD check).

Part frame: +Z along the thread axis; origin at the center of one bearing face; the nut spans z = 0 to 5.0.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

AF, H, D = 10.0, 5.0, 6.0
DATUMS = {"bearing_face": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0)}, "far_face": {"origin": (0.0, 0.0, H), "normal": (0.0, 0.0, 1.0)}}


def drawing():
    return cq.Workplane("XY").polygon(6, AF / math.cos(math.pi / 6)).extrude(H).cut(L.cyl(D / 2 + 0.01, -1.0, H + 1.0))


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
