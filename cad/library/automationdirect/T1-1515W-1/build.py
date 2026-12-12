"""AutomationDirect T1-1515W-1: Iboco T1 open-slot wide-finger wire duct, 1.5 x 1.5 in., 2 m, white,
cover included.

Part frame: X along the duct from x = 0; Y across it (centerline y = 0); Z out of the panel (base on
the panel at z = 0, cover top at z = 40). build("auto") uses AutomationDirect's STEP (2 m) when cached;
the reconstruction is the channel and cover profiles measured on that file's sections (issue 48: walls
and base 2.0 thick with their fillets, the inturned lip the cover snaps over, the cover's 1.0 mm top and
hooked skirts), the finger slots (8.0 mm window, 2.1 mm neck, 20 mm pitch) and the base's mounting slots
(6.5 x 14 and 4.5 x 8 obrounds, alternating every 25 mm; every other 6.5 mm slot in a raised conical boss).
Channel and cover are separate solids, as sold.
cut(length) gives a cut length. The maker's STEP draws the finger slots on its last ten pitches only
(x 1805.5 to 1993.5); the duct is slotted along its whole length, so the default slots it all the way and
build(..., slot_start=1809.5) is the file's variant, used only by the fidelity check.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

W, H = 40.0, 40.0          # channel width and height with the cover on (STEP)
WALL, BASE = 2.0, 2.0      # wall and base thickness (STEP sections)
COVER_TOP = 1.0            # cover plate thickness (z 39 to 40)
LENGTH = 2000.0

# Finger slots (STEP, issue 48): a window 8.0 wide from z 9.0 to 25.79, tapering at 30 deg to a 2.1 mm neck
# (z 30.9 to 31.9), opening again at 30 deg to 8.0 wide at z 37.01 through the lip; pitch 20, first center 9.5.
SLOT_PITCH, SLOT_W, SLOT_NECK = 20.0, 8.0, 2.1
SLOT_Z = (9.0, 25.79, 30.9, 31.9, 37.01)
SLOT_FIRST = 9.5
# Base mounting slots (STEP): 6.5 x 14 obrounds centered at x = 1.5 + 50 k and 4.5 x 8 at x = 26.5 + 50 k.
BASE_SLOTS = ((6.5, 14.0, 1.5), (4.5, 8.0, 26.5))
BASE_SLOT_PITCH = 50.0
# Every other 6.5 mm slot (x = 51.5 + 100 k) sits in a raised boss: a 45 deg frustum, 20 dia on the base, 15 dia
# at its flat top 2.5 mm up (STEP).
BOSS_FIRST, BOSS_PITCH, BOSS_D0, BOSS_D1, BOSS_H = 51.5, 100.0, 20.0, 15.0, 2.5

# Half profiles (y >= 0), (y, z) with an arc center where the segment is an arc; mirrored about y = 0.
CHANNEL_HALF = [
    (0.0, 0.0),
    ((18.5, 0.0), None), ((20.0, 1.5), (18.5, 1.5)),                  # outer bottom corner, r 1.5
    ((20.0, 30.293), None), ((19.714, 31.174), (18.5, 30.293)),        # outer wall, r 1.5 into the lip's slope
    ((16.643, 35.4), None),                                            # lip slope (outer)
    ((16.5, 35.822), (17.25, 35.841)), ((17.367, 36.545), (17.25, 35.804)),   # notch the cover hook sits in, r 0.75
    ((18.133, 36.424), None),
    ((19.0, 37.164), (18.25, 37.164)), ((18.367, 37.905), (18.25, 37.164)),   # lip nose, r 0.75 (touches the skirt)
    ((16.0, 38.28), None), ((14.5, 36.78), (16.0, 36.78)),             # lip top, r 1.5
    ((14.5, 35.435), None), ((14.786, 34.553), (16.0, 35.435)),        # lip inner face
    ((17.714, 30.524), None), ((18.0, 29.643), (16.5, 29.643)),        # lip underside back to the wall
    ((18.0, 3.5), None), ((16.5, 2.0), (16.5, 3.5)),                   # inner wall, r 1.5 into the base
    ((0.0, 2.0), None),
]
COVER_HALF = [
    (0.0, 39.0),
    ((19.0, 39.0), None), ((19.0, 35.564), None),                      # underside of the top, inner skirt face
    ((18.125, 35.233), (18.5, 35.564)), ((17.724, 35.687), None),      # hook
    ((17.018, 35.731), (17.349, 35.356)), ((16.849, 35.356), (17.349, 35.356)), ((16.974, 35.025), (17.349, 35.356)),
    ((19.125, 32.59), None), ((20.0, 32.921), (19.5, 32.921)),         # skirt foot, r 0.5
    ((20.0, 39.5), None), ((19.5, 40.0), (19.5, 39.5)),                # outer corner, r 0.5
    ((0.0, 40.0), None),
]

DATUMS = {
    "base": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0), "note": "screws or rivets through the base into the subpanel"},
    "cover_top": {"origin": (0.0, 0.0, H), "normal": (0.0, 0.0, 1.0)},
}


def _full(half):
    """Close a half profile by mirroring it about y = 0: (start, [(end, center or None), ...])."""
    pts = [half[0]] + [p for p, _ in half[1:]]
    cen = [None] + [c for _, c in half[1:]]
    segs = list(half[1:])
    for i in range(len(pts) - 1, 0, -1):
        p, c = pts[i - 1], cen[i]
        segs.append(((-p[0], p[1]), None if c is None else (-c[0], c[1])))
    return half[0], segs


def _extrude(half, x0, length):
    start, segs = _full(half)
    wp = cq.Workplane("YZ", origin=(x0, 0, 0)).moveTo(*start)
    cur = start
    for end, c in segs:
        if abs(end[0] - cur[0]) < 1e-9 and abs(end[1] - cur[1]) < 1e-9:
            continue
        if c is None:
            wp = wp.lineTo(*end)
        else:
            r = math.hypot(cur[0] - c[0], cur[1] - c[1])
            mx, my = (cur[0] + end[0]) / 2 - c[0], (cur[1] + end[1]) / 2 - c[1]
            m = math.hypot(mx, my)
            wp = wp.threePointArc((c[0] + r * mx / m, c[1] + r * my / m), end)
        cur = end
    return wp.close().extrude(length)


def _obround(xc, width, length):
    return cq.Workplane("XY", origin=(0, 0, -1)).center(xc, 0).slot2D(length, width).extrude(BASE + BOSS_H + 2)


def cut(length: float, slot_start: float = SLOT_FIRST) -> cq.Workplane:
    """The duct cut to `length` from x = 0: channel and cover, one compound."""
    ch = _extrude(CHANNEL_HALF, 0.0, length)
    xb, bosses = BOSS_FIRST, []
    while xb + BOSS_D0 / 2 <= length:
        bosses.append(cq.Solid.makeCone(BOSS_D0 / 2, BOSS_D1 / 2, BOSS_H, cq.Vector(xb, 0, BASE), cq.Vector(0, 0, 1)))
        xb += BOSS_PITCH
    if bosses:
        ch = ch.union(cq.Workplane().add(cq.Compound.makeCompound(bosses)))
    cutters = []
    z0, z1, z2, z3, z4 = SLOT_Z
    a, n = SLOT_W / 2, SLOT_NECK / 2
    xc = slot_start
    while xc - a < length:
        prof = [(xc - a, z0), (xc + a, z0), (xc + a, z1), (xc + n, z2), (xc + n, z3), (xc + a, z4), (xc + a, H + 1),
                (xc - a, H + 1), (xc - a, z4), (xc - n, z3), (xc - n, z2), (xc - a, z1)]
        # across the whole width: above the base only the walls and lips are in the way (XZ extrudes toward -Y)
        cutters.append(cq.Workplane("XZ", origin=(0, W / 2 + 1, 0)).polyline(prof).close().extrude(W + 2).val())
        xc += SLOT_PITCH
    for wdt, ln, x_first in BASE_SLOTS:
        xc = x_first
        while xc - ln / 2 < length:
            cutters.append(_obround(xc, wdt, ln).val())
            xc += BASE_SLOT_PITCH
    if cutters:
        ch = ch.cut(cq.Workplane().add(cq.Compound.makeCompound(cutters)))
    cover = _extrude(COVER_HALF, 0.0, length)
    return cq.Workplane().add(cq.Compound.makeCompound([ch.val(), cover.val()]))


def drawing(slot_start: float = SLOT_FIRST) -> cq.Workplane:
    return cut(LENGTH, slot_start)


def build(source: str = "auto", slot_start: float = SLOT_FIRST):
    return L.choose(HERE, lambda: drawing(slot_start), source)


if __name__ == "__main__":
    wp, used = build("drawing")
    print(used, [round(x, 2) for x in L.bbox_dims(wp)])
