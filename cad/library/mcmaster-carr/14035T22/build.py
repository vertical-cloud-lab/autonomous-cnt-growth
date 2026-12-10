"""McMaster-Carr 14035T22: blank NFPA 704 diamond sign, 11 x 11 in., 0.1 in. fiberglass, 4 x 7/32 in. holes.

Lab-door placard. Part frame (part.yaml `frame`, wall-device convention): origin on the wall at the
center of the sign's back face; +Z out of the wall; +Y up; +X to the right facing the sign. The
11 x 11 in. is taken as the vertex-to-vertex extent of the diamond (McMaster table); hole positions
are not in the readable text and are estimates near the four vertices. The quadrant boundaries are
scored 0.2 mm deep so a render can color the blue, red, yellow and white fields.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

IN = 25.4
SPAN = 11 * IN            # 279.4 vertex to vertex (McMaster table, read as the diamond's extent)
T = 0.1 * IN              # 2.54 fiberglass (McMaster table)
D_HOLE = 7 / 32 * IN      # 5.56 (McMaster table)
HOLE_R = SPAN / 2 - 22.0  # holes 22 mm in from each vertex along the axes (estimate)
HOLES = [(0.0, HOLE_R), (HOLE_R, 0.0), (0.0, -HOLE_R), (-HOLE_R, 0.0)]

DATUMS = {
    "wall_face": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0)},
    "front_face": {"origin": (0.0, 0.0, T), "normal": (0.0, 0.0, 1.0)},
    "mounting_holes": {"points": [(x, y, 0.0) for x, y in HOLES], "diameter": D_HOLE, "axis": (0.0, 0.0, 1.0),
                       "screw": "#10 or M5 (not included); positions estimated"},
}


def drawing() -> cq.Workplane:
    s = SPAN / 2
    v = cq.Workplane("XY").polyline([(0, s), (s, 0), (0, -s), (-s, 0)]).close().extrude(T)
    for x, y in HOLES:
        v = v.cut(L.cyl(D_HOLE / 2, -1, T + 1, x, y))
    q = s / 2  # the four 704 fields meet on two lines through the center, edge midpoint to edge midpoint
    for a, b in (((-q, q), (q, -q)), ((-q, -q), (q, q))):
        (x0, y0), (x1, y1) = a, b
        ln = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
        ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
        groove = (cq.Workplane("XY").rect(ln, 1.0).extrude(0.4).translate((0, 0, T - 0.2))
                  .rotate((0, 0, 0), (0, 0, 1), ang).translate(((x0 + x1) / 2, (y0 + y1) / 2, 0)))
        v = v.cut(groove)
    return v.clean()


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    print(used, [round(x, 2) for x in L.bbox_dims(wp)])
