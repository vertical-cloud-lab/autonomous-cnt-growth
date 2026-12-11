"""DINnector DN-R35S1-2: 35 x 7.5 mm slotted top-hat DIN rail (EN 60715), plated steel, 1 m, pack of 2 (AutomationDirect).

The same rail as DN-R35S1 (pack of 10), so it is drawn from the same AutomationDirect drawing, DN-R35S1.pdf in
https://ftp.automationdirect.com/support/drawings/2d/DN-R35S1.zip: 35.0 wide, 7.5 high, 1.0 thick, 27.0 inside the
base, 6.3 x 18.0 slots on a 25.0 mm pitch. AutomationDirect publishes no STEP for either part number (the STEP URL
returns 404, 2026-12-11), and no separate drawing for DN-R35S1-2 (404). Until 2026-12-11 this part was an
EN 60715 profile drawn crown-out with a 25 mm crown and 15 x 5.2 slots (issue 51 audit); the extents were right,
the profile was not.

Frame: rail along X from x = 0 to its cut length; Y across it (center line y = 0); the back (panel) face at
z = -7.5 and the front face, where DIN devices seat, at z = 0.

    build(source="auto") -> (cq.Workplane, source used); drawing(length) -> cq.Workplane; DATUMS
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import libcad  # noqa: E402

_SAME = libcad.load_module("automationdirect/DN-R35S1")   # the same rail, pack of 10: one drawing for both
W, HT, T = _SAME.W, _SAME.H, _SAME.T                     # 35.0, 7.5, 1.0 (drawing DN-R35S1)
BASE_IN = _SAME.BASE_IN                                  # 27.0 inside the base (drawing DN-R35S1)
SLOT = (_SAME.SLOT_L, _SAME.SLOT_W, _SAME.PITCH)         # 18.0 x 6.3 on 25.0 (drawing DN-R35S1)


def drawing(length: float = 200.0):
    return _SAME.cut(length)


def build(source: str = "auto", length: float = 200.0):
    return libcad.choose(HERE, lambda: drawing(length), source)


DATUMS = {"back": {"origin": (0.0, 0.0, -HT), "normal": (0.0, 0.0, -1.0), "mates": "automationdirect/SCE-16P12 front"},
          "crown": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, 1.0), "note": "DIN devices seat here (their z = 0)"}}


if __name__ == "__main__":
    wp, used = build()
    bb = wp.val().BoundingBox()
    print(f"{HERE.parent.name}/{HERE.name} ({used}): {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
