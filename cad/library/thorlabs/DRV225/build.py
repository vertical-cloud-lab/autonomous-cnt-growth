"""Thorlabs DRV225 25 mm travel high-load stepper motor actuator: our reconstruction and the vendor STEP.

Sources: the maker's drawing etn043210-e0w.pdf (rev B, "25mm TRAVEL HIGH-LOAD STEPPER MOTOR ACTUATOR")
for the envelope, tip travel and mounting holes, and the maker's STEP etn043210-e0w.step (cached, not
committed) for the levels the drawing does not dimension (see part.yaml for each feature's source).

Frame: x along the actuator axis, tip toward +x; origin on the axis at the body's front face (where the
tip comes out); z up toward the connector housing and the cable exit; y across (the 2 x dia 4.1 mm
mounting holes run along y). `extension` is how far the R2.0 ball tip's front point sits ahead of the
front face: 5.5 mm fully retracted to 30.5 mm at the homed position (drawing).
"""
from __future__ import annotations

import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))   # cad/library: libcad
ROOT = HERE.parents[3]
STEP = ROOT / "cad" / "vendor-cache" / "thorlabs" / "DRV225" / "etn043210-e0w.step"

EXT_MIN, EXT_MAX = 5.5, 30.5         # drawing: fully retracted 5.5 mm, homed 30.5 mm, high
R_BALL = 2.0                         # drawing: R2.0 mm, high
L_BODY = 129.0                       # drawing: motor back to front face, high
L_ALL = 143.9                        # drawing: damper back to front face, high
MOTOR = 35.0                         # drawing: 35.0 x 35.0 mm motor, high
X_MOTOR = (-L_BODY, -92.0)           # STEP, high
X_FLANGE = (-92.0, -85.5)            # STEP: 35 mm square flange at the back of the front body, high
W_BODY, Z_BODY = 26.0, (-13.0, 17.5)  # drawing 26.0 wide; STEP levels, high
W_BARS, Z_BARS, X_BARS = 32.8, (5.1, 12.5), (-30.54, -1.0)  # drawing 32.8; STEP, high
D_HOLE, Z_HOLE = 4.1, 8.8            # drawing: 2 x dia 4.1 mm, 8.8 mm above the axis, high
X_HOLES = (-8.5, -8.5 - 12.5)        # drawing: 8.5 mm from the front face, 12.5 mm apart, high
D_DAMPER, X_DAMPER = 33.3, (-L_ALL, -136.48)  # drawing dia 33.3; STEP thickness, high
D_HUB_FACE, X_HUB_FACE = 8.2, -144.0  # STEP: the hub and shaft end stand 0.1 mm proud of the damper's back, high
SHAFT_FLAT = 2.0                     # STEP: the dia 5 rear shaft's D flat, 2.0 mm below the axis, high
H_TOTAL = 44.0                       # drawing: motor bottom to connector housing top, high
CABLE_X, CABLE_Y, CABLE_D, CABLE_TOP = -89.0, -3.75, 5.9, 59.96  # STEP: cable stub as the maker models it, high
Z_COVER = 22.2                       # STEP: top of the cover over the motor, high
W_HOUSING_TOP = 21.74                # STEP: the connector housing's top width (sides drafted 4 deg from 23.0), high
# STEP, high: the cover's front screw (M2 socket head, 1.5 mm hex) in a dia 4.4 counterbore down to z 19.8,
# its dia 3.8 head (0.1 mm top chamfer) ending 0.4 mm below the cover top
SCREW_XY, SCREW_CB_D, SCREW_CB_Z = (-79.0, -4.4), 4.4, 19.8
SCREW_HEAD_D, SCREW_TOP, SCREW_HEX, SCREW_HEX_Z = 3.8, 21.8, 1.5, 20.8
# the motor maker's name raised on the damper's back face (markings=True), measured on Thorlabs' STEP: "LinEng", 0.2 mm
# proud of the damper back, reading along +y with its letters' tops toward -z, baseline at z -12.1, an oblique leaning
# 0.169 mm per mm of height (9.6 deg); each letter's box (u along +y, v up from the baseline toward -z), the font
# (Liberation Sans, regular weight, the nearest to the file's 0.26 mm strokes) sheared and fitted to them
MARK_TEXT, MARK_PROUD, MARK_BASE_Z, MARK_SLANT = "LinEng", 0.2, -12.1, 0.169
MARK_BOXES = [(-4.773, -3.377, 0.0, 2.5), (-3.182, -2.497, 0.0, 2.5), (-2.533, -1.091, 0.0, 1.851),
              (-0.098, 1.785, 0.0, 2.5), (1.785, 3.227, 0.0, 1.851), (3.376, 4.921, -0.714, 1.851)]


