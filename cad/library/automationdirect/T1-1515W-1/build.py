"""AutomationDirect T1-1515W-1: Iboco T1 open-slot wide-finger wire duct, 1.5 x 1.5 in., 2 m, white,
cover included.

Part frame: X along the duct from x = 0; Y across it (centerline y = 0); Z out of the panel (base on
the panel at z = 0, cover top at z = 40). build("auto") uses AutomationDirect's STEP (2 m) when cached;
the reconstruction is the 40 x 40 mm channel measured on that file with the finger slots of the
T1 series and the snap-on cover. cut(length) gives a cut length (reconstruction).
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

W, H = 40.0, 40.0          # measured on AutomationDirect's STEP (the catalog calls it 1.5 x 1.5 in.)
WALL, BASE, COVER = 1.6, 1.8, 1.6   # agent estimates for Iboco T1 PVC wall, base and cover thickness
FINGER, SLOT, SLOT_DEPTH = 8.0, 4.2, 28.0   # finger pitch, slot width and depth: estimates from the T1 photos
LENGTH = 2000.0

DATUMS = {
    "base": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0), "note": "screws or rivets through the base into the subpanel"},
    "cover_top": {"origin": (0.0, 0.0, H), "normal": (0.0, 0.0, 1.0)},
}


def cut(length: float) -> cq.Workplane:
    ch = L.box(0, length, -W / 2, W / 2, 0, H - COVER).cut(L.box(-1, length + 1, -W / 2 + WALL, W / 2 - WALL, BASE, H))
    x = FINGER / 2
    while x + SLOT / 2 < length:
        ch = ch.cut(L.box(x - SLOT / 2, x + SLOT / 2, -W / 2 - 1, W / 2 + 1, H - COVER - SLOT_DEPTH, H))
        x += FINGER + SLOT
    cover = L.box(0, length, -W / 2, W / 2, H - COVER, H)
    return ch.union(cover)


def drawing() -> cq.Workplane:
    return cut(LENGTH)


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build("drawing")
    print(used, [round(x, 2) for x in L.bbox_dims(wp)])
