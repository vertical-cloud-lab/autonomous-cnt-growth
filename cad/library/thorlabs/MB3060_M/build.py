"""Thorlabs MB3060/M aluminum breadboard, 300 x 600 x 12.7 mm, 288 M6 taps on 25 mm centers: our
reconstruction and the vendor STEP.

Sources: the maker's drawing 6281-e0w.pdf ("MB3060/M", 5.86 kg: 600.0 x 300.0 x 12.7 mm, 288 x M6 x 1.0
tapped holes on a 25.0 mm grid 12.5 mm in from each edge, 5 counterbored holes to suit M6 socket cap
screws, 4 x R3.0 corners) and the maker's STEP 6281-e0w.step (cached, not committed). Hole diameters
and the counterbore depth are the MB3030/M's, read from that part's STEP (same product family).

Frame: z up, origin at the center of the TOP face (bottom at z = -12.7); x along the 600 mm length,
y along the 300 mm width. Tap (i, j), i = 0..23, j = 0..11, is at x = -287.5 + 25 i, y = -137.5 + 25 j.

own(markings=True) engraves the THORLABS logo and "MB3060/M" on the -y edge face as Thorlabs' STEP does, 7.5 mm in from
the -x end, with MB3030/M's marking_faces() (same layout; this part number's letter boxes measured on this STEP).
"""
from __future__ import annotations

import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))   # cad/library: libcad
ROOT = HERE.parents[3]
STEP = ROOT / "cad" / "vendor-cache" / "thorlabs" / "MB3060_M" / "6281-e0w.step"

LX, LY, T = 600.0, 300.0, 12.7          # drawing, high
PITCH, EDGE = 25.0, 12.5                # drawing, high
NX, NY = 24, 12                         # drawing: 288 taps, high
R_CORNER = 3.0                          # drawing, high
CSK_D, EDGE_CH, CB_CH_D = 7.0, 0.3, 11.5   # STEP (issue 48): tap countersinks 1.0 x 45 deg both faces, 0.3 x 45 deg on
                                        # the top and bottom edges, counterbores chamfered to 11.5; high
D_TAP = 5.0                             # MB3030/M STEP (same family), medium
D_CB, CB_DEPTH, D_CLR = 11.0, 6.2, 6.6  # MB3030/M STEP (same family), medium
CBORES = [(-275.0, -125.0), (-275.0, 125.0), (275.0, -125.0), (275.0, 125.0), (0.0, 0.0)]  # drawing 550 / 275 / 250 / 125; the fifth at the center (STEP)

X0, Y0 = -LX / 2 + EDGE, -LY / 2 + EDGE
TAPS = [(X0 + PITCH * i, Y0 + PITCH * j) for i in range(NX) for j in range(NY)]


# the part number's letter boxes on the -y edge face, measured on this STEP (u from the -x end, z); the logo is MB3030/M's
MARK_PN = [(39.735, 43.101, -8.225, -4.725), (43.819, 46.421, -8.225, -4.725), (46.870, 49.114, -8.270, -4.725),
           (49.562, 51.806, -8.270, -4.725), (52.165, 54.498, -8.270, -4.725), (54.947, 57.190, -8.270, -4.725),
           (57.415, 58.773, -8.225, -4.725), (59.075, 62.440, -8.225, -4.725)]


def _mb3030():
    import importlib.util
    spec = importlib.util.spec_from_file_location("tl_mb3030m", HERE.parent / "MB3030_M" / "build.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def tap(i: int, j: int) -> tuple[float, float]:
    return (X0 + PITCH * i, Y0 + PITCH * j)


def _hole_tool(d: float, csk_d: float, d2: float | None = None, z_cb: float | None = None) -> cq.Solid:
    """A through hole at the origin from z = 0 down to -T with 45 deg countersinks to csk_d at both faces (the taps,
    Thorlabs' STEP, issue 48), or with d2 and z_cb: a counterbore d down to z_cb, chamfered csk_d at the top, then d2."""
    import libcad as _L
    if z_cb is None:
        c = (csk_d - d) / 2
        pts = [(0, 1), (csk_d / 2 + 1, 1), (csk_d / 2 + 1, 0), (csk_d / 2, 0), (d / 2, -c), (d / 2, -T + c),
               (csk_d / 2, -T), (csk_d / 2 + 1, -T), (csk_d / 2 + 1, -T - 1), (0, -T - 1)]
    else:
        c = (csk_d - d) / 2
        pts = [(0, 1), (csk_d / 2 + 1, 1), (csk_d / 2 + 1, 0), (csk_d / 2, 0), (d / 2, -c), (d / 2, z_cb), (d2 / 2, z_cb),
               (d2 / 2, -T - 1), (0, -T - 1)]
    return _L.revolve_profile(pts).val()


def _cut_at(plate, tool: cq.Solid, points):
    return plate.cut(cq.Workplane("XY").newObject([cq.Compound.makeCompound([tool.moved(cq.Location(cq.Vector(x, y, 0)))
                                                                               for x, y in points])]))


def own(markings: bool = False):
    plate = cq.Workplane("XY").rect(LX, LY).extrude(-T).edges("|Z").fillet(R_CORNER)
    plate = plate.faces(">Z").chamfer(EDGE_CH).faces("<Z").chamfer(EDGE_CH)
    plate = _cut_at(plate, _hole_tool(D_TAP, CSK_D), TAPS)
    plate = _cut_at(plate, _hole_tool(D_CB, CB_CH_D, D_CLR, -CB_DEPTH), CBORES)
    if markings:
        tool = _mb3030().marking_tool(-LX / 2, -LY / 2, "MB3060/M", MARK_PN)
        plate = plate.cut(cq.Workplane("XY").newObject([tool]))
    return plate


def vendor():
    if not STEP.exists():
        return None
    raw = cq.importers.importStep(str(STEP)).val()
    bb = raw.BoundingBox()
    # move the maker's solid so its thickness runs along z, top face at z = 0, centered (see part.yaml)
    if bb.zlen < 20 and bb.xlen > bb.ylen:          # already flat, long side along x
        s = raw
    elif bb.ylen < 20:                               # thickness along y (the MB3030/M STEP's layout)
        s = raw.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 90)
    else:
        s = raw
    bb = s.BoundingBox()
    if bb.ylen > bb.xlen:
        s = s.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 90)
        bb = s.BoundingBox()
    s = s.translate(cq.Vector(-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmax))
    return cq.Workplane("XY").newObject([s])


def build(source: str = "auto", **kw):
    """(workplane, source used), the cad/library/libcad.py convention."""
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
    "top_face": dict(origin=(0.0, 0.0, 0.0), normal=(0, 0, 1)),
    "bottom_face": dict(origin=(0.0, 0.0, -T), normal=(0, 0, -1)),
    "hole_grid": dict(origin=(X0, Y0, 0.0), normal=(0, 0, 1), pitch=PITCH, count=(NX, NY), first_from_edge=EDGE,
                      thread="M6 x 1.0, through"),
    "counterbores": dict(origin=(0.0, 0.0, 0.0), normal=(0, 0, 1), screw="M6 socket head cap screw",
                         points=[(x, y, 0.0) for x, y in CBORES]),
}
