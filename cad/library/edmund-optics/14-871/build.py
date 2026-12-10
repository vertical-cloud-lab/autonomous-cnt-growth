"""Allied Vision Alvium 1800 U-319m (Edmund Optics #14-871): 3.2 MP mono USB3 camera, closed housing, C-Mount.

Part frame: +Z toward the lens and object, origin on the optical axis at the front face of the round
C-Mount boss (where the lens's flange seats); the boss runs back to z = -7.5, the square housing to
z = -30.3 and the cooling fins to z = -38.2; the sensor plane is 17.526 behind the front face
(C-Mount). +Y is the top face. From Allied Vision's Alvium 1800 U-319 data sheet V1.3.0 (2024-06-13),
technical drawing: 29.35 square, 38.2 overall, 30.3 (+0.5/-0.8) housing, 27.8 across the drafted middle
band, front M2 x 2.6 (4x) on a 24 square, M3 x 3.7 (2x) on the top and bottom faces 20 apart and 13
from the front, USB screw-lock M2 x 3.3 (2x) 18 apart at the back. The boss length (7.5) and OD (28.6)
are read off Allied Vision's large-filter front-housing STEP, which the U-319 uses (Alvium STEP
assembly guide, table 1). Fin and connector shapes are agent-drawn as an envelope.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

W, L_ALL, L_HOUSING, W_MID, FFD = 29.35, 38.2, 30.3, 27.8, 17.526
BOSS_L, BOSS_R = 7.5, 14.3

DATUMS = {
    "front_face": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, 1.0), "thread": "C-Mount 1-32 UNS-2B female",
                   "note": "lens cmount_flange seats here"},
    "sensor_plane": {"origin": (0.0, 0.0, -FFD), "normal": (0.0, 0.0, 1.0), "note": "Sony IMX265, 1/1.8 in., 2064 x 1544, 3.45 um"},
    "m3_top": {"origin": (0.0, W / 2, -13.0), "normal": (0.0, 1.0, 0.0), "thread": "M3 x 3.7, two holes at x = +/-10"},
    "m3_bottom": {"origin": (0.0, -W / 2, -13.0), "normal": (0.0, -1.0, 0.0), "thread": "M3 x 3.7, two holes at x = +/-10"},
    "usb": {"origin": (0.0, 0.0, -L_ALL), "normal": (0.0, 0.0, -1.0), "connector": "USB 3.1 Gen 1 Micro-B, M2 screw locks 18 apart"},
}


def drawing():
    boss = L.ring(BOSS_R, 25.4 / 2, -BOSS_L, 0.0)                         # C-Mount 1-32 UNS-2B (major dia)
    body = L.box(-W / 2, W / 2, -W / 2, W / 2, -L_HOUSING, -BOSS_L)
    body = body.cut(L.box(W_MID / 2, W / 2 + 1, -W / 2 - 1, W / 2 + 1, -26.3, -12.0))      # drafted band, +X
    body = body.cut(L.box(-W / 2 - 1, -W_MID / 2, -W / 2 - 1, W / 2 + 1, -26.3, -12.0))    # and -X
    body = body.cut(L.cyl(11.0, -BOSS_L - 1.0, -BOSS_L + 0.1))                # sensor window (large filter)
    for x in (-12.0, 12.0):
        for y in (-12.0, 12.0):
            body = body.cut(L.cyl(1.0, -BOSS_L - 2.6, -BOSS_L + 0.1, x, y))   # M2 x 2.6 on the 24 square
    for sy in (-1, 1):
        for x in (-10.0, 10.0):
            body = body.cut(cq.Workplane("XZ").circle(1.25).extrude(-3.7 * sy).translate((x, sy * (W / 2 + 0.01), -13.0)))
    fins = L.box(-11.0, 11.0, -12.5, 12.5, -L_ALL, -L_HOUSING)            # connectors and fins (envelope)
    for x in (-9.0, -5.0, -1.0):
        fins = fins.cut(L.box(x, x + 2.0, -12.6, 12.6, -L_ALL - 1, -L_HOUSING - 1.5))
    return boss.union(body).union(fins)


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
