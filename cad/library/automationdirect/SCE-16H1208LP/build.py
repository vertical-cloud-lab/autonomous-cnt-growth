"""Saginaw SCE-16H1208LP: NEMA 3R/4/12/13 wall-mount enclosure, 16 x 12 x 8 in., carbon steel, ANSI 61 gray, single door, two clamps (AutomationDirect).

Reconstruction from the maker's drawing and data (part.yaml lists every number with its source and
confidence). Frame: Vendor STEP frame: X across the width (+-152.4), Y up the height (+-201.3 body; feet to +-235.0), Z out through the door; back wall outer face z = -101.6, foot back faces z = -107.06 (they bear on the wall or rails), door outer face about z = 122.2.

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

W, H = 304.8, 402.6          # body 12.00 x 15.85 in. (vendor STEP; drawing 12.00 x 16.00 nominal)
Z_BACK, Z_FRONT = -101.6, 107.9   # body back face and the door seat (vendor STEP)
T = 1.9                      # 14 gauge walls (vendor STEP sliced: side and back walls 1.91)
DOOR = (-144.1, 130.2, -178.562, 178.562, 107.9, 122.2)   # door tray: drawing 10.80 x 14.06 in. (issue 48: was +-178.6); depth and offset from the vendor STEP
FOOT_HOLE = 11.2             # 0.44 in. (drawing)
FOOT_PITCH = (241.3, 436.6)  # 9.50 x 17.19 in. (drawing)
STUD_PITCH = (184.15, 285.75)  # 7.25 x 11.25 in. subpanel studs (drawing)
STUD_Z = (-99.7, -87.0)      # stud from the back wall to the subpanel seat (vendor STEP)


def drawing() -> cq.Workplane:
    body = box(-W / 2, W / 2, -H / 2, H / 2, Z_BACK, Z_FRONT).cut(
        box(-W / 2 + T, W / 2 - T, -H / 2 + T, H / 2 - T, Z_BACK + T, Z_FRONT + 1))
    x0, x1, y0, y1, z0, z1 = DOOR
    door = box(*DOOR).cut(box(x0 + T, x1 - T, y0 + T, y1 - T, z0 - 1, z1 - T))   # pressed pan: 1.9 mm face and rim
    parts = [body.val(), door.val()]
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, x1 = sorted((sx * 95.2, sx * 146.1))
            y0, y1 = sorted((sy * 171.4, sy * 235.0))
            foot = box(x0, x1, y0, y1, -107.06, -104.4)
            pad = box(x0, x1, *sorted((sy * 171.4, sy * (H / 2 - 0.01))), -104.4, Z_BACK)
            hole = cq.Workplane("XY").circle(FOOT_HOLE / 2).extrude(10).translate((sx * FOOT_PITCH[0] / 2, sy * FOOT_PITCH[1] / 2, -108))
            parts.append(foot.union(pad).cut(hole).val())
            parts.append(cq.Workplane("XY").circle(8.0).extrude(STUD_Z[1] - STUD_Z[0])
                         .translate((sx * STUD_PITCH[0] / 2, sy * STUD_PITCH[1] / 2, STUD_Z[0])).val())
    for y in (-90.0, 90.0):                       # two clamps on the latch side (vendor STEP)
        parts.append(box(124.0, 151.0, y - 8, y + 8, 88.8, 115.0).val())
    for y in (-120.0, 120.0):                     # two concealed hinges (vendor STEP)
        parts.append(box(-145.7, -128.3, y - 12.7, y + 12.7, 109.6, 130.4).val())
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound(parts)])


DATUMS = {
    "foot_holes": {"points": [(sx * FOOT_PITCH[0] / 2, sy * FOOT_PITCH[1] / 2, -107.06) for sx in (-1, 1) for sy in (-1, 1)],
                   "normal": (0.0, 0.0, -1.0), "hole_d": FOOT_HOLE, "mates": "hanger rails (5537T902) front face"},
    "subpanel_seat": {"origin": (0.0, 0.0, STUD_Z[1]), "normal": (0.0, 0.0, 1.0),
                      "studs": [(sx * STUD_PITCH[0] / 2, sy * STUD_PITCH[1] / 2) for sx in (-1, 1) for sy in (-1, 1)],
                      "mates": "automationdirect/SCE-16P12 back face"},
    "door_face": {"origin": (0.0, 0.0, 122.2), "normal": (0.0, 0.0, 1.0), "door_opening": (274.3, 357.1)},
}


def build(source: str = "auto"):
    return libcad.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    bb = wp.val().BoundingBox()
    v = sum(s.Volume() for s in wp.vals()[0].Solids())
    print(f"{HERE.parent.name}/{HERE.name} ({used}): {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, {v:.0f} mm3")
