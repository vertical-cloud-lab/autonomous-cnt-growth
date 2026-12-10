"""Mean Well HDR-150-24: 150 W, 24 V 6.25 A step-shape DIN-rail supply (DigiKey 1866-5578-ND).

Reconstruction: the side outline measured on the maker's STEP (Mean Well download; not committed), extruded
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
WIDTH = 105.0
SILHOUETTES = [
    [
        (-43.91, -4.9), (-43.83, -0.25), (-42.09, 0.01), (-41.26, 29.72), (-40.82, 30.0), (-29.12, 30.48),
        (-28.6, 41.42), (-19.88, 42.06), (-19.48, 50.32), (-16.39, 53.4), (21.98, 53.4), (25.07, 50.32),
        (25.47, 42.06), (34.19, 41.43), (34.71, 30.48), (46.41, 30.0), (46.86, 29.69), (47.8, -4.9),
        (18.23, -4.9), (18.34, -3.33), (20.45, -1.62), (20.17, -0.4), (16.71, -0.9), (13.36, -0.0),
        (-13.36, -0.0), (-13.65, -0.26), (-13.53, -1.18), (-11.69, -1.38), (-11.69, -1.68), (-15.23, -4.9),
    ],
]  # (y, z) outlines seen along X, measured on the vendor STEP (X = STEP x - 195.915, Y = STEP y + 99.625 (rail center at the crown channel's middle), Z = STEP z - 4.6 (the crown channel bottom)), simplified to 0.25 mm


def drawing() -> cq.Workplane:
    """The measured side outline extruded across the housing width (front detail such as terminals and labels is
    not reproduced)."""
    out = None
    for outline in SILHOUETTES:
        prof = cq.Workplane("YZ", origin=(-WIDTH / 2, 0, 0)).polyline(outline).close().extrude(WIDTH)
        out = prof if out is None else out.union(prof)
    # the STEP's crown channel is 26.7 mm wide at the back; open it to the rail's 27.2 so the crown clears
    return out.cut(cq.Workplane("XY").box(WIDTH + 2, 27.2, 8.0, centered=(True, True, False)).translate((0, 0, -8.0)))


DATUMS = {"rail_seat": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0), "mates": "automationdirect/DN-R35S1-2 crown"},
          "width": WIDTH}


def build(source: str = "auto"):
    return libcad.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    bb = wp.val().BoundingBox()
    v = sum(s.Volume() for s in wp.vals()[0].Solids())
    print(f"{HERE.parent.name}/{HERE.name} ({used}): {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, {v:.0f} mm3")
