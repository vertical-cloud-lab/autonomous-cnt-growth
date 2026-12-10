"""IDEC XW1E-BV402M-R: 22 mm XW E-stop, 40 mm mushroom, push-lock turn-reset, 2NC, screw terminals.

Part frame (part.yaml `frame`): origin on the button axis at the FRONT face of the mounting panel,
+Z toward the operator, +Y up, +X to the right when facing the button. PANEL_T is the panel the
operator is drawn for (the 3 mm cover of the IDEC FB1W-111Y box, idec/FB1W-111Y); everything behind
the panel moves with it. Reconstruction from IDEC's XW dimension drawing (datasheet "22mm XW E-Stops",
dimensions page): 40 mm button, 32 mm in front of the panel, 48.7 mm behind it with the terminal
cover, contact block 37 high and 18.5 + 20.1 wide, 22.3 mm panel hole. Head length, bezel diameter and
the operator base were scaled from the same drawing (medium confidence). IDEC's STEP needs a sign-in.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

PANEL_T = 3.0          # panel (box cover) thickness used here; IDEC allows 0.8 to 6
D_HEAD = 40.0          # drawing: ø40 mm button
FRONT = 32.0           # drawing: panel front face to the button's front
HEAD_LEN = 17.7        # scaled from the drawing (head cylinder)
D_BEZEL = 29.0         # scaled from the drawing (ribbed operator ring between panel and head)
GASKET_T = 0.5         # drawing: gasket 0.5 at the panel front
D_HOLE = 22.3          # drawing: panel hole ø22.3 +0.4/0
D_THREAD = 22.0        # operator thread through the panel (fits the 22.3 hole)
BEHIND = 48.7          # drawing: panel back face to the rear of the terminal cover
BLOCK_H = 37.0         # drawing: contact block height
BLOCK_XL, BLOCK_XR = 18.5, 20.1   # drawing: contact block half-widths left/right of the axis (rear view)
BASE_LEN = 23.0        # scaled: operator base behind the panel before the contact block starts
D_LOCKRING = 33.0      # scaled: locking ring behind the panel
LOCKRING_T = 2.5       # scaled
DOME = 2.0             # photo: slight dome on the mushroom face (low confidence)

DATUMS = {
    "panel_front": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, 1.0), "note": "operator gasket seats here"},
    "panel_hole": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, 1.0), "diameter": D_HOLE,
                   "note": "ø22.3 +0.4/0 hole, no anti-rotation notch on the XW layout; 70 mm min spacing"},
    "panel_back": {"origin": (0.0, 0.0, -PANEL_T), "normal": (0.0, 0.0, -1.0), "panel_thickness_range": (0.8, 6.0)},
    "button_front": {"origin": (0.0, 0.0, FRONT), "normal": (0.0, 0.0, 1.0), "stroke_mm": 4.5},
    "terminal_rear": {"origin": (0.0, 0.0, -PANEL_T - BEHIND), "normal": (0.0, 0.0, -1.0),
                      "note": "rear of the XW9Z-VL2M terminal cover; wiring leaves here"},
}


def drawing() -> cq.Workplane:
    z_head0 = FRONT - HEAD_LEN
    head = L.cyl(D_HEAD / 2, z_head0, FRONT - DOME)
    cap = cq.Workplane("XY").sphere((D_HEAD / 2) ** 2 / (2 * DOME) + DOME / 2).translate(
        (0, 0, FRONT - ((D_HEAD / 2) ** 2 / (2 * DOME) + DOME / 2)))
    head = head.union(cap.intersect(L.cyl(D_HEAD / 2, FRONT - DOME, FRONT)))
    bezel = L.cyl(D_BEZEL / 2, GASKET_T, z_head0)
    gasket = L.cyl(D_BEZEL / 2, 0.0, GASKET_T)
    thread = L.cyl(D_THREAD / 2, -PANEL_T, 0.0)
    z_back = -PANEL_T
    lockring = L.cyl(D_LOCKRING / 2, z_back - LOCKRING_T, z_back)
    base = L.cyl(15.5, z_back - BASE_LEN, z_back - LOCKRING_T)
    block = L.box(-BLOCK_XL, BLOCK_XR, -BLOCK_H / 2, BLOCK_H / 2, z_back - BEHIND, z_back - BASE_LEN)
    # two NC contact elements: terminal screw heads on the block's rear face (drawing rear view, M3 screws)
    for x in (-9.0, 9.0):
        for y in (-11.0, 11.0):
            block = block.cut(L.cyl(2.6, z_back - BEHIND - 0.1, z_back - BEHIND + 1.5, x, y))
    return head.union(bezel).union(gasket).union(thread).union(lockring).union(base).union(block)


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    print(used, [round(x, 2) for x in L.bbox_dims(wp)])
