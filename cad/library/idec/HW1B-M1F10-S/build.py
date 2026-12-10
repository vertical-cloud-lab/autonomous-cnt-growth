"""IDEC HW1B-M1F10-S: 22 mm HW series pushbutton, round flush, momentary, 1NO fingersafe contact, blue.

Part frame: origin on the button axis at the front face of the mounting panel, +Z toward the
operator, +Y up (same as idec/XW1E-BV402M-R). Only the 22.3 mm panel hole is from IDEC (DigiKey's
listing of IDEC's data); IDEC's HW drawing could not be reached from the runner (idec.com captcha;
Mouser and Arrow copies timed out), so the envelope is an ESTIMATE from IDEC's 22 mm family (low
confidence, flagged in part.yaml). Replace with the HW drawing's numbers before any fit decision.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

PANEL_T = 3.0          # same panel as the E-stop drawing (0.8 to 6 allowed, estimate for HW)
D_HOLE = 22.3          # DigiKey / IDEC: circular cutout 22.30 mm
D_BEZEL = 29.8         # ESTIMATE (IDEC 22 mm round bezels)
BEZEL_LEN = 9.0        # ESTIMATE: projection of the bezel in front of the panel
D_BUTTON = 24.0        # ESTIMATE: flush button inside the bezel
BEHIND = 49.0          # ESTIMATE: panel back to the rear of the contact block
BLOCK_W = BLOCK_H = 30.0   # ESTIMATE: one HW contact block
BASE_LEN = 16.0        # ESTIMATE

DATUMS = {
    "panel_front": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, 1.0), "mates": "idec/FB1W-111Z operator_hole (3.0 cover)"},
    "panel_hole": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, 1.0), "diameter": D_HOLE},
    "panel_back": {"origin": (0.0, 0.0, -PANEL_T), "normal": (0.0, 0.0, -1.0)},
    "button_front": {"origin": (0.0, 0.0, BEZEL_LEN), "normal": (0.0, 0.0, 1.0)},
}


def drawing() -> cq.Workplane:
    bezel = L.ring(D_BEZEL / 2, D_BUTTON / 2 + 0.6, 0.0, BEZEL_LEN)
    bezel = bezel.union(L.cyl(D_BEZEL / 2, 0.0, 1.0))   # bezel back wall on the panel ties ring, button and barrel together
    button = L.cyl(D_BUTTON / 2, 0.0, BEZEL_LEN - 0.3)
    thread = L.cyl(11.0, -PANEL_T, 0.0)
    z_back = -PANEL_T
    nut = cq.Workplane("XY").polygon(6, 32.0).extrude(3.0).translate((0, 0, z_back - 3.0))
    base = L.cyl(14.0, z_back - BASE_LEN, z_back - 3.0)
    block = L.box(-BLOCK_W / 2, BLOCK_W / 2, -BLOCK_H / 2, BLOCK_H / 2, z_back - BEHIND, z_back - BASE_LEN)
    return bezel.union(button).union(thread).union(nut).union(base).union(block)


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    print(used, [round(x, 2) for x in L.bbox_dims(wp)])
