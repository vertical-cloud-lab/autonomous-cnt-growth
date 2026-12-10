"""Thorlabs PDA100A2: amplified Si detector, 340-1100 nm, 100 mm2 (9.8 mm dia), switchable gain.

Part frame (same as Thorlabs' STEP): +Z out of the front face toward the light; origin on the detector
axis 0.33 behind the front of the SM1 boss; +Y up (BNC and power connector on top). From Thorlabs
drawing TTN134694: housing 49.9 W x 59.3 H x 20.3 D, 52.5 / 70.9 / 22.5 over switches, connectors and
the boss; detector 25.0 from the right side and 24.9 above the bottom; SM05 internal and SM1 external
front threads; 8-32 and M4 taps underneath on the detector axis.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import libcad as L  # noqa: E402

X0, X1, Y0, Y1, Z0, Z1 = -24.9, 25.0, -25.0, 34.3, -22.17, -1.87
BOSS_D, BOSS_FRONT, DET_D = 26.3, 0.33, 9.8
DATUMS = {"detector": {"origin": (0.0, 0.0, BOSS_FRONT - 3.3), "normal": (0.0, 0.0, 1.0), "diameter": DET_D},
          "front_thread": {"origin": (0.0, 0.0, BOSS_FRONT), "normal": (0.0, 0.0, 1.0), "thread": "SM05 internal, SM1 external"},
          "post_tap": {"origin": (0.0, Y0, -12.8), "normal": (0.0, -1.0, 0.0), "thread": "8-32 (and M4 beside it)"}}


def drawing():
    body = L.box(X0, X1, Y0, Y1, Z0, Z1)
    boss = L.ring(BOSS_D / 2, 13.97 / 2, Z1, BOSS_FRONT)                  # SM1 male boss with SM05 female bore
    switches = L.box(-27.48, X0, -10.0, 20.0, -16.0, -6.0)                # gain switch and power switch side
    bnc = L.cyl(4.75, 0.0, 11.6).rotate((0, 0, 0), (1, 0, 0), -90).translate((-9.0, Y1, -11.0))
    pwr = L.cyl(4.0, 0.0, 8.0).rotate((0, 0, 0), (1, 0, 0), -90).translate((10.0, Y1, -11.0))
    return body.union(boss).union(switches).union(bnc).union(pwr).cut(L.cyl(DET_D / 2, -3.0, BOSS_FRONT + 1))


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
