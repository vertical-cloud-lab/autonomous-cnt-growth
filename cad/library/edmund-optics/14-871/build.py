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

W, L_ALL, L_HOUSING, W_MID, FFD = 29.35, 38.2, 29.75, 27.6, 17.526   # STEP: square cover ends at 29.75
BOSS_L = 7.5                                    # C-Mount thread depth
Z_BAND = (-13.25, -21.8)                        # STEP: 27.6 square waist between these
CONN_A = (-4.4, 14.5, -W / 2, W / 2, -31.5, -L_HOUSING)          # STEP: rear step, full height
CONN_B = (-4.2, 14.3, -11.5, 9.8, -33.2, -31.5)                  # STEP: connector flange
CONN_C = (-3.4, 13.3, -11.0, 5.5, -L_ALL, -33.2)                 # STEP: connector housing to 38.2 (drafted; mean)

DATUMS = {
    "front_face": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, 1.0), "thread": "C-Mount 1-32 UNS-2B female",
                   "note": "lens cmount_flange seats here"},
    "sensor_plane": {"origin": (0.0, 0.0, -FFD), "normal": (0.0, 0.0, 1.0), "note": "Sony IMX265, 1/1.8 in., 2064 x 1544, 3.45 um"},
    "m3_top": {"origin": (0.0, W / 2, -13.0), "normal": (0.0, 1.0, 0.0), "thread": "M3 x 3.7, two holes at x = +/-10"},
    "m3_bottom": {"origin": (0.0, -W / 2, -13.0), "normal": (0.0, -1.0, 0.0), "thread": "M3 x 3.7, two holes at x = +/-10"},
    "usb": {"origin": (5.0, -2.8, -L_ALL), "normal": (0.0, 0.0, -1.0), "connector": "USB 3.1 Gen 1 Micro-B, M2 screw locks 18 apart"},
}


def drawing():
    """Envelope read off Allied Vision's own STEP (large-filter front housing + USB180 cover), solid inside."""
    body = L.box(-W / 2, W / 2, -W / 2, W / 2, -L_HOUSING, 0.0)               # square front from the lens face
    band = L.box(-W / 2 - 1, W / 2 + 1, -W / 2 - 1, W / 2 + 1, Z_BAND[1], Z_BAND[0])
    band = band.cut(L.box(-W_MID / 2, W_MID / 2, -W_MID / 2, W_MID / 2, Z_BAND[1] - 1, Z_BAND[0] + 1))
    body = body.cut(band)                                                    # waist where housing meets cover
    body = body.cut(L.cyl(25.4 / 2, -BOSS_L, 0.1))                           # C-Mount 1-32 UNS-2B (major dia)
    body = body.cut(L.cyl(11.0, -BOSS_L - 1.0, -BOSS_L + 0.1))               # sensor window (large filter)
    for x in (-12.0, 12.0):
        for y in (-12.0, 12.0):
            body = body.cut(L.cyl(1.0, -2.6, 0.1, x, y))                     # M2 x 2.6 on the 24 square, front face
    for sy in (-1, 1):
        for x in (-10.0, 10.0):
            body = body.cut(cq.Workplane("XZ").circle(1.25).extrude(-3.7 * sy).translate((x, sy * (W / 2 + 0.01), -13.0)))
    rear = L.box(*CONN_A).union(L.box(*CONN_B)).union(L.box(*CONN_C))                              # USB Micro-B housing, off center
    return body.union(rear)


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
