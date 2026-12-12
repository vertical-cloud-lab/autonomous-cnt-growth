"""Thorlabs KB25/M 25 x 25 mm magnetic kinematic base (metric): our reconstruction and the vendor STEP.

Sources: the maker's drawing 3701-e0w.pdf (rev C, "25mm KINEMATIC BASE") for the 25.0 x 25.0 x 12.7 mm
envelope, the centered M4 counterbores, the 2 magnets and the 3 ball / dowel-seat pairs, and the
maker's STEP 3701-e0w.step (cached, not committed) for every position and depth the drawing does not
dimension (see part.yaml).

Frame: z up, origin at the center of the bottom plate's (KBB25/M) bottom face; the top plate (KBT25/M)
seated on it. +y points at the single ball / dowel seat, the other two are at the -y corners (as the
drawing's top view shows them); the magnets sit on the x axis. own() returns the maker's 15 solids in one
compound, as the STEP has them (issue 48): the two plates, 4 magnets in their pockets, 3 balls in their
holes in the top plate and 6 dowel pins in their slots in the bottom plate (the plates touch only where
the balls rest on the pins).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))   # cad/library: libcad
ROOT = HERE.parents[3]
STEP = ROOT / "cad" / "vendor-cache" / "thorlabs" / "KB25_M" / "3701-e0w.step"

S = 25.0                          # drawing: 25.0 x 25.0 mm (STEP 24.994), high
T_PLATE = 6.096                   # STEP: each plate 0.240 in thick, high
Z_TOP_PLATE = 6.563               # STEP: top plate bottom face (0.47 mm gap when seated), high
H = Z_TOP_PLATE + T_PLATE         # 12.659 (drawing 12.7), high
BEVEL = 0.254                     # STEP: the top plate's 0.010 in bevels, top and bottom edges, and its hole entries, high
D_CLR, D_CB = 4.78, 7.95          # STEP: M4 clearance and counterbore diameters, high
Z_CB_FLOOR_BOTTOM = 1.78          # STEP: bottom plate counterbore floor (head seat), from the top, high
Z_CB_FLOOR_TOP = 10.88            # STEP: top plate counterbore floor (head seat), from the bottom, high
X_MAGNET, D_MAGNET = 7.366, 6.35  # STEP: magnets on the x axis, dia 6.35 (1/4 in), high
T_MAGNET, R_MAGNET_EDGE = 3.175, 0.3175   # STEP: 1/8 in thick, rounded edges; each flush with its plate's mating face, high
# STEP, high: magnet pockets, a dia 6.5024 entry then the dia 6.3246 press fit; bottom plate entry down to z 4.572,
# floor z 2.870; top plate entry (beveled) up to z 8.087, floor z 9.789
D_POCKET, D_PRESS = 6.5024, 6.3246
Z_POCKET_STEP, Z_POCKET_FLOOR = (4.572, 8.087), (2.870, 9.789)
R_BALL, Z_BALL = 2.38125, 7.942   # STEP: 3/16 in steel balls, center height when seated, high
BALLS = [(0.0, 8.636), (-8.128, -8.128), (8.128, -8.128)]   # STEP, high (drawing: 1 on the centerline, 2 at the corners)
Z_BALL_HOLE, DRILL_SEMI = 9.306, 59.618   # STEP: ball holes (dia = ball) in the top plate to z 9.306, then a drill point, high
R_PIN, Z_PIN, L_PIN, PIN_GAP, PIN_RADIAL = 0.79375, 5.6195, 6.35, 2.159, -0.533  # STEP: 1/16 in dowel pins, high
PIN_CH = (0.127, 0.254)            # STEP: pin end chamfers, inner and outer end, high
Z_SEAT = 4.572                    # STEP: dia 3.556 seat pocket floor under each ball, high
# STEP, high: each pin lies in a dia 1.5748 round-ended slot (pin press fit), floor z 4.826, its end centers
# 3.302 inward and 2.540 outward of the ball along the radial direction
SLOT_W, SLOT_FLOOR, SLOT_ENDS = 1.5748, 4.826, (-3.302, 2.540)
# drawing: a metric identification mark on each plate's mating face; STEP, high: blind holes 0.508 deep,
# dia 1.6002 at (-7.366, 8.636) in the bottom plate and dia 1.5875 at (0, -8.128) in the top plate
MARKS, MARK_DEPTH = ((-7.366, 8.636, 1.6002), (0.0, -8.128, 1.5875)), 0.508


def _plate(z0):
    """A plate with sharp vertical corners (drawing and STEP)."""
    return cq.Workplane("XY").rect(S, S).extrude(T_PLATE).translate((0, 0, z0))


def _mark(x, y, d, z_face, down):
    z0 = z_face - MARK_DEPTH if down else z_face - 1.0
    return cq.Workplane("XY").center(x, y).circle(d / 2).extrude(MARK_DEPTH + 1.0).translate((0, 0, z0))


def _rev(pts, x=0.0, y=0.0):
    """Solid of revolution about the vertical axis through (x, y) from (r, z) points around a closed outline."""
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0)).translate((x, y, 0))


def _magnet(x, z0):
    return cq.Workplane("XY").circle(D_MAGNET / 2).extrude(T_MAGNET).edges("%CIRCLE").fillet(R_MAGNET_EDGE).translate((x, 0, z0))


def own():
    """The maker's 15 solids: both plates, 4 magnets, 3 balls and 6 dowel pins, in one compound."""
    bottom = _plate(0.0)
    bottom = bottom.cut(cq.Workplane("XY").circle(D_CLR / 2).extrude(T_PLATE))
    bottom = bottom.cut(cq.Workplane("XY").workplane(offset=Z_CB_FLOOR_BOTTOM).circle(D_CB / 2).extrude(T_PLATE))
    rp, rc = D_PRESS / 2, D_POCKET / 2
    zs, zf = Z_POCKET_STEP[0], Z_POCKET_FLOOR[0]
    for x in (-X_MAGNET, X_MAGNET):
        bottom = bottom.cut(_rev([(0, zf), (rp, zf), (rp, zs), (rc, zs), (rc, T_PLATE + 1), (0, T_PLATE + 1)], x))
    solids, pins = [], []
    for bx, by in BALLS:   # dowel seat: a dia 3.556 pocket between two radial dowel pins in their slots
        bottom = bottom.cut(cq.Workplane("XY").workplane(offset=Z_SEAT).center(bx, by).circle(1.778).extrude(2))
        a = math.degrees(math.atan2(by, bx))
        ux, uy = math.cos(math.radians(a)), math.sin(math.radians(a))
        u0, u1 = SLOT_ENDS
        for s in (-1, 1):
            sx = bx + (u0 + u1) / 2 * ux - s * PIN_GAP * uy
            sy = by + (u0 + u1) / 2 * uy + s * PIN_GAP * ux
            slot = (cq.Workplane("XY").slot2D(u1 - u0 + SLOT_W, SLOT_W).extrude(T_PLATE + 1 - SLOT_FLOOR)
                    .rotate((0, 0, 0), (0, 0, 1), a).translate((sx, sy, SLOT_FLOOR)))
            bottom = bottom.cut(slot)
            cx = bx + PIN_RADIAL * ux - s * PIN_GAP * uy
            cy = by + PIN_RADIAL * uy + s * PIN_GAP * ux
            pin = (cq.Workplane("YZ").circle(R_PIN).extrude(L_PIN).faces("<X").chamfer(PIN_CH[0]).faces(">X").chamfer(PIN_CH[1]).translate((-L_PIN / 2, 0, 0))
                   .rotate((0, 0, 0), (0, 0, 1), a).translate((cx, cy, Z_PIN)))
            pins.append(pin.val())
    bottom = bottom.cut(_mark(*MARKS[0], T_PLATE, True))
    top = _plate(Z_TOP_PLATE).faces(">Z").chamfer(BEVEL).faces("<Z").chamfer(BEVEL)
    top = top.cut(_mark(*MARKS[1], Z_TOP_PLATE, False))
    top = top.cut(cq.Workplane("XY").workplane(offset=Z_TOP_PLATE).circle(D_CLR / 2).extrude(T_PLATE))
    top = top.faces(">Z").edges("%CIRCLE").chamfer(0.25)
    z0, b = Z_TOP_PLATE - 0.5, BEVEL + 0.5             # tools start 0.5 below the face, on the entry bevel's line
    r = D_CB / 2
    top = top.cut(_rev([(0, z0), (r + b, z0), (r, Z_TOP_PLATE + BEVEL), (r, Z_CB_FLOOR_TOP), (0, Z_CB_FLOOR_TOP)]))
    zs, zf = Z_POCKET_STEP[1], Z_POCKET_FLOOR[1]
    for x in (-X_MAGNET, X_MAGNET):
        top = top.cut(_rev([(0, z0), (rc + b, z0), (rc, Z_TOP_PLATE + BEVEL), (rc, zs), (rp, zs), (rp, zf), (0, zf)], x))
    r = R_BALL
    apex = Z_BALL_HOLE + r / math.tan(math.radians(DRILL_SEMI))
    for bx, by in BALLS:
        top = top.cut(_rev([(0, z0), (r + b, z0), (r, Z_TOP_PLATE + BEVEL), (r, Z_BALL_HOLE), (0, apex)], bx, by))
        solids.append(cq.Solid.makeSphere(R_BALL, cq.Vector(bx, by, Z_BALL), angleDegrees1=-90, angleDegrees2=90))
    magnets = [_magnet(x, z).val() for x in (-X_MAGNET, X_MAGNET) for z in (T_PLATE - T_MAGNET, Z_TOP_PLATE)]
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound([bottom.val(), top.val(), *magnets, *solids, *pins])])