def _box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def marking():
    """The raised lettering on the damper's back face, as one solid (sunk 0.05 into the face for a clean union)."""
    sys.path.insert(0, str(HERE.parents[1] / "standards"))
    import markings as M
    faces = M.boxed_text(MARK_TEXT, MARK_BOXES, "Liberation Sans", "regular", slant=MARK_SLANT, flat=True)
    return M.raised(faces, (-L_ALL, 0.0, MARK_BASE_Z), (-1.0, 0.0, 0.0), (0.0, 1.0, 0.0), MARK_PROUD, sink=0.05)


def own(extension: float = 18.0, markings: bool = False):
    if not EXT_MIN <= extension <= EXT_MAX:
        raise ValueError(f"extension {extension} outside {EXT_MIN}..{EXT_MAX} mm")
    e = extension - EXT_MIN
    h = MOTOR / 2
    motor = _box(*X_MOTOR, -h, h, -h, h).edges("|X").chamfer(1.82)              # STEP: corner flats at 15.68 mm
    flange = _box(*X_FLANGE, -h, h, -h, h).edges("|X").chamfer(1.82)
    body = _box(X_FLANGE[1] - 0.01, 0.0, -W_BODY / 2, W_BODY / 2, *Z_BODY)
    body = body.edges("|X and <Z").fillet(5.5).faces(">X").edges().chamfer(1.0)  # STEP: bottom radius 5.5, 1 mm front chamfer
    bars = _box(*X_BARS, -W_BARS / 2, W_BARS / 2, *Z_BARS)
    cover = _box(-111.7, -104.1, -10.5, 10.5, h - 0.01, 26.1).union(_box(-104.1, -76.5, -6.94, 6.94, h - 0.01, Z_COVER))
    # connector housing (STEP): sides drafted 4 degrees, 23.0 wide on the motor to 21.74 at the top, sharp edges
    housing = cq.Workplane("YZ").polyline([(-11.5, h - 0.01), (11.5, h - 0.01), (11.5, h), (W_HOUSING_TOP / 2, H_TOTAL - h),
                                           (-W_HOUSING_TOP / 2, H_TOTAL - h), (-11.5, h)]).close()
    housing = housing.extrude(L_BODY - 111.7).translate((-L_BODY, 0, 0))
    damper = cq.Workplane("YZ").circle(D_DAMPER / 2).extrude(X_DAMPER[1] - X_DAMPER[0]).translate((X_DAMPER[0], 0, 0))
    damper = damper.faces("<X").edges().chamfer(0.5)
    hub_face = cq.Workplane("YZ").circle(D_HUB_FACE / 2).extrude(-L_ALL - X_HUB_FACE + 0.01).translate((X_HUB_FACE, 0, 0))
    hub = cq.Workplane("YZ").circle(5.0).extrude(-131.53 - X_DAMPER[1] + 0.02).translate((X_DAMPER[1] - 0.01, 0, 0))  # size low
    shaft = cq.Workplane("YZ").circle(2.5).extrude(-129.0 + 131.53 + 0.02).translate((-131.53 - 0.01, 0, 0))
    shaft = shaft.cut(_box(-131.6, -128.9, -3.0, 3.0, -3.0, -SHAFT_FLAT))       # STEP: the rear shaft's D flat
    cable = cq.Workplane("XY").center(CABLE_X, CABLE_Y).circle(CABLE_D / 2).extrude(CABLE_TOP - h).translate((0, 0, h))
    # moving tip: plunger (dia 12), 8 mm hex jam nut, R2 ball (STEP)
    plunger = cq.Workplane("YZ").circle(6.0).extrude(0.5 + e + 0.01).translate((-0.01, 0, 0))
    nut = cq.Workplane("YZ").polygon(6, 8.0 / 0.8660254).extrude(3.5).translate((0.5 + e, 0, 0))
    ball = cq.Workplane("XY").sphere(R_BALL, direct=(1, 0, 0)).translate((extension - R_BALL, 0, 0))  # poles on the axis
    part = motor
    for p in (flange, body, bars, cover, housing, damper, hub_face, hub, shaft, cable, plunger, nut, ball):
        part = part.union(p)
    for x in X_HOLES:
        part = part.cut(cq.Workplane("XZ").center(x, Z_HOLE).circle(D_HOLE / 2).extrude(W_BARS, both=True))
    # the cover's front screw: counterbore, then the head (with its hex socket) back in it
    sx, sy = SCREW_XY
    part = part.cut(cq.Workplane("XY").center(sx, sy).circle(SCREW_CB_D / 2).extrude(Z_COVER + 1 - SCREW_CB_Z)
                    .translate((0, 0, SCREW_CB_Z)))
    r = SCREW_HEAD_D / 2
    head = cq.Workplane("XZ").polyline([(0, SCREW_CB_Z - 0.01), (r, SCREW_CB_Z - 0.01), (r, SCREW_TOP - 0.1),
                                        (r - 0.1, SCREW_TOP), (0, SCREW_TOP)]).close().revolve(360, (0, 0, 0), (0, 1, 0))
    head = head.cut(cq.Workplane("XY").polygon(6, SCREW_HEX / 0.8660254).extrude(1.0).translate((0, 0, SCREW_HEX_Z)))
    part = part.union(head.translate((sx, sy, 0)))
    if markings:
        part = part.union(cq.Workplane("XY").newObject([marking()]))
    return part


