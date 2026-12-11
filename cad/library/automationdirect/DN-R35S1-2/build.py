"""DINnector DN-R35S1-2: 35 x 7.5 mm slotted top-hat DIN rail (EN 60715), plated steel, 1 m, pack of 2 (AutomationDirect).

Reconstruction from the maker's drawing and data (part.yaml lists every number with its source and
confidence). Frame: Rail along X from x = 0 to its cut length; Y up (rail center line y = 0); the back (panel) face at z = -7.5, the top-hat front face at z = 0.

    build(source="auto") -> (cq.Workplane, source used); drawing() -> cq.Workplane; DATUMS
"""
from __future__ import annotations

import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import libcad  # noqa: E402
from libcad import box  # noqa: E402

W, HT, T = 35.0, 7.5, 1.0      # EN 60715 top hat 35 x 7.5, 1 mm steel (page: 35 mm wide, 7.5 mm high)
CROWN = 25.0                   # top-hat crown width (EN 60715)
SLOT = (15.0, 5.2, 25.0)       # slot length, width, pitch (DINnector slotted rail; agent-read from the 2-D drawing)


def drawing(length: float = 200.0) -> cq.Workplane:
    c = CROWN / 2
    pts = [(-W / 2, -HT), (-c + T, -HT), (-c + T, -T), (c - T, -T), (c - T, -HT), (W / 2, -HT), (W / 2, -HT + T),
           (c, -HT + T), (c, 0.0), (-c, 0.0), (-c, -HT + T), (-W / 2, -HT + T)]
    rail = cq.Workplane("YZ").polyline(pts).close().extrude(length)
    n = int((length - SLOT[0]) // SLOT[2]) + 1
    x0 = (length - (n - 1) * SLOT[2]) / 2
    for i in range(n):
        rail = rail.cut(box(x0 + i * SLOT[2] - SLOT[0] / 2, x0 + i * SLOT[2] + SLOT[0] / 2, -SLOT[1] / 2, SLOT[1] / 2, -HT - 1, 1))
    return rail


def build(source: str = "auto", length: float = 200.0):
    return libcad.choose(HERE, lambda: drawing(length), source)


DATUMS = {"back": {"origin": (0.0, 0.0, -HT), "normal": (0.0, 0.0, -1.0), "mates": "automationdirect/SCE-16P12 front"},
          "crown": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, 1.0), "note": "DIN devices seat here (their z = 0)"}}


if __name__ == "__main__":
    wp, used = build()
    bb = wp.val().BoundingBox()
    print(f"{HERE.parent.name}/{HERE.name} ({used}): {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
