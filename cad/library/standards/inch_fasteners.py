"""Fasteners for the part library (units mm, threads not modeled).

Hex cap screws ASME B18.2.1, hex nuts ASME B18.2.2, SAE flat washers ASME B18.22.1: head and nut widths
across flats and heights from those standards as commonly tabulated (not checked against the standard's
text), confidence medium. Metric hex screw ISO 4017 M8: 13 mm across flats, 5.3 mm head. Each solid's
frame: the bearing face of the head (or the nut's / washer's face) at z = 0, shank along -z.
"""
from __future__ import annotations

import math

import cadquery as cq

IN = 25.4
# nominal dia (in): (head AF in, head height in, nut AF in, nut height in, washer ID in, washer OD in, washer t in)
INCH = {
    "1/4": (7 / 16, 5 / 32, 7 / 16, 7 / 32, 0.281, 0.625, 0.065),
    "5/16": (1 / 2, 13 / 64, 1 / 2, 17 / 64, 0.344, 0.688, 0.065),
}
METRIC = {"M8": dict(d=8.0, af=13.0, head_h=5.3)}


def _hex(af: float, h: float) -> cq.Workplane:
    return cq.Workplane("XY").polygon(6, af / math.cos(math.radians(30))).extrude(h).edges("not |Z").chamfer(min(0.6, h / 6))


def hex_bolt(size: str, length_in: float) -> cq.Workplane:
    """Head above z = 0 (bearing face on z = 0), shank from 0 to -length."""
    af, hh = INCH[size][0] * IN, INCH[size][1] * IN
    d = {"1/4": 0.25, "5/16": 0.3125}[size] * IN
    return _hex(af, hh).union(cq.Workplane("XY").circle(d / 2).extrude(-length_in * IN))


def hex_nut(size: str) -> cq.Workplane:
    """Nut from z = 0 up to its height, bore at the nominal diameter."""
    af, h = INCH[size][2] * IN, INCH[size][3] * IN
    d = {"1/4": 0.25, "5/16": 0.3125}[size] * IN
    return _hex(af, h).cut(cq.Workplane("XY").circle(d / 2 + 0.05).extrude(h))


def flat_washer(size: str) -> cq.Workplane:
    wi, wo, wt = INCH[size][4] * IN, INCH[size][5] * IN, INCH[size][6] * IN
    return cq.Workplane("XY").circle(wo / 2).circle(wi / 2).extrude(wt)


def washer_t(size: str) -> float:
    return INCH[size][6] * IN


def nut_h(size: str) -> float:
    return INCH[size][3] * IN


def set_screw(size: str, length_in: float) -> cq.Workplane:
    """Socket set screw used as a stud: from z = 0 down to -length (hex socket not modeled)."""
    d = {"1/4": 0.25, "5/16": 0.3125}[size] * IN
    return cq.Workplane("XY").circle(d / 2).extrude(-length_in * IN)


def metric_hex_bolt(size: str, length: float) -> cq.Workplane:
    m = METRIC[size]
    return _hex(m["af"], m["head_h"]).union(cq.Workplane("XY").circle(m["d"] / 2).extrude(-length))
