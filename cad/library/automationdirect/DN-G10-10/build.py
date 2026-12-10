"""DINnector DN-G10-10: screw grounding terminal block, 24-10 AWG, yellow/green, pack of 10 (AutomationDirect).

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
WIDTH = 7.0
SILHOUETTES = [
    [
        (-29.0, -4.0), (-29.0, 4.68), (-28.66, 5.79), (-27.78, 6.52), (-20.49, 8.65), (-22.0, 24.0),
        (-21.61, 24.39), (-20.88, 24.0), (-18.3, 26.57), (-12.4, 32.47), (-12.77, 33.23), (-11.5, 34.5),
        (-3.5, 34.5), (-3.5, 27.3), (-3.2, 27.0), (3.43, 27.11), (3.5, 34.5), (11.5, 34.5),
        (12.77, 33.23), (12.4, 32.47), (20.49, 24.38), (20.96, 23.96), (21.61, 24.39), (22.0, 24.0),
        (20.52, 8.59), (27.78, 6.52), (28.98, 4.99), (29.0, -4.0), (25.16, -4.01), (24.78, -5.05),
        (24.1, -5.49), (17.85, -5.5), (16.0, -2.3), (16.13, -1.45), (17.31, -1.82), (18.03, -0.86),
        (17.38, -0.0), (9.31, -0.0), (3.1, 0.0), (-17.41, -0.0), (-18.03, -0.86), (-17.31, -1.82),
        (-16.13, -1.45), (-16.0, -2.3), (-17.85, -5.5), (-24.08, -5.49), (-24.78, -5.05), (-25.16, -4.01),
    ],
]  # (y, z) outlines seen along X, measured on the vendor STEP (X = STEP z, Y = STEP x, Z = STEP y, the DN-T12-A convention; the ground spring's 0.6 mm dip into the rail face drawn flat), simplified to 0.25 mm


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
