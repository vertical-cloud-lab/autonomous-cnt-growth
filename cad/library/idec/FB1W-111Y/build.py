"""IDEC FB1W-111Y: one-hole yellow control box (76 type) for a 22 mm operator such as the XW1E E-stop.

Part frame (part.yaml `frame`): origin at the center of the rear (wall) face, +Z out of the wall
toward the operator, +Y up. Reconstruction from IDEC's FB series datasheet (External, Internal and
Back dimensions): 76 x 76 x 59.5 mm, ø22.3 hole centered in the 3 mm cover, 2 x ø21.3 side knockouts
centered 18 mm off the wall, ø14 rear knockout, 2 x ø4.6 front-mounting holes on a 62 x 41 diagonal,
4 x M4 rear tapped holes. Corner radius, wall thickness and the hole positions read off the drawing
image are flagged in part.yaml. No IDEC CAD reachable (idec.com returned a captcha).
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

W = H = 76.0           # IDEC drawing
D = 59.5               # IDEC drawing (wall face to cover front)
COVER_T = 3.0          # IDEC internal dimensions (switch and pilot device mounting area thickness 3)
BASE_T = 2.0           # IDEC internal dimensions (2)
WALL_T = 2.5           # estimate: (76 - inside width) / 2 is not dimensioned
R_CORNER = 6.0         # scaled from the drawing (low)
D_HOLE = 22.3          # IDEC drawing
D_KO_SIDE, KO_SIDE_Z = 21.3, 18.0   # IDEC drawing: 2-ø21.3 knockouts, centers 18 from the base
D_KO_REAR, KO_REAR_XY = 14.0, (17.0, 19.0)   # ø14 knockout; position scaled (low)
FRONT_HOLES = [(-31.0, 20.5), (31.0, -20.5)]  # 2-ø4.6, 62 apart in X, 41 in Y (drawing; diagonal reading medium)
D_FRONT_HOLE = 4.6
REAR_M4 = [(-32.0, 29.5), (32.0, 29.5), (-32.0, -29.5), (32.0, -29.5)]  # scaled from the back view (low)
COVER_SCREWS = [(-31.0, -31.0), (31.0, -31.0), (-31.0, 31.0), (31.0, 31.0)]  # scaled from the front view (low)

DATUMS = {
    "wall_face": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0)},
    "estop_hole": {"origin": (0.0, 0.0, D), "normal": (0.0, 0.0, 1.0), "diameter": D_HOLE,
                   "panel_thickness": COVER_T, "mates": "idec/XW1E-BV402M-R panel_front"},
    "front_mount_holes": {"points": [(x, y, 0.0) for x, y in FRONT_HOLES], "diameter": D_FRONT_HOLE,
                          "axis": (0.0, 0.0, 1.0), "screw": "M4 (not included)"},
    "rear_m4_tapped": {"points": [(x, y, 0.0) for x, y in REAR_M4], "thread": "M4", "depth": 10.0, "axis": (0.0, 0.0, 1.0)},
    "side_knockouts": {"points": [(0.0, H / 2, KO_SIDE_Z), (0.0, -H / 2, KO_SIDE_Z)], "diameter": D_KO_SIDE,
                       "note": "M20 gland; which pair of opposite walls is a reading of the drawing (medium)"},
}


def drawing() -> cq.Workplane:
    outer = cq.Workplane("XY").rect(W, H).extrude(D).edges("|Z").fillet(R_CORNER)
    inner = (cq.Workplane("XY").rect(W - 2 * WALL_T, H - 2 * WALL_T).extrude(D - COVER_T - BASE_T)
             .edges("|Z").fillet(R_CORNER - WALL_T).translate((0, 0, BASE_T)))
    body = outer.cut(inner)
    body = body.cut(L.cyl(D_HOLE / 2, D - COVER_T - 1, D + 1))
    for sgn in (1, -1):
        ko = cq.Workplane("XZ").circle(D_KO_SIDE / 2).extrude(WALL_T + 2).translate((0, sgn * (H / 2 + 1), KO_SIDE_Z))
        if sgn < 0:
            ko = ko.translate((0, WALL_T + 2, 0))
        body = body.cut(ko)
    body = body.cut(L.cyl(D_KO_REAR / 2, -1, BASE_T + 1, *KO_REAR_XY))
    for x, y in FRONT_HOLES:
        body = body.cut(L.cyl(D_FRONT_HOLE / 2, -1, BASE_T + 1, x, y))
    for x, y in REAR_M4:  # bosses carry the M4 rear tapped holes, drawn as 3.3 mm tap drill, 10 deep
        body = body.union(L.cyl(4.0, BASE_T, 10.0, x * 0.97, y * 0.97)).cut(L.cyl(1.65, -1, 10.0, x, y))
    for x, y in COVER_SCREWS:  # cover screw heads, flush recesses on the front
        body = body.cut(L.cyl(3.5, D - 0.8, D + 1, x, y))
    return body.clean()


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    print(used, [round(x, 2) for x in L.bbox_dims(wp)])
