"""Eaton FAZ-C6-2-NA-L: miniature circuit breaker, 2-pole, 6 A, C curve, 240 VAC/96 VDC, 10 kA, DIN rail (AutomationDirect). Supplies branch (24 V supply and heater supply).

Reconstruction from the maker's drawing and data (part.yaml lists every number with its source and
confidence). Frame: DIN-rail device frame: X along the rail (width centered on x = 0), Y up the panel (the rail's center line at y = 0), Z out of the panel; z = 0 is the rail's front (top-hat) face, where the device's back seats.

    build(source="auto") -> (cq.Workplane, source used); drawing() -> cq.Workplane; DATUMS
"""
from __future__ import annotations

import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import libcad  # noqa: E402
from libcad import box  # noqa: E402
WIDTH = 35.4
BODY = (105.0, 44.0)            # (height, depth from the rail face)
FRONT = (45.0, 43.99, 60.0)            # (height, z0, z1) front step, or None
TOGGLE = (12.0, 10.0, 67.5)          # (width, height, z1) handle, or None


def drawing() -> cq.Workplane:
    w, (h, d) = WIDTH, BODY
    s = box(-w / 2, w / 2, -h / 2, h / 2, 0.0, d)
    if FRONT:
        fh, z0, z1 = FRONT
        s = s.union(box(-w / 2, w / 2, -fh / 2, fh / 2, z0, z1))
    if TOGGLE:
        tw, th, z1 = TOGGLE
        z0 = (FRONT[2] if FRONT else d) - 0.01
        s = s.union(box(-tw / 2, tw / 2, -th / 2, th / 2, z0, z1))
    # DIN clip channel across the back (the rail's 35 mm crown sits in it)
    s = s.cut(box(-w / 2 - 1, w / 2 + 1, -12.5, 12.5, -0.01, 0.0 + 0.01))
    return s


DATUMS = {"rail_seat": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0), "mates": "automationdirect/DN-R35S1-2 crown"},
          "width": WIDTH}


def build(source: str = "auto"):
    return libcad.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    bb = wp.val().BoundingBox()
    v = sum(s.Volume() for s in wp.vals()[0].Solids())
    print(f"{HERE.parent.name}/{HERE.name} ({used}): {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, {v:.0f} mm3")
