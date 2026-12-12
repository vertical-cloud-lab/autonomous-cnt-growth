"""McMaster-Carr 91828A251: 18-8 stainless hex nut, M6 x 1 mm (10 mm across flats x 5.0 mm, as McMaster's STEP and DIN 934;
the earlier ISO 4032 5.2 mm was 4 % thick, found by the PR 40 vendor-CAD check). The corner rounds, the 30 degree
chamfers on both faces and the countersinks at both ends of the thread are measured from McMaster's STEP (cached
privately, otherwise used only to check the drawing; issue 48). By default the thread is drawn at its major diameter (plus
0.01 mm a side, so an M6 screw drawn at 6.0 touches nothing); build(threads=True) draws the helical thread.

Part frame: +Z along the thread axis; origin at the center of one bearing face; the nut spans z = 0 to 5.0.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
sys.path.insert(0, str(HERE.parents[1] / "standards"))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402
import threads as TH  # noqa: E402

AF, H, D = 10.0, 5.0, 6.0
# McMaster's STEP (issue 48): hex corners rounded r 0.15 (11.50 across corners); a 30 degree chamfer on both faces from a
# 10.0 mm circle; a 90 degree countersink 6.7 mm across at both ends of the thread
CORNER_R, CHAMFER_D, CSK_D = 0.15, 10.0, 6.7
DATUMS = {"bearing_face": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0)}, "far_face": {"origin": (0.0, 0.0, H), "normal": (0.0, 0.0, 1.0)}}


# The thread (threads=True; cad/library/standards/THREADS.md): M6 x 1 right hand, internal, in McMaster's form (crest
# and root flats P/8, depth 3H/4, 60 degrees: the bore at the minor diameter 4.70), its phase fitted to McMaster's STEP;
# the countersinks then bevel the thread's crests as the STEP shows
THREAD = TH.Form(1.0, D, 1.0 / 8, 1.0 / 8, 60.0, external=False)
PHASE = 0.9375                       # mm along +Z: the middle of the root flat (at the major diameter) at +X


def drawing(threads: bool = False):
    hexa = cq.Workplane("XY").polygon(6, AF / math.cos(math.pi / 6)).extrude(H).edges("|Z").fillet(CORNER_R)
    r0, t = CHAMFER_D / 2, math.tan(math.radians(60))
    chamf = (cq.Workplane("XZ").polyline([(0, 0), (r0, 0), (r0 + H / 2 * t, H / 2), (r0, H), (0, H)]).close()
             .revolve(360, (0, 0, 0), (0, 1, 0)))
    bore = THREAD.minor / 2 if threads else D / 2 + 0.01
    nut = hexa.intersect(chamf).cut(L.cyl(bore, -1.0, H + 1.0))
    e = 0.05                                                   # the cones start outside the faces: no coincident faces
    r = CSK_D / 2 + e
    for z, u in ((-e, 1), (H + e, -1)):
        nut = nut.cut(cq.Workplane("XY").newObject([cq.Solid.makeCone(r, 0.0, r, cq.Vector(0, 0, z), cq.Vector(0, 0, u))]))
    if threads:
        nut = TH.cut(nut, TH.internal_cutter(THREAD, -1.0, H + 1.0, PHASE, "right"))
    return nut


def build(source: str = "auto", threads: bool = False):
    """threads=False (default): the bore at the major diameter, light enough for assemblies; True: the helical internal
    thread."""
    return L.choose(HERE, lambda: drawing(threads), source)
