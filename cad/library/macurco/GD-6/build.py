"""Macurco GD-6: fixed combustible gas detector (catalytic, set to hydrogen), 4-20 mA and two relays.

Part frame (part.yaml `frame`): origin at the center of the detector's mounting face (the back plate
that becomes the cover of a 4 in. square (4S) electrical box), +Z out of the wall into the room, +Y
up. Macurco publishes no dimensioned drawing and no CAD: the envelope is the manual's size line
(4 1/2 x 4 x 2 1/8 in.), the back plate is a 4S box cover (4.06 in. square), and the front details
(display window, TEST button, vent grille, side and bottom vents) are read from the manual's photos
(low confidence, flagged in part.yaml). OX-6 (macurco/OX-6) uses the same housing.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

IN = 25.4
W, H, D = 4.0 * IN, 4.5 * IN, 2.125 * IN     # manual: Size 4 1/2 x 4 x 2 1/8 in. (taller side vertical, photos)
PLATE = 4.06 * IN                            # 4S flat cover footprint (Raco listing, 4.06 in. square)
PLATE_T = 1.6                                # estimate (16 ga cover plate)
R_FRONT = 5.0                                # photo: rounded front edges (low)
BOX_SCREWS = [(-45.2, 45.2), (45.2, -45.2)]  # estimate: 4S box cover screws on a diagonal (low)
WIN = (80.0, 60.0, 21.0)                     # photo: dark display window w, h, center y (low)
TEST_BTN = (10.0, -3.0)                      # photo: TEST button dia, center y (low)
GRILLE_Y, GRILLE_N = -36.0, 7                # photo: vent slots under the window (low)

DATUMS = {
    "box_cover_face": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0),
                       "note": "seats on the front rim of a 4 in. square (4S) box, 2 1/8 in. deep, supplied by the contractor"},
    "box_wall_face": {"origin": (0.0, 0.0, -2.125 * 25.4), "normal": (0.0, 0.0, -1.0),
                      "note": "wall face if the 4S box is surface-mounted; flush box: wall at box_cover_face; "
                              "the box's own wall screws depend on the box chosen (not in the BOM)"},
    "box_cover_screws": {"points": [(x, y, 0.0) for x, y in BOX_SCREWS], "screw": "#8-32 (box)", "axis": (0.0, 0.0, 1.0),
                         "note": "4S pattern estimate; confirm on the box drawing"},
    "front_face": {"origin": (0.0, 0.0, D), "normal": (0.0, 0.0, 1.0)},
    "sensor_vent": {"origin": (0.0, GRILLE_Y, D), "normal": (0.0, 0.0, 1.0), "note": "keep unobstructed; gas enters here"},
}


def drawing() -> cq.Workplane:
    plate = L.box(-PLATE / 2, PLATE / 2, -PLATE / 2, PLATE / 2, 0.0, PLATE_T)
    for x, y in BOX_SCREWS:
        plate = plate.cut(L.cyl(2.4, -1, PLATE_T + 1, x, y))
    body = (cq.Workplane("XY").rect(W, H).extrude(D - PLATE_T).translate((0, 0, PLATE_T))
            .faces(">Z").edges().fillet(R_FRONT))
    ww, wh, wy = WIN
    window = L.box(-ww / 2, ww / 2, wy - wh / 2, wy + wh / 2, D - 0.6, D - 0.2)
    body = body.cut(L.box(-ww / 2, ww / 2, wy - wh / 2, wy + wh / 2, D - 0.6, D + 1)).union(window)
    body = body.cut(L.cyl(TEST_BTN[0] / 2, D - 1.5, D + 1, 0.0, TEST_BTN[1]))
    body = body.union(L.cyl(TEST_BTN[0] / 2 - 0.8, D - 1.5, D - 0.3, 0.0, TEST_BTN[1]))
    for i in range(GRILLE_N):
        y = GRILLE_Y + (i - (GRILLE_N - 1) / 2) * 3.4
        body = body.cut(L.box(-11, 11, y - 0.9, y + 0.9, D - 3, D + 1))
    for sx in (-1, 1):  # side vents, five per side (photo)
        for i in range(5):
            y = -40 + i * 18.0
            body = body.cut(L.box(sx * W / 2 - 1.5 * (sx > 0) - 1 * (sx < 0), sx * W / 2 + 1.5 * (sx < 0) + 1 * (sx > 0),
                                  y - 1.2, y + 1.2, PLATE_T + 20, D - 10))
    for i in range(5):  # bottom vents (photo)
        x = -36 + i * 18.0
        body = body.cut(L.box(x - 1.2, x + 1.2, -H / 2 - 1, -H / 2 + 1.5, PLATE_T + 20, D - 10))
    return plate.union(body).clean()


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    print(used, [round(x, 2) for x in L.bbox_dims(wp)])
