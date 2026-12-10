"""Swagelok DP series diaphragm valve, low-pressure body, 1/4 in. Swagelok tube fitting ends (6LVV-DP*S4*).

Shared builder for 6LVV-DPS4-C (pneumatic, normally closed), 6LVV-DPS4-O (pneumatic, normally open),
6LVV-DPS4-CM-2 (normally closed with factory-assembled indicator switch, normally-closed contact) and
6LVV-DPLS4 (manual, integral lockable handle).

Sources (catalog MS-01-165, zh edition, page 5, read 2026-12-10; measured at 300 dpi in /tmp):
- H 2.46 in. (62.5 mm) end to end with the nuts finger-tight (table, 6LVV-DPS4-). Exact.
- Pneumatic actuator diameter 1.49 in. (37.8 mm); overall height 3.38 in. (85.9 mm) from the BOTTOM of
  the body to the top of the actuator; flow centerline 0.44 in. (11.2 mm) above the bottom. Exact.
- Lockable handle: 3.73 in. (94.7 mm) open, 4.07 in. (103 mm) closed and locked, from the body bottom;
  padlock hole 0.33 in. (8.4 mm), handle diameter 1.49 in. (37.8 mm). Exact.
- Bottom view: body 1.06 x 1.06 in. (26.9 mm) square; four M5 x 0.8-6H tapped holes 0.25 in. (6.4 mm) deep,
  at 45 deg to the centerline on a 1.00 in. (25.4 mm) bolt circle ("compatible with 10-32 screws"). Exact.
- Body height, bonnet neck and hex, actuator neck: scaled from the drawing (about +-1 mm). Medium.
- Indicator-switch housing on -CM-2: no drawing in the catalog; drawn as a small box. Low (unconfirmed).
Frame: flow axis X (inlet -X, outlet +X; the body arrow points +X), actuator up +Z, body bottom at
z = -11.2 (the mounting face, normal -Z). Units: mm.
"""
from __future__ import annotations

import math

import cadquery as cq

import _swagelok as S

H = 2.46 * S.IN              # 62.48 end to end
STOP = H / 2 - S.INSERT_D    # 16.0 from the center to each tube stop
BODY = 1.06 * S.IN           # 26.92 square
Z_BOT = -0.44 * S.IN         # -11.18 mounting face
Z_BODY_TOP = 11.5            # scaled from the drawing (medium)
BONNET_NECK_D, Z_HEX0 = 21.0, 15.0
HEX_AF, Z_HEX1 = 27.0, 26.5  # bonnet hex: 1-1/16 in. across flats, scaled (medium)
ACT_D = 1.49 * S.IN          # 37.85
Z_ACT0 = 29.8
Z_ACT_TOP = 3.38 * S.IN + Z_BOT          # 74.67 above the centerline
Z_LOCK_TOP = 3.73 * S.IN + Z_BOT         # 83.56 (open)
Z_LOCK_TOP_LOCKED = 4.07 * S.IN + Z_BOT  # 92.20
BOLT_CIRCLE = 1.00 * S.IN
M5_DEPTH = 0.25 * S.IN


def mount_holes() -> list[tuple[float, float]]:
    r = BOLT_CIRCLE / 2
    return [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in (45, 135, 225, 315)]


def _body() -> cq.Workplane:
    blk = S.box(-BODY / 2, BODY / 2, -BODY / 2, BODY / 2, Z_BOT, Z_BODY_TOP)
    for x, y in mount_holes():
        blk = blk.cut(S.zcyl(4.2, Z_BOT - 0.1, M5_DEPTH + 0.1).translate(cq.Vector(x, y, 0)))
    stubs = S.fuse([S.box(-STOP - S.HEX_TOP, -BODY / 2 + 0.1, -5.5, 5.5, -5.5, 5.5),
                    S.box(BODY / 2 - 0.1, STOP + S.HEX_TOP, -5.5, 5.5, -5.5, 5.5)])
    neck = S.zcyl(BONNET_NECK_D, Z_BODY_TOP - 0.1, Z_HEX0 - Z_BODY_TOP + 0.2)
    hexb = S.hex_prism(HEX_AF, Z_HEX0, Z_HEX1 - Z_HEX0)
    return S.fuse([blk, stubs, neck, hexb])


