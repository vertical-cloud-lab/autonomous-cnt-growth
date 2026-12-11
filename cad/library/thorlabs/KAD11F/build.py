"""Thorlabs KAD11F: SM1-threaded kinematic pitch/yaw mount for 11 mm collimators (+/-6 deg).

Part frame (same as Thorlabs' STEP): +Z is the beam direction; origin on the axis at the front face of
the SM1-threaded body. From Thorlabs drawing TTN021739: SM1 (1.035-40) body 11.43 long, SM1NT
locking ring 31.8 dia x 2.8, kinematic plate 23.6 dia x 5.7 holding the 11.0 bore, 19.7 overall.
Everything else is measured from Thorlabs' STEP (issue 48) and drawn as the file's separate solids: the
body, locking ring and plate, the two adjuster screws (at their thread's major diameter, with hex sockets
and ball tips), the +x adjuster's pad, the pivot ball between conical seats, the radial set screw, and
the two extension springs that hold the plate to the body, hooked over dowel pins in slots in the body's
front face and the plate's back face (each spring a swept coil; its hooks drawn as straight wire ends).
Not drawn: the -x adjuster's two small V rods and their pocket, the thread forms and the front-face
lettering (see part.yaml).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import libcad as L  # noqa: E402

SM1_D, BODY_L, RING_D, RING_Z, PLATE_D, PLATE_Z, BORE = 26.289, 11.43, 31.75, (-7.112, -4.318), 23.622, (-19.685, -13.97), 11.0744
# STEP, high: SM1 thread drawn at its 1.035 in major diameter with 30 deg end chamfers 0.254 long; dia 13.589 body bore;
# 0.254 x 45 deg chamfers on the other edges and hole entries
BODY_BORE, CH = 13.589, 0.254
RING_THREAD_CH = 60.0                 # STEP: the locking ring's thread entries, 60 deg from the axis, 0.254 deep, high
ADJUSTERS, D_ADJ, ADJ_Z = ((9.334, 0.0), (-9.334, 0.0)), 3.5052, (-13.792, 0.0)   # STEP: pitch / yaw screws, high
# STEP, high: each adjuster's back end has a dia 2.3876 bore 0.741 deep with a 90 deg point, holding a dia 2.381
# ball tip (centers z -13.059 at +x, on the plate's pad; -13.541 at -x, in its V)
TIP_BORE, TIP_BORE_DEPTH, R_TIP, TIP_Z = 2.3876, 0.741, 1.1906, (-13.059, -13.541)
ADJ_HEX_AF, ADJ_HEX_DEPTH = 1.984, 3.048   # STEP: 5/64 hex socket in each adjuster's front end, high
# STEP, high: the +x pad, a dia 4.064 x 0.508 disk in a dia 4.2164 pocket 0.787 deep in the plate's front face,
# over a dia 2.54 relief 0.254 deeper
PAD_D, PAD_T, PAD_POCKET_D, PAD_POCKET_Z, RELIEF_D, RELIEF_Z = 4.064, 0.508, 4.2164, -14.757, 2.54, -15.011
FRONT_HOLES, FRONT_HOLE, FRONT_HOLE_DEPTH = ((0.0, 10.16), (0.0, -10.16)), 1.143, 2.54   # STEP: spanner holes in the front face, high
BALL, R_BALL, R_SEAT = (0.0, -9.334, -12.7), 2.38125, 2.0976   # STEP: pivot ball and its 90 deg conical seats, high
LOBE_D, LOBE_XY = 10.414, (0.523, -0.523)   # STEP: the bore's side lobe toward +x -y, high
RADIAL_D, RADIAL_Z, RADIAL_A = 4.1656, -16.828, 135.0   # STEP: #8-32 radial hole for the set screw, high
# STEP, high: the #8-32 set screw in it, along the hole from the axis (s): 90 deg cone point from s 5.944 to its
# dia 2.2098 at s 7.049, a 118 deg chamfer up to the 4.1656 major diameter, 55 deg end chamfer from s 11.519 to
# its end face flush with the plate's rim (s 11.811); 5/64 hex socket down to s 10.668, then a 118 deg drill point
SS_TIP, SS_POINT_D, SS_POINT_S, SS_CH_S, SS_END_S = 5.944, 2.2098, 7.049, 11.519, 11.811
SS_HEX_AF, SS_HEX_S, SS_HEX_POINT = 1.984, 10.668, 59.0
# STEP, high: extension springs (OD 3.175, wire 0.505, 16 coils between z -18.89 and -0.80) in dia 3.81 holes,
# their hooks reaching z -20.511 and 0.822 over the pins
SPRINGS, D_SPRING_HOLE = ((7.809, -4.508), (-7.809, -4.508)), 3.81
SPRING_OD, SPRING_WIRE, SPRING_COILS, COIL_Z, SPRING_Z = 3.175, 0.505, 16, (-18.89, -0.80), (-20.511, 0.822)
# STEP, high: 1/16 in dowel pins (6.35 long), two in the body's front face and two in the plate's back face, under
# the spring hooks; (x, y, z, axis angle about z)
PINS = ((7.8455, -4.472, -0.476, 35.0), (-7.7725, -4.545, -0.476, -35.0),
        (7.8455, -4.472, -19.209, 35.0), (-7.7725, -4.545, -19.209, -35.0))
R_PIN, L_PIN, PIN_CH = 0.79375, 6.35, (0.127, 0.254)
PIN_SLOT = 6.16                      # STEP: the pins' round-ended slots, 6.16 between end centers, 1.27 deep, medium

DATUMS = {"sm1_thread": {"origin": (0.0, 0.0, -BODY_L), "normal": (0.0, 0.0, 1.0), "thread": "SM1 (1.035-40) external, 11.43 long"},
          "bore": {"origin": (0.0, 0.0, PLATE_Z[0]), "normal": (0.0, 0.0, 1.0), "diameter": BORE, "mates": "thorlabs/CPS635R barrel"}}


def _rev(pts):
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))


def _cyl(r, z0, z1, x=0.0, y=0.0):
    return cq.Workplane("XY").center(x, y).circle(r).extrude(z1 - z0).translate((0, 0, z0))


def _hole(d, z0, z1, x, y):
    """Through hole from z0 to z1 with 0.254 x 45 deg entry chamfers at both ends."""
    r, b = d / 2, CH + 0.5
    return _rev([(0, z0 - 0.5), (r + b, z0 - 0.5), (r, z0 + CH), (r, z1 - CH), (r + b, z1 + 0.5), (0, z1 + 0.5)]).translate((x, y, 0))


def _seat(z_face, up):
    """90 degree conical ball seat in a face at z_face, opening toward -z (up=True) or +z."""
    d = 1 if up else -1
    return cq.Workplane("XY").newObject([cq.Solid.makeCone(R_SEAT + 0.5, 0.0, R_SEAT + 0.5,
                                                           cq.Vector(BALL[0], BALL[1], z_face - d * 0.5), cq.Vector(0, 0, d))])


def _pin(x, y, z, a):
    p = cq.Workplane("YZ").circle(R_PIN).extrude(L_PIN).faces("<X").chamfer(PIN_CH[0]).faces(">X").chamfer(PIN_CH[1])
    return p.translate((-L_PIN / 2, 0, 0)).rotate((0, 0, 0), (0, 0, 1), a).translate((x, y, z))


def _adjuster(x, y):
    r, rt = D_ADJ / 2, TIP_BORE / 2
    zb = ADJ_Z[0] + TIP_BORE_DEPTH
    a = _rev([(rt, ADJ_Z[0]), (r - CH, ADJ_Z[0]), (r, ADJ_Z[0] + CH), (r, ADJ_Z[1] - CH), (r - CH, ADJ_Z[1]),
              (0, ADJ_Z[1]), (0, zb + rt), (rt, zb)])
    a = a.cut(cq.Workplane("XY").polygon(6, ADJ_HEX_AF / math.cos(math.radians(30))).extrude(ADJ_HEX_DEPTH + 1)
              .translate((0, 0, ADJ_Z[1] - ADJ_HEX_DEPTH)))
    return a.translate((x, y, 0))


def _set_screw():
    """The radial set screw, drawn along +z (s) at its major diameter, then turned into the radial hole."""
    r, rp = RADIAL_D / 2, SS_POINT_D / 2
    s_major = SS_POINT_S + (r - rp) / math.tan(math.radians(59.0))
    r_end = r - (SS_END_S - SS_CH_S) * math.tan(math.radians(55.0))
    body = _rev([(rp, SS_POINT_S), (r, s_major), (r, SS_CH_S), (r_end, SS_END_S), (0, SS_END_S), (0, SS_POINT_S)])
    point = cq.Workplane("XY").newObject([cq.Solid.makeCone(0.0, rp, SS_POINT_S - SS_TIP, cq.Vector(0, 0, SS_TIP), cq.Vector(0, 0, 1))])
    hex_ = (cq.Workplane("XY").polygon(6, SS_HEX_AF / math.cos(math.radians(30))).extrude(SS_END_S + 1 - SS_HEX_S)
            .translate((0, 0, SS_HEX_S)).rotate((0, 0, 0), (0, 0, 1), 30))
    drill = cq.Workplane("XY").newObject([cq.Solid.makeCone(
        0.0, SS_HEX_AF / 2, SS_HEX_AF / 2 / math.tan(math.radians(SS_HEX_POINT)),
        cq.Vector(0, 0, SS_HEX_S - SS_HEX_AF / 2 / math.tan(math.radians(SS_HEX_POINT))), cq.Vector(0, 0, 1))])
    screw = body.union(point).cut(hex_).cut(drill)
    return screw.rotate((0, 0, 0), (0, 1, 0), 90).rotate((0, 0, 0), (0, 0, 1), RADIAL_A).translate((0, 0, RADIAL_Z))


def _spring(x, y):
    """Swept coil plus a straight wire at each end standing in for the hook: three solids (a union of the sweep
    with the wires is not a valid solid)."""
    rw, rc = SPRING_WIRE / 2, (SPRING_OD - SPRING_WIRE) / 2
    h = COIL_Z[1] - COIL_Z[0]
    helix = cq.Wire.makeHelix(h / SPRING_COILS, h, rc)
    coil = cq.Workplane("XZ").center(rc, 0).circle(rw).sweep(cq.Workplane("XY").add(helix), isFrenet=True)
    parts = [coil.translate((0, 0, COIL_Z[0])), _cyl(rw, SPRING_Z[0], COIL_Z[0], rc, 0), _cyl(rw, COIL_Z[1], SPRING_Z[1], rc, 0)]
    return [p.translate((x, y, 0)).val() for p in parts]


def drawing():
    rt, rb, t30 = SM1_D / 2, BODY_BORE / 2, CH * math.tan(math.radians(30))
    body = _rev([(rb, -BODY_L), (rt - t30, -BODY_L), (rt, -BODY_L + CH), (rt, -CH), (rt - t30, 0.0), (rb + CH, 0.0), (rb, -CH)])
    for x, y in SPRINGS:
        body = body.cut(_hole(D_SPRING_HOLE, -BODY_L, 0.0, x, y))
    adjusters = [_adjuster(x, y) for x, y in ADJUSTERS]
    for x, y in ADJUSTERS:
        body = body.cut(_hole(D_ADJ, -BODY_L, 0.0, x, y))
    body = body.cut(_seat(-BODY_L, True))
    rh = FRONT_HOLE / 2
    for hx, hy in FRONT_HOLES:
        body = body.cut(_rev([(0, -FRONT_HOLE_DEPTH), (rh, -FRONT_HOLE_DEPTH), (rh, -CH), (rh + CH + 0.5, 0.5), (0, 0.5)])
                        .translate((hx, hy, 0)))
    t60 = CH * math.tan(math.radians(RING_THREAD_CH))
    r0, r1 = RING_D / 2, rt
    ring = _rev([(r1 + t60, RING_Z[0]), (r0 - CH, RING_Z[0]), (r0, RING_Z[0] + CH), (r0, RING_Z[1] - CH), (r0 - CH, RING_Z[1]),
                 (r1 + t60, RING_Z[1]), (r1, RING_Z[1] - CH), (r1, RING_Z[0] + CH)])
    rp, rbo = PLATE_D / 2, BORE / 2
    z0, z1 = PLATE_Z
    plate = _rev([(rbo + CH, z0), (rp - CH, z0), (rp, z0 + CH), (rp, z1 - CH), (rp - CH, z1), (rbo + CH, z1), (rbo, z1 - CH),
                  (rbo, z0 + CH)])
    plate = plate.cut(_cyl(LOBE_D / 2, z0 + CH, z1 - CH, *LOBE_XY))
    plate = plate.cut(cq.Workplane("YZ").circle(RADIAL_D / 2).extrude(rp + 1).rotate((0, 0, 0), (0, 0, 1), RADIAL_A)
                      .translate((0, 0, RADIAL_Z)))
    for x, y in SPRINGS:
        plate = plate.cut(_hole(D_SPRING_HOLE, z0, z1, x, y))
    plate = plate.cut(_seat(z1, False))
    px, py = ADJUSTERS[0]
    plate = plate.cut(_cyl(PAD_POCKET_D / 2, PAD_POCKET_Z, z1 + 1, px, py)).cut(_cyl(RELIEF_D / 2, RELIEF_Z, z1, px, py))
    pad = _cyl(PAD_D / 2, PAD_POCKET_Z, PAD_POCKET_Z + PAD_T, px, py)
    tips = [cq.Solid.makeSphere(R_TIP, cq.Vector(x, y, z), angleDegrees1=-90, angleDegrees2=90)
            for (x, y), z in zip(ADJUSTERS, TIP_Z)]
    pins = [_pin(*p) for p in PINS]
    w = 2 * R_PIN
    for i, (x, y, z, a) in enumerate(PINS):     # each pin lies in a round-ended slot, its floor tangent to the pin
        if i < 2:                               # body front face: floor below the pin, open to the front
            zs, hs = z - R_PIN, 1.0 - (z - R_PIN)
        else:                                   # plate back face: floor above the pin, open to the back
            zs = PLATE_Z[0] - 1.0
            hs = z + R_PIN - zs
        slot = (cq.Workplane("XY").slot2D(PIN_SLOT + w, w).extrude(hs)
                .rotate((0, 0, 0), (0, 0, 1), a).translate((x, y, zs)))
        if i < 2:
            body = body.cut(slot)
        else:
            plate = plate.cut(slot)
    springs = [s for x, y in SPRINGS for s in _spring(x, y)]
    ball = cq.Solid.makeSphere(R_BALL, cq.Vector(*BALL), angleDegrees1=-90, angleDegrees2=90)
    solids = [body.val(), ring.val(), plate.val(), *[p.val() for p in adjusters], *tips, pad.val(), *springs, ball,
              *[p.val() for p in pins], _set_screw().val()]
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound(solids)])


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
