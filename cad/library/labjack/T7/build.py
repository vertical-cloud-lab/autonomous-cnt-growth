"""LabJack T7: USB/Ethernet DAQ, 14 analog inputs (DigiKey 2173-T7-ND); enclosure with screw terminals and two keyhole mounting slots for #8 screws in its floor.

Reconstruction from the maker's drawing and data (part.yaml lists every number with its source and
confidence). Frame: Vendor STEP frame: X along the length (ends at +-93.98), Y up from the base (base at y = -17.34, top y = 14.29), Z across (-40.13 at the DB37/DB15 shells to 37.465 at the enclosure side).

    build(source="auto") -> (cq.Workplane, source used); drawing() -> cq.Workplane; DATUMS
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import libcad  # noqa: E402
from libcad import box  # noqa: E402

IN = 25.4
L_BODY = 7.400 * IN               # 187.96 enclosure length (LabJack drawing t7_views_3: 7.400 in.)
L_TABS = L_BODY                   # name kept: the T7 has no tabs, its mounting slots are keyholes in the floor
Y0, Y1 = -17.34, 14.29            # base (feet) and top: 1.245 in. on the drawing; vendor STEP -17.335 / 14.288
Z_BODY = 2.950 * IN / 2           # enclosure sides at +-37.465 (drawing 2.950 in.)
Z0, Z1 = Z_BODY - 3.055 * IN, Z_BODY   # DB37/DB15 shell faces at -40.13: (3.055) in. over the shells (STEP -40.132)
CONN = [(-3.03, 66.32), (-59.11, -19.96)]   # DB37 and DB15 shells along X (vendor STEP; not dimensioned)
CONN_Y = (-4.7, 7.9)              # their extent up the side (vendor STEP -4.76 to 7.94)
Y_FLOOR = -9.21                   # top of the floor bosses the keyholes pass through (vendor STEP -9.208)
TAB_T = 3.0                       # screw-head seat above the base used by groups/controls.py (its screws stand in the keyhole centers)
SLOT_X = L_BODY / 2 - 0.825 * IN  # keyhole centers 0.825 in. from each end (6.575 in. from the -X end for the +X one): +-73.025
SLOT_R = 0.170 * IN               # keyhole center relief, R0.170 in. (4.318)
SLOT_D = 0.170 * IN               # keyhole lobes, dia. 0.170 in. [4] PL (#8 pan head)
LOBE = (5.385, 5.39)              # lobe offsets from the keyhole center, -X/+Z and +X/-Z (vendor STEP; not dimensioned)
HOLE_X = -L_BODY / 2 + 7.030 * IN  # two dia. 0.17 in. holes 7.030 in. from the -X end (84.582) ...
HOLE_Z = 0.750 * IN               # ... at +-0.750 in. (19.05) from the keyhole line
HOLE_TOP = -12.26                 # the floor's top over them (vendor STEP -12.255)


def _prism(x: float, z: float, r: float, top: float) -> cq.Workplane:
    """A vertical cylinder from below the base up to y = top."""
    return cq.Workplane("XZ", origin=(0, Y0 - 1.0, 0)).center(x, z).circle(r).extrude(-(top - Y0 + 1.0))


def _keyhole(xc: float) -> cq.Workplane:
    """Center relief and two lobes joined by slots of the lobe width (the figure-8 in the drawing's bottom view)."""
    h = Y_FLOOR - Y0 + 1.0
    k = _prism(xc, 0.0, SLOT_R, Y_FLOOR)
    for s in (-1, 1):
        lx, lz = xc + s * LOBE[0], -s * LOBE[1]
        ang = math.degrees(math.atan2(lz, lx - xc))
        slot = (cq.Workplane("XY").box(math.hypot(lx - xc, lz), h, SLOT_D).rotate((0, 0, 0), (0, 1, 0), -ang)
                .translate(((xc + lx) / 2, Y0 - 1.0 + h / 2, lz / 2)))
        k = k.union(_prism(lx, lz, SLOT_D / 2, Y_FLOOR)).union(slot)
    return k


def drawing() -> cq.Workplane:
    body = box(-L_BODY / 2, L_BODY / 2, Y0, Y1, -Z_BODY, Z_BODY)
    for x0, x1 in CONN:
        body = body.union(box(x0, x1, CONN_Y[0], CONN_Y[1], Z0, -Z_BODY + 0.5))
    for xc in (-SLOT_X, SLOT_X):
        body = body.cut(_keyhole(xc))
    for z in (-HOLE_Z, HOLE_Z):
        body = body.cut(_prism(HOLE_X, z, SLOT_D / 2, HOLE_TOP))
    return body


DATUMS = {"base": {"origin": (0.0, Y0, 0.0), "normal": (0.0, -1.0, 0.0)},
          "mount_slots": {"points": [(-SLOT_X, Y0, 0.0), (SLOT_X, Y0, 0.0)], "screw": "#8 or M4 pan head",
                          "note": "keyhole centers, 0.825 and 6.575 in. from the -X end on LabJack's drawing"}}


def build(source: str = "auto"):
    return libcad.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    bb = wp.val().BoundingBox()
    v = sum(s.Volume() for s in wp.vals()[0].Solids())
    print(f"{HERE.parent.name}/{HERE.name} ({used}): {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, {v:.0f} mm3")