def _pneumatic(normally_open: bool, switch: bool) -> cq.Workplane:
    neck = S.zcyl(28.0, Z_HEX1 - 0.1, Z_ACT0 - Z_HEX1 + 0.2)
    cyl = cq.Workplane("XY").workplane(offset=Z_ACT0).circle(ACT_D / 2).extrude(Z_ACT_TOP - Z_ACT0 - 2.6)
    cyl = cyl.faces(">Z").edges().fillet(2.0).val()
    boss = S.zcyl(11.0, Z_ACT_TOP - 2.7, 2.7)               # 1/8-27 NPT female air inlet boss
    act = S.fuse([neck, cyl, boss]).cut(S.zcyl(8.7, Z_ACT_TOP - 9.0, 9.5))
    if normally_open:  # catalog: normally open actuators carry a green ring on top of the cylinder
        act = act.cut(S.zcyl(ACT_D + 1, Z_ACT_TOP - 9.0, 1.0).cut(S.zcyl(ACT_D - 1.2, Z_ACT_TOP - 10, 3)))
    if switch:         # indicator-switch housing and lead exit: unconfirmed geometry (no drawing)
        act = S.fuse([act, S.box(ACT_D / 2 - 3, ACT_D / 2 + 9, -7, 7, Z_ACT0 + 14, Z_ACT0 + 36),
                      S.zcyl(5.0, 0, 8).rotate((0, 0, 0), (0, 1, 0), 90).translate(
                          cq.Vector(ACT_D / 2 + 9, 0, Z_ACT0 + 24))])
    return act


def _lockable() -> cq.Workplane:
    neck = S.zcyl(24.0, Z_HEX1 - 0.1, 33.8 - Z_HEX1 + 0.2)
    hd = cq.Workplane("XY").workplane(offset=33.8).circle(ACT_D / 2).extrude(Z_LOCK_TOP - 1.4 - 33.8)
    hd = hd.edges().fillet(3.0).val()
    hd = hd.cut(cq.Workplane("XZ").center(0, Z_LOCK_TOP - 9.5).circle(0.33 * S.IN / 2).extrude(30, both=True).val())
    hd = hd.cut(S.box(-11, 11, -ACT_D / 2 - 1, -ACT_D / 2 + 0.8, 46, 58))   # indicator window (cosmetic)
    boss = S.zcyl(7.0, Z_LOCK_TOP - 1.5, 1.5)
    return S.fuse([neck, hd, boss])


def build(variant: str = "C") -> cq.Workplane:
    """variant: 'C', 'O', 'CM-2' (pneumatic) or 'L' (lockable manual handle)."""
    body = _body()
    top = _lockable() if variant == "L" else _pneumatic(variant == "O", variant.startswith("CM"))
    body = S.fuse([body, top])
    return cq.Workplane().add(S.assemble(body, [S.tube_port(STOP, (-1, 0, 0)), S.tube_port(STOP, (1, 0, 0))]))


def datums(variant: str = "C") -> dict:
    return {"ports": {"inlet": S.port_datum(STOP, (-1, 0, 0)), "outlet": S.port_datum(STOP, (1, 0, 0))},
            "mount_face": {"point": (0.0, 0.0, Z_BOT), "normal": (0.0, 0.0, -1.0),
                           "holes_M5x0.8_6.4deep": mount_holes()},
            "top": Z_LOCK_TOP if variant == "L" else Z_ACT_TOP,
            "air_inlet_1/8NPT": None if variant == "L" else {"point": (0.0, 0.0, Z_ACT_TOP), "axis": (0, 0, 1)}}
