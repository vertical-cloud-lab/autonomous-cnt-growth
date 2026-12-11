"""Accuform MCHL273VA: OSHA Danger sign 'DANGER FLAMMABLE GAS NO SMOKING MATCHES OR OPEN LIGHTS', 10 x 14 in. aluminum.

Gas cabinet and lab door. Part frame (part.yaml `frame`, wall-device convention): origin on the wall
at the center of the sign's back face; +Z out of the wall; +Y up; +X to the right facing the sign.
Accuform sizes read height x width, so the sign is landscape, 14 in. wide x 10 in. high. The Airgas
listing gives rounded corners and 3/16 in. holes; the 'VA' aluminum is 0.040 in. on other Accuform
10 x 14 in. aluminum listings; hole count, positions and corner radius are estimates. Reuses the plate
builder of mcmaster-carr/7592T663.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

_P = L.load_module("mcmaster-carr/7592T663")

IN = 25.4
W, H, T = 14 * IN, 10 * IN, 0.040 * IN   # 355.6 x 254 x 1.016
D_HOLE = 3 / 16 * IN                      # 4.7625 (Airgas listing features: 3/16 in. mounting holes)
INSET = 3 / 8 * IN                        # estimate
R_CORNER = 6.35                           # estimate
HEADER_H = 0.25 * H                       # Danger header band (estimate)
HOLES = [(sx * (W / 2 - INSET), sy * (H / 2 - INSET)) for sx in (-1, 1) for sy in (-1, 1)]

DATUMS = {
    "wall_face": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0)},
    "front_face": {"origin": (0.0, 0.0, T), "normal": (0.0, 0.0, 1.0)},
    "mounting_holes": {"points": [(x, y, 0.0) for x, y in HOLES], "diameter": D_HOLE, "axis": (0.0, 0.0, 1.0),
                       "screw": "#8 or M4 (not included); positions estimated"},
}


def drawing() -> cq.Workplane:
    return _P.plate(W, H, T, HOLES, D_HOLE, R_CORNER, HEADER_H)


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    print(used, [round(x, 2) for x in L.bbox_dims(wp)])
