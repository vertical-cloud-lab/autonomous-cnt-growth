"""Swagelok DP series diaphragm valve, low-pressure body, 1/4 in. Swagelok tube fitting ends (6LVV-DP*S4*).

Shared builder for 6LVV-DPS4-C (pneumatic, normally closed), 6LVV-DPS4-O (pneumatic, normally open),
6LVV-DPS4-CM-2 (normally closed with factory-assembled indicator switch, normally-closed contact) and
6LVV-DPLS4 (manual, integral lockout handle; 'L' is the lockout insert, MS-01-165 p. 8).

Sources (MS-01-165 rev P, en and zh editions, p. 5, read 2026-12-10). Table and drawing values, exact:
- H 2.46 in. (62.5 mm) end to end with the nuts finger-tight (6LVV-DPS4-).
- Pneumatic actuator 1.49 in. (37.8 mm) dia; 3.38 in. (85.9 mm) from the body bottom to the actuator top;
  flow centerline 0.44 in. (11.2 mm) above the bottom; air inlet 1/8-27 NPT on top.
- Lockout handle: 3.73 in. (94.7 mm) open, 4.07 in. (103 mm) closed and locked, from the body bottom;
  1.49 in. (37.8 mm) wide; padlock hole 0.33 in. (8.4 mm), shackle 0.18 in. (4.6 mm) minimum.
- Bottom: body 1.06 x 1.06 in. (26.9 mm); four M5 x 0.8 tapped holes 0.25 in. (6.4 mm) deep at 45 deg on a
  1.00 in. (25.4 mm) circle.
Measured on the p. 5 vector drawings (pneumatic: 1.227 pt/mm, fitted to the 1.06 in. body and the 3.38 in.
height; lockout: 1.235 pt/mm), +-0.5 mm: body top z 10.0; neck 24.0 dia to 12.0; plate 28.3 dia to 14.9;
bonnet hex 27.9 mm across flats (32.2 across corners), 14.9 to 26.7, 1.2 mm vent hole on the front flat at
z 21.4; ring 28.1 dia to 29.6; actuator from 29.6. Lockout: neck 19.0 dia to 30.4; double-D lower block
37.8 x 26 from 39.6 to 58.4 over a 30.0 skirt; upper block 31.0 wide to 72.7; lock tab 17.6 wide, tapered,
to 83.56 (open) or 92.2 (locked). Lockout drawing refit with the camera: 10.28 x 10.35 px/mm at 600 dpi.
From the product photos (swagelok.com product images 6LVV-DPS4-C and 6LVV-DPLFR4-P; cited by URL in part.yaml),
+-1.5 mm: actuator cap seam 9 mm below the top, top fillet 2.5 mm, two 3 mm holes beside the air inlet, the
lockout handle's raised front insert and side slot.
-CM-2 indicator switch (MS-02-494 and the MS-01-165 photo; no drawing): threaded into the actuator top 11.5 mm
off the axis toward +X with a jam nut; metal sleeve 10.5 dia x 12; rubber boot 12 to 9.6 dia x 34; cable
6 dia (stub 10 mm drawn; 24 in. leads). Proportions from the photo, scaled to the actuator. Low to medium.
Frame: flow axis X (inlet -X, outlet +X; the body arrow points +X), actuator up +Z, body bottom at
z = -11.18 (the mounting face, normal -Z). Units: mm.
"""
from __future__ import annotations

import math

import cadquery as cq

import _swagelok as S

H = 2.46 * S.IN              # 62.48 end to end
STOP = H / 2 - S.INSERT_D    # 16.0 from the center to each tube stop
BODY = 1.06 * S.IN           # 26.92 square
FACE = BODY / 2 - STOP       # body side face relative to each stop: -2.54
Z_BOT = -0.44 * S.IN         # -11.18 mounting face
Z_BODY_TOP = 10.0
NECK = (24.0, 12.0)          # dia, top z
PLATE = (28.3, 14.9)
HEX_AF, Z_HEX0, Z_HEX1 = 27.9, 14.9, 26.7
RING = (28.1, 29.6)
ACT_D = 1.49 * S.IN          # 37.85
Z_ACT0 = RING[1]
Z_ACT_TOP = 3.38 * S.IN + Z_BOT          # 74.67 above the centerline
Z_SEAM = Z_ACT_TOP - 9.0
Z_LOCK_TOP = 3.73 * S.IN + Z_BOT         # 83.56 (open)
Z_LOCK_TOP_LOCKED = 4.07 * S.IN + Z_BOT  # 92.20
BOLT_CIRCLE = 1.00 * S.IN
M5_DEPTH = 0.25 * S.IN
SWITCH_X = 11.5
SWITCH = {"sleeve": (10.5, 12.0), "boot": (12.0, 9.6, 34.0), "cable": (6.0, 10.0), "jam_nut_af": 12.0}
Z_SWITCH_TOP = Z_ACT_TOP + SWITCH["sleeve"][1] + SWITCH["boot"][2] + SWITCH["cable"][1]


