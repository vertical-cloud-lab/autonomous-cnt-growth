"""Thorlabs SS25S050, 1/4-20 stainless setscrew, 1/2 in. long, cup point, 1/8 in. hex (25 pack).

Part frame: +Z along the screw axis, origin at the hex end, cup point at z = 12.7. From Thorlabs drawing
SS25S050 (rev A). Measured from Thorlabs' STEP (issue 48): drawn at the 1/4 in. major diameter (the file's
thread flanks are cosmetic here), the hex end chamfered at 55 deg from the axis to 0.200 in. dia, the point
end at 45 deg to 0.137 in. dia, a 118 deg cup 0.041 in. deep, and the 1/8 in. hex socket 0.078 in. deep with
a 0.144 in. countersink and a 120 deg drill-point bottom.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

IN = 25.4
D, LEN = 6.35, 12.7
HEX_END_D, HEX_END_CH = 0.200 * IN, 0.444      # hex-end chamfer: face dia, axial length (55 deg)
POINT_D = 0.137 * IN                            # point-end chamfer (45 deg) down to the cup's rim
CUP_DEPTH = (POINT_D / 2) / math.tan(math.radians(59.0))   # 118 deg cup
HEX_AF, HEX_DEPTH, HEX_CSK_D = 0.125 * IN, 1.984, 3.6662   # 1/8 in. socket, depth to its floor, countersink dia
DATUMS = {"hex_end": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0)},
          "point_end": {"origin": (0.0, 0.0, LEN), "normal": (0.0, 0.0, 1.0)}}


def drawing():
    r, rp = D / 2, POINT_D / 2
    s = L.revolve_profile([(0.0, 0.0), (HEX_END_D / 2, 0.0), (r, HEX_END_CH), (r, LEN - (r - rp)), (rp, LEN), (0.0, LEN)])
    k = 2.0                                     # the cup, cut as a cone opening along +z (from its apex)
    s = s.cut(cq.Workplane("XY").newObject([cq.Solid.makeCone(0.0, k * rp, k * CUP_DEPTH, cq.Vector(0, 0, LEN - CUP_DEPTH),
                                                              cq.Vector(0, 0, 1))]))
    rh = HEX_AF / 2
    hexa = (cq.Workplane("XY").polygon(6, HEX_AF / math.cos(math.radians(30.0))).extrude(HEX_DEPTH + 0.5)
            .rotate((0, 0, 0), (0, 0, 1), 30).translate((0, 0, -0.5)))     # flats normal to x, as in the file
    hexa = hexa.union(L.revolve_profile([(0.0, HEX_DEPTH - 0.01), (rh, HEX_DEPTH - 0.01), (rh, HEX_DEPTH),
                                         (0.0, HEX_DEPTH + rh * math.tan(math.radians(30.0)))]))
    csk = L.revolve_profile([(0.0, -0.5), (HEX_CSK_D / 2, -0.5), (HEX_CSK_D / 2, 0.0), (0.0, HEX_CSK_D / 2)])
    return s.cut(hexa.union(csk))


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
