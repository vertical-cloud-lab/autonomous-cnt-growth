"""McMaster-Carr 2283T1: wall-mount single-cylinder rack with chain lock, for 7 to 9 1/2 in. OD cylinders.

Part frame (part.yaml `frame`, same convention as the other wall devices): origin on the wall face at
the center of the back strip; +Z out of the wall toward the cylinder; +Y up; +X to the right facing
the wall. McMaster's table gives 11 in. wide x 1 1/2 in. high x 6 in. deep, 2 x 3/8 in. mounting
holes, green painted steel, chain lock; the hole spacing, steel thickness and chain line are not in
the readable text and are estimates (flagged). McMaster CAD is not used (its terms forbid
redistribution); this is a table-dimension model. Two racks per cylinder (upper and lower third).
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

IN = 25.4
W, H, D = 11 * IN, 1.5 * IN, 6 * IN     # 279.4 x 38.1 x 152.4 (McMaster table)
T = 3.2                                 # 1/8 in. steel strap (estimate)
D_HOLE = 3 / 8 * IN                     # 9.5 (McMaster table)
HOLE_X = 95.0                           # +/- from center (estimate; drawing is on the JS-only page)
CHAIN_Z, D_CHAIN = D - 8.0, 6.0         # chain line across the arm tips (estimate; chain is flexible)

DATUMS = {
    "wall_face": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0)},
    "mounting_holes": {"points": [(-HOLE_X, 0.0, 0.0), (HOLE_X, 0.0, 0.0)], "diameter": D_HOLE, "axis": (0.0, 0.0, 1.0),
                       "screw": "3/8 in. (M10) wall anchors, not included; spacing estimated"},
    "cylinder_axis": {"origin": (0.0, 0.0, T + 120.65), "axis": (0.0, 1.0, 0.0),
                      "note": "axis of a 9 1/2 in. (241.3) OD cylinder touching the back strip; smaller cylinders sit closer"},
    "chain_line": {"origin": (0.0, 0.0, CHAIN_Z), "axis": (1.0, 0.0, 0.0)},
}


def drawing() -> cq.Workplane:
    back = L.box(-W / 2, W / 2, -H / 2, H / 2, 0.0, T)
    arms = L.box(-W / 2, -W / 2 + T, -H / 2, H / 2, 0.0, D).union(L.box(W / 2 - T, W / 2, -H / 2, H / 2, 0.0, D))
    v = back.union(arms)
    for x in (-HOLE_X, HOLE_X):
        v = v.cut(L.cyl(D_HOLE / 2, -1, T + 1, x, 0.0))
    chain = cq.Workplane("YZ").circle(D_CHAIN / 2).extrude(W - 2 * T).translate((-W / 2 + T, 0.0, CHAIN_Z))
    return v.union(chain).clean()


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    print(used, [round(x, 2) for x in L.bbox_dims(wp)])
