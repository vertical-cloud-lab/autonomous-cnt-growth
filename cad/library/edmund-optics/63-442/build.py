"""Edmund Optics #63-442, mounting clamp, 33.5 mm inner diameter (for the PlatinumTL #62-932).

Part frame: +Z along the clamp bore (the lens axis), origin on the bore axis midway between the two
rings' outer faces, +Y up (base underneath). Reconstruction from Edmund drawing 63442: base 69.85 x
53.98 x 6.35, bore 33.50 at 44.45 above the base, overall height 70.09, rings 50.80 apart (inner
faces), #8-32 split-ring screws, 5 x 1/4-20 tapped through holes and 4 x 7.14 clearance holes on a
25.4 mm square in the base. Saddle shape under each ring is agent-drawn (the drawing's views show
it; no dimensions). build("auto") uses Edmund's STEP when cached.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

BASE_L, BASE_W, BASE_T = 69.85, 53.98, 6.35   # along the axis, across, thick
AXIS_H, TOTAL_H = 44.45, 70.09
BORE = 33.50
RING_GAP = 50.80                               # between the rings' inner faces
RING_T = (BASE_L - RING_GAP) / 2               # 9.525 each
R_OUT = TOTAL_H - AXIS_H                       # 25.64
Y_BASE = -AXIS_H

DATUMS = {
    "bore_axis": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, 1.0), "diameter": BORE,
                  "note": "lens clamp_seat; ring faces at z = +/-34.925 (outer), +/-25.40 (inner)"},
    "base_bottom": {"origin": (0.0, Y_BASE, 0.0), "normal": (0.0, -1.0, 0.0),
                    "holes": "1/4-20 tapped thru at (0,0), (+/-12.7,0), (0,+/-12.7); 7.14 thru at (+/-12.7,+/-12.7) (x, z)"},
    "post_tap": {"origin": (0.0, Y_BASE, 0.0), "normal": (0.0, -1.0, 0.0), "thread": "1/4-20 UNC-2B thru, center"},
}


def drawing() -> cq.Workplane:
    base = L.box(-BASE_W / 2, BASE_W / 2, Y_BASE, Y_BASE + BASE_T, -BASE_L / 2, BASE_L / 2)
    for x, z in [(0, 0), (12.7, 0), (-12.7, 0), (0, 12.7), (0, -12.7)]:
        base = base.cut(cq.Workplane("XZ").circle(5.0 / 2).extrude(-20).translate((x, Y_BASE - 1, z)))  # 1/4-20 minor dia
    for x in (-12.7, 12.7):
        for z in (-12.7, 12.7):
            base = base.cut(cq.Workplane("XZ").circle(7.14 / 2).extrude(-20).translate((x, Y_BASE - 1, z)))
    out = base
    for s in (-1, 1):
        z0, z1 = sorted((s * RING_GAP / 2, s * BASE_L / 2))
        ring = L.ring(R_OUT, BORE / 2, z0, z1)
        saddle = L.box(-19.0, 19.0, Y_BASE + BASE_T, -8.0, z0, z1).cut(L.cyl(R_OUT - 0.01, z0 - 1, z1 + 1))
        ring = ring.cut(L.box(-R_OUT - 1, R_OUT + 1, -0.4, 0.4, z0 - 1, z1 + 1))          # split line
        for x in (-20.2, 20.2):                                                            # #8-32 SHCS heads
            ring = ring.union(cq.Workplane("XZ").circle(2.75).extrude(-4.0).translate((x, 3.0, (z0 + z1) / 2)))
        out = out.union(ring).union(saddle)
    return out.clean()


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    print(used, [round(x, 2) for x in L.bbox_dims(wp)])
