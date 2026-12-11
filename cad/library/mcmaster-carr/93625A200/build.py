"""McMaster-Carr 93625A200: 18-8 stainless steel nylon-insert locknut, M5 x 0.8 mm (ISO 10511 M5: 8 mm across flats,
5 mm high overall). The shape is measured from McMaster's STEP (cached privately, otherwise used only to check the
drawing; issue 48): a hex body with rounded corners and 30 degree chamfers at both ends, then a thin round collar whose
end is curled over a separate nylon ring; countersinks at both ends of the thread. Two solids: the steel nut and the
nylon insert. The thread is drawn at its major diameter (plus 0.01 mm a side, so an M5 screw drawn at 5.0 touches the
steel nowhere); the thread form is not drawn. The nylon ring's bore is smaller than the thread, as on the real nut (the
screw cuts its own thread in it), so a screw drawn through the nut overlaps the ring.

Part frame: +Z along the thread axis from the bearing face (z = 0) to the nylon-insert end (z = H).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

D, AF, H = 5.0, 8.0, 5.0                 # thread, across flats, overall height
# McMaster's STEP (issue 48): hex body 3.9133 high, corners rounded r 0.4118 (9.11 across corners), 30 degree chamfers
# from an 8.0 mm circle at both ends; 90 degree countersinks 5.8 mm across at both ends of the hex body's thread
HEX_H, CORNER_R, CHAMFER_D, CSK_D = 3.9133, 0.4118, 8.0, 5.8
# collar: 8.0 OD, 0.175 wall (7.65 ID), curled over at the top into a 0.175 lip with a 5.8 mm hole; outer round r 0.35,
# inner round r 0.175; the nylon ring fills the collar from the hex body to the lip, 3.961 mm bore
COLLAR_OD, WALL, LIP_ID, R_OUT, INSERT_ID = 8.0, 0.175, 5.8, 0.35, 3.961
DATUMS = {"bearing_face": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0)},
          "top": {"origin": (0.0, 0.0, H), "normal": (0.0, 0.0, 1.0)},
          "axis": {"origin": (0.0, 0.0, 0.0), "axis": (0.0, 0.0, 1.0), "thread": "M5 x 0.8"}}


def _revolve(pts_arcs) -> cq.Workplane:
    """A closed (r, z) profile of lines and three-point arcs, revolved about Z."""
    wp = cq.Workplane("XZ").moveTo(*pts_arcs[0])
    for p in pts_arcs[1:]:
        wp = wp.threePointArc(p[0], p[1]) if isinstance(p[0], tuple) else wp.lineTo(*p)
    return wp.close().revolve(360, (0, 0, 0), (0, 1, 0))


def _arc_mid(c, r, a0, a1):
    a = math.radians((a0 + a1) / 2)
    return (c[0] + r * math.cos(a), c[1] + r * math.sin(a))


def steel() -> cq.Workplane:
    hexa = cq.Workplane("XY").polygon(6, AF / math.cos(math.pi / 6)).extrude(HEX_H).edges("|Z").fillet(CORNER_R)
    r0, t = CHAMFER_D / 2, math.tan(math.radians(60))
    body = hexa.intersect(_revolve([(0, 0), (r0, 0), (r0 + HEX_H / 2 * t, HEX_H / 2), (r0, HEX_H), (0, HEX_H)]))
    ro, ri = COLLAR_OD / 2, COLLAR_OD / 2 - WALL
    zc = H - R_OUT                                                     # center of both rounds
    rc = ro - R_OUT
    collar = _revolve([(ri, HEX_H), (ro, HEX_H), (ro, zc), (_arc_mid((rc, zc), R_OUT, 0, 90), (rc, H)),
                       (LIP_ID / 2, H), (LIP_ID / 2, H - WALL), (rc, H - WALL),
                       (_arc_mid((rc, zc), R_OUT - WALL, 90, 0), (ri, zc))])
    nut = body.union(collar).cut(L.cyl(D / 2 + 0.01, -1.0, HEX_H + 1.0))
    e = 0.05                                                           # cones start outside the faces
    r = CSK_D / 2 + e
    for z, u in ((-e, 1), (HEX_H + e, -1)):
        nut = nut.cut(cq.Workplane("XY").newObject([cq.Solid.makeCone(r, 0.0, r, cq.Vector(0, 0, z), cq.Vector(0, 0, u))]))
    return nut


def insert() -> cq.Workplane:
    ri, zc, rc = COLLAR_OD / 2 - WALL, H - R_OUT, COLLAR_OD / 2 - R_OUT
    return _revolve([(INSERT_ID / 2, HEX_H), (ri, HEX_H), (ri, zc), (_arc_mid((rc, zc), R_OUT - WALL, 0, 90), (rc, H - WALL)),
                     (INSERT_ID / 2, H - WALL)])


def drawing():
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound([steel().val(), insert().val()])])


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