def vendor():
    if not STEP.exists():
        return None
    raw = cq.importers.importStep(str(STEP)).val()
    # maker's frame: up is +y (bottom face y = -17.393), center (x, z) = (-3.842, 11.7735).
    # Ours: x = x_m + 3.842, y = 11.7735 - z_m, z = y_m + 17.393, a 90 degree turn about x.
    return cq.Workplane("XY").newObject(
        [raw.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 90).translate(cq.Vector(3.842, 11.7735, 17.393))])


def build(source: str = "auto", **kw):
    """(workplane, source used), the cad/library/libcad.py convention: the maker's CAD from the cache
    for "auto" or "vendor" when it is there, otherwise own(), the reconstruction ("drawing")."""
    import libcad as _L          # the render guard: renders and CNT_VENDOR_CAD=off keep the reconstruction (issue 48)
    if source == "vendor" or (source == "auto" and _L.vendor_allowed()):
        v = vendor()
        if v is not None:
            _L.VENDOR_USED.add(_L.ref_of(HERE))   # arms libcad's write guard in this process
            return v, "vendor"
        if source == "vendor":
            raise FileNotFoundError("vendor CAD not cached: run cad/library/fetch_vendor_cad.py")
    return own(**kw), "drawing"


DATUMS = {
    "bottom_face": dict(origin=(0.0, 0.0, 0.0), normal=(0, 0, -1)),
    "top_face": dict(origin=(0.0, 0.0, H), normal=(0, 0, 1)),
    "bottom_plate_m4_cbore": dict(origin=(0.0, 0.0, Z_CB_FLOOR_BOTTOM), normal=(0, 0, 1), points=[(0.0, 0.0, Z_CB_FLOOR_BOTTOM)],
                                  screw="M4 (#8) cap screw down into the table", clearance=D_CLR, counterbore=D_CB),
    "top_plate_m4_cbore": dict(origin=(0.0, 0.0, Z_CB_FLOOR_TOP), normal=(0, 0, -1), points=[(0.0, 0.0, H)],
                               screw="M4 (#8) cap screw up into the carried part", clearance=D_CLR, counterbore=D_CB),
    "kinematic_balls": dict(origin=(0.0, 0.0, Z_BALL), normal=(0, 0, -1), points=[(x, y, Z_BALL) for x, y in BALLS]),
    "magnets": dict(origin=(0.0, 0.0, T_PLATE), normal=(0, 0, 1), points=[(-X_MAGNET, 0.0, T_PLATE), (X_MAGNET, 0.0, T_PLATE)]),
    "top_plate_bottom": dict(origin=(0.0, 0.0, Z_TOP_PLATE), normal=(0, 0, -1)),
}
