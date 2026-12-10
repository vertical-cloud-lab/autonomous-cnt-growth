"""Kurt J. Lesker VPZL-275Q: zero-length UV fused silica viewport on a 2.75 in. (DN35-40CF) flange.

Part frame: +Z along the viewing axis from vacuum toward air; origin at the center of the
knife-edge (vacuum-side) face; the air-side face is at z = 12.7. Bolt holes start at +X.
From Lesker's product page (2026-12-10: flange OD 69.85, view area 1.40 in., window 0.125 in. HPFS
7980, 304L flange and sleeve, -100 to 200 C) and its dimensional drawing (side and face views):
window flush with the air-side face, 6 holes on the 58.7 bolt circle with leak-check slots at
90 and 270 deg. Knife edge and gasket recess follow the ConFlat 2.75 in. standard (agent-applied,
not on Lesker's drawing).
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

OD, T, BC, N_BOLT, HOLE = 69.85, 12.7, 58.72, 6, 6.6
VIEW, WIN_T, WIN_D, POCKET_D = 35.6, 3.2, 44.5, 46.4
RECESS_D, RECESS_H, KNIFE_D, KNIFE_H = 48.4, 1.0, 41.9, 0.25  # ConFlat 2.75 in. (standard, agent-applied)
JOINT_GAP = 0.55   # seal face to seal face, hand-tight: knife edges just touch an uncompressed 2.03 gasket

DATUMS = {
    "seal_face": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0), "bolt_circle": BC, "bolts": "6 x 1/4-28 (thru holes 6.6)",
                  "gasket": "kurt-j-lesker/VZCUA38", "note": "knife edge in a 48.4 recess"},
    "air_face": {"origin": (0.0, 0.0, T), "normal": (0.0, 0.0, 1.0)},
    "window_outer": {"origin": (0.0, 0.0, T), "normal": (0.0, 0.0, 1.0), "clear_aperture": VIEW},
    "window_inner": {"origin": (0.0, 0.0, T - WIN_T), "normal": (0.0, 0.0, -1.0)},
}


def drawing():
    fl = L.cyl(OD / 2, 0.0, T)
    fl = fl.cut(L.cyl(VIEW / 2, -1.0, T + 1.0))                                     # view bore
    fl = fl.cut(L.cyl(POCKET_D / 2, T - WIN_T - 0.8, T + 1.0))                      # window pocket and sleeve
    fl = fl.cut(L.cyl(RECESS_D / 2, -1.0, RECESS_H))                                 # gasket recess
    knife = L.revolve_profile([(KNIFE_D / 2, RECESS_H), (KNIFE_D / 2 + 1.0, RECESS_H), (KNIFE_D / 2, RECESS_H - KNIFE_H)])
    fl = fl.union(knife)
    for x, y in L.bolt_circle(N_BOLT, BC, 0.0):
        fl = fl.cut(L.cyl(HOLE / 2, -1.0, T + 1.0, x, y))
    for ang in (90.0, 270.0):                                                        # leak-check slots
        slot = L.box(-0.8, 0.8, RECESS_D / 2 - 0.5, OD / 2 + 1.0, -0.1, 0.8).rotate((0, 0, 0), (0, 0, 1), ang - 90.0)
        fl = fl.cut(slot)
    win = L.cyl(WIN_D / 2, T - WIN_T, T)
    return fl.union(win)


def window():
    """The fused-silica disc alone (for transparent rendering)."""
    return L.cyl(WIN_D / 2, T - WIN_T, T)


def flange():
    return drawing().cut(L.cyl(WIN_D / 2 + 0.01, T - WIN_T, T + 0.01)).union(L.ring(POCKET_D / 2, WIN_D / 2, T - WIN_T, T))


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
