"""Power-Sonic PS-1270 F2: 12 V 7 Ah VRLA/AGM battery with 0.250 in. (F2) quick-connect tabs.

Two in series back up the 24 V safety supply (DRC-100B). Part frame (part.yaml `frame`): origin at
the center of the case bottom; +Z up; +X along the length; +Y across the width toward the terminal
edge. Datasheet (rev. 1.6, 2025-10-29): L 151.0, W 65.0, H 94.0, height over terminals 100.0
(+/-2 mm); F2 tab 6.35 wide x 0.8 thick. The terminal positions on the lid and the lid step are
read from the product photo (low).
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

LEN, WID, HGT, TH = 151.0, 65.0, 94.0, 100.0   # datasheet
TAB_W, TAB_T = 6.35, 0.8                        # F2 FASTON tab (datasheet)
TERM_X, TERM_Y = 151.0 / 2 - 12.0, 65.0 / 2 - 10.0   # photo reading (low); + at +X (low)
LID_Z = HGT - 6.0                                # lid step (photo, low)

DATUMS = {
    "bottom_face": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0),
                    "note": "rests on a shelf or bracket with a hold-down strap (not DIN-rail); 1.97 kg"},
    "terminal_pos": {"origin": (TERM_X, TERM_Y, TH), "axis": (0.0, 0.0, 1.0), "tab": "0.250 x 0.032 in. FASTON",
                     "note": "position and polarity side from the photo (low)"},
    "terminal_neg": {"origin": (-TERM_X, TERM_Y, TH), "axis": (0.0, 0.0, 1.0), "tab": "0.250 x 0.032 in. FASTON"},
}


def drawing() -> cq.Workplane:
    case = L.box(-LEN / 2, LEN / 2, -WID / 2, WID / 2, 0.0, LID_Z)
    lid = L.box(-LEN / 2 + 1.0, LEN / 2 - 1.0, -WID / 2 + 1.0, WID / 2 - 1.0, LID_Z, HGT)
    v = case.union(lid).edges("|Z").fillet(2.0)
    for x in (-TERM_X, TERM_X):
        v = v.union(L.box(x - TAB_W / 2, x + TAB_W / 2, TERM_Y - TAB_T / 2, TERM_Y + TAB_T / 2, HGT, TH))
    return v.clean()


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    print(used, [round(x, 2) for x in L.bbox_dims(wp)])
