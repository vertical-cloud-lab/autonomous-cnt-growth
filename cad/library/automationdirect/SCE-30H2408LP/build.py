"""AutomationDirect (Saginaw) SCE-30H2408LP: wall-mount enclosure, 30 x 24 x 8 in., carbon steel,
NEMA 4/12, hinged door with quarter-turn latches, gray.

Part frame: origin at the center of the outside back face (on the wall); X right (facing the door),
Y up, Z toward the door. The subpanel's front face sits at z = 30.5 (measured on Saginaw's STEP, which
shows a reference plate there) and the door's inside face at z = 228.5, leaving the drawing's 7.80 in.
(198 mm) of usable depth. Reconstruction from drawing SCE-30H2408LP: 24.00 x 30.00 x 8.00 in. body,
22.80 x 28.06 in. door hinged on the right, wall-mount feet with 0.44 in. slots 18.00 in. apart
across and 31.19 in. apart vertically, stud pattern 19.25 x 25.25 in.; feet 825.5 mm (32.50 in.)
overall and sheet 1.9 mm (14 gauge) measured on Saginaw's STEP; issue 48 took the feet (pads standing 5.461 behind
the back face, slots at +-396.875) and the latches (1.578 proud of the door, near its free edge) from the STEP.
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
LATCH = 1.578                                     # STEP (issue 48): latch faces 1.578 proud of the door (z 231.978)
LATCH_XY, LATCH_W, LATCH_H = (-289.38, 260.353), 17.375, 25.4   # STEP (issue 48): latch centers (x, +-y) and footprint
FEET_X, SLOTS_Y, SLOT = 18.00 * IN, 31.19 * IN, 0.44 * IN   # drawing: slot centers across and vertically
FEET_SPAN = 825.5                                 # STEP: feet overall (32.50 in.)
# Wall-mount feet (STEP, issue 48): 2.00 x 2.50 in. pads, x 203.2 to 254.0 and y 349.25 to 412.75 from the center,
# standing 5.461 behind the back face (their wall face at z = -5.461); 0.438 in. slot at y +-396.875 (the drawing's
# 31.19 in. says +-396.1); bolted to the back through a 7.92 hole at y +-361.95.
FOOT_X, FOOT_Y, FOOT_Z = (203.2, 254.0), (349.25, 412.75), -5.461
FOOT_SLOT_Y, FOOT_SLOT_D = 396.875, 11.125
SUBPANEL_Z = 30.5                                  # STEP reference plate face (subpanel front face)
STUD_X, STUD_Y = 19.25 * IN, 25.25 * IN             # drawing

DATUMS = {
    "wall_face": {"origin": (0.0, 0.0, FOOT_Z), "normal": (0.0, 0.0, -1.0),
                  "note": "the feet's wall face, 5.461 behind the back face (STEP, issue 48; was z = 0)"},
    "mount_slots": {"points": [(sx * FEET_X / 2, sy * FOOT_SLOT_Y, FOOT_Z) for sx in (-1, 1) for sy in (-1, 1)],
                    "normal": (0.0, 0.0, -1.0), "note": "0.438 in. slots in the four feet (STEP); 3/8 in. anchors"},
    "subpanel_face": {"origin": (0.0, 0.0, SUBPANEL_Z), "normal": (0.0, 0.0, 1.0), "note": "SCE-30P24 front face"},
    "door_inside": {"origin": (0.0, 0.0, DOOR_Z0), "normal": (0.0, 0.0, -1.0), "note": "usable depth 198 mm from the subpanel face"},
    "hinge_side": {"origin": (W / 2, 0.0, D), "normal": (1.0, 0.0, 0.0)},
}


def drawing() -> cq.Workplane:
    body = L.box(-W / 2, W / 2, -H / 2, H / 2, 0, D).cut(L.box(-W / 2 + T, W / 2 - T, -H / 2 + T, H / 2 - T, T, D + 1))
    door = L.box(-DOOR_W / 2, DOOR_W / 2, -DOOR_H / 2, DOOR_H / 2, DOOR_Z0, DOOR_Z0 + T)
    door = door.union(L.box(-DOOR_W / 2, DOOR_W / 2, -DOOR_H / 2, DOOR_H / 2, D, DOOR_Z0)
                      .cut(L.box(-DOOR_W / 2 + T, DOOR_W / 2 - T, -DOOR_H / 2 + T, DOOR_H / 2 - T, D - 1, DOOR_Z0)))
    lx, ly = LATCH_XY
    for sy in (-1, 1):  # quarter-turn latches on the left (free) edge (STEP: their faces only)
        door = door.union(L.box(lx - LATCH_W / 2, lx + LATCH_W / 2, sy * ly - LATCH_H / 2, sy * ly + LATCH_H / 2,
                                DOOR_Z0 + T, DOOR_Z0 + T + LATCH))
        # hinges on the right
        door = door.union(L.box(DOOR_W / 2, DOOR_W / 2 + 14.0, sy * DOOR_H / 3 - 30, sy * DOOR_H / 3 + 30, DOOR_Z0 - 10, DOOR_Z0 + T))
    feet = None
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, x1 = sorted((sx * FOOT_X[0], sx * FOOT_X[1]))
            y0, y1 = sorted((sy * FOOT_Y[0], sy * FOOT_Y[1]))
            f = L.box(x0, x1, y0, y1, FOOT_Z, 0.0)
            f = f.cut(L.cyl(FOOT_SLOT_D / 2, FOOT_Z - 1, 1, sx * FEET_X / 2, sy * FOOT_SLOT_Y))
            feet = f if feet is None else feet.union(f)
    studs = None
    for sx in (-1, 1):
        for sy in (-1, 1):
            s = L.cyl(4.5, T, SUBPANEL_Z - 3.04, sx * STUD_X / 2, sy * STUD_Y / 2)  # to the 11 gauge subpanel back
            studs = s if studs is None else studs.union(s)
    return body.union(door).union(feet).union(studs)


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build("drawing")
    print(used, [round(x, 2) for x in L.bbox_dims(wp)])
