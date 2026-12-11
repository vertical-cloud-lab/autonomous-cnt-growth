"""IDEC XW1E-BV402M-R: 22 mm XW E-stop, 40 mm red mushroom, push-lock turn-reset, 2NC, screw terminals with cover.

Part frame (part.yaml `frame`): origin on the button axis at the FRONT face of the mounting panel, +Z toward the
operator, +Y up, +X to the right when facing the button. PANEL_T is the panel the operator is drawn for (the
3 mm cover of the FB1W-111Y box); only the locking ring moves with it.

Reconstruction 15 from IDEC's vector drawing ("22mm XW E-Stops" datasheet, page 4, Dimensions (mm), XW
Non-Illuminated (with terminal cover): side, top and rear views), one scale for all views (1.1827 pt/mm; 48.7,
47.2, 32, 37 and 18.5 + 20.1 all agree to 0.05 %). Published: ø40 button, 32 in front of the panel front face,
48.7 behind the panel FRONT face to the rear of the XW9Z-VL2M terminal cover (47.2 to the block), contact block
37 high, 18.5 + 20.1 across in the rear view, gasket 0.5, panel 0.8 to 6, ø22.3 hole. The top view (third-angle
projection: +X up) shows that the 20.1 is the release latch on the operator base (z -24 to -11.5, on -X), not
the block: the block and cover are +/-16.1 to +/-16.8 wide with tabs to 18.5 between z -42.6 and -38.1. The
rear assembly is the intersection of the side silhouette, the rear view's outline and the top silhouette (a
three-view visual hull); the cover's upper corners stay inside the head's ø40 outline, as the rear view shows.
The rest (head and skirt outlines, notched bezel, locking ring, base, the eight M3 terminal screws and two slotted corner screws) was read from
the vector outlines with the drawn line's half width (0.12 mm) removed; part.yaml gives each source, recon/
the checks (drawing views and a video frame).

Correction (2026-12-10): the drawing measures 47.2 and 48.7 from the panel FRONT face (the gasket face; the top
view's panel lines and the side view's extension line coincide at 193.7 pt). The previous model added the panel
thickness, putting the cover's rear 3 mm too far back (-51.7 instead of -48.7). The rear view also puts the 20.1
side at -X and the 18.5 side at +X when facing the button (the previous box had them the other way round).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

PANEL_T = 3.0          # panel (box cover) thickness used here; IDEC allows 0.8 to 6
D_HEAD = 40.0          # drawing: ø40 mm button
FRONT = 32.0           # drawing: panel front face to the button's front
GASKET_T = 0.5         # drawing: gasket at the panel front
D_HOLE = 22.3          # drawing: panel hole ø22.3 +0.4/0
BEHIND = 48.7          # drawing: panel FRONT face to the rear of the XW9Z-VL2M terminal cover
BEHIND_BLOCK = 47.2    # drawing: panel FRONT face to the rear of the contact block (terminal screw heads)
BLOCK_H = 37.0         # drawing: contact block height
BLOCK_XL, BLOCK_XR = 20.1, 18.5   # drawing (rear view): -X extent (release latch) and +X extent (cover tab)
STROKE = 4.5           # push-lock stroke (datasheet operating characteristics)
RING_LEN = 5.37        # vector: locking ring length (drawn on a 1.4 mm panel: -1.4 to -6.77)

# Mushroom head, skirt, ribbed bezel ring, gasket and barrel: (r, z) outlines from the side view.
HEAD_RZ = [(0.0, 18.9), (17.0, 18.9), (19.0, 18.95), (19.55, 19.4), (19.88, 20.2), (20.0, 21.6), (20.0, 28.7),
           (19.6, 29.6), (18.25, 30.3), (16.0, 30.8), (13.7, 31.2), (10.0, 31.6), (6.0, 31.85), (0.0, FRONT)]
SKIRT_RZ = [(0.0, 6.7), (15.2, 6.7), (16.9, 7.4), (17.05, 18.9), (0.0, 18.9)]
BEZEL_RZ = [(0.0, GASKET_T), (14.85, GASKET_T), (14.85, 6.7), (0.0, 6.7)]
GASKET_RZ = [(11.15, 0.0), (14.55, 0.0), (14.55, GASKET_T), (11.15, GASKET_T)]
BASE_RZ = [(0.0, -11.4), (13.0, -11.4), (14.1, -12.75), (14.95, -16.25), (15.0, -21.45), (0.0, -21.45)]
# Contact block and cover: side silhouette (z, y), z from -48.7 to -21.4, line half width removed.
BLOCK_ZY = [(-48.45, 15.87), (-48.08, 16.0), (-43.83, 16.0), (-42.6, 18.05), (-42.33, 18.35), (-41.83, 18.5),
            (-38.21, 18.45), (-38.14, 18.36), (-38.12, 16.15), (-37.5, 16.38), (-33.46, 16.4), (-33.28, 16.65),
            (-33.15, 16.68), (-28.84, 16.68), (-28.72, 16.65), (-28.61, 16.51), (-28.4, 16.48), (-27.74, 15.82),
            (-27.5, 16.15), (-27.2, 16.16), (-27.02, 15.98), (-23.34, 15.98), (-23.3, 16.38), (-23.09, 16.67),
            (-22.83, 16.78), (-22.04, 16.78), (-21.75, 16.67), (-21.54, 16.38), (-21.5, 14.98), (-21.4, 14.98),
            (-21.4, -15.11), (-21.5, -15.11), (-21.54, -16.54), (-21.77, -16.83), (-21.99, -16.9), (-22.86, -16.9),
            (-23.08, -16.83), (-23.29, -16.57), (-23.37, -16.11), (-27.53, -16.11), (-27.9, -16.58), (-28.42, -16.81),
            (-33.24, -16.81), (-34.09, -18.19), (-34.37, -18.45), (-34.68, -18.5), (-34.96, -18.5), (-41.99, -18.5),
            (-42.26, -18.45), (-42.56, -18.19), (-43.85, -16.06), (-45.04, -16.08), (-45.04, -17.2), (-45.28, -17.46),
            (-48.13, -17.48), (-48.34, -17.41), (-48.7, -17.15), (-48.7, 15.57)]
# Rear-view outline (X, Y) facing the button (X = -u of the rear view): cover, block top and bottom, side latches.
REAR_XY_BOXES = [(-16.95, 16.8, -16.9, 16.2), (-8.65, 8.75, 16.0, 18.5), (-9.0, 9.0, -18.5, -16.7),
                 (16.6, BLOCK_XR, -9.0, 8.8), (-19.2, -16.8, -6.5, 3.4), (-BLOCK_XL, -19.0, -4.9, 0.85)]
# Top view (third-angle projection: drawing up = +X), outline of everything behind the barrel, z -48.7 to -11.4,
# traced from the vector drawing and deflated by the line half-width. It carries what the side and rear views
# cannot: the cover tabs at X +/-18.6 only between z -42.6 and -38.1, the neck at z -27.5 to -24.4, the +X
# shoulder of the base (17.4) and the release latch on -X (hook to X -20.1, z -24 to -11.5).
TOP_ZX = [(-48.0, 16.08), (-43.81, 16.08), (-42.59, 18.14), (-42.15, 18.49), (-41.77, 18.58), (-38.37, 18.58),
          (-38.15, 18.41), (-38.12, 16.23), (-37.53, 16.45), (-33.72, 16.45), (-33.17, 16.76), (-28.22, 16.68),
          (-27.75, 16.34), (-27.55, 15.92), (-27.47, 13.63), (-24.43, 13.68), (-24.43, 17.01), (-24.21, 17.35),
          (-23.83, 17.45), (-21.28, 17.4), (-16.51, 15.05), (-12.5, 14.98), (-11.72, 14.2), (-11.55, 13.78),
          (-11.5, -10.3), (-11.55, -19.7), (-11.64, -19.92), (-12.01, -20.13), (-15.43, -20.1), (-15.82, -19.96),
          (-18.06, -18.03), (-21.47, -18.03), (-22.69, -18.99), (-23.16, -19.13), (-23.73, -19.1), (-23.93, -18.88),
          (-23.93, -16.67), (-23.81, -16.49), (-18.89, -15.97), (-18.66, -15.81), (-18.66, -15.27), (-18.9, -15.03),
          (-24.08, -14.98), (-24.38, -14.67), (-24.49, -13.63), (-27.47, -13.63), (-27.55, -15.91), (-27.91, -16.51),
          (-28.41, -16.73), (-33.15, -16.73), (-33.59, -16.45), (-37.53, -16.45), (-38.12, -16.23), (-38.15, -18.34),
          (-38.37, -18.51), (-41.91, -18.51), (-42.19, -18.42), (-42.59, -18.1), (-43.86, -16.01), (-48.13, -16.01),
          (-48.48, -15.87), (-48.7, -15.63), (-48.7, 15.65), (-48.64, 15.79)]
LATCH_Y = (-6.5, 3.4)           # Y extent of the release latch (rear view: X -19.2 to -16.8 over Y -6.5 to 3.4)
SHOULDER_Y = (-9.0, 8.8)        # Y extent of the +X shoulder (guess: same as the cover tab seen in the rear view)
SCREWS_XY = [(12.0, 4.0), (12.0, -4.0), (-12.0, 4.0), (-12.0, -4.0), (4.0, 12.0), (-4.0, 12.0), (4.0, -12.0),
             (-4.0, -12.0)]                      # M3 cross-recess terminal screws (rear view, vector), facing the button
SLOTTED_XY = [(12.0, -12.0), (-12.0, -12.0)]     # slotted screws, bottom corners (rear view)
N_GROOVES = 18         # grip grooves round the head (8 visible over the side view at 20 degree pitch)

DATUMS = {
    "panel_front": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, 1.0), "note": "operator gasket seats here; 32, 47.2 and 48.7 are measured from this face"},
    "panel_hole": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, 1.0), "diameter": D_HOLE,
                   "note": "ø22.3 +0.4/0 hole, no anti-rotation notch on the XW layout; 70 mm min spacing"},
    "panel_back": {"origin": (0.0, 0.0, -PANEL_T), "normal": (0.0, 0.0, -1.0), "panel_thickness_range": (0.8, 6.0)},
    "button_front": {"origin": (0.0, 0.0, FRONT), "normal": (0.0, 0.0, 1.0), "stroke_mm": STROKE},
    "terminal_rear": {"origin": (0.0, 0.0, -BEHIND), "normal": (0.0, 0.0, -1.0),
                      "note": "rear of the XW9Z-VL2M terminal cover (48.7 from the panel FRONT face); wiring leaves here"},
    "terminal_screws": {"points": [(x, y, -BEHIND_BLOCK) for x, y in SCREWS_XY], "axis": (0.0, 0.0, -1.0), "thread": "M3"},
}


def _head() -> cq.Workplane:
    head = L.revolve_profile(HEAD_RZ)
    for i in range(N_GROOVES):   # U-shaped grip grooves, 2.3 wide, from z = 22.3 to 29.6 (depth 0.8 estimated)
        a = 360.0 * i / N_GROOVES
        g = (cq.Workplane("XY").box(1.6, 2.3, 6.15, centered=(True, True, False)).translate((20.0, 0, 22.3))
             .union(cq.Workplane("YZ").circle(1.15).extrude(1.6).translate((19.2, 0, 28.45))))
        head = head.cut(g.rotate((0, 0, 0), (0, 0, 1), a + 10.0))
    return head


def _operator() -> cq.Workplane:
    op = L.revolve_profile(SKIRT_RZ).union(L.revolve_profile(BEZEL_RZ)).union(L.revolve_profile(GASKET_RZ))
    for i in range(16):          # rectangular notches at the front edge of the bezel ring (z 4.6 to 6.7)
        n = cq.Workplane("XY").box(1.4, 2.4, 2.1, centered=(True, True, False)).translate((14.85, 0, 4.6))
        op = op.cut(n.rotate((0, 0, 0), (0, 0, 1), 11.25 + 22.5 * i))
    barrel = L.cyl(11.1, -10.5, GASKET_T + 0.2).union(L.cyl(10.3, -12.0, -10.45))   # runs into the base
    z1 = -PANEL_T
    ring = L.ring(14.3, 11.0, z1 - RING_LEN, z1)
    for i in range(12):          # ribs of the locking ring (drawn as notches; count estimated)
        r = cq.Workplane("XY").box(1.2, 1.8, RING_LEN - 1.0).translate((14.3, 0, z1 - RING_LEN / 2))
        ring = ring.cut(r.rotate((0, 0, 0), (0, 0, 1), 30.0 * i))
    return op.union(barrel).union(ring)


def _block() -> cq.Workplane:
    x0, x1 = -BLOCK_XL - 0.05, BLOCK_XR + 0.05
    side = cq.Workplane("YZ").polyline([(y, z) for z, y in BLOCK_ZY]).close().extrude(x1 - x0).translate((x0, 0, 0))
    rear = None
    for bx0, bx1, by0, by1 in REAR_XY_BOXES:    # fillet each box before the union (a fillet on the fused
        r = min(0.6, 0.45 * min(bx1 - bx0, by1 - by0))                         # outline fails in OCCT)
        b = L.box(bx0, bx1, by0, by1, -49.0, -21.0).edges("|Z").fillet(r)
        rear = b if rear is None else rear.union(b)
    # rear view: the cover's upper corners stay inside the head's ø40 outline, its lower corners stand proud of it
    blk = side.intersect(rear).intersect(L.cyl(19.9, -49.0, -21.0).union(L.box(-21.0, 21.0, -21.0, 0.0, -49.0, -21.0)))
    base = L.revolve_profile(BASE_RZ)
    base = base.union(L.box(14.0, 17.6, SHOULDER_Y[0], SHOULDER_Y[1], -24.45, -16.4))           # +X shoulder
    base = base.union(L.box(-19.2, -14.0, LATCH_Y[0], LATCH_Y[1], -24.1, -11.4))                # release latch
    base = base.union(L.box(-20.1, -18.9, -4.9, 0.85, -24.1, -11.4))
    top = cq.Workplane("XZ").polyline([(x, z) for z, x in TOP_ZX]).close().extrude(21.0, both=True)
    blk = blk.union(base).intersect(top)
    assert blk.val().Volume() > 1000.0, "rear-outline intersection failed"
    for x, y in SCREWS_XY + SLOTTED_XY:          # cover openings and the screw heads behind them
        blk = blk.cut(L.cyl(3.5, -BEHIND - 0.1, -BEHIND_BLOCK + 1.5, x, y))
        head = L.cyl(3.25, -BEHIND_BLOCK, -BEHIND_BLOCK + 1.6, x, y)
        if (x, y) in SLOTTED_XY:
            head = head.cut(L.box(x - 0.35, x + 0.35, y - 3.3, y + 3.3, -BEHIND_BLOCK - 0.1, -BEHIND_BLOCK + 0.7))
        else:
            head = head.cut(L.box(x - 0.35, x + 0.35, y - 1.8, y + 1.8, -BEHIND_BLOCK - 0.1, -BEHIND_BLOCK + 0.8)).cut(
                L.box(x - 1.8, x + 1.8, y - 0.35, y + 0.35, -BEHIND_BLOCK - 0.1, -BEHIND_BLOCK + 0.8))
        blk = blk.union(head)
    return blk.cut(L.box(-7.3, 7.3, -7.6, 7.3, -BEHIND - 0.1, -BEHIND + 0.5))   # center recess of the cover


def drawing() -> cq.Workplane:
    return _head().union(_operator()).union(_block()).clean()


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    print(used, [round(x, 2) for x in L.bbox_dims(wp)])
