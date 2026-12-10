"""Accu-Glass Products 101040: 9D air service cable assembly, molded male/female D-type connectors on both
ends, 10 ft long. Envelope only: the air-side female hood that plugs onto the 9D-K40's air-side male shell.

Source: product page (part number, description, $98.00, read 2026-12-10). No drawing or STEP is offered;
the hood is a generic molded DE-9 envelope (low confidence): 31 x 16 mm hood, 38 mm long, 6 mm cable.
Frame: axis z, z = 0 the mating face, the hood and cable toward -z.
"""
from __future__ import annotations

import cadquery as cq

HOOD_W, HOOD_H, HOOD_L = 31.0, 16.0, 38.0   # assumed (generic molded DE-9), low
CABLE_D = 6.0                                # assumed, low


def own(cable: float = 80.0):
    hood = cq.Workplane("XY").rect(HOOD_W, HOOD_H).extrude(-HOOD_L)
    hood = hood.edges("|Z").fillet(3.0)
    tail = cq.Workplane("XY").circle(CABLE_D / 2 + 1.5).extrude(-12.0).translate((0, 0, -HOOD_L))
    part = hood.union(tail)
    if cable > 0:
        part = part.union(cq.Workplane("XY").circle(CABLE_D / 2).extrude(-cable).translate((0, 0, -HOOD_L - 12.0)))
    return part


def vendor():
    return None


def build(source: str = "auto", **kw):
    """(workplane, source used), the cad/library/libcad.py convention: the maker's CAD from the cache
    for "auto" or "vendor" when it is there, otherwise own(), the reconstruction ("drawing")."""
    if source in ("auto", "vendor"):
        v = vendor()
        if v is not None:
            return v, "vendor"
        if source == "vendor":
            raise FileNotFoundError("vendor CAD not cached: run cad/library/fetch_vendor_cad.py")
    return own(**kw), "drawing"


DATUMS = {
    "mating_face": dict(origin=(0.0, 0.0, 0.0), normal=(0, 0, 1)),
    "cable_exit": dict(origin=(0.0, 0.0, -HOOD_L - 12.0), normal=(0, 0, -1)),
}
