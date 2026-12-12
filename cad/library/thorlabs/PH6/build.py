"""Thorlabs PH6, 1/2 in. post holder, spring-loaded hex-locking thumbscrew, L = 6 in.

Part frame: +Z up along the bore; origin on the axis at the bottom face; thumbscrew toward +X. From
Thorlabs drawing PH6 (rev E): body 25.0 dia x 152.4, bore for 1/2 in. posts, 1/4-20 tapped through hole in
the bottom, thumbscrew 14.5 dia at 139.7 from the bottom.

Measured from Thorlabs' STEP (issue 48), which draws six solids, kept separate here as in the file:
  body      25.0 dia x 152.4, 0.025 in. x 45 deg bottom edge chamfer, 30 deg top chamfer over its last 0.15 in.;
            bore 0.503 in. (12.776) from 6.858 (0.27 in.) to the top with a 60 deg entry chamfer, and a 0.254 in.
            wide key slot along its -x side to 0.265 in. from the axis; a 5/8 in. counterbore 0.27 in. deep in the
            bottom (0.010 in. entry chamfer) holding the insert; a #7 (0.201 in.) tap drill for the thumbscrew;
  insert    5/8 in. dia, 0.889 to 6.858 above the bottom (0.030 in. chamfers), 1/4-20 tap drill (0.010 in.
            countersinks): the 1/4-20 tapped hole in the bottom;
  thumbscrew  knob 0.570 in. (14.478) dia from x = 15.04 to 22.914 (0.020 in. chamfers), 3/16 in. hex socket 0.135
            in. deep with a 0.240 in. countersink, 1/4 in. shank to x = 7.039 (the file draws it over the tap
            drill), bored for the spring plunger;
  plunger   2.286 dia pin with a 1.143 radius ball nose 0.62 inside the bore wall, 2.997 dia collar;
  spring    between the collar and the #6 retaining setscrew, drawn as a tube (the file draws the coil);
  setscrew  #6 x 1/8 in. cup point (0.138 in. major), 1/16 in. hex socket.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

IN = 25.4
D, H, BORE, KNOB_D, KNOB_Z = 25.0, 152.4, 0.503 * IN, 0.570 * IN, 139.7
BORE_FLOOR = 0.27 * IN                  # bore bottom (the insert's top) above the bottom face
BORE_DEPTH = H - BORE_FLOOR             # 145.542
KNOB_X0, KNOB_X1 = 15.04, 22.914        # knob inner and outer faces (x)
KNOB_LEN = KNOB_X1 - KNOB_X0            # 7.874 (drawing: 0.31 in.)
KNOB_OUT = KNOB_X1 - D / 2              # knob face from the body surface, 10.414
SLOT_W, SLOT_X = 0.254 * IN, -0.265 * IN   # key slot along the bore (-x side): width, floor
CB_D, INS_Z0 = 0.625 * IN, 0.035 * IN   # bottom counterbore (= insert dia), insert bottom
TAP7 = 0.201 * IN                        # #7 tap drill (1/4-20)
HOLE_CH_X, HOLE_CH_SLOPE = 11.858, 0.709  # its edge break, as a cone through the file's top and bottom points

DATUMS = {
    "bottom": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0), "thread": "1/4-20 tapped thru"},
    "bore": {"origin": (0.0, 0.0, H), "normal": (0.0, 0.0, 1.0), "diameter": BORE, "depth": BORE_DEPTH,
             "note": "TR posts slide in; bore bottom at z = H - depth"},
    "thumbscrew": {"origin": (D / 2, 0.0, KNOB_Z), "normal": (1.0, 0.0, 0.0), "note": "3/16 in. hex"},
}


def _rev_x(pts) -> cq.Workplane:
    """Solid of revolution about the thumbscrew axis (+X through z = KNOB_Z) from (x, r) points."""
    return L.revolve_profile([(r, x) for x, r in pts]).rotate((0, 0, 0), (0, 1, 0), 90).translate((0, 0, KNOB_Z))


def body() -> cq.Workplane:
    R, Rb, Rc = D / 2, BORE / 2, CB_D / 2
    b = L.revolve_profile([(Rc + 0.254, 0.0), (R - 0.635, 0.0), (R, 0.635), (R, H - 3.81),
                           (R - 3.81 * math.tan(math.radians(30.0)), H), (Rb + 0.623 * math.tan(math.radians(60.0)), H),
                           (Rb, H - 0.623), (Rb, BORE_FLOOR), (Rc, BORE_FLOOR), (Rc, 0.254)])
    b = b.cut(L.box(SLOT_X, 0.0, -SLOT_W / 2, SLOT_W / 2, BORE_FLOOR, H + 1))
    hole = _rev_x([(0.0, 0.0), (0.0, TAP7 / 2), (HOLE_CH_X, TAP7 / 2), (HOLE_CH_X + 2.0, TAP7 / 2 + 2.0 * HOLE_CH_SLOPE),
                   (HOLE_CH_X + 2.0, 0.0)])         # edge break where the tap drill leaves the body
    return b.cut(hole)


def insert() -> cq.Workplane:
    r, rt = CB_D / 2, TAP7 / 2
    return L.revolve_profile([(rt + 0.254, INS_Z0), (r - 0.762, INS_Z0), (r, INS_Z0 + 0.762), (r, BORE_FLOOR - 0.762),
                              (r - 0.762, BORE_FLOOR), (rt + 0.254, BORE_FLOOR), (rt, BORE_FLOOR - 0.254),
                              (rt, INS_Z0 + 0.254)])


def thumbscrew() -> cq.Workplane:
    hex_af = 0.1875 * IN
    t = _rev_x([(6.785, 1.778), (6.785, 2.921), (7.039, 3.175), (KNOB_X0, 3.175), (KNOB_X0, 6.731),
                (KNOB_X0 + 0.508, KNOB_D / 2), (KNOB_X1 - 0.508, KNOB_D / 2), (KNOB_X1, 6.731), (KNOB_X1, 3.048),
                (KNOB_X1 - (3.048 - hex_af / 2), hex_af / 2), (19.485, hex_af / 2), (19.485, 2.3114),
                (19.104, 2.3114), (19.104, 1.7526), (15.802, 1.7526), (15.802, 1.5875), (8.563, 1.5875),
                (8.563, 1.27), (7.293, 1.27)])
    hexa = (cq.Workplane("YZ").polygon(6, hex_af / math.cos(math.radians(30.0))).extrude(KNOB_X1 - 19.485 + 1.0)
            .translate((19.485, 0, KNOB_Z)))
    return t.cut(hexa)


def plunger() -> cq.Workplane:
    ball = cq.Workplane("XY").sphere(1.143).translate((6.912, 0, KNOB_Z))
    return ball.union(_rev_x([(6.912, 0.0), (6.912, 1.143), (8.563, 1.143), (8.563, 1.4986), (9.325, 1.4986),
                              (9.325, 0.0)]))


def spring() -> cq.Workplane:
    return _rev_x([(9.325, 1.073), (9.325, 1.524), (15.929, 1.524), (15.929, 1.073)])


def setscrew() -> cq.Workplane:
    s = _rev_x([(16.875, 0.0), (16.31, 0.94), (16.779, 1.7526), (19.107, 1.7526), (19.485, 1.374), (19.485, 0.0)])
    hexa = (cq.Workplane("YZ").polygon(6, 0.0625 * IN / math.cos(math.radians(30.0))).extrude(3.0)
            .rotate((0, 0, 0), (1, 0, 0), 22.81).translate((17.453, 0, KNOB_Z)))
    return s.cut(hexa)


def drawing() -> cq.Workplane:
    """The six solids of the holder, as in Thorlabs' file (the thumbscrew's shank overlaps its tap drill there)."""
    parts = [body(), insert(), thumbscrew(), plunger(), spring(), setscrew()]
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound([p.val() for p in parts])])


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
