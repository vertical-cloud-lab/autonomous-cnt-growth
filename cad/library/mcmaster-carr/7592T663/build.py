"""McMaster-Carr 7592T663: OSHA 'Danger - Hydrogen' sign, 10 in. wide x 7 in. high, 0.04 in. aluminum, 4 x 3/16 in. holes.

Gas cabinet and lab door. Part frame (part.yaml `frame`, wall-device convention): origin on the wall
at the center of the sign's back face; +Z out of the wall; +Y up; +X to the right facing the sign.
Hole positions and corner radius are not in the readable text (estimates). The Danger header band
is scored 0.1 mm deep so a render can color it.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

IN = 25.4
W, H, T = 10 * IN, 7 * IN, 0.04 * IN   # 254 x 177.8 x 1.016 (McMaster table)
D_HOLE = 3 / 16 * IN                    # 4.76 (McMaster table)
INSET = 3 / 8 * IN                      # hole centers 9.5 in from each edge (estimate)
R_CORNER = 6.35                         # estimate
HEADER_H = 0.28 * H                     # Danger header band height (estimate)
HOLES = [(sx * (W / 2 - INSET), sy * (H / 2 - INSET)) for sx in (-1, 1) for sy in (-1, 1)]

DATUMS = {
    "wall_face": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0)},
    "front_face": {"origin": (0.0, 0.0, T), "normal": (0.0, 0.0, 1.0)},
    "mounting_holes": {"points": [(x, y, 0.0) for x, y in HOLES], "diameter": D_HOLE, "axis": (0.0, 0.0, 1.0),
                       "screw": "#8 or M4 (not included); positions estimated"},
}


def plate(w: float, h: float, t: float, holes, d_hole: float, r: float, header_h: float) -> cq.Workplane:
    v = cq.Workplane("XY").rect(w, h).extrude(t).edges("|Z").fillet(r)
    for x, y in holes:
        v = v.cut(L.cyl(d_hole / 2, -1, t + 1, x, y))
    y_line = h / 2 - header_h
    return v.cut(L.box(-w / 2 + 3, w / 2 - 3, y_line - 0.4, y_line + 0.4, t - 0.1, t + 1)).clean()


def drawing() -> cq.Workplane:
    return plate(W, H, T, HOLES, D_HOLE, R_CORNER, HEADER_H)


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    print(used, [round(x, 2) for x in L.bbox_dims(wp)])
