"""Matheson 1179F: three-cylinder exhausted gas cabinet (1170F series), 12 ga steel, two self-closing
doors with 1/4 in. wire-glass windows, lockable access panels, air-intake louvers, 8 in. exhaust
stack, 155 F sprinkler on a 1/2 in. NPT water connection.

Part frame (right-handed, part.yaml `frame`): origin at floor level at the center of the BACK face;
+Z up; +Y out through the doors into the room; +X = Y x Z, which is the cabinet's own right side,
i.e. the LEFT of a person standing in front of the doors. Reconstruction from Matheson's outline
drawing 1179F-OL rev B (40.0 x 19.4 x 74.9 in., stack 8 in. dia to 77.3 in., 11.0 in. from the back,
sprinkler 5.5 in. from the back, restraints at 30 in.); door, window, access-panel, louver and latch
sizes and positions were measured on Matheson's STEP (cached, not committed) and agree with the
drawing's scale within about 1 %. build("vendor") returns Matheson's own STEP when it is cached.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

IN = 25.4
W, D, H = 40.0 * IN, 19.4 * IN, 74.9 * IN     # drawing: body 40.0 W x 19.4 D x 74.9 H in.
H_STACK_TOP, D_STACK, Y_STACK = 77.3 * IN, 8.0 * IN, 11.0 * IN   # drawing
Y_SPRINKLER = 5.5 * IN                         # drawing: 1/2 in. NPT female water connection on top
T = 0.1046 * IN                                # 12 ga cold-rolled steel (2.66 mm)
DOOR_T = 22.1                                  # STEP: door panels 468.1 to 490.2 in Matheson's file
Y_DOOR0 = D - DOOR_T
TOP_BAND = (H - 92.0, H)                       # header band 92 high (STEP); body top at the drawing's 74.9 in.
# doors and openings as (xv0, xv1, z0, z1) in the VIEWER's x (+ to the right facing the doors); X = -xv
LEFT_DOOR, RIGHT_DOOR = (-491.95, 102.85, 6.4, 1828.8), (107.65, 492.05, 6.4, 1828.8)
WINDOWS = [(-411.95, 24.05, 1394.4, 1674.4), (179.65, 419.65, 1394.4, 1674.4)]      # 1/4 in. wire glass
ACCESS = [(-423.95, 32.05, 1186.4, 1342.4), (167.65, 431.65, 1186.4, 1342.4)]       # lockable access panels
LOUVERS = [(-359.65, -29.45, 64.1, 368.9), (134.75, 464.95, 64.1, 368.9)]            # air intake
LATCHES = [(-76.75, 75.25, 857.3, 967.7), (135.35, 287.25, 861.3, 971.8)]            # paddle latches
# proud hardware measured on Matheson's STEP, in PART X (not viewer's x): access-panel pull knobs, latch
# lever handles, louver hoods (the knobs set the overall depth, 516.2, 23.4 proud of the door face)
KNOBS = [(180.2, 208.9, 1200.3, 1229.0), (-314.2, -285.5, 1200.3, 1229.0)]
KNOB_Y = 516.2
HANDLES = [(-237.4, -171.2, 883.0, 950.1), (-39.3, 26.9, 879.0, 946.0)]
HANDLE_Y = 499.0
LOUVER_PROUD = 13.2
# floor anchors (STEP): 4 slots 1/2 in. wide, arc centers 8.1 apart along Y, through the 22.1 base channel
ANCHORS = [(sx * 431.8, yc) for sx in (-1, 1) for yc in (84.05, 388.85)]
ANCHOR_R, ANCHOR_HALF = 6.35, 4.05
RESTRAINT_Z = 30.0 * IN                        # drawing: cylinder restraints 30.0 in. above the floor
CYL_XV = (-328.0, -28.0, 305.0)                # scaled from Section 1-1 (low): cylinder centers, viewer's x
CYL_Y = 11.0 * IN                              # Detail A: holder 11.0 in. from the back (medium)


def _x(xv0, xv1):
    return -xv1, -xv0                         # viewer's x to part X


DATUMS = {
    "floor": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0)},
    "floor_anchors": {"points": [(x, y, 0.0) for x, y in ANCHORS], "axis": (0.0, 0.0, 1.0),
                      "slot": "12.7 wide x 20.8 long (along Y), 1/2 in. anchors", "source": "Matheson STEP (drawing note: 4 x 1/2 in. holes)"},
    "back_face": {"origin": (0.0, 0.0, H / 2), "normal": (0.0, -1.0, 0.0), "note": "against the wall"},
    "door_face": {"origin": (0.0, D, H / 2), "normal": (0.0, 1.0, 0.0)},
    "exhaust_stack": {"origin": (0.0, Y_STACK, H_STACK_TOP), "normal": (0.0, 0.0, 1.0), "diameter": D_STACK,
                      "exhaust_scfm": 450, "note": "8 in. duct connection"},
    "sprinkler_water": {"origin": (0.0, Y_SPRINKLER, H), "normal": (0.0, 0.0, 1.0), "thread": "1/2 in. NPT female",
                        "note": "155 F head, 35 gpm at 40 psi"},
    "cylinder_positions": {"points": [(-xv, CYL_Y, 0.0) for xv in CYL_XV], "restraint_height": RESTRAINT_Z,
                           "note": "centers scaled from Section 1-1 (low); listed left to right as seen facing the doors"},
    "door_swing": {"left_door_hinge": (-LEFT_DOOR[0], D, 0.0), "right_door_hinge": (-RIGHT_DOOR[1], D, 0.0),
                   "note": "left door hinged at the viewer's left edge, right door at the viewer's right edge"},
}


def drawing() -> cq.Workplane:
    shell = L.box(-W / 2, W / 2, 0.0, Y_DOOR0, 0.0, TOP_BAND[1])
    shell = shell.cut(L.box(-W / 2 + T, W / 2 - T, T, Y_DOOR0 + 1, T, TOP_BAND[1] - T))
    top = L.box(-W / 2, W / 2, 0.0, D - 10.3, TOP_BAND[0], TOP_BAND[1]).cut(        # header band (sheet)
        L.box(-W / 2 + T, W / 2 - T, T, D - 10.3 - T, TOP_BAND[0] - 1, TOP_BAND[1] - T))
    body = shell.union(top)
    for xv0, xv1, z0, z1 in (LEFT_DOOR, RIGHT_DOOR):
        x0, x1 = _x(xv0, xv1)
        door = L.box(x0, x1, Y_DOOR0, D, z0, z1).cut(L.box(x0 + T, x1 - T, Y_DOOR0 - 1, D - T, z0 + T, z1 - T))
        body = body.union(door)
    for xv0, xv1, z0, z1 in WINDOWS:            # glass set behind the door sheet
        x0, x1 = _x(xv0, xv1)
        body = body.cut(L.box(x0, x1, D - T - 0.5, D + 1, z0, z1))
        body = body.union(L.box(x0 - 5.0, x1 + 5.0, D - 8.0, D - T, z0 - 5.0, z1 + 5.0))   # glass held on the door sheet
    for xv0, xv1, z0, z1 in ACCESS:             # access panels, 3 mm proud plates
        x0, x1 = _x(xv0, xv1)
        body = body.union(L.box(x0, x1, D, D + 3.0, z0, z1))
    for xv0, xv1, z0, z1 in LOUVERS:            # louver slots
        x0, x1 = _x(xv0, xv1)
        n = 9
        for i in range(n):
            zc = z0 + (i + 0.5) * (z1 - z0) / n
            for xa, xb in ((x0 + 10, (x0 + x1) / 2 - 8), ((x0 + x1) / 2 + 8, x1 - 10)):
                body = body.cut(L.box(xa, xb, D - T - 1, D + 1, zc - 6, zc + 6))
                body = body.union(L.box(xa, xb, D, D + LOUVER_PROUD, zc + 6, zc + 7.5))   # hood over the slot
    for xv0, xv1, z0, z1 in LATCHES:            # paddle latch housings, flush (non-protruding type)
        x0, x1 = _x(xv0, xv1)
        body = body.union(L.box(x0 + 20, x1 - 20, D - 2, D + 1.3, z0 + 10, z1 - 10))
    for x, y in ANCHORS:                        # floor anchor slots
        body = body.cut(L.box(x - ANCHOR_R, x + ANCHOR_R, y - ANCHOR_HALF, y + ANCHOR_HALF, -1, T + 1))
        body = body.cut(L.cyl(ANCHOR_R, -1, T + 1, x, y - ANCHOR_HALF)).cut(L.cyl(ANCHOR_R, -1, T + 1, x, y + ANCHOR_HALF))
    for x0, x1, z0, z1 in KNOBS:                # access-panel pull knobs (part X)
        body = body.union(L.box(x0, x1, D + 3.0, KNOB_Y, z0, z1))
    for x0, x1, z0, z1 in HANDLES:              # latch lever handles (part X)
        body = body.union(L.box(x0, x1, D + 1.3, HANDLE_Y, z0, z1))
    stack = L.ring(D_STACK / 2, D_STACK / 2 - 1.0, TOP_BAND[1], H_STACK_TOP).translate((0, Y_STACK, 0))
    sprinkler = L.cyl(13.9, TOP_BAND[1], TOP_BAND[1] + 12.7, 0.0, Y_SPRINKLER)
    return body.union(stack).union(sprinkler).clean()


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    print(used, [round(x, 2) for x in L.bbox_dims(wp)])