def vendor(extension: float = 18.0, markings: bool = False):
    """The maker's STEP in this frame, its tip group (plunger, nut, ball) moved from fully retracted to `extension`."""
    if not STEP.exists():
        return None
    raw = cq.importers.importStep(str(STEP)).val()
    # maker's frame: tip toward +z, connector up +y, axis at (x, y) = (154.206, 168.653), front face z = 489.76.
    # Ours: x = z_m - 489.76, y = x_m - 154.206, z = y_m - 168.653, a 120 degree turn about (1, 1, 1).
    out = []
    for s in raw.Solids():
        s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 1, 1), 120).translate(cq.Vector(-489.76, -154.206, -168.653))
        bb = s.BoundingBox()
        if max(abs(bb.ymin), abs(bb.ymax), abs(bb.zmin), abs(bb.zmax)) <= 6.1 and bb.xmin >= -53.6 and bb.xmax >= 0.4:
            s = s.translate(cq.Vector(extension - EXT_MIN, 0, 0))
        out.append(s)
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound(out)])


def build(source: str = "auto", **kw):
    """(workplane, source used), the cad/library/libcad.py convention: the maker's CAD from the cache
    for "auto" or "vendor" when it is there, otherwise own(), the reconstruction ("drawing")."""
    import libcad as _L          # the render guard: renders and CNT_VENDOR_CAD=off keep the reconstruction (issue 48)
    if source == "vendor" or (source == "auto" and _L.vendor_allowed()):
        v = vendor(**kw)
        if v is not None:
            _L.VENDOR_USED.add(_L.ref_of(HERE))   # arms libcad's write guard in this process
            return v, "vendor"
        if source == "vendor":
            raise FileNotFoundError("vendor CAD not cached: run cad/library/fetch_vendor_cad.py")
    return own(**kw), "drawing"


def datums(extension: float = 18.0) -> dict:
    hole = dict(normal=(0, 1, 0), diameter=D_HOLE, through_to_y=-W_BARS / 2)
    return {
        "tip": dict(origin=(extension, 0.0, 0.0), normal=(1, 0, 0)),
        "front_face": dict(origin=(0.0, 0.0, 0.0), normal=(1, 0, 0)),
        "mount_hole_1": dict(origin=(X_HOLES[0], W_BARS / 2, Z_HOLE), **hole),
        "mount_hole_2": dict(origin=(X_HOLES[1], W_BARS / 2, Z_HOLE), **hole),
        "motor_back": dict(origin=(-L_BODY, 0.0, 0.0), normal=(-1, 0, 0)),
        "damper_back": dict(origin=(-L_ALL, 0.0, 0.0), normal=(-1, 0, 0)),
        "cable_exit": dict(origin=(CABLE_X, CABLE_Y, 22.2), normal=(0, 0, 1)),
    }


DATUMS = datums()
