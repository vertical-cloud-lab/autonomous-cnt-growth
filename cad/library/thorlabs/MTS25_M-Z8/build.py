"""Thorlabs MTS25/M-Z8 25 mm motorized translation stage (metric): our reconstruction and the vendor STEP.

Sources: the maker's drawing 19759-e0w.pdf (rev 2, "MOTORISED 25MM TRAVEL STAGE METRIC") for the
envelope, travel and hole patterns, and the maker's STEP 19759-e0w.step (cached, not committed) for
the levels and hole positions the drawing does not dimension (see part.yaml for each feature's source).

Frame: z up, z = 0 the base's bottom (mounting) face; x along the travel axis with the motor housing
toward +x; y across, centered. The origin is under the carriage center at mid travel. `travel` runs
0..25 mm; the carriage center sits at x = travel - 12.5, so travel = 12.5 is mid travel, 0 is the
front limit (carriage overhanging the front end by 12.25 mm) and 25 is the limit next to the motor
housing (where the drawing and the vendor STEP show it).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))   # cad/library: libcad
ROOT = HERE.parents[3]
STEP = ROOT / "cad" / "vendor-cache" / "thorlabs" / "MTS25_M-Z8" / "19759-e0w.step"

TRAVEL = 25.0                       # drawing: 25.0 mm TRAVEL, high
MID = TRAVEL / 2
L_BASE, W = 134.8, 43.0             # drawing: 134.8 x 43.0 mm, high
X_FRONT = -21.75                    # STEP: base front end 34.25 mm ahead of the carriage center at the motor-side limit, high
X_BACK = X_FRONT + L_BASE           # 113.05
H_BASE = 10.5                       # STEP: base top, high
Z_RAIL_SEAT, Z_RAIL_TOP = 9.7, 13.4  # STEP, high
Y_RAIL = (10.3, 14.7)               # STEP: rail inner/outer edges, high
X_RAIL = (-21.25, 32.75)            # STEP, high
L_CAR = 43.0                        # drawing: carriage 43.0 mm, high
Z_CAR_TOP = 22.04                   # STEP 22.036 (drawing 22.0 overall), high
Z_CAR_PLATE = 15.74                 # STEP: underside of the carriage plate, high
Z_CAR_SKIRT = 11.04                 # STEP: bottom of the carriage side skirts, high
Y_SKIRT = 15.5                      # STEP: skirts from |y| = 15.5 to 21.5, high
X_MOTOR = (40.05, X_BACK)           # STEP: motor housing, high (drawing: 79 mm from the carriage edge to the end)
Z_MOTOR = (9.5, 22.0)               # STEP, high (drawing 22.0)
Z_SCREW_AXIS, R_SCREW = 12.04, 2.5  # STEP: lead screw axis height and radius, high
X_KNOB, R_KNOB = (-24.4, -19.9), 3.5  # STEP: front knob, protrudes 2.65 mm past the base, high

# carriage top, relative to the carriage center (STEP, matches the drawing's 12.7/25.0/37.5 and 12.5/25.0/37.5 mm)
CAR_M3 = ([(sx * 18.75, y) for sx in (-1, 1) for y in (-18.75, 0.0, 18.75)]
          + [(sx * 12.5, sy * yy) for sx in (-1, 1) for sy in (-1, 1) for yy in (6.25, 12.5)]
          + [(sx * 6.35, sy * 12.7) for sx in (-1, 1) for sy in (-1, 1)])            # 18 x M3 (drawing: 18 places)
CAR_M4 = [(0.0, 0.0)]                                                                  # 1 x M4 (drawing: 1 place)
CAR_PINS = [(-12.5, 0.0), (12.5, 0.0), (0.0, -12.5), (0.0, 12.5)]                      # 4 x dia 3 alignment pin holes, 25 mm spacing
CAR_SLOTS = [(0.0, -12.5), (0.0, 12.5)]                                                # counterbored slots, 8 mm long (STEP)
# base: M3 tapped from the bottom (drawing: 8 places; 131.0/97.4/79.0 mm from the motor end, 25.4 mm pitch,
# 14.8/16.2/25.8 mm across), in the stage frame
BASE_M3 = [(X_BACK - 131.0, s * 7.4) for s in (-1, 1)] + [(X_BACK - 122.8, s * 8.1) for s in (-1, 1)] \
    + [(X_BACK - 97.4, s * 8.1) for s in (-1, 1)] + [(X_BACK - 79.0, s * 12.9) for s in (-1, 1)]


def _box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def _carriage(cx: float):
    plate = _box(cx - L_CAR / 2, cx + L_CAR / 2, -W / 2, W / 2, Z_CAR_PLATE, Z_CAR_TOP)
    plate = plate.edges("|Z").fillet(0.5)
    skirts = [_box(cx - L_CAR / 2, cx + L_CAR / 2, s0, s1, Z_CAR_SKIRT, Z_CAR_PLATE + 0.01)
              for s0, s1 in ((-W / 2, -Y_SKIRT), (Y_SKIRT, W / 2))]
    # rail blocks between the rails and the plate are not modeled (hidden inside the skirts in every view)
    c = plate
    for s in skirts:
        c = c.union(s)
    top = cq.Workplane("XY").workplane(offset=Z_CAR_TOP)
    c = c.cut(top.pushPoints([(cx + x, y) for x, y in CAR_M3]).circle(1.25).extrude(-(Z_CAR_TOP - Z_CAR_PLATE) - 0.1))
    c = c.cut(top.pushPoints([(cx + x, y) for x, y in CAR_M4]).circle(1.65).extrude(-(Z_CAR_TOP - Z_CAR_PLATE) - 0.1))
    c = c.cut(top.pushPoints([(cx + x, y) for x, y in CAR_PINS]).circle(1.5).extrude(-3.5))
    c = c.cut(top.pushPoints([(cx + x, y) for x, y in CAR_SLOTS]).slot2D(8.0 + 4.4, 4.4, 90).extrude(-2.0))
    c = c.cut(top.pushPoints([(cx + x, y) for x, y in CAR_SLOTS]).slot2D(8.0 + 3.0, 3.0, 90).extrude(-(Z_CAR_TOP - Z_CAR_PLATE) - 0.1))
    return c


def own(travel: float = MID):
    if not 0.0 <= travel <= TRAVEL:
        raise ValueError(f"travel {travel} outside 0..{TRAVEL} mm")
    cx = travel - MID
    # base: front section under the carriage (rail seats and a center channel), lower deck under the motor
    base = _box(X_FRONT, 37.25, -W / 2, W / 2, 0, H_BASE).union(_box(37.25, X_BACK, -W / 2, W / 2, 0, Z_MOTOR[0] + 0.01))
    for s in (-1, 1):
        y0, y1 = sorted((s * 10.25, s * 15.5))
        base = base.cut(_box(X_FRONT - 1, 37.25, y0, y1, Z_RAIL_SEAT, H_BASE + 1))
    base = base.cut(_box(X_FRONT - 1, 34.25, -10.25, 10.25, 9.2, H_BASE + 1))
    # underside: 0.75 mm relief under the motor and the 6 mm cable slot from the front end (drawing bottom view)
    base = base.cut(_box(38.25, 98.05, -W / 2 - 1, W / 2 + 1, -1, 0.75))
    base = base.cut(cq.Workplane("XY").center((X_FRONT - 1 + 26.75) / 2, 0).slot2D(26.75 - X_FRONT + 1 + 6.0, 6.0)
                    .extrude(0.75 + 1).translate((0, 0, -1)))
    bottom = cq.Workplane("XY")
    base = base.cut(bottom.pushPoints(BASE_M3).circle(1.25).extrude(9.2))                       # M3 tapped, 9.2 deep (STEP)
    base = base.cut(bottom.pushPoints([(x, s * 12.5) for x in (-16.75, -1.75, 13.25, 28.25) for s in (-1, 1)])
                    .circle(2.75).extrude(3.0))                                                # rail screw counterbores
    base = base.cut(bottom.pushPoints([(108.05, -16.5), (108.05, 16.5), (42.55, -14.0), (42.55, 14.0)])
                    .circle(3.0).extrude(4.25))                                                # housing screw counterbores
    rails = [_box(X_RAIL[0], X_RAIL[1], *sorted((s * Y_RAIL[0], s * Y_RAIL[1])), Z_RAIL_SEAT - 0.01, Z_RAIL_TOP)
             for s in (-1, 1)]
    housing = _box(*X_MOTOR, -W / 2, W / 2, Z_MOTOR[0], Z_MOTOR[1]).edges(">Z or |X").fillet(0.5)
    coupling = _box(35.05, X_MOTOR[0] + 0.01, -7.0, 7.0, 9.0, 19.0)                            # STEP: drive coupling block
    screw = cq.Workplane("YZ").center(0, Z_SCREW_AXIS).circle(R_SCREW).extrude(35.05 - X_KNOB[1]).translate((X_KNOB[1], 0, 0))
    knob = cq.Workplane("YZ").center(0, Z_SCREW_AXIS).circle(R_KNOB).extrude(X_KNOB[1] - X_KNOB[0]).translate((X_KNOB[0], 0, 0))
    knob = knob.faces("<X").edges().chamfer(0.6)
    body = base
    for p in rails + [housing, coupling, screw, knob, _carriage(cx)]:
        body = body.union(p)
    return body


def vendor(travel: float = MID):
    """The maker's STEP in this frame, its carriage group moved from the as-drawn motor-side limit to `travel`."""
    if not STEP.exists():
        return None
    raw = cq.importers.importStep(str(STEP)).val()
    # maker's frame: y up, base bottom at y = 0, front end at z = 0, motor toward -z, carriage center at
    # z = -34.25. Ours: x = -z_m + X_FRONT, y = -x_m, z = y_m, a 120 degree turn about (1, -1, -1).
    moved = []
    for sh in raw.Shells():
        s = sh.rotate(cq.Vector(0, 0, 0), cq.Vector(1, -1, -1), 120).translate(cq.Vector(X_FRONT, 0, 0))
        bb = s.BoundingBox()
        # carriage plate and the screws in its slots ride with the carriage (everything above the rails
        # and inside the carriage's length at the as-drawn position)
        if bb.zmin > 11.0 and bb.xmin >= (TRAVEL - MID) - L_CAR / 2 - 0.1 and bb.xmax <= (TRAVEL - MID) + L_CAR / 2 + 0.1:
            s = s.translate(cq.Vector(travel - TRAVEL, 0, 0))
        moved.append(s)
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound(moved)])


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


