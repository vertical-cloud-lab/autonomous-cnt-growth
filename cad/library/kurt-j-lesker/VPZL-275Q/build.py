"""Kurt J. Lesker VPZL-275Q: VIEWPORT, ZERO LENGTH, FUSED SILICA, 2-3/4" CF (DN40CF), non-rotatable.

Reconstruction 11 (2026-12-10) from Lesker's own tessellated model (inline 3D viewer, check-only, not committed),
its shaded drawing and spec table, and ISO/TS 3669-2:2007; every number's source and uncertainty in part.yaml.
The viewport is made to a different drawing from Lesker's own flanges: OD 2.7499 in. with 0.032 in. chamfers,
recess 1.902 in., a vertical inner knife flank and a 0.051 in. deep inner floor with a relief groove in it. The
fused-silica disc (1.745 x 0.125 in.) sits 0.024 in. below the air-side face, held at its edge by a thin metal
sleeve whose conical membrane is welded to a lip at the air end of the 1.420 in. view bore.
Frame (unchanged, the in-situ model's): mm, +Z from vacuum to air, the seal (knife-edge) face at z = 0 facing -z,
the air-side face at z = T. Unlike the other CF parts, the 6 clearance holes are ON +x (0, 60, ... degrees, as on
Lesker's model and as the in-situ model places its bolts); the leak-check grooves are on +-y.
JOINT_GAP keeps its old meaning (face gap with the knife edges just touching a free 2.032 gasket), now from the
measured knife tips: 0.711. A made-up joint has zero gap (Lesker: tighten until the faces meet); see VZCUA38's
installed shape and crush().
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import libcad  # noqa: E402

_s = importlib.util.spec_from_file_location("lesker_cf", HERE.parent / "_cf.py")
CF = importlib.util.module_from_spec(_s)
_s.loader.exec_module(CF)

VENDOR, PN = "kurt-j-lesker", "VPZL-275Q"
SIZE = "DN40CF"
KNIFE = CF.knife(SIZE, "VPZL-275Q")
OD, T, BC, N_BOLT, HOLE = CF._in(2.7499), CF._in(0.500), CF._in(2.312), 6, CF._in(0.265)
CHAMFER = CF._in(0.032)
RECESS_D, RECESS_H = KNIFE["recess_d"], KNIFE["wall_z"]          # 48.311, 1.825 at the wall
KNIFE_D, KNIFE_H = KNIFE["tip_d"], KNIFE["wall_z"] - KNIFE["tip_z"]   # 41.913; tip 0.660 below the face
FLOOR_Z = KNIFE["floor_z"]                                         # 1.295 inner floor
FLOOR_GROOVE = (CF._in(0.740), CF._in(0.790), CF._in(0.040))      # relief groove in the inner floor: r, r, depth (STEP)
BORE = CF._in(1.420)                                               # view bore (the spec's 1.40 in. rounded down)
VIEW, VIEW_SPEC = BORE, CF._in(1.40)
LIP_R, Z_LIP0, Z_LIP1 = CF._in(0.720), CF._in(0.200), 6.1423       # membrane weld lip (r 18.034 to 18.288; Lesker's STEP)
STEP_D, Z_STEP = CF._in(1.655), T - CF._in(0.215)                  # 42.04 counterbore from 5.08 to 7.239
POCKET_D = CF._in(1.8299)                                          # air-side counterbore 46.48, 5.461 deep
WIN_D, WIN_T = CF._in(1.745), CF._in(0.125)                        # fused silica disc
WIN_Z1 = T - CF._in(0.024)                                         # 12.090: the glass's air face
WIN_Z0 = WIN_Z1 - WIN_T                                            # 8.915: its vacuum face
WIN_BEAD_D = CF._in(1.747)                                           # 44.374 below the sleeve's end at 11.836 (Lesker's STEP)
# Sleeve (Lesker's VacuCAD STEP, issue 48): a 0.254 (0.010 in.) wall in a 30 degree cone from the lip, flat to r 21.908,
# a bend (0.254 inside, 0.508 outside, centered at r 21.908, z 8.153) into the cylinder that holds the glass, OD 44.831
SLV_IN0, SLV_IN1, SLV_OUT1 = (CF._in(0.710), 6.2889), (20.8234, 7.8994), (20.8915, 7.6454)
BEND_C, SLV_OD, SLV_END = (CF._in(0.8625), CF._in(0.321)), CF._in(1.765), CF._in(0.466)
SLOT_R = SLOT_DEPTH = CF._in(0.026)                                # leak-check grooves: 1.32 wide, 0.66 deep
GASKET_T = CF._in(0.080)
JOINT_GAP = round(GASKET_T - KNIFE["tip_z"] - CF.knife(SIZE)["tip_z"], 3)   # 0.711 hand-tight (see docstring)
MADE_UP_GAP = CF.MADE_UP_GAP
DATUMS = {
    "seal_face": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0), "xref": (1.0, 0.0, 0.0), "bolt_circle": BC,
                  "bolts": "6 x 1/4-28 through clearance holes 6.731, holes on xref",
                  "gasket": "kurt-j-lesker/VZCUA38", "note": "knife edge 41.913 at 0.660 in a 48.311 x 1.825 recess"},
    "air_face": {"origin": (0.0, 0.0, T), "normal": (0.0, 0.0, 1.0), "xref": (1.0, 0.0, 0.0)},
    "window_outer": {"origin": (0.0, 0.0, WIN_Z1), "normal": (0.0, 0.0, 1.0), "clear_aperture": VIEW},
    "window_inner": {"origin": (0.0, 0.0, WIN_Z0), "normal": (0.0, 0.0, -1.0)},
}


def hole_points():
    return libcad.bolt_circle(N_BOLT, BC, 0.0)


def flange_body() -> cq.Workplane:
    fl = CF.disc(OD, T, 0.0, CHAMFER, z0=T)
    fl = fl.cut(CF.flip(CF.recess_cutter(KNIFE, BORE / 2), 0.0))
    fl = fl.cut(CF._rev([(0, -1.0), (BORE / 2, -1.0), (BORE / 2, Z_LIP1), (LIP_R, Z_LIP1), (LIP_R, Z_LIP0),
                         (STEP_D / 2, Z_LIP0), (STEP_D / 2, Z_STEP), (POCKET_D / 2, Z_STEP), (POCKET_D / 2, T + 1),
                         (0, T + 1)]))
    r0, r1, d = FLOOR_GROOVE
    fl = fl.cut(libcad.ring(r1, r0, FLOOR_Z - 0.01, FLOOR_Z + d))
    # no OD groove: Lesker's model of this viewport has a plain OD from chamfer to chamfer
    fl = fl.cut(CF._wp([CF._hole_cutter(HOLE / 2, 0.0, T, 0.0, x, y) for x, y in hole_points()]))   # square-edged
    return fl.cut(CF.flip(CF.leak_slots(SIZE, KNIFE, OD, angles=(90.0, 270.0), r=SLOT_R, depth=SLOT_DEPTH), 0.0))


def _arc(c, r, a0, a1, n=8):
    """Points on a quarter-bend arc (r, z plane), center c, from angle a0 to a1 in degrees (end points excluded)."""
    import math
    return [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(1, n)]


def sleeve() -> cq.Workplane:
    """Thin metal sleeve brazed to the glass edge; its conical membrane is welded to the lip at r 18.03 to 18.29."""
    c, ro, ri = BEND_C, SLV_OD / 2 - BEND_C[0], WIN_D / 2 - BEND_C[0]       # bend radii 0.508 outside, 0.254 inside
    pts = [(BORE / 2, Z_LIP1), (LIP_R, Z_LIP1), SLV_OUT1, (c[0], c[1] - ro)]
    pts += _arc(c, ro, -90.0, 0.0) + [(SLV_OD / 2, c[1]), (SLV_OD / 2, SLV_END), (WIN_D / 2, SLV_END), (WIN_D / 2, c[1])]
    pts += _arc(c, ri, 0.0, -90.0) + [(c[0], c[1] - ri), SLV_IN1, SLV_IN0]
    return CF._rev(pts)


def window() -> cq.Workplane:
    """The fused-silica disc alone (for transparent rendering)."""
    return libcad.cyl(WIN_D / 2, WIN_Z0, SLV_END).union(libcad.cyl(WIN_BEAD_D / 2, SLV_END, WIN_Z1))


def flange() -> cq.Workplane:
    """Flange and sleeve (everything but the glass)."""
    return CF._wp(flange_body().solids().vals() + sleeve().solids().vals())


def reconstruction() -> cq.Workplane:
    return CF._wp(flange().solids().vals() + window().solids().vals())


def drawing():
    return reconstruction()


def build(source: str = "auto", **kw):
    """(Workplane, source used). Lesker's STEP from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction. Options (kw) always use the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(HERE, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(sum(s.Volume() for s in build()[0].solids().vals()) / 1000, 2), "cm3")
