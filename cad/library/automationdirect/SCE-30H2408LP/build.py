"""AutomationDirect (Saginaw) SCE-30H2408LP: wall-mount enclosure, 30 x 24 x 8 in., carbon steel,
NEMA 4/12, hinged door with quarter-turn latches, gray.

Part frame: origin at the center of the outside back face (on the wall); X right (facing the door),
Y up, Z toward the door. The subpanel's front face sits at z = 30.5 (measured on Saginaw's STEP, which
shows a reference plate there) and the door's inside face at z = 228.5, leaving the drawing's 7.80 in.
(198 mm) of usable depth. Reconstruction from drawing SCE-30H2408LP: 24.00 x 30.00 x 8.00 in. body,
22.80 x 28.06 in. door hinged on the right, wall-mount feet with 0.44 in. slots 18.00 in. apart
across and 31.19 in. apart vertically, stud pattern 19.25 x 25.25 in.; feet 825.5 mm (32.50 in.)
overall, latch protrusion 7.0 mm and sheet 1.9 mm (14 gauge) measured on Saginaw's STEP.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

IN = 25.4
W, H, D = 24.00 * IN, 30.00 * IN, 8.00 * IN        # drawing
T = 1.9                                           # 14 gauge, measured on the STEP
DOOR_W, DOOR_H = 22.80 * IN, 28.06 * IN            # drawing
DOOR_Z0 = 228.5                                   # STEP: door inside face
DOOR_RETURN = DOOR_Z0 - D                         # door return flange meets the body's front edge (estimate)
LATCH = 7.0                                       # STEP: latch protrusion beyond the door
FEET_X, SLOTS_Y, SLOT = 18.00 * IN, 31.19 * IN, 0.44 * IN   # drawing: slot centers across and vertically
FEET_SPAN = 825.5                                 # STEP: feet overall (32.50 in.)
SUBPANEL_Z = 30.5                                  # STEP reference plate face (subpanel front face)
STUD_X, STUD_Y = 19.25 * IN, 25.25 * IN             # drawing

DATUMS = {
    "wall_face": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0)},
    "mount_slots": {"points": [(sx * FEET_X / 2, sy * SLOTS_Y / 2, 0.0) for sx in (-1, 1) for sy in (-1, 1)],
                    "normal": (0.0, 0.0, -1.0), "note": "0.44 in. slots in the four feet; 3/8 in. anchors"},
    "subpanel_face": {"origin": (0.0, 0.0, SUBPANEL_Z), "normal": (0.0, 0.0, 1.0), "note": "SCE-30P24 front face"},
    "door_inside": {"origin": (0.0, 0.0, DOOR_Z0), "normal": (0.0, 0.0, -1.0), "note": "usable depth 198 mm from the subpanel face"},
    "hinge_side": {"origin": (W / 2, 0.0, D), "normal": (1.0, 0.0, 0.0)},
}


def drawing() -> cq.Workplane:
    body = L.box(-W / 2, W / 2, -H / 2, H / 2, 0, D).cut(L.box(-W / 2 + T, W / 2 - T, -H / 2 + T, H / 2 - T, T, D + 1))
    door = L.box(-DOOR_W / 2, DOOR_W / 2, -DOOR_H / 2, DOOR_H / 2, DOOR_Z0, DOOR_Z0 + T)
    door = door.union(L.box(-DOOR_W / 2, DOOR_W / 2, -DOOR_H / 2, DOOR_H / 2, D, DOOR_Z0)
                      .cut(L.box(-DOOR_W / 2 + T, DOOR_W / 2 - T, -DOOR_H / 2 + T, DOOR_H / 2 - T, D - 1, DOOR_Z0)))
    for sy in (-1, 1):  # quarter-turn latches on the left (free) edge
        door = door.union(L.cyl(9.0, DOOR_Z0 + T, DOOR_Z0 + T + LATCH, -DOOR_W / 2 + 30.0, sy * DOOR_H / 4))
        # hinges on the right
        door = door.union(L.box(DOOR_W / 2, DOOR_W / 2 + 14.0, sy * DOOR_H / 3 - 30, sy * DOOR_H / 3 + 30, DOOR_Z0 - 10, DOOR_Z0 + T))
    feet = None
    for sx in (-1, 1):
        for sy in (-1, 1):
            f = L.box(sx * FEET_X / 2 - 19, sx * FEET_X / 2 + 19, min(sy * (H / 2 - 20), sy * FEET_SPAN / 2), max(sy * (H / 2 - 20), sy * FEET_SPAN / 2), 0, 3.0)
            f = f.cut(L.cyl(SLOT / 2, -1, 4, sx * FEET_X / 2, sy * SLOTS_Y / 2))
            feet = f if feet is None else feet.union(f)
    studs = None
    for sx in (-1, 1):
        for sy in (-1, 1):
            s = L.cyl(4.5, T, SUBPANEL_Z - 3.04, sx * STUD_X / 2, sy * STUD_Y / 2)
            studs = s if studs is None else studs.union(s)
    return body.union(door).union(feet).union(studs)


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build("drawing")
    print(used, [round(x, 2) for x in L.bbox_dims(wp)])
