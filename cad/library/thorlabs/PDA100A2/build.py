"""Thorlabs PDA100A2: amplified Si detector, 340-1100 nm, 100 mm2 (9.8 mm dia), switchable gain.

Part frame (same as Thorlabs' STEP): +Z out of the front face toward the light; origin on the detector
axis 0.33 behind the front of the SM1 boss; +Y up (BNC and power connector on top). From Thorlabs
drawing TTN134694: housing 49.9 W x 59.3 H x 20.3 D, 52.5 / 70.9 / 22.5 over switches, connectors and
the boss; detector 25.0 from the right side and 24.9 above the bottom; SM05 internal and SM1 external
front threads; 8-32 and M4 taps underneath on the detector axis.

Issue 48: Thorlabs' STEP has the SM1 boss toward its -Z, so the earlier identity registration compared a
mirror image; part.yaml now turns the file 180 deg about Y (boss front at z = 0.33), and the envelope below
is measured from it in this frame: the housing a 46.07 x 58.93 rounded box (R5.08 corners) from z = -22.149
to -1.829, the SM1 boss 26.289 dia to 0.33 with its SM05 bore (12.878 dia, 3.94 deep), the switch panel on
+x, a 0.6 mm block on -x, two connectors on top at x = +/-7.62, and the post pad under the detector axis
with its 8-32 tap (#29 drill, 6.86 deep) at z = -12.497. Internals (boards, parts, the detector stack) are
not drawn: an envelope model.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import libcad as L  # noqa: E402

XH, Y0, Y1, Z0, Z1, R_CORNER = 23.035, -24.638, 34.29, -22.149, -1.829, 5.08   # housing (STEP, issue 48)
BOSS_D, BOSS_FRONT, DET_D = 26.289, 0.33, 9.8
SM05_D, SM05_DEPTH = 12.878, 3.937        # SM05 internal thread, modeled at the STEP's bore
PAD, PAD_Y0, TAP_Z = (-5.2, 5.2, -17.697, -7.297), -25.0, -12.497     # post pad (x0, x1, z0, z1), its face, 8-32 tap axis
TAP_D, TAP_DEPTH = 3.454, 6.86            # #29 drill (8-32)
DATUMS = {"detector": {"origin": (0.0, 0.0, BOSS_FRONT - 3.3), "normal": (0.0, 0.0, 1.0), "diameter": DET_D},
          "front_thread": {"origin": (0.0, 0.0, BOSS_FRONT), "normal": (0.0, 0.0, 1.0), "thread": "SM05 internal, SM1 external"},
          "post_tap": {"origin": (0.0, PAD_Y0, TAP_Z), "normal": (0.0, -1.0, 0.0), "thread": "8-32"}}


def drawing():
    import cadquery as cq
    body = (cq.Workplane("XY").rect(2 * XH, Y1 - Y0).extrude(Z1 - Z0).edges("|Z").fillet(R_CORNER)
            .translate((0, (Y0 + Y1) / 2, Z0)))
    boss = L.cyl(BOSS_D / 2, Z1, BOSS_FRONT).cut(L.cyl(SM05_D / 2, BOSS_FRONT - SM05_DEPTH, BOSS_FRONT + 1))
    side_px = L.box(XH - 0.5, 27.483, -17.923, 28.234, -21.734, -7.698)          # switch panel (+x)
    side_nx = L.box(-25.0, -XH + 0.5, -6.834, 6.394, -19.037, -5.958)            # block on -x
    pad = L.box(PAD[0], PAD[1], PAD_Y0, Y0 + 0.5, PAD[2], PAD[3])
    part = body.union(boss).union(side_px).union(side_nx).union(pad)
    for x in (-7.62, 7.62):                                                      # connectors on top
        flange = L.cyl(12.4968 / 2, 0.0, 34.9 - 33.655).rotate((0, 0, 0), (1, 0, 0), -90).translate((x, 33.655, -12.751))
        barrel = L.cyl(9.6012 / 2, 0.0, 45.898 - 34.9).rotate((0, 0, 0), (1, 0, 0), -90).translate((x, 34.9, -12.751))
        part = part.union(flange).union(barrel)
    tap = L.cyl(TAP_D / 2, 0.0, TAP_DEPTH).rotate((0, 0, 0), (1, 0, 0), -90).translate((0, PAD_Y0, TAP_Z))
    return part.cut(tap).cut(L.cyl(DET_D / 2, BOSS_FRONT - SM05_DEPTH - 0.6, BOSS_FRONT))


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
