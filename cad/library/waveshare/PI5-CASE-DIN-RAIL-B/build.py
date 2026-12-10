"""Waveshare PI5-CASE-DIN-RAIL-B: ABS DIN-rail (TS35) case for a Raspberry Pi 5 with room for one HAT,
4 modules wide.

Part frame: DIN-rail library frame (X along the rail, Y up, Z out of the panel; origin on the rail
centerline at the rail's front face). Reconstruction from Waveshare's dimension image on the product
page (71 wide, 90 high, 62 deep, 48.3 to the shoulders). The 45 mm front section is the usual modular
DIN front (not dimensioned by Waveshare) and the rail centerline is taken at mid-height. Waveshare
publishes no CAD for this case (2026-12-10).
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

W, H, D, D_SHOULDER = 71.0, 90.0, 62.0, 48.3   # Waveshare dimension image
H_FRONT = 45.0                                # modular DIN front height (estimate)
VENT = (2.0, 16.0, 7)                         # slot width, length, count on each side face (photo, low)

DATUMS = {
    "rail_seat": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0), "note": "rail centerline at mid-height (medium)"},
    "left_side": {"origin": (-W / 2, 0.0, 0.0), "normal": (-1.0, 0.0, 0.0)},
    "right_side": {"origin": (W / 2, 0.0, 0.0), "normal": (1.0, 0.0, 0.0)},
    "front": {"origin": (0.0, 0.0, D), "normal": (0.0, 0.0, 1.0), "note": "clear cover over the Pi's LEDs"},
}


def drawing() -> cq.Workplane:
    body = L.box(-W / 2, W / 2, -H / 2, H / 2, 0.0, D_SHOULDER)
    body = body.union(L.box(-W / 2, W / 2, -H_FRONT / 2, H_FRONT / 2, D_SHOULDER, D))
    body = body.cut(L.box(-W, W, -17.6, 17.6, -1.0, 0.8))          # rail flange relief behind the seat
    for s in (-1, 1):
        for i in range(VENT[2]):
            z = 8.0 + i * 4.5
            body = body.cut(L.box(s * W / 2 - 1.0, s * W / 2 + 1.0, H / 2 - 30.0 - VENT[1], H / 2 - 30.0, z, z + VENT[0]))
    return body


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    print(used, [round(x, 2) for x in L.bbox_dims(wp)])
