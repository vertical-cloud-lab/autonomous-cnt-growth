"""Dwyer ADPS-08-2-N: adjustable differential pressure switch, 0.08 to 1.20 in. w.c., SPDT, M20 gland.

Part frame (part.yaml `frame`): origin on the housing axis at the back (wall) face, +Z out of the
wall, +Y up (ports point down, the mounting orientation Dwyer specifies). Reconstruction from Dwyer
Bulletin E-80-ADPS's drawing: 57 mm deep, 4 lugs with 4.5 mm holes 65 mm apart, 50 mm rear bracket
holes, 18 mm base, two 6 mm barbs pointing down with P1 7 mm from the back, P2 18 mm in front of P1,
both ending 59 mm below the center. The housing diameter is an estimate and the lugs' vertical positions
and the gland's are drawn but not dimensioned; DwyerOmega's CAD is on TraceParts behind an account.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

DEPTH = 57.0            # drawing: 2-1/4 in. [57]
BASE = 18.0             # drawing: 45/64 in. [18]
R_HOUSING = 42.5        # estimate: housing about 85 dia (not dimensioned)
LUG_X = 65.0 / 2        # drawing: lug holes 2-9/16 in. [65] apart
# The drawing is drawn to its mm values (side and rear views measure 57.0, 18.0, 7.0, 18.0, 65.0 and 50.0 mm at one
# 0.857 pt/mm scale); each inch fraction is the nearest 1/64 in. except 51/64, which should read 45/64 (issue 48 check).
LUG_Y = (32.5, -32.5)   # drawn, not dimensioned: front and rear views both put the lug holes on a 65 mm square about
                        # the axis (vector drawing, 2026-12-11; was +31 / -50, scaled from a raster)
D_LUG_HOLE, LUG_W, LUG_T = 4.5, 8.5, 3.0   # drawing: ø11/64 [4.5], lug width 21/64 [8.5]; thickness estimate
BRACKET_X = 50.0 / 2    # drawing: 1-31/32 [50] inner holes for the A-288/A-289 bracket
PORT_Z = {"P1_high": 7.0, "P2_low": 25.0}   # drawing: P1 9/32 [7] from the back face; 51/64 [18] is P1 to P2 (its
                                            # arrows end on the two port centerlines), so P2 sits 25 from the back
PORT_Y_END, D_BARB = -59.0, 6.0             # drawing: 2-21/64 [59] below the center, ø15/64 [6]
GLAND_Z = 42.4          # drawn, not dimensioned: the side view's gland spans 30.5 to 54.3 from the back (was 36, which
                        # put the gland over P2)

DATUMS = {
    "wall_face": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0), "note": "mount vertical, ports down"},
    "lug_holes": {"points": [(sx * LUG_X, y, 0.0) for sx in (-1, 1) for y in LUG_Y], "diameter": D_LUG_HOLE,
                  "axis": (0.0, 0.0, 1.0), "note": "vertical positions scaled (low); horizontal 65 mm from the drawing"},
    "bracket_holes": {"points": [(-BRACKET_X, 0.0, 0.0), (BRACKET_X, 0.0, 0.0)], "note": "A-288 L / A-289 S bracket, 3.5 x 8 mm screws"},
    "port_P1_high": {"origin": (0.0, PORT_Y_END, PORT_Z["P1_high"]), "normal": (0.0, -1.0, 0.0), "barb_od": D_BARB,
                     "tube": "1/4 in. (6 mm) ID, 5/16 in. OD"},
    "port_P2_low": {"origin": (0.0, PORT_Y_END, PORT_Z["P2_low"]), "normal": (0.0, -1.0, 0.0), "barb_od": D_BARB},
    "cable_gland": {"origin": (0.0, -R_HOUSING, GLAND_Z), "normal": (0.0, -1.0, 0.0), "thread": "M20"},
}


def drawing() -> cq.Workplane:
    prof = [(0.0, 0.0), (R_HOUSING - 2.0, 0.0), (R_HOUSING - 2.0, BASE), (R_HOUSING, BASE), (R_HOUSING, DEPTH - 8.0),
            (R_HOUSING - 6.0, DEPTH - 1.5), (R_HOUSING - 12.0, DEPTH), (0.0, DEPTH)]
    body = L.revolve_profile(prof)
    knob = L.cyl(14.0, DEPTH - 0.5, DEPTH + 0.0)       # scaled setpoint knob ring (photo, low)
    body = body.union(knob)
    for sx in (-1, 1):
        for y in LUG_Y:
            x = sx * LUG_X
            # lug: a strip from the housing edge out past the hole
            ang_r = (x ** 2 + y ** 2) ** 0.5
            ux, uy = x / ang_r, y / ang_r
            lug = (cq.Workplane("XY").rect(ang_r - R_HOUSING + 2 + LUG_W / 2 + 6, LUG_W).extrude(LUG_T)
                   .translate(((ang_r + R_HOUSING) / 2 - 1, 0, 0)))
            import math
            lug = lug.rotate((0, 0, 0), (0, 0, 1), math.degrees(math.atan2(uy, ux)))
            lug = lug.cut(L.cyl(D_LUG_HOLE / 2, -1, LUG_T + 1, x, y))
            body = body.union(lug)
    def down(wp_along_z, y0, z):  # a solid drawn along +Z from 0, turned to point along -Y from (0, y0, z)
        return wp_along_z.rotate((0, 0, 0), (1, 0, 0), 90).translate((0, y0, z))

    for z in PORT_Z.values():  # barbs pointing down, ending 59 mm below the center
        length = -PORT_Y_END - (R_HOUSING - 3.0)
        barb = L.cyl(D_BARB / 2, 0.0, length).union(L.cyl(D_BARB / 2 + 0.6, length - 6.0, length - 3.0))
        body = body.union(down(barb, -(R_HOUSING - 3.0), z))
    gland = cq.Workplane("XY").polygon(6, 27.0).extrude(12.0).union(L.cyl(8.0, 12.0, 16.0))
    body = body.union(down(gland, -(R_HOUSING - 2.0), GLAND_Z))
    for sx in (-1, 1):
        body = body.cut(L.cyl(1.75, -1, 4.0, sx * BRACKET_X, 0.0))
    return body.clean()


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    print(used, [round(x, 2) for x in L.bbox_dims(wp)])