def datums(travel: float = MID) -> dict:
    cx = travel - MID
    return {
        "base_bottom": dict(origin=(0.0, 0.0, 0.0), normal=(0, 0, -1)),
        "carriage_top": dict(origin=(cx, 0.0, Z_CAR_TOP), normal=(0, 0, 1)),
        "carriage_m3_holes": dict(origin=(cx, 0.0, Z_CAR_TOP), normal=(0, 0, 1),
                                  points=[(cx + x, y, Z_CAR_TOP) for x, y in CAR_M3]),
        "carriage_m4_hole": dict(origin=(cx, 0.0, Z_CAR_TOP), normal=(0, 0, 1)),
        "carriage_pin_holes": dict(origin=(cx, 0.0, Z_CAR_TOP), normal=(0, 0, 1),
                                   points=[(cx + x, y, Z_CAR_TOP) for x, y in CAR_PINS]),
        "base_m3_holes": dict(origin=(0.0, 0.0, 0.0), normal=(0, 0, -1),
                              points=[(x, y, 0.0) for x, y in BASE_M3]),
        "travel_axis": dict(origin=(cx, 0.0, Z_CAR_TOP), normal=(1, 0, 0)),
        "motor_end": dict(origin=(X_BACK, 0.0, 11.0), normal=(1, 0, 0)),
    }


DATUMS = datums()
