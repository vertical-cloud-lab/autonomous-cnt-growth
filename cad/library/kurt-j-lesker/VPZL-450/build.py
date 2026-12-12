"""Kurt J. Lesker VPZL-450: VIEWPORT, ZERO LENGTH, KODIAL GLASS, 4-1/2" CF (DN63CF), non-rotatable.

Reconstruction 11 (2026-12-10) from Lesker's own tessellated model (inline 3D viewer, check-only, not committed),
its shaded drawing and spec table, and ISO/TS 3669-2:2007; every number's source and uncertainty in part.yaml.
The viewport is made to a different drawing from Lesker's own flanges: OD 4.500 in. (Lesker's flanges 4.470),
knife edge 3.0211 in. (theirs 3.040). The Kodial disc (2.4991 x 0.143 in.) is sealed into the lip of a Kovar
sleeve (0.042 in. wall) that hangs in the flange's 2.928 in. air-side bore. The glass's vacuum face is 4.80 mm
behind the knife-edge face. Lesker's page gives a 2.56 in. (65.0 mm) clear view, but the model's glass is only
63.48 mm across, so VIEW is 63.48 here and VIEW_SPEC keeps the page's number (part.yaml).
Frame: mm, axis z, the CF face (vacuum side) at z = 0 facing +z, the air-side face at z = -T. The 8 clearance
holes straddle +x; the leak-check grooves are on +-y. part: 'flange' (flange and sleeve), 'glass' or 'both'.
"""
from __future__ import annotations

import importlib.util
import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import libcad  # noqa: E402

_s = importlib.util.spec_from_file_location("lesker_cf", HERE.parent / "_cf.py")
CF = importlib.util.module_from_spec(_s)
_s.loader.exec_module(CF)

VENDOR, PN = "kurt-j-lesker", "VPZL-450"
SIZE = "DN63CF"
S = CF.SIZES[SIZE]
T = S["t"]                              # 17.272 (0.680 in.)
OD = CF._in(4.500)
OD_GROOVE = (CF._in(0.040), CF._in(0.010))  # OD groove: arc radius, depth (Lesker's DXF; the mesh fit gave r 0.041 in.)
KNIFE = CF.knife(SIZE, "VPZL-450")
BORE_VAC, BORE_AIR = CF._in(2.7609), CF._in(2.928)                 # vacuum-side and air-side bores
Z_STEP = -(T - CF._in(0.4470))                                     # -5.918: where they meet
CB_AIR, CB_AIR_DEPTH = CF._in(3.0791), CF._in(0.071)               # air-side counterbore
GLASS_D, GLASS_T = CF._in(2.4991), CF._in(0.143)                   # Kodial disc
GLASS_Z = -CF._in(0.189)                                           # -4.801: the glass's vacuum face
VIEW, VIEW_SPEC = GLASS_D, CF._in(2.56)
SLEEVE_OD, SLEEVE_ID = CF._in(2.927), CF._in(2.843)                # Kovar sleeve, 0.042 in. wall
NECK_OD, NECK_ID, LIP_ID, LIP_T = CF._in(2.7604), CF._in(2.7209), CF._in(2.5009), CF._in(0.020)
SLEEVE_Z0 = -(T - CF._in(0.031))                                   # -16.485: the sleeve's air-side end
BEND_R = (1.393, 1.376)                                            # neck-to-lip bend: outer, inner arc radii
SLOT_R, SLOT_DEPTH = CF._in(0.09375), 0.7607                       # leak-check grooves: 3/16 in. round (DXF), depth (STEP)
DATUMS = dict(cf_face=dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0],
                           note="DN63CF knife-edge face (vacuum side); 8 clearance holes straddle xref"),
              air_face=dict(origin=[0, 0, -T], normal=[0, 0, -1], xref=[1, 0, 0], note="air-side face, camera side"),
              window=dict(origin=[0, 0, GLASS_Z], normal=[0, 0, 1], xref=[1, 0, 0],
                          note="vacuum face of the glass; clear aperture VIEW (63.48), glass 3.632 thick"))


