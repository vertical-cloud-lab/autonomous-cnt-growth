"""AutomationDirect (Saginaw) SCE-30P24: subpanel for 30 x 24 in. enclosures, 27 x 21 in. nominal,
11 gauge carbon steel, white powder coat.

Part frame: origin at the center of the subpanel's front (mounting) face; X right, Y up, Z toward the
door. Reconstruction: plate and rear flanges measured on Saginaw's STEP (531.8 x 684.2 mm, flanges to
22.2 mm behind the face) with 11 gauge (3.04 mm) plate; four mounting holes on the enclosure's
19.25 x 25.25 in. stud pattern (enclosure drawing SCE-30H2408LP).
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

W, H = 531.8, 684.2          # measured on Saginaw's STEP (nominal 21 x 27 in.)
T = 3.04                     # 11 gauge
FLANGE = 22.23               # depth behind the face, Saginaw STEP
STUD_X, STUD_Y = 19.25 * 25.4, 25.25 * 25.4   # enclosure drawing: stud pattern
HOLE_D = 8.0                 # clearance for 1/4-20 collar studs (estimate)

DATUMS = {
    "front_face": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, 1.0), "note": "rails, duct and the battery shelf mount here"},
    "stud_holes": {"points": [(sx * STUD_X / 2, sy * STUD_Y / 2, 0.0) for sx in (-1, 1) for sy in (-1, 1)],
                   "normal": (0.0, 0.0, -1.0), "note": "onto the enclosure's collar studs"},
}


def drawing() -> cq.Workplane:
    plate = L.box(-W / 2, W / 2, -H / 2, H / 2, -T, 0.0)
    for sx in (-1, 1):  # flanges bent back on the long sides
        x0, x1 = sorted((sx * W / 2, sx * (W / 2 - T)))
        plate = plate.union(L.box(x0, x1, -H / 2, H / 2, -FLANGE, 0.0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            plate = plate.cut(L.cyl(HOLE_D / 2, -T - 1, 1, sx * STUD_X / 2, sy * STUD_Y / 2))
    return plate


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    print(used, [round(x, 2) for x in L.bbox_dims(wp)])
