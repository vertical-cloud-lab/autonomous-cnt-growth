"""Kurt J. Lesker HBS25028138: 1/4-28 x 1-3/8 in. hex-head bolt and nut set for clearance-hole CF flanges.

One bolt with its nut. Part frame: +Z along the bolt axis from the head toward the tip; origin at the
bearing face under the head. 1/4-28 UNF, 1.375 in. (34.9 mm) under the head; hex head 7/16 in.
across flats x 5/32 in.; hex nut 7/16 in. across flats x 7/32 in. (ASME B18.2.1 and B18.2.2, agent-
applied; Lesker's page names the set but gives no drawing). build(nut_z=...) places the nut's
bearing face at z = nut_z (the grip length).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

D, LEN, AF, HEAD_H, NUT_H = 6.35, 34.93, 11.11, 3.97, 5.56
DATUMS = {"head_bearing": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0)},
          "tip": {"origin": (0.0, 0.0, LEN), "normal": (0.0, 0.0, 1.0)}}


def hexagon(af: float, z0: float, z1: float) -> cq.Workplane:
    return cq.Workplane("XY").polygon(6, af / math.cos(math.pi / 6)).extrude(z1 - z0).translate((0, 0, z0))


def bolt(length: float = LEN) -> cq.Workplane:
    return hexagon(AF, -HEAD_H, 0.0).union(L.cyl(D / 2, 0.0, length))


def nut(z: float) -> cq.Workplane:
    return hexagon(AF, z, z + NUT_H).cut(L.cyl(D / 2, z - 1, z + NUT_H + 1))


def drawing(nut_z: float = 25.9):
    return bolt().union(nut(nut_z))


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