def flange_body() -> cq.Workplane:
    fl = CF.disc(OD, T, 0.0, S["chamfer"])
    fl = fl.cut(CF.recess_cutter(KNIFE, BORE_VAC / 2, 0.0))   # bore edge sharp on Lesker's DXF and STEP (issue 48)
    fl = fl.cut(CF._rev([(0, 1), (BORE_VAC / 2, 1), (BORE_VAC / 2, Z_STEP), (BORE_AIR / 2, Z_STEP),
                         (BORE_AIR / 2, -T + CB_AIR_DEPTH), (CB_AIR / 2, -T + CB_AIR_DEPTH), (CB_AIR / 2, -T - 1),
                         (0, -T - 1)]))
    fl = fl.cut(CF.od_groove(OD, T, OD_GROOVE[0], OD_GROOVE[1]))   # r 0.040 in., 0.010 in. deep
    fl = fl.cut(CF.clearance_holes(SIZE, 0.0, -T, ch=0.0))                # square-edged holes on Lesker's model
    return fl.cut(CF.leak_slots(SIZE, KNIFE, OD, r=SLOT_R, depth=SLOT_DEPTH))


def sleeve() -> cq.Workplane:
    """Kovar sleeve, as Lesker's model draws it: a 0.042 in. wall in the air-side bore up to a flat shoulder level
    with the glass's air face (0.020 in. thick), a 0.020 in. neck, and a lip over the glass's vacuum face. The neck
    turns into the lip through two arcs fitted on the model (outer r 1.393, inner r 1.376, rms 0.002 mm). The neck's
    OD is drawn 0.013 smaller than the model's 70.122, so it does not touch the 70.132 vacuum-side bore."""
    zg, zs = GLASS_Z, GLASS_Z - GLASS_T                    # lip top (glass vacuum face); shoulder (glass air face)
    ro, ri, rw, rl = NECK_OD / 2 - 0.013, NECK_ID / 2, SLEEVE_OD / 2, SLEEVE_ID / 2
    c45 = math.cos(math.pi / 4)
    co, ci = (ro - BEND_R[0], zg - BEND_R[0]), (ri - BEND_R[1], zg - LIP_T - BEND_R[1])
    prof = (cq.Workplane("XZ").moveTo(rl, SLEEVE_Z0).lineTo(rw, SLEEVE_Z0).lineTo(rw, zs + LIP_T)
            .lineTo(ro, zs + LIP_T).lineTo(ro, co[1])
            .threePointArc((co[0] + BEND_R[0] * c45, co[1] + BEND_R[0] * c45), (co[0], zg))
            .lineTo(LIP_ID / 2, zg).lineTo(LIP_ID / 2, zg - LIP_T).lineTo(ci[0], zg - LIP_T)
            .threePointArc((ci[0] + BEND_R[1] * c45, ci[1] + BEND_R[1] * c45), (ri, ci[1]))
            .lineTo(ri, zs).lineTo(rl, zs).close())
    return prof.revolve(360, (0, 0, 0), (0, 1, 0))


def glass() -> cq.Workplane:
    return cq.Workplane("XY").circle(GLASS_D / 2).extrude(GLASS_T).translate((0, 0, GLASS_Z - GLASS_T))


def reconstruction(part: str = "both") -> cq.Workplane:
    if part == "glass":
        return glass()
    flange = CF._wp(flange_body().solids().vals() + sleeve().solids().vals())
    if part == "flange":
        return flange
    return CF._wp(flange.solids().vals() + glass().solids().vals())


def build(source: str = "auto", **kw):
    """(Workplane, source used). Lesker's STEP from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction. Options (kw) always use the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(HERE, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(sum(s.Volume() for s in build()[0].solids().vals()) / 1000, 2), "cm3")
