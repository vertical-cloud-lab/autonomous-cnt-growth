"""Edmund Optics #73-830, 2 in. x 2 in. 470 nm collimated backlight (Advanced Illumination BX2 series).

Part frame: +Z is the emission direction (toward the camera), origin at the center of the window
face; the housing runs back to z = -19.1. +Y is the cable-entry side. From Edmund's
page (106.7 L x 106.7 W x 19.1 T mm) and the maker's installation drawing on that page (BX2-XXXYYY,
"for quoting purposes only", scale NTS): unit = active size + 55.9 mm (2 in. -> 106.7), window =
active size - 1.5 mm (49.3), M6 nut channel on all four sides, one mounting tab on each of the +/-X
sides (27.2 wide, 23.9 out from the side face, 3.0 thick, its plate 6.4 from the back face) with two
5.1 x 7.9 obround slots 19.1 apart, 9.1 from the tab's free end. Channel profile, corner blocks and
cable gland are agent-drawn.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

W, T, WIN = 106.7, 19.1, 49.3
CH_OPEN, CH_LIP, CH_IN_W, CH_IN_D = 6.6, 1.5, 10.5, 7.0   # M6 nut T-channel: opening x lip, interior width x depth
                                                          # (agent-assumed so a 10 AF x 5 M6 nut slides in from a channel end; not on the drawing)
TAB_OUT, TAB_T, TAB_W, TAB_BACK, SLOT_PITCH = 23.9, 3.0, 27.2, 6.4, 19.1

DATUMS = {
    "window": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, 1.0), "size": (WIN, WIN), "note": "collimated 470 nm output"},
    "channel_bottom": {"origin": (0.0, -W / 2, -T / 2), "normal": (0.0, -1.0, 0.0),
                       "note": "M6 nut T-channel along X on the -Y side face: 6.6 opening, 1.5 lip, 10.5 x 7.0 interior (mates the backlight bracket)"},
    "tab_px": {"origin": (W / 2 + TAB_OUT - 9.1, 0.0, -T + TAB_BACK), "normal": (0.0, 0.0, 1.0), "note": "two 5.1 x 7.9 slots at y = +/-9.55"},
    "tab_nx": {"origin": (-(W / 2 + TAB_OUT - 9.1), 0.0, -T + TAB_BACK), "normal": (0.0, 0.0, 1.0), "note": "two 5.1 x 7.9 slots at y = +/-9.55"},
}


def drawing():
    body = L.box(-W / 2, W / 2, -W / 2, W / 2, -T, 0.0)
    body = body.cut(L.box(-WIN / 2, WIN / 2, -WIN / 2, WIN / 2, -1.0, 0.5))             # window recess (1 mm)
    zc, (o, w) = -T / 2, (CH_OPEN / 2, CH_IN_W / 2)                                     # M6 nut T-channels, 4 sides
    for sgn in (-1, 1):
        f = sgn * W / 2
        lip = sorted((f + sgn * 1.0, f - sgn * CH_LIP))
        inner = sorted((f - sgn * (CH_LIP - 0.01), f - sgn * (CH_LIP + CH_IN_D)))
        for y0, y1, h in ((lip[0], lip[1], o), (inner[0], inner[1], w)):
            body = body.cut(L.box(-W / 2 - 1, W / 2 + 1, y0, y1, zc - h, zc + h))      # channels run out at the ends
            body = body.cut(L.box(y0, y1, -W / 2 - 1, W / 2 + 1, zc - h, zc + h))      # (agent-assumed: nuts slide in there)
    for sx in (-1, 1):                                                                  # mounting tabs on +/-X
        xa, xb = sorted((sx * W / 2, sx * (W / 2 + TAB_OUT)))
        tab = L.box(xa, xb, -TAB_W / 2, TAB_W / 2, -T + TAB_BACK - TAB_T, -T + TAB_BACK)
        for y in (-SLOT_PITCH / 2, SLOT_PITCH / 2):
            tab = tab.cut(cq.Workplane("XY").slot2D(7.9, 5.1, angle=0).extrude(TAB_T + 2)
                          .translate((sx * (W / 2 + TAB_OUT - 9.1), y, -T + TAB_BACK - TAB_T - 1)))
        body = body.union(tab)
    gland = cq.Workplane("XZ").circle(4.0).extrude(-3.0).translate((0, W / 2, -T / 2))   # cable entry (3.0 proud)
    return body.union(gland)


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