def mount_holes() -> list[tuple[float, float]]:
    r = BOLT_CIRCLE / 2
    return [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in (45, 135, 225, 315)]


def _arrow_front(z: float) -> cq.Shape:
    """Flow arrow engraved on the body's front face (-Y), pointing +X."""
    a = S.engraved_arrow(BODY / 2, length=13.0, width=4.4, depth=0.12)
    return a.rotate((0, 0, 0), (0, 1, 0), 90).rotate((0, 0, 0), (1, 0, 0), -90).translate(cq.Vector(0, 0, z))


def _body(threads: bool = False) -> cq.Shape:
    """threads=True: the four M5 x 0.8 mounting holes get a right-hand helical thread, ISO 68-1 basic internal profile
    (crest flat P/4 at the minor, root flat P/8 at the 5.000 major), cut from the 4.2 tap-drill bore (inside the 6H
    minor range, 4.134 to 4.334) over the catalog's 0.25 in. depth; the phase is free (root flat's middle on +X at
    z = 0). The 1/8 NPT air inlet stays a plain bore (an internal taper thread is not drawn)."""
    blk = cq.Workplane("XY").box(BODY, BODY, Z_BODY_TOP - Z_BOT).translate((0, 0, (Z_BODY_TOP + Z_BOT) / 2)) \
        .edges().chamfer(0.5).val()
    for x, y in mount_holes():
        blk = blk.cut(S.zcyl(4.2, Z_BOT - 0.1, M5_DEPTH + 0.1).translate(cq.Vector(x, y, 0)))
    if threads:
        TH = S.threads_module()
        g = TH.internal_cutter(TH.iso_basic(5.0, 0.8, external=False), round(Z_BOT - 1.0, 6), round(Z_BOT + M5_DEPTH, 6),
                               0.0, "right")
        blk = blk.cut(cq.Compound.makeCompound([g.translate(cq.Vector(x, y, 0)) for x, y in mount_holes()])).clean()
    blk = blk.cut(_arrow_front(-4.0))
    neck = S.zcyl(NECK[0], Z_BODY_TOP - 0.1, NECK[1] - Z_BODY_TOP + 0.2)
    plate = S.zcyl(PLATE[0], NECK[1], PLATE[1] - NECK[1] + 0.05)
    hexb = S.body_hex(HEX_AF, Z_HEX0, Z_HEX1)
    vent = S.zcyl(1.2, 0, 4.0).rotate((0, 0, 0), (1, 0, 0), 90).translate(cq.Vector(0, -HEX_AF / 2 + 3.0, (Z_HEX0 + Z_HEX1) / 2 + 0.6))
    return S.fuse([blk, neck, plate, hexb]).cut(vent)


def _pneumatic(switch: bool) -> cq.Shape:
    ring = S.zcyl(RING[0], Z_HEX1 - 0.05, RING[1] - Z_HEX1 + 0.1)
    act = cq.Workplane("XY").workplane(offset=Z_ACT0).circle(ACT_D / 2).extrude(Z_ACT_TOP - Z_ACT0) \
        .faces(">Z").edges().fillet(2.5).faces("<Z").edges().fillet(1.2).val()
    act = act.cut(S.zcyl(ACT_D + 2, Z_SEAM - 0.25, 0.5).cut(S.zcyl(ACT_D - 0.6, Z_SEAM - 1, 2)))   # cap seam
    act = act.cut(S.zcyl(8.7, Z_ACT_TOP - 10.0, 10.5))                                          # 1/8 NPT air inlet
    for y in (5.0, -5.0):
        act = act.cut(S.zcyl(3.0, Z_ACT_TOP - 4.0, 4.5).translate(cq.Vector(-SWITCH_X, y, 0)))
    parts = [ring, act]
    if switch:
        d_s, l_s = SWITCH["sleeve"]
        d0, d1, l_b = SWITCH["boot"]
        d_c, l_c = SWITCH["cable"]
        z = Z_ACT_TOP
        jam = S.body_hex(SWITCH["jam_nut_af"], z - 0.05, z + 2.5)
        sleeve = S.zcyl(d_s, z, l_s)
        boot = S.zcone(d0, d1, z + l_s - 0.05, l_b + 0.05)
        cable = S.zcyl(d_c, z + l_s + l_b - 0.05, l_c + 0.05)
        sw = S.fuse([jam, sleeve, boot, cable]).translate(cq.Vector(SWITCH_X, 0, 0))
        parts.append(sw)
    return S.fuse(parts)


