"""Transducer Techniques GSO-100 (100 g, about 1 N) precision gram load cell: our reconstruction.

Source: the maker's dimensioned drawing on the product page (gso-series-load-cell-specifications.png,
"Dimensions in Inches, GSO-10 through 1000"), read 2026-12-10, and the product photo for the flexure
slot and the cable exit (see part.yaml). No vendor CAD is published, so there is no vendor() model.

Frame: x along the 1.350 in. length from the cable end, y across the 0.900 in. width (centered),
z up the 0.630 in. height (load axis) from the mounting face. The cell bolts down through the
counterbored hole near the cable end (one 6-32 socket head cap screw); the load goes in at the 6-32
tapped-through load point near the other end, along z, in tension or compression.
"""
from __future__ import annotations

import cadquery as cq

IN = 25.4
L, W, H = 1.350 * IN, 0.900 * IN, 0.630 * IN      # drawing, high
X_BOLT = 0.175 * IN                               # drawing: bolt-down hole from the cable end, high
X_LOAD = X_BOLT + 1.050 * IN                      # drawing: 1.050 in. hole to hole, high
GAP = 0.080 * IN                                  # drawing ".080 TYP": flexure gaps, medium (placement from the photo)
D_632 = 0.138 * IN                                # 6-32 UNC major diameter (ASME B1.1), high
D_CLR = 0.144 * IN                                # 6-32 close-fit clearance (No. 27 drill), medium
D_CB, CB_DEPTH = 0.250 * IN, 0.150 * IN           # counterbore for the No. 6 SHCS head (0.226 in.), low
CABLE_D, CABLE_STUB = 3.2, 25.0                   # 4-conductor shielded cable, 10 ft; diameter assumed, low


def own(capacity: str = "GSO-100"):
    body = cq.Workplane("XY").box(L, W, H, centered=(False, True, False))
    # parallelogram flexure: a through slot across the width between the two ends (photo), and the
    # 0.080 in. reliefs that leave the load end free of the mounting face and the fixed end free of
    # the load side (drawing ".080 TYP", placement from the photo)
    x0, x1 = 0.36 * IN, 1.04 * IN
    slot = cq.Workplane("XY").box(x1 - x0, W + 2, GAP, centered=(False, True, False)).translate((x0, 0, H / 2 - GAP / 2))
    body = body.cut(slot)
    for xc in (x0, x1):
        body = body.cut(cq.Workplane("XZ").center(xc, H / 2).circle(GAP).extrude(W / 2 + 1, both=True))
    relief_bottom = cq.Workplane("XY").box(L - x1 + 1, W + 2, GAP, centered=(False, True, False)).translate((x1, 0, -0.01))
    relief_top = cq.Workplane("XY").box(x0 + 1, W + 2, GAP, centered=(False, True, False)).translate((-1, 0, H - GAP + 0.01))
    body = body.cut(relief_bottom).cut(relief_top)
    # bolt-down hole (counterbored from the top) and tapped load point (modeled at the major diameter)
    body = body.cut(cq.Workplane("XY").center(X_BOLT, 0).circle(D_CLR / 2).extrude(H + 2).translate((0, 0, -1)))
    body = body.cut(cq.Workplane("XY").center(X_BOLT, 0).circle(D_CB / 2).extrude(CB_DEPTH + 1)
                    .translate((0, 0, H - GAP - CB_DEPTH)))
    body = body.cut(cq.Workplane("XY").center(X_LOAD, 0).circle(D_632 / 2).extrude(H + 2).translate((0, 0, -1)))
    # cable with a molded strain relief at the cable end (photo), stub only
    relief = cq.Workplane("YZ").center(-W / 2 + 0.22 * IN, 0.20 * IN).circle(2.6).extrude(-6.0)
    cable = cq.Workplane("YZ").center(-W / 2 + 0.22 * IN, 0.20 * IN).circle(CABLE_D / 2).extrude(-CABLE_STUB)
    return body.union(relief).union(cable)


def vendor():
    return None      # no vendor CAD published (product page and support pages checked 2026-12-10)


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
    "mount_face": dict(origin=(X_BOLT, 0.0, 0.0), normal=(0, 0, -1)),        # seat under the fixed end
    "bolt_down_seat": dict(origin=(X_BOLT, 0.0, H - GAP - CB_DEPTH), normal=(0, 0, 1)),  # 6-32 SHCS head seat
    "load_point": dict(origin=(X_LOAD, 0.0, H), normal=(0, 0, 1)),          # 6-32 tapped through; load axis z
    "load_point_bottom": dict(origin=(X_LOAD, 0.0, 0.0), normal=(0, 0, -1)),
    "cable_exit": dict(origin=(-CABLE_STUB, -W / 2 + 0.22 * IN, 0.20 * IN), normal=(-1, 0, 0)),
}
