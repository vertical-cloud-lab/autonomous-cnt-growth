"""Labconco 3887320: 3 ft XPert Nano Enclosure (built-in blower, ULPA exhaust filter, no ionizer, 115 V).

CNT-handling enclosure, ducted to building exhaust through the 3924401 canopy connection. Part frame
(part.yaml `frame`): origin on the bench (base stand) top at the middle of the back face's bottom
edge; +Z up; +Y out through the front (toward the operator); +X = Y x Z, which is the operator's LEFT
when facing the sash (right-handed, same convention as matheson/1179F). Dimensioned in the manual
(Part 3881800 Rev. J, Appendix B, Figures B-1 and B-2): exterior 908.1 W x 739.9 D x 971.6 H,
interior 881.6 x 593.9 x 574.8, sash opening 238.3 high, exhaust centerline 297.2 from the back,
about centered left-right. The vertical and front-back placement of the interior (work-surface
height, rear plenum depth) and the top housing split are estimates (flagged).
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

W, D, H = 908.1, 739.9, 971.6            # exterior (Figure B-1)
IW, ID, IH = 881.6, 593.9, 574.8          # interior (Figure B-1)
SASH = 238.3                              # work opening height (Figure B-1, 9.38 in.)
Y_EXHAUST = 297.2                         # exhaust centerline from the back face (Figure B-2)
D_EXHAUST = 153.9                         # exhaust collar ID (Figure B-2; the collar is the 3924401 canopy)
Z_FLOOR = 38.0                            # work surface above the stand top (estimate)
Y_BACK_IN = 110.0                         # rear baffle/plenum depth (estimate)
FRONT_T = D - Y_BACK_IN - ID              # 36.0 front frame and glass (follows from the estimates)

DATUMS = {
    "stand_top": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0),
                  "footprint_x": (-W / 2, W / 2), "footprint_y": (0.0, D),
                  "note": "base stand or bench required (not included); 115.7 kg"},
    "work_surface": {"origin": (0.0, Y_BACK_IN + ID / 2, Z_FLOOR), "normal": (0.0, 0.0, 1.0),
                     "size": (IW, ID), "note": "height above the stand estimated"},
    "sash_opening": {"origin": (0.0, D, Z_FLOOR + SASH / 2), "normal": (0.0, 1.0, 0.0), "width": IW, "height": SASH},
    "exhaust_outlet": {"origin": (0.0, Y_EXHAUST, H), "normal": (0.0, 0.0, 1.0), "diameter": D_EXHAUST,
                       "mates": "labconco/3924401 frame (identical frame; place at identity)"},
}


def drawing() -> cq.Workplane:
    v = L.box(-W / 2, W / 2, 0.0, D, 0.0, H)
    v = v.cut(L.box(-IW / 2, IW / 2, Y_BACK_IN, Y_BACK_IN + ID, Z_FLOOR, Z_FLOOR + IH))
    v = v.cut(L.box(-IW / 2, IW / 2, Y_BACK_IN + ID - 1, D + 1, Z_FLOOR, Z_FLOOR + SASH))   # work opening
    v = v.cut(L.box(-IW / 2 + 20, IW / 2 - 20, D - 3, D + 1, Z_FLOOR + IH + 30, H - 30))      # front panel recess on the blower housing
    v = v.cut(L.cyl(D_EXHAUST / 2, H - 20, H + 1, 0.0, Y_EXHAUST))                          # exhaust outlet
    return v.clean()


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    bb = wp.val().BoundingBox()
    print(used, [round(x, 2) for x in L.bbox_dims(wp)], "y", round(bb.ymin, 1), round(bb.ymax, 1))
