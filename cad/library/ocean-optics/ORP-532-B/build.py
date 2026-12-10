"""Ocean Optics ORP-532-B Raman probe with the ORP-LWD-47 long-working-distance lens barrel.

Part frame: +Z along the probe axis toward the sample; origin at the front of the 3/8 in. shaft; the
body is behind. From Ocean's Raman probe product sheet: body 2.25 x 0.96 x 0.58 in. (57.2 x 24.4 x 14.7),
shaft 3/8 in. dia x 2 in. (9.5 x 50.8), 316 SS; ORP-LWD-47 accessory sheet: working distance 47 mm,
NA 0.20, 0-125 C. The LWD barrel's own size is not published: drawn 12.7 dia x 25 over the shaft end
(agent-assumed), so the focus sits 47 mm beyond its front face.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import libcad as L  # noqa: E402

BODY = (57.2, 24.4, 14.7)
SHAFT_D, SHAFT_L, BARREL_D, BARREL_L, BARREL_OVER, WD = 9.53, 50.8, 12.7, 25.0, 15.0, 47.0
Z_BARREL_FRONT = BARREL_L - BARREL_OVER
DATUMS = {"focus": {"origin": (0.0, 0.0, Z_BARREL_FRONT + WD), "normal": (0.0, 0.0, 1.0), "note": "WD 47 from the LWD barrel"},
          "shaft": {"origin": (0.0, 0.0, -SHAFT_L), "normal": (0.0, 0.0, 1.0), "diameter": SHAFT_D}}


def drawing(lwd: bool = True):
    body = L.box(-BODY[1] / 2, BODY[1] / 2, -BODY[2] / 2, BODY[2] / 2, -SHAFT_L - BODY[0], -SHAFT_L)
    shaft = L.cyl(SHAFT_D / 2, -SHAFT_L, 0.0)
    out = body.union(shaft)
    if lwd:
        out = out.union(L.ring(BARREL_D / 2, SHAFT_D / 2, -BARREL_OVER, Z_BARREL_FRONT)).union(L.cyl(BARREL_D / 2, 0.0, Z_BARREL_FRONT))
    return out


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
