"""Eaton FAZ-C6-2-NA-L: miniature circuit breaker, 2-pole, 6 A, C curve, 240 VAC/96 VDC, 10 kA, DIN rail (AutomationDirect). Supplies branch (24 V supply and heater supply).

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
WIDTH = 35.4
SILHOUETTES = [
    [
        (-52.42, 1.49), (-52.5, 38.0), (-52.04, 40.1), (-50.2, 42.21), (-48.13, 42.96), (-40.02, 44.0),
        (-22.63, 44.05), (-22.48, 58.27), (-22.02, 59.3), (-21.07, 59.92), (-11.66, 60.0), (-8.03, 63.78),
        (0.41, 63.71), (3.48, 67.47), (4.18, 67.54), (6.52, 65.66), (6.59, 64.95), (3.21, 60.76),
        (3.6, 60.0), (20.51, 60.0), (22.02, 59.3), (22.5, 58.01), (22.66, 44.04), (40.5, 44.0),
        (48.16, 42.98), (50.75, 41.83), (52.09, 40.01), (52.5, 38.02), (52.45, 1.49), (51.31, -1.05),
        (48.99, -2.59), (39.59, -5.5), (18.51, -5.5), (17.24, -4.81), (15.3, -1.47), (16.8, -0.825),
        (18.5, -0.7), (18.0, -0.2), (18.0, 0.0), (-17.5, 0.0), (-17.5, -1.0), (-14.5, -4.0), (-14.5, -5.5), (-33.99, -5.5),
        (-39.71, -4.79), (-49.43, -2.24), (-51.22, -0.96),
    ],
]  # (y, z) outlines seen along X, measured on the vendor STEP (X = STEP z + 8.85, Y = STEP x - 40, Z = STEP y - 5.5; the rail face is the 35 mm channel bottom, 5.5 mm in; points within 0.2 mm under it set on it), simplified to 0.25 mm;
# the front step's face set flat at the drawing's 60.0 from the rail face (issue 48: the simplified points sat at 60.03 and 60.05);
# the rail channel's two hooks re-read from sections of the STEP (issue 48): the seat runs from -17.5 to 18.0, 35.5 as
# the drawing says (the simplified points gave 35.37 and put the lower hook 0.3 mm into the rail's lip)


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
