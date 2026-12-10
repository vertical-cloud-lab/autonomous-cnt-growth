"""Labconco 3924401: 3 ft canopy (thimble) exhaust connection, 6 in. duct collar, for the XPert Nano 3887320.

Part frame (part.yaml `frame`): identical to labconco/3887320's (origin on the stand top at the
middle of the enclosure's back face bottom edge; +Z up; +Y toward the operator; +X = Y x Z), so it is
placed at identity on the enclosure. Only the collar is dimensioned (manual Figure B-2: 153.9 ID,
104.9 above the enclosure top, centerline 297.2 from the back, about centered); the canopy skirt and
the wall thickness are estimates (low).
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

Z_TOP = 971.6            # enclosure top (labconco/3887320, Figure B-1)
COLLAR_H = 104.9         # collar top above the enclosure top (Figure B-2); overall 1076.5
D_ID = 153.9             # collar ID (Figure B-2), accepts 6 in. nominal duct
WALL = 1.2               # estimate
Y_AXIS = 297.2           # from the enclosure back face (Figure B-2)
SKIRT_D, SKIRT_H = 260.0, 40.0   # canopy skirt over the filter exhaust (estimate)

DATUMS = {
    "enclosure_top": {"origin": (0.0, Y_AXIS, Z_TOP), "normal": (0.0, 0.0, -1.0), "mates": "labconco/3887320 exhaust_outlet"},
    "duct_end": {"origin": (0.0, Y_AXIS, Z_TOP + COLLAR_H), "normal": (0.0, 0.0, 1.0), "inside_diameter": D_ID,
                 "note": "6 in. nominal duct slips over or into the collar; damper and building exhaust per design/safety"},
}


def drawing() -> cq.Workplane:
    collar = L.ring(D_ID / 2 + WALL, D_ID / 2, Z_TOP + SKIRT_H - 3.0, Z_TOP + COLLAR_H)   # overlaps the skirt so they fuse
    skirt = L.revolve_profile([(D_ID / 2, Z_TOP + SKIRT_H), (SKIRT_D / 2, Z_TOP + 6.0), (SKIRT_D / 2, Z_TOP),
                               (SKIRT_D / 2 - WALL, Z_TOP), (SKIRT_D / 2 - WALL, Z_TOP + 6.0 - WALL * 0.2),
                               (D_ID / 2, Z_TOP + SKIRT_H - WALL * 1.5)])
    return collar.union(skirt).translate((0.0, Y_AXIS, 0.0)).clean()


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    bb = wp.val().BoundingBox()
    print(used, [round(x, 2) for x in L.bbox_dims(wp)], "z", round(bb.zmin, 1), round(bb.zmax, 1), "y", round(bb.ymin, 1), round(bb.ymax, 1))
