"""DINnector DN-EC1210MN: end cover for DN-T12/DN-T10, gray, pack of 25 (AutomationDirect).

Reconstruction: the side outline measured on the maker's STEP (AutomationDirect download; not committed), extruded
across the housing width; numbers and sources in part.yaml (part.yaml lists every number with its source and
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
WIDTH = 3.5
SILHOUETTES = [
    [
        (-22.0, 24.4), (-11.4, 35.0), (11.4, 35.0), (22.0, 24.4), (20.5, 9.02), (20.5, 3.7),
        (14.16, 3.66), (14.0, 0.0), (-14.0, 0.0), (-14.16, 3.66), (-20.5, 3.7), (-20.5, 9.02),
    ],
]  # (y, z) outlines seen along X, measured on the vendor STEP (X = STEP z - 1.75, Y = STEP x, Z = STEP y, the DN-T12-A convention), simplified to 0.25 mm


def drawing() -> cq.Workplane:
    """The measured side outline extruded across the housing width (front detail such as terminals and labels is
    not reproduced)."""
    out = None
    for outline in SILHOUETTES:
        prof = cq.Workplane("YZ", origin=(-WIDTH / 2, 0, 0)).polyline(outline).close().extrude(WIDTH)
        out = prof if out is None else out.union(prof)
    return out


DATUMS = {"rail_seat": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0), "mates": "automationdirect/DN-R35S1-2 crown"},
          "width": WIDTH}


def build(source: str = "auto"):
    return libcad.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    bb = wp.val().BoundingBox()
    v = sum(s.Volume() for s in wp.vals()[0].Solids())
    print(f"{HERE.parent.name}/{HERE.name} ({used}): {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, {v:.0f} mm3")
