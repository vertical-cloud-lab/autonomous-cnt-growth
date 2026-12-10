"""Backlight bracket (drawn part, C9): a plate under the Edmund #73-830 collimated backlight, fastened
into the backlight's M6 nut channel by two M6 x 10 cap screws (Thorlabs SH6MS10) and M6 hex nuts
slid into the channel, and carried on a Thorlabs TR6 post whose 8-32 stud threads into the plate's
center tap. Slotted holes let the backlight slide +/-6 mm along the channel to center its beam.

Part frame: +Z up; origin at the center of the plate's top face (which bears on the backlight's
channel side). +X is along the plate's 32 mm width (the backlight's 19.1 mm thickness direction),
+Y along the channel. 6061-T6, 8.0 thick. Agent-proposed design.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4] / "cad" / "library"))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

LX, LY, T = 32.0, 84.0, 8.0
SCREW_Y, SLOT_TRAVEL = 30.0, 6.0      # M6 screws at y = +/-30 (inside the channel's 82.7 open length), +/-6 slot
CLEAR, CB_D, CB_H = 6.6, 11.0, 6.4    # M6 close-fit clearance; counterbore for the cap-screw head (ISO 4762 M6: 10.0 x 6.0)
TAP_D, TAP_DEPTH = 4.18, 7.0          # 8-32 UNC tap (#29 drill 3.45; drawn at the 4.17 major dia), TR6 stud 4.6-5.3 proud

DATUMS = {
    "top": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, 1.0), "mates": "edmund-optics/73-830 channel side face"},
    "post_tap": {"origin": (0.0, 0.0, -T), "normal": (0.0, 0.0, -1.0), "thread": "8-32 UNC, 7 deep", "mates": "thorlabs/TR6 stud_end"},
    "screws": {"origin": (0.0, 0.0, -T), "normal": (0.0, 0.0, -1.0), "note": "2 x M6 x 10 SHCS up through slots at y = +/-30 into M6 nuts in the channel"},
}


def drawing():
    plate = L.box(-LX / 2, LX / 2, -LY / 2, LY / 2, -T, 0.0)
    for y in (-SCREW_Y, SCREW_Y):
        slot = cq.Workplane("XY").slot2D(CLEAR + 2 * SLOT_TRAVEL, CLEAR, angle=90).extrude(T + 2).translate((0, y, -T - 1))
        cb = cq.Workplane("XY").slot2D(CB_D + 2 * SLOT_TRAVEL, CB_D, angle=90).extrude(T - 2.0 + 0.01).translate((0, y, -T - 0.01))
        plate = plate.cut(slot).cut(cb)
    plate = plate.cut(L.cyl(TAP_D / 2, -T - 1, -T + TAP_DEPTH))
    return plate.edges("|Z").fillet(3.0)


def build(source: str = "drawing"):
    return drawing(), "drawing"


if __name__ == "__main__":
    s = drawing().val()
    bb = s.BoundingBox()
    print(f"backlight_bracket: {bb.xlen:.2f} x {bb.ylen:.2f} x {bb.zlen:.2f} mm, {s.Volume():.0f} mm3, {s.Volume() * 2.70e-3:.1f} g")