def _lockout(locked: bool = False) -> cq.Shape:
    """Integral lockout handle as the p. 5 drawing's width profile (fitted camera, +-0.3 mm): neck 19.0 dia to
    30.4, skirt 30.0 wide to 39.6, lower block 37.8 wide (double-D, 26 deep) to 58.4, upper block 31.0 wide to
    72.7, lock tab 17.6 wide with a 6 mm taper to 6.2 at the top (83.56 open, 92.2 closed and locked). The
    padlock hole (8.4 dia) is drawn blind from both faces: the metal lock plate fills its middle (photo)."""
    neck = S.zcyl(19.0, Z_HEX1 - 0.05, 30.4 - Z_HEX1 + 0.1)
    dd = lambda w, z0, z1: S.zcyl(ACT_D, z0, z1 - z0).intersect(S.box(-w / 2, w / 2, -13.0, 13.0, z0 - 1, z1 + 1))
    skirt = dd(30.0, 30.3, 39.7)
    lower = dd(37.8, 39.6, 58.5)
    upper = cq.Workplane("XY").box(31.0, 26.0, 72.7 - 58.4).translate((0, 0, (72.7 + 58.4) / 2)) \
        .edges("|Z").fillet(4.0).faces(">Z").edges().chamfer(1.0).val()
    top = Z_LOCK_TOP_LOCKED if locked else Z_LOCK_TOP
    zt = top - 6.0
    tab = cq.Workplane("XZ").polyline([(-8.8, 72.6), (8.8, 72.6), (8.8, zt), (3.1, top), (-3.1, top), (-8.8, zt)]) \
        .close().extrude(5.0, both=True).val()
    boss = S.box(-9.0, 9.0, -13.8, -12.9, 44.0, 56.0)                     # raised lockout insert (photo)
    body = S.fuse([neck, skirt, lower, upper, tab, boss])
    for sgn in (-1, 1):                                                   # padlock hole, blind from each face
        h = S.zcyl(8.4, 0, 6.0).rotate((0, 0, 0), (1, 0, 0), 90 * sgn).translate(cq.Vector(0, sgn * 13.5, 66.0))
        body = body.cut(h)
    slot = S.box(14.0, 16.0, -1.5, 1.5, 40.0, 70.0)                       # side slot (+X, photo)
    return body.cut(slot)


def build(variant: str = "C", advance: float = 0.0, locked: bool = False, threads: bool = False) -> cq.Workplane:
    """variant: 'C', 'O', 'CM-2' (pneumatic) or 'L' (lockout handle; locked=True raises the lock tab). threads=True:
    both tube ends' 7/16-20 threads on the body and nuts as right-hand helices (S.tube_port) and the four M5 mounting
    holes' threads (_body); much heavier."""
    body = _body(threads)
    top = _lockout(locked) if variant == "L" else _pneumatic(variant.startswith("CM"))
    body = S.fuse([body, top])
    return cq.Workplane().add(S.assemble(body, [S.tube_port(STOP, (-1, 0, 0), face=FACE, advance=advance, threads=threads),
                                                S.tube_port(STOP, (1, 0, 0), face=FACE, advance=advance, threads=threads)]))


def datums(variant: str = "C") -> dict:
    d = {"ports": {"inlet": S.port_datum(STOP, (-1, 0, 0), face=FACE), "outlet": S.port_datum(STOP, (1, 0, 0), face=FACE)},
         "mount_face": {"point": (0.0, 0.0, Z_BOT), "normal": (0.0, 0.0, -1.0),
                        "holes_M5x0.8_6.4deep": mount_holes()},
         "bonnet_hex": {"af": HEX_AF, "z": [Z_HEX0, Z_HEX1]},
         "top": Z_LOCK_TOP if variant == "L" else Z_ACT_TOP,
         "air_inlet_1/8NPT": None if variant == "L" else {"point": (0.0, 0.0, Z_ACT_TOP), "axis": (0, 0, 1)}}
    if variant == "L":
        d["top_locked"] = Z_LOCK_TOP_LOCKED
        d["handle_swept_diameter"] = ACT_D
    if variant.startswith("CM"):
        d["switch"] = {"axis_point": (SWITCH_X, 0.0, Z_ACT_TOP), "axis": (0.0, 0.0, 1.0), "top_of_cable_stub": Z_SWITCH_TOP,
                       "leads_mm": 610, "note": "boot top at %.1f; the cable bends from there (allow its bend radius)"
                       % (Z_ACT_TOP + SWITCH["sleeve"][1] + SWITCH["boot"][2])}
    return d
