"""WEG CWBS12-33-30C03: IEC safety contactor, 12 A, 3 NO power poles, 3 NO / 3 NC mirror auxiliary contacts, 24 VDC coil, DIN rail (AutomationDirect).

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
WIDTH = 44.8
SILHOUETTES = [
    [
        (-37.04, 52.36), (-36.95, 70.72), (-34.34, 71.95), (-26.96, 71.99), (-25.97, 73.33), (-25.73, 87.16),
        (-21.92, 88.6), (-13.29, 88.82), (-13.26, 92.86), (-13.87, 93.1), (-14.19, 94.1), (-15.9, 103.39),
        (-20.47, 108.0), (-20.47, 130.1), (-16.12, 130.11), (-15.87, 131.5), (-5.9, 132.9), (9.97, 132.9),
        (19.93, 131.5), (20.17, 130.11), (24.53, 130.1), (24.53, 108.0), (19.96, 103.42), (19.19, 98.9),
        (19.46, 98.6), (23.12, 98.6), (23.12, 95.6), (19.66, 95.59), (17.79, 93.99), (17.53, 88.87),
        (17.82, 88.6), (26.18, 88.6), (29.98, 87.16), (30.18, 73.46), (30.98, 72.69), (31.02, 72.12),
        (38.59, 71.95), (41.36, 70.47), (41.29, 52.36), (40.53, 48.4), (39.13, 48.1), (39.13, 41.45),
        (39.63, 41.15), (39.63, 35.85), (34.9, 35.85), (34.63, 35.55), (34.63, 2.45), (41.13, 2.45),
        (41.13, -3.84), (37.12, -4.55), (16.13, -4.55), (16.45, -1.55), (17.29, -1.06), (19.97, -0.76),
        (19.86, 0.45), (16.6, 0.45), (16.33, 0.0), (11.83, 0.0), (11.53, 0.45), (4.19, 0.45),
        (2.57, 0.05), (0.06, 0.45), (-16.37, 0.45), (-16.66, -0.68), (-15.67, -1.02), (-15.67, -1.72),
        (-17.97, -4.55), (-36.87, -4.55), (-36.87, 11.65), (-30.38, 11.89), (-30.37, 35.55), (-30.64, 35.85),
        (-35.37, 35.85), (-35.37, 41.15), (-34.87, 41.45), (-34.88, 48.13), (-36.27, 48.4),
    ],
]  # (y, z) outlines seen along X, measured on the vendor STEP (translate 0.36, -4.77, 77.62 into this frame, as for CWBS9-33-30C03; points within 0.2 mm under the rail face set on it), simplified to 0.25 mm; the two
# faces at the top and bottom of the front body set 0.06 mm out each so its height is the drawing's 78.4 (issue 48: the
# simplified outline gave 78.28), and the back plate's front face set flat at z = 2.45, the drawing's 7.0 from its back
# (it sloped to 2.69)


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
