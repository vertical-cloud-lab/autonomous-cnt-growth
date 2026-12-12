"""Thorlabs TR6, 1/2 in. dia optical post, stainless, L = 6 in., 8-32 setscrew, 1/4-20 tap.

Part frame: +Z along the post axis; origin on the axis at the 1/4-20 tapped end face; the end with the
removable SS8E50D 8-32 double-ended setscrew at z = 152.4 (stud protrudes up to 5.3 mm). From
Thorlabs drawing TR6 (rev F): 1/2 in. dia x 6.00 in., 1/4-20 mounting hole 0.34 in. (8.6) deep, 0.13 in.
(3.2) cross hole 0.50 in. from the setscrew end, SS8E50D (8-32 x 0.5 in., 5/64 in. hex both ends) 0.18 to
0.21 in. (4.6 to 5.3) above the end. In design/in-situ the post is used tap end up (a 1/4-20 setscrew
joins it to the Edmund #63-442 clamp).

Measured from Thorlabs' STEP (issue 48): the post is 0.499 in. (12.675) dia; the tapped end has a 0.020 in.
45 deg edge chamfer and a #7 (0.201 in.) tap drill 0.49 in. deep with a 118 deg point and a 0.020 in.
countersink; the setscrew end tapers over its last 0.15 in. at 18.4 deg (1:3) to 0.399 in. (10.135) and has
a #29 (0.136 in.) tap drill 0.24 in. deep with a 0.010 in. countersink; the cross hole is 1/8 in. The
setscrew is 0.164 in. (8-32 major) by 0.5 in., 30 deg end chamfers, 5/64 in. hex sockets 0.11 in. deep
with drill-point bottoms. The STEP sets the setscrew only 1/16 in. proud, overlapping the post below its
tap drill; build(cad_true=True) draws that (a separate solid, as in the file) for the fidelity check only.
The default follows the drawing (STUD = 5.0 proud, the setscrew fused to the post).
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
D, LEN, TAP_DEPTH, STUD = 0.499 * IN, 152.4, 8.6, 5.0     # TAP_DEPTH: full thread (drawing)
STUD_CAD = 0.0625 * IN                 # the STEP's setscrew, 1/16 in. proud (fidelity check only)
EDGE_CH = 0.020 * IN                   # 45 deg chamfer on the tapped end's edge
TAP_DRILL, TAP_DRILL_DEPTH, TAP_CSK = 0.201 * IN, 0.49 * IN, 0.020 * IN   # #7 drill, depth, 45 deg countersink
TAPER_LEN, TAPER_END_D = 0.15 * IN, 0.499 * IN - 2 * 0.05 * IN            # setscrew end: 1:3 taper to 0.399 in.
STUD_DRILL, STUD_DRILL_DEPTH, STUD_CSK = 0.136 * IN, 0.24 * IN, 0.010 * IN  # #29 drill (8-32 tap)
CROSS_D, CROSS_Z = 0.125 * IN, LEN - 0.5 * IN
SS_D, SS_LEN, SS_CH = 0.164 * IN, 0.5 * IN, 0.010 * IN    # setscrew: 8-32 major, length, 30 deg chamfer radial depth
HEX_AF, HEX_DEPTH, HEX_CSK_D = 0.079 * IN, 0.11 * IN, 0.095 * IN   # 5/64 in. socket (as drawn), depth, entry dia
HEX_CONE_D = 0.0781 * IN               # drill point under the socket (118 deg)
POINT = math.tan(math.radians(59.0))   # 118 deg drill point: radius over depth

DATUMS = {
    "tap_end": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0), "thread": "1/4-20, 8.6 deep"},
    "stud_end": {"origin": (0.0, 0.0, LEN), "normal": (0.0, 0.0, 1.0), "thread": "8-32 setscrew SS8E50D, 4.6-5.3 proud"},
    "axis": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, 1.0), "diameter": D},
}


def _drill(d: float, depth: float, csk: float) -> cq.Workplane:
    """A drilled hole down from z = 0 into -z: countersink csk deep at 45 deg, depth to the shoulder, 118 deg point."""
    r = d / 2
    pts = [(0.0, 1.0), (r + csk + 1.0, 1.0), (r + csk + 1.0, 0.0), (r + csk, 0.0), (r, -csk), (r, -depth),
           (0.0, -depth - r / POINT)]
    return L.revolve_profile(pts)


def post() -> cq.Workplane:
    R, Re = D / 2, TAPER_END_D / 2
    p = L.revolve_profile([(0.0, 0.0), (R - EDGE_CH, 0.0), (R, EDGE_CH), (R, LEN - TAPER_LEN), (Re, LEN), (0.0, LEN)])
    p = p.cut(_drill(TAP_DRILL, TAP_DRILL_DEPTH, TAP_CSK).mirror("XY"))          # 1/4-20 tap drill, up from z = 0
    p = p.cut(_drill(STUD_DRILL, STUD_DRILL_DEPTH, STUD_CSK).translate((0, 0, LEN)))   # 8-32 tap drill
    return p.cut(cq.Workplane("YZ").circle(CROSS_D / 2).extrude(D + 2).translate((-(D / 2 + 1), 0, CROSS_Z)))


def setscrew(proud: float) -> cq.Workplane:
    """SS8E50D: 8-32 x 0.5 in., drawn at the major diameter, hex sockets at both ends; top at LEN + proud."""
    r, c = SS_D / 2, SS_CH / math.tan(math.radians(30.0))
    s = L.revolve_profile([(0.0, 0.0), (r - SS_CH, 0.0), (r, c), (r, SS_LEN - c), (r - SS_CH, SS_LEN), (0.0, SS_LEN)])
    rc = HEX_CONE_D / 2
    for z0, sgn in ((0.0, 1.0), (SS_LEN, -1.0)):
        hexa = cq.Workplane("XY").polygon(6, HEX_AF / math.cos(math.radians(30.0))).extrude(HEX_DEPTH + 0.5)
        hexa = hexa.translate((0, 0, -0.5))
        hexa = hexa.union(L.revolve_profile([(0.0, HEX_DEPTH - 0.01), (rc, HEX_DEPTH - 0.01), (rc, HEX_DEPTH),
                                             (0.0, HEX_DEPTH + rc / POINT)]))
        csk = L.revolve_profile([(0.0, -0.5), (HEX_CSK_D / 2, -0.5), (HEX_CSK_D / 2, 0.0),
                                 (0.0, HEX_CSK_D / 2)])           # 45 deg entry countersink
        tool = hexa.union(csk)
        if sgn < 0:
            tool = tool.mirror("XY")
        s = s.cut(tool.translate((0, 0, z0)))
    return s.translate((0, 0, LEN + proud - SS_LEN))


def drawing(cad_true: bool = False) -> cq.Workplane:
    """The drawing's post (default: setscrew STUD proud, fused), or cad_true: Thorlabs' STEP as drawn, the setscrew
    1/16 in. proud as a separate solid overlapping the post (fidelity check only)."""
    if cad_true:
        return cq.Workplane("XY").newObject([cq.Compound.makeCompound([post().val(), setscrew(STUD_CAD).val()])])
    return post().union(setscrew(STUD))


def build(source: str = "auto", **kw):
    if kw:
        return drawing(**kw), "drawing"
    return L.choose(HERE, drawing, source)
