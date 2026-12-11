"""Thorlabs AV4/M Sorbothane bumper (vibration-damping foot), dia 27.0 x 25.4 mm, M6 insert: our reconstruction and the vendor STEP.

Sources: the maker's drawing etn017397-e0w.pdf (rev A, "SORBOTHANE BUMPER 27mm (SET OF 4)") for the
diameter, height and the 10.0 mm M6 thread, and the maker's STEP etn017397-e0w.step (cached, not
committed) for the insert (see part.yaml). One foot; the BOM line buys a set of 4.

Frame: z up, origin at the center of the bottom (floor-side) face; the M6 insert opens on the top face,
where a breadboard's M6 tap is fastened to it with an M6 setscrew or cap screw.
"""
from __future__ import annotations

import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))   # cad/library: libcad
ROOT = HERE.parents[3]
STEP = ROOT / "cad" / "vendor-cache" / "thorlabs" / "AV4_M" / "etn017397-e0w.step"

D, H = 27.0, 25.4              # drawing, high
D_M6, DEPTH = 6.0, 10.0        # drawing: M6 thread, 10.0 mm (modeled at the 6.0 mm major diameter), high
D_INSERT = 7.5                 # STEP: threaded insert outside diameter, high


def own():
    """The bumper and its threaded insert, two solids as in the maker's STEP (issue 48): the insert (7.5 OD, the M6
    drawn at its 6.0 major diameter) sits in a 7.5 pocket 10.0 deep in the Sorbothane."""
    foot = cq.Workplane("XY").circle(D / 2).extrude(H)
    foot = foot.cut(cq.Workplane("XY").workplane(offset=H).circle(D_INSERT / 2).extrude(-DEPTH))
    insert = cq.Workplane("XY").workplane(offset=H - DEPTH).circle(D_INSERT / 2).circle(D_M6 / 2).extrude(DEPTH)
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound([foot.val(), insert.val()])])


def vendor():
    if not STEP.exists():
        return None
    raw = cq.importers.importStep(str(STEP)).val()
    # maker's frame: axis along y, bottom face at y = -16.4, insert at y = +9.0. Ours: x = x_m, y = -z_m,
    # z = y_m + 16.4, a 90 degree turn about x.
    return cq.Workplane("XY").newObject([raw.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 90).translate(cq.Vector(0, 0, 16.4))])


def build(source: str = "auto", **kw):
    """(workplane, source used), the cad/library/libcad.py convention: the maker's CAD from the cache
    for "auto" or "vendor" when it is there, otherwise own(), the reconstruction ("drawing")."""
    import libcad as _L          # the render guard: renders and CNT_VENDOR_CAD=off keep the reconstruction (issue 48)
    if source == "vendor" or (source == "auto" and _L.vendor_allowed()):
        v = vendor()
        if v is not None:
            _L.VENDOR_USED.add(_L.ref_of(HERE))   # arms libcad's write guard in this process
            return v, "vendor"
        if source == "vendor":
            raise FileNotFoundError("vendor CAD not cached: run cad/library/fetch_vendor_cad.py")
    return own(**kw), "drawing"


DATUMS = {
    "bottom_face": dict(origin=(0.0, 0.0, 0.0), normal=(0, 0, -1)),
    "top_face": dict(origin=(0.0, 0.0, H), normal=(0, 0, 1), thread="M6 x 1.0 insert, 10.0 mm deep"),
}
