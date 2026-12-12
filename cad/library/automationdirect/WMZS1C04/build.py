"""AutomationDirect WMZS1C04: Eaton WMZS supplementary protector, UL 1077, 1-pole, 4 A, C curve, 35 mm rail.

Part frame: DIN-rail library frame (X along the rail, Y up, Z out of the panel; origin on the rail
centerline at the rail's front face). Reconstruction from AutomationDirect's drawing WMZS1C04.pdf
(0.70 in. [17.8] wide, 3.15 [80.0] high, 2.80 [71.1] deep with the toggle, front section 1.77 [45.0] high from 1.95 [49.5];
the drawing's 0.25 [6.4] is a width in its top view, not the toggle's protrusion, which it does not dimension). AutomationDirect publishes no STEP for this part (2026-12-10). The rail centerline is taken
at mid-height (the drawing does not dimension it; Eaton's WMZ clip is central): medium confidence.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

POLES = 1
W = 17.8                    # drawing
H_BODY, D_SHOULDER = 80.0, 49.5          # drawing: 3.15 in. high; 1.95 in. to the front section
H_FRONT, D_FRONT = 45.0, 71.1 - 6.4      # drawing: 1.77 in. high front section; 2.80 in. less the toggle
TOGGLE = (12.0, 10.0, 6.4)               # toggle width per pole, height, protrusion: estimates (the drawing's 0.25 [6.4] is a top-view width)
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
    # the clip slider sits flush with the bottom face (the drawing's 3.15 in. is the overall height): only its slot is drawn
    body = body.cut(L.box(-CLIP_SLOT[0] / 2, CLIP_SLOT[0] / 2, -H_BODY / 2 - 1.0, -H_BODY / 2 + CLIP_SLOT[1], 1.5, 1.5 + CLIP_SLOT[2]))
    return body


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    print(used, [round(x, 2) for x in L.bbox_dims(wp)])
