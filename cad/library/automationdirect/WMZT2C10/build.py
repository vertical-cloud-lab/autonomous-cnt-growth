"""AutomationDirect WMZT2C10: Eaton WMZT miniature circuit breaker, UL 489, 2-pole, 10 A, C curve, current limiting, 10 kA, 35 mm rail.

Part frame: DIN-rail library frame (X along the rail, Y up, Z out of the panel; origin on the rail
centerline at the rail's front face). Reconstruction from AutomationDirect's drawing WMZT2C10.pdf
(1.39 in. [35.4] wide, 4.13 [105.0] high, 2.88 [73.0] deep with the handle, 1.95 [49.5] from the back to the front
section, which is 1.77 [45.0] high and 0.63 [16.0] deep, handle 0.30 [7.5] proud of it, 2.60 [66.0] between terminal
screws). Issue 48: the body was drawn 80.0 high and 71.1 deep from the WMZS1C04 drawing, a different housing.
AutomationDirect publishes no STEP for this part (2026-12-10). The rail centerline is taken
at mid-height (the drawing does not dimension it; Eaton's WMZ clip is central): medium confidence.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

POLES = 2
W = 35.4                    # drawing
H_BODY, D_SHOULDER = 105.0, 49.5         # drawing WMZT2C10: 4.13 in. [105.0] high; 1.95 in. [49.5] to the front section
H_FRONT, D_FRONT = 45.0, 49.5 + 16.0     # drawing: 1.77 in. [45.0] high front section, 0.63 in. [16.0] deep
TOGGLE = (12.0, 10.0, 7.5)               # toggle width per pole (estimate), height (estimate), 0.30 in. [7.5] proud (drawing)
TERM_PITCH = 66.0                        # drawing: 2.60 in. between terminal screws
CLIP_SLOT = (4.0, 4.0, 3.0)               # screwdriver slot in the flush DIN clip slider: width, height, depth (estimate)

DATUMS = {
    "rail_seat": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0), "note": "rail centerline at mid-height (medium confidence)"},
    "line_terminal": {"origin": (0.0, TERM_PITCH / 2, D_SHOULDER - 6.0), "normal": (0.0, 0.0, 1.0)},
    "load_terminal": {"origin": (0.0, -TERM_PITCH / 2, D_SHOULDER - 6.0), "normal": (0.0, 0.0, 1.0)},
    "left_side": {"origin": (-W / 2, 0.0, 0.0), "normal": (-1.0, 0.0, 0.0)},
    "right_side": {"origin": (W / 2, 0.0, 0.0), "normal": (1.0, 0.0, 0.0)},
}


def drawing() -> cq.Workplane:
    body = L.box(-W / 2, W / 2, -H_BODY / 2, H_BODY / 2, 0.0, D_SHOULDER)
    body = body.union(L.box(-W / 2, W / 2, -H_FRONT / 2, H_FRONT / 2, D_SHOULDER, D_FRONT))
    body = body.cut(L.box(-W, W, -17.6, 17.6, -1.0, 1.0))           # rail flange relief behind the seat
    pole = W / POLES
    for i in range(POLES):
        xc = -W / 2 + pole * (i + 0.5)
        body = body.union(L.box(xc - TOGGLE[0] / 2 + 0.5, xc + TOGGLE[0] / 2 - 0.5, -TOGGLE[1] / 2, TOGGLE[1] / 2, D_FRONT, D_FRONT + TOGGLE[2]))
        for s in (1, -1):  # terminal screw access holes
            body = body.cut(L.cyl(2.6, D_SHOULDER - 8.0, D_SHOULDER + 1.0, xc, s * TERM_PITCH / 2))
    # the clip slider sits flush with the bottom face (the drawing's 4.13 in. is the overall height): only its slot is drawn
    body = body.cut(L.box(-CLIP_SLOT[0] / 2, CLIP_SLOT[0] / 2, -H_BODY / 2 - 1.0, -H_BODY / 2 + CLIP_SLOT[1], 1.5, 1.5 + CLIP_SLOT[2]))
    return body


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    print(used, [round(x, 2) for x in L.bbox_dims(wp)])
