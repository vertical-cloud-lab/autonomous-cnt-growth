"""McMaster-Carr 2283T1: wall-mount single-cylinder rack with chain lock, for 7 to 9 1/2 in. OD cylinders.

Part frame (part.yaml `frame`, same convention as the other wall devices): origin on the wall face at
the center of the back strip; +Z out of the wall toward the cylinder; +Y up; +X to the right facing
the wall. McMaster's table gives 11 in. wide x 1 1/2 in. high x 6 in. deep, 2 x 3/8 in. mounting
holes, green painted steel, chain lock; the hole spacing, steel thickness and chain line are not in
the readable text and are estimates (flagged). Two racks per cylinder (upper and lower third).

PR 40 integration: McMaster's STEP (cached privately for checks, never committed or rendered; its terms forbid
redistribution) showed the earlier box-shaped model was wrong where it mates: the back strip is 223 mm wide,
not 279.4, the arms run straight out from it (6.8 mm thick, outer faces 111.5 mm off center) to about
z = 95 and then flare to the 279.4 mm tips, and the mounting holes are 3 in. apart. Those numbers are used
here; the overall 279.4 x 38.1 x 152.4 envelope is unchanged.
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
T = 3.2                                 # 1/8 in. steel back strap (checked on the maker's STEP)
X_ARM, T_ARM, Z_BEND = 111.54, 6.83, 95.0   # arm outer face off center, arm thickness, start of the flare (STEP)
D_HOLE = 3 / 8 * IN                     # 9.5 (McMaster table)
HOLE_X = 38.1                           # +/- from center: 3 in. apart (checked on the maker's STEP, PR 40 integration; was a 95 mm estimate)
CHAIN_Z, D_CHAIN = D - 8.0, 6.0         # chain line across the arm tips (estimate; chain is flexible)

DATUMS = {
    "wall_face": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0)},
    "mounting_holes": {"points": [(-HOLE_X, 0.0, 0.0), (HOLE_X, 0.0, 0.0)], "diameter": D_HOLE, "axis": (0.0, 0.0, 1.0),
                       "screw": "3/8 in. (M10) wall anchors, not included; 3 in. apart (maker's STEP)"},
    "cylinder_axis": {"origin": (0.0, 0.0, T + 120.65), "axis": (0.0, 1.0, 0.0),
                      "note": "axis of a 9 1/2 in. (241.3) OD cylinder touching the back strip; smaller cylinders sit closer"},
    "chain_line": {"origin": (0.0, 0.0, CHAIN_Z), "axis": (1.0, 0.0, 0.0)},
}


def _arm(sign: float) -> cq.Workplane:
    """One arm in the XZ plane: straight out from the back strip, then flared to the tip at x = +-W/2."""
    pts = [(X_ARM - T_ARM, 0.0), (X_ARM, 0.0), (X_ARM, Z_BEND), (W / 2, D), (W / 2 - T_ARM, D), (X_ARM - T_ARM, Z_BEND)]
    pts = [(sign * x, z) for x, z in pts]
    return cq.Workplane("XZ").polyline(pts).close().extrude(H / 2, both=True)


def drawing() -> cq.Workplane:
    back = L.box(-X_ARM, X_ARM, -H / 2, H / 2, 0.0, T)
    v = back.union(_arm(1.0)).union(_arm(-1.0))
    for x in (-HOLE_X, HOLE_X):
        v = v.cut(L.cyl(D_HOLE / 2, -1, T + 1, x, 0.0))
    x_in = W / 2 - T_ARM - (D - CHAIN_Z) * 0.0          # chain between the arms' inner faces near the tips
    chain = cq.Workplane("YZ").circle(D_CHAIN / 2).extrude(2 * x_in).translate((-x_in, 0.0, CHAIN_Z))
    return v.union(chain).clean()


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    print(used, [round(x, 2) for x in L.bbox_dims(wp)])
