"""AutomationDirect DN-R35S1: 35 x 7.5 mm slotted steel DIN rail, 1 m lengths (package of 10).

Part frame (DIN-rail library frame): X along the rail from x = 0, Y across it (centerline y = 0), Z out
of the panel; the rail's back sits on the panel at z = -7.5 and its front (top-hat) face is z = 0, so a
device's rail_seat datum lands on it directly. Reconstruction from AutomationDirect's drawing
DN-R35S1 (35.0 wide, 7.5 high, 1.0 thick, 27.0 over the webs' outer faces, so 25.0 inside the base, 6.3 x 18.0
slots on 25.0 mm pitch)
and EN 60715. AutomationDirect publishes no STEP for this part. build() is 1 m; cut(length) gives a
cut length with the slot pattern starting 12.5 mm from the end.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

W, H, T, BASE_IN = 35.0, 7.5, 1.0, 25.0      # drawing DN-R35S1: its 27.0 is over the webs' outer faces (issue 48; was 27.0 inside)
SLOT_W, SLOT_L, PITCH = 6.3, 18.0, 25.0      # drawing DN-R35S1
LENGTH = 1000.0

DATUMS = {
    "front_face": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, 1.0), "note": "devices' rail_seat lands here"},
    "back_face": {"origin": (0.0, 0.0, -H), "normal": (0.0, 0.0, -1.0), "note": "on the subpanel"},
    "first_slot": {"origin": (PITCH / 2, 0.0, -H), "normal": (0.0, 0.0, -1.0), "note": "mounting screw slots every 25 mm"},
}


def cut(length: float) -> cq.Workplane:
    z0 = -H
    base = L.box(0, length, -BASE_IN / 2 - T, BASE_IN / 2 + T, z0, z0 + T)
    webs = L.box(0, length, -BASE_IN / 2 - T, -BASE_IN / 2, z0, 0).union(L.box(0, length, BASE_IN / 2, BASE_IN / 2 + T, z0, 0))
    flanges = L.box(0, length, -W / 2, -BASE_IN / 2 - T, -T, 0).union(L.box(0, length, BASE_IN / 2 + T, W / 2, -T, 0))
    rail = base.union(webs).union(flanges)
    x = PITCH / 2
    while x + SLOT_L / 2 <= length - 2:
        slot = cq.Workplane("XY").slot2D(SLOT_L, SLOT_W).extrude(T + 2).translate((x, 0, z0 - 1))
        rail = rail.cut(slot)
        x += PITCH
    return rail


def drawing() -> cq.Workplane:
    return cut(LENGTH)


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    print(used, [round(x, 2) for x in L.bbox_dims(wp)])
