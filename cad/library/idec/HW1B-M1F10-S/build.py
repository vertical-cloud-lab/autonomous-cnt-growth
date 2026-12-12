"""IDEC HW1B-M1F10-S: 22 mm HW series pushbutton, round flush, momentary, one 1NO fingersafe contact block, blue.

Part frame (part.yaml `frame`): origin on the button axis at the FRONT face of the mounting panel, +Z toward
the operator, +Y up, +X to the right when facing the button (same as idec/XW1E-BV402M-R). PANEL_T is the
panel the operator is drawn for (the 3 mm cover of the FB1W-111Z box); only the locking ring moves with it.

Reconstruction from IDEC's dimensioned vector drawing (HW series catalog, 2019, p. 685, "Flush (HW1B-M1,
-A1)"; p. 686 contact block bottom view and terminal wiring). Every published dimension is used exactly:
bezel ø29, button ø23.6, 13 in front of the panel front face, 49.4 from the panel front face to the rear of a
one-tier contact block, 41.4 x 29.4 contact block, □29.6 adapter, 25 and 26.5 to the top of the safety lever
lock. The rest was read from the drawing's vector outlines, each view scaled by its own arrow tips (side view
0.8891 pt/mm, front view 0.8973 pt/mm; every dimension checks to 0.03 %), traced with the drawn line's half
width (0.12 mm) taken off. part.yaml lists each feature with its source and confidence.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

PANEL_T = 3.0          # panel drawn for here (FB1W-111Z cover); IDEC allows 0.8 to 6
D_HOLE = 22.3          # IDEC: panel cutout ø22.3
D_BEZEL = 29.0         # drawing: ø29 (rear cylinder of the bezel)
D_BUTTON = 23.6        # drawing: ø23.6 flush button (front view)
FRONT = 13.0           # drawing: panel front face to the bezel's front
BEHIND = 49.4          # drawing: panel FRONT face to the rear of one tier of contact blocks ("1 or 2 blocks")
BLOCK_H, BLOCK_W = 41.4, 29.4      # drawing: contact block height (side and front views) and two-block width
ADAPTER = 29.6         # drawing: □29.6 operator adapter (front view)
LEVER_TOP = 25.0       # drawing: axis to the top of the safety lever lock (26.5 is its swing envelope)
LEVER_ENVELOPE = 26.5
RING_LEN = 5.2         # vector: locking ring incl. its rear lip (4.55 toothed + 0.65 lip)
BLOCK_X = (-14.7, 5.15)  # vector (bottom view): one block spans 19.85 mm, on the -X side facing the button
SCREW_XY = [(-10.4, 16.8), (-10.4, -16.8)]   # vector (bottom view): the two M3.5 terminal screws of the 1NO block

# Bezel and button, (r, z) outlines read from the side and front views (line half width removed).
BEZEL_RZ = [(10.5, 0.0), (13.95, 0.0), (13.95, 0.3), (14.33, 0.3), (D_BEZEL / 2, 0.55), (D_BEZEL / 2, 6.35),
            (14.33, 6.6), (13.88, 7.0), (13.85, 12.55), (13.25, FRONT), (12.40, FRONT), (12.40, 10.5), (10.5, 10.5)]
BUTTON_RZ = [(0.0, 10.0), (D_BUTTON / 2, 10.0), (D_BUTTON / 2, 12.7), (11.7, 12.8), (10.45, 12.8), (10.45, 12.5), (10.0, 12.5),
             (10.0, 12.8), (0.0, 12.8)]
# Contact block with its latch arms: side silhouette (z, y), traced from the vector side view, z from -49.4 to -15.2.
BLOCK_ZY = [(-15.22, -18.21), (-15.53, -18.53), (-17.0, -18.58), (-17.0, -20.0), (-17.7, -20.7), (-21.38, -20.7),
            (-21.56, -20.43), (-21.58, -18.56), (-30.49, -18.56), (-32.41, -19.99), (-32.6, -20.06), (-33.23, -20.06),
            (-33.4, -20.0), (-33.53, -19.81), (-33.56, -18.56), (-35.86, -18.56), (-36.97, -19.13), (-36.97, -19.98),
            (-37.7, -20.7), (-46.26, -20.7), (-46.48, -20.68), (-46.65, -20.5), (-47.61, -18.56), (-48.75, -18.57),
            (-48.75, -13.1), (-48.53, -12.97), (-48.53, -8.07), (-49.22, -7.99), (-49.4, -7.86), (-49.4, -5.42),
            (-49.22, -5.29), (-48.53, -5.21), (-48.53, 5.13), (-49.22, 5.19), (-49.4, 5.31), (-49.4, 7.78),
            (-49.22, 7.9), (-48.53, 7.96), (-48.53, 12.87), (-48.75, 12.99), (-48.75, 16.09), (-48.53, 16.54),
            (-48.48, 18.39), (-47.62, 18.45), (-46.65, 20.41), (-46.47, 20.59), (-46.28, 20.7), (-37.76, 20.7),
            (-37.64, 20.62), (-37.02, 20.0), (-36.97, 19.02), (-35.83, 18.45), (-33.58, 18.45), (-33.49, 19.81),
            (-33.25, 19.95), (-32.57, 19.95), (-32.36, 19.87), (-30.49, 18.45), (-21.58, 18.48), (-21.56, 20.36),
            (-21.38, 20.62), (-20.84, 20.7), (-17.79, 20.65), (-17.66, 20.62), (-17.0, 19.9), (-16.95, 18.45),
            (-15.62, 18.45), (-15.44, 18.39), (-15.2, 18.15)]

DATUMS = {
    "panel_front": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, 1.0), "mates": "idec/FB1W-111Z operator_hole (3.0 cover)"},
    "panel_hole": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, 1.0), "diameter": D_HOLE},
    "panel_back": {"origin": (0.0, 0.0, -PANEL_T), "normal": (0.0, 0.0, -1.0), "panel_thickness_range": (0.8, 6.0)},
    "button_front": {"origin": (0.0, 0.0, FRONT), "normal": (0.0, 0.0, 1.0),
                     "note": "bezel front face (drawing 13); the flush button face is 0.2 mm behind it"},
    "terminal_rear": {"origin": (0.0, 0.0, -BEHIND), "normal": (0.0, 0.0, -1.0),
                      "note": "rear of the contact block (49.4 from the panel FRONT face); M3.5 screws face the rear, wires enter from the top and bottom"},
    "terminal_screws": {"points": [(x, y, -46.8) for x, y in SCREW_XY], "axis": (0.0, 0.0, -1.0), "thread": "M3.5"},
}


def _bezel_button() -> cq.Workplane:
    return L.revolve_profile(BEZEL_RZ).union(L.revolve_profile(BUTTON_RZ))


def _barrel_and_ring() -> cq.Workplane:
    barrel = L.cyl(11.0, -11.62, 0.0).union(L.cyl(10.17, -11.88, -11.62)).union(L.cyl(13.15, -12.75, -11.88))
    z0, z1 = -PANEL_T - 4.55, -PANEL_T
    ring = L.ring(14.07, 11.0, z0, z1).union(L.ring(12.45, 11.0, z0 - 0.65, z0))
    for i in range(12):   # wrench teeth: 12 axial grooves round the toothed part (drawing shows the notches; count estimated)
        g = (cq.Workplane("XY").box(1.8, 1.2, 4.6).translate((0, 14.07 - 0.5, (z0 + z1) / 2))
             .rotate((0, 0, 0), (0, 0, 1), 15 + 30 * i))
        ring = ring.cut(g)
    return barrel.union(ring)


def _adapter_and_lever() -> cq.Workplane:
    # operator housing behind the flange, seen beside a single block in the bottom view: 29.2 x 25.7, R1.5 corners (vector)
    ad = L.box(-14.6, 14.6, -12.75, 12.95, -28.5, -12.75).edges("|Z").fillet(1.5)
    lever = L.box(-4.73, -0.12, 13.9, LEVER_TOP, -15.07, -13.77).edges("|Z and >Y").fillet(1.0)
    lever = lever.cut(L.box(-3.08, -1.54, 18.0, 24.1, -16.0, -12.0).edges("|Z").fillet(0.7))
    return ad.union(lever)


def _contact_block() -> cq.Workplane:
    x0, x1 = BLOCK_X
    blk = cq.Workplane("YZ").polyline([(y, z) for z, y in BLOCK_ZY]).close().extrude(x1 - x0).translate((x0, 0, 0))
    # the block's front frame: its half of the □29.6 square in the front view (two blocks make the whole square);
    # y ±14.8: the front view dimensions □29.6 vertically, centered on the axis (was -14.45 to 14.0, traced from
    # the side view, which draws it 0.3 to 0.9 smaller); z from -17.0 (estimate, hidden by the latch arms) to -12.75
    frame = L.box(-ADAPTER / 2, x1, -ADAPTER / 2, ADAPTER / 2, -17.0, -12.75).edges("|Z and <X").chamfer(0.8)
    blk = blk.union(frame)
    for x, y in SCREW_XY:
        s = 1 if y > 0 else -1
        blk = blk.cut(L.cyl(3.6, -50.0, -45.6, x, y))                            # screw pocket open to the rear
        head = L.cyl(3.1, -47.6, -45.3, x, y)                                   # M3.5 head with captive washer
        head = head.cut(L.box(x - 0.4, x + 0.4, y - 2.0, y + 2.0, -47.7, -46.8)).cut(
            L.box(x - 2.0, x + 2.0, y - 0.4, y + 0.4, -47.7, -46.8))           # cross recess
        blk = blk.union(head)
        blk = blk.cut(L.box(x - 2.5, x + 2.5, s * 15.6 if s > 0 else -21.0, 21.0 if s > 0 else -15.6, -45.3, -40.8))  # wire entry
    return blk


def drawing() -> cq.Workplane:
    body = _bezel_button().union(_barrel_and_ring()).union(_adapter_and_lever()).union(_contact_block())
    return body.clean()


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    print(used, [round(x, 2) for x in L.bbox_dims(wp)])
