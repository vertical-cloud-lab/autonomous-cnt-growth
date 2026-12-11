"""Thorlabs KB25/M 25 x 25 mm magnetic kinematic base (metric): our reconstruction and the vendor STEP.

Sources: the maker's drawing 3701-e0w.pdf (rev C, "25mm KINEMATIC BASE") for the 25.0 x 25.0 x 12.7 mm
envelope, the centered M4 counterbores, the 2 magnets and the 3 ball / dowel-seat pairs, and the
maker's STEP 3701-e0w.step (cached, not committed) for every position and depth the drawing does not
dimension (see part.yaml).

Frame: z up, origin at the center of the bottom plate's (KBB25/M) bottom face; the top plate (KBT25/M)
seated on it. +y points at the single ball / dowel seat, the other two are at the -y corners (as the
drawing's top view shows them); the magnets sit on the x axis. own() returns the two plates as two
solids in one compound (they touch only where the balls rest on the dowel pins).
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
T_PLATE = 6.10                    # STEP: each plate 6.10 thick, high
Z_TOP_PLATE = 6.563               # STEP: top plate bottom face (0.46 mm gap when seated), high
H = Z_TOP_PLATE + T_PLATE         # 12.66 (drawing 12.7), high
D_CLR, D_CB = 4.78, 7.95          # STEP: M4 clearance and counterbore diameters, high
Z_CB_FLOOR_BOTTOM = 1.78          # STEP: bottom plate counterbore floor (head seat), from the top, high
Z_CB_FLOOR_TOP = 10.88            # STEP: top plate counterbore floor (head seat), from the bottom, high
X_MAGNET, D_MAGNET = 7.37, 6.35   # STEP: magnets on the x axis, dia 6.35 (1/4 in), high
R_BALL, Z_BALL = 2.381, 7.943     # STEP: 3/16 in steel balls, center height when seated, high
BALLS = [(0.0, 8.64), (-8.13, -8.13), (8.13, -8.13)]   # STEP, high (drawing: 1 on the centerline, 2 at the corners)
R_PIN, Z_PIN, L_PIN, PIN_GAP, PIN_RADIAL = 0.795, 5.615, 6.35, 2.16, -0.54  # STEP: 1/16 in dowel pins, high


def _plate(z0):
    return cq.Workplane("XY").rect(S, S).extrude(T_PLATE).translate((0, 0, z0)).edges("|Z").chamfer(0.25)


def own():
    bottom = _plate(0.0)
    bottom = bottom.cut(cq.Workplane("XY").circle(D_CLR / 2).extrude(T_PLATE))
    bottom = bottom.cut(cq.Workplane("XY").workplane(offset=Z_CB_FLOOR_BOTTOM).circle(D_CB / 2).extrude(T_PLATE))
    bottom = bottom.cut(cq.Workplane("XY").workplane(offset=T_PLATE - 0.32)
                        .pushPoints([(-X_MAGNET, 0), (X_MAGNET, 0)]).circle(3.25).extrude(1))      # magnets 0.32 below the face
    for bx, by in BALLS:   # dowel seat: a dia 3.56 pocket between two radial dowel pins
        bottom = bottom.cut(cq.Workplane("XY").workplane(offset=4.57).center(bx, by).circle(1.778).extrude(2))
        a = math.degrees(math.atan2(by, bx))
        ux, uy = math.cos(math.radians(a)), math.sin(math.radians(a))
        for s in (-1, 1):
            cx = bx + PIN_RADIAL * ux - s * PIN_GAP * uy
            cy = by + PIN_RADIAL * uy + s * PIN_GAP * ux
            pin = (cq.Workplane("YZ").circle(R_PIN).extrude(L_PIN).translate((-L_PIN / 2, 0, 0))
                   .rotate((0, 0, 0), (0, 0, 1), a).translate((cx, cy, Z_PIN)))
            bottom = bottom.union(pin)
    top = _plate(Z_TOP_PLATE).faces(">Z").chamfer(0.25)                                  # STEP: 0.25 mm top bevel
    top = top.cut(cq.Workplane("XY").workplane(offset=Z_TOP_PLATE).circle(D_CLR / 2).extrude(T_PLATE))
    top = top.faces(">Z").edges("%CIRCLE").chamfer(0.25)
    top = top.cut(cq.Workplane("XY").workplane(offset=Z_TOP_PLATE - 1).circle(D_CB / 2).extrude(Z_CB_FLOOR_TOP - Z_TOP_PLATE + 1))
    top = top.cut(cq.Workplane("XY").workplane(offset=Z_TOP_PLATE - 1)
                  .pushPoints([(-X_MAGNET, 0), (X_MAGNET, 0)]).circle(3.25).extrude(1.32))
    for bx, by in BALLS:
        top = top.union(cq.Workplane("XY").sphere(R_BALL).translate((bx, by, Z_BALL)))
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound([bottom.val(), top.val()])])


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
