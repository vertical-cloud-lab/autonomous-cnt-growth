"""DINnector DN-EB35MN: screw-down end bracket, 9 mm wide, pack of 20 (AutomationDirect).

Reconstruction: drawn by automationdirect/DN-EB35/build.py (the same bracket in a pack of 50; both part numbers
link to the same STEP); numbers and sources in part.yaml (part.yaml lists every number with its source and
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
_SAME = libcad.load_module("automationdirect/DN-EB35")   # same bracket, pack of 50; AutomationDirect serves one STEP for both
WIDTH = _SAME.WIDTH


def drawing() -> cq.Workplane:
    """DN-EB35's outline, measured on DN-EB35.STEP (sha256 266324a6...7389, the file both part numbers link to)."""
    return _SAME.drawing()


DATUMS = {"rail_seat": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0), "mates": "automationdirect/DN-R35S1-2 crown"},
          "width": WIDTH}


def build(source: str = "auto"):
    return libcad.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    bb = wp.val().BoundingBox()
    v = sum(s.Volume() for s in wp.vals()[0].Solids())
    print(f"{HERE.parent.name}/{HERE.name} ({used}): {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, {v:.0f} mm3")
