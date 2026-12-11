"""Thorlabs MB3030/M aluminum breadboard, 300 x 300 x 12.7 mm, M6 taps on 25 mm centers: our reconstruction and the vendor STEP.

Sources: the maker's drawing 0738-e0w.pdf (rev B, "ALUMINIUM BREADBOARD 300 X 300 X 12.7mm") for the size,
the 144 M6 x 1.0 taps on a 25.0 mm grid 12.5 mm in from each edge, the 4 counterbored M6 holes 25.0 mm
in from the edges and the R3.0 corners, and the maker's STEP 0738-e0w.step (cached, not committed) for
the hole diameters and counterbore depth (see part.yaml).

Frame: z up, origin at the center of the TOP face (the bottom is z = -12.7); x and y along the edges.
Tap (i, j), i, j = 0..11, is at x = -137.5 + 25 i, y = -137.5 + 25 j.
"""
from __future__ import annotations

import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))   # cad/library: libcad
ROOT = HERE.parents[3]
STEP = ROOT / "cad" / "vendor-cache" / "thorlabs" / "MB3030_M" / "0738-e0w.step"

L, T = 300.0, 12.7            # drawing, high
PITCH, EDGE = 25.0, 12.5      # drawing: 25.0 mm grid, first tap 12.5 mm from each edge, high
N = 12                        # drawing: 144 x M6 x 1.0 tapped holes, high
R_CORNER = 3.0                # drawing: 4 x R3.0, high
CSK_D, EDGE_CH, CB_CH_D = 7.0, 0.3, 11.5   # STEP (issue 48): tap countersinks 1.0 x 45 deg both faces, 0.3 x 45 deg on
                                        # the top and bottom edges, counterbores chamfered to 11.5; high
D_TAP = 5.0                   # STEP: M6 tap drill, through, with 1.0 mm countersinks top and bottom (the thread not drawn), high
CB_AT = 125.0                 # drawing: counterbored holes 25.0 mm from the edges (250.0 mm apart), high
D_CB, CB_DEPTH, D_CLR = 11.0, 6.2, 6.6   # STEP: counterbore dia 11.0 x 6.2 deep from the top, M6 clearance dia 6.6, high

FIRST = -L / 2 + EDGE         # -137.5
TAPS = [(FIRST + PITCH * i, FIRST + PITCH * j) for i in range(N) for j in range(N)]
CBORES = [(sx * CB_AT, sy * CB_AT) for sx in (-1, 1) for sy in (-1, 1)]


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


def own():
    plate = cq.Workplane("XY").rect(L, L).extrude(-T).edges("|Z").fillet(R_CORNER)
    plate = plate.faces(">Z").chamfer(EDGE_CH).faces("<Z").chamfer(EDGE_CH)
    plate = _cut_at(plate, _hole_tool(D_TAP, CSK_D), TAPS)
    return _cut_at(plate, _hole_tool(D_CB, CB_CH_D, D_CLR, -CB_DEPTH), CBORES)


def vendor():
    if not STEP.exists():
        return None
    raw = cq.importers.importStep(str(STEP)).val()
    # maker's frame: thickness along y (0..12.7, counterbores open at y = 12.7), centered in x and z.
    # Ours: x = x_m, y = -z_m, z = y_m - 12.7, a 90 degree turn about x.
    return cq.Workplane("XY").newObject([raw.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 90).translate(cq.Vector(0, 0, -T))])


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
    "top_face": dict(origin=(0.0, 0.0, 0.0), normal=(0, 0, 1)),
    "bottom_face": dict(origin=(0.0, 0.0, -T), normal=(0, 0, -1)),
    "hole_grid": dict(origin=(FIRST, FIRST, 0.0), normal=(0, 0, 1), pitch=PITCH, count=(N, N), first_from_edge=EDGE,
                      thread="M6 x 1.0", points=[(x, y, 0.0) for x, y in TAPS]),
    "counterbores": dict(origin=(0.0, 0.0, 0.0), normal=(0, 0, 1), screw="M6 socket head cap screw",
                         seat_z=-CB_DEPTH, points=[(x, y, 0.0) for x, y in CBORES]),
}
