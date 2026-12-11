"""Kurt J. Lesker RF450X275: REDUCING FLANGE, 4-1/2" OD (DN63CF) X 2-3/4" (DN40CF), non-rotatable.

Reconstruction 11 (2026-12-10) from Lesker's own tessellated model (inline 3D viewer, check-only, not committed)
and ISO/TS 3669-2:2007; knife-edge profiles in ../_cf.py, every number's source and uncertainty in part.yaml.
One 0.680 in. plate with a DN63 knife edge on one side and a DN40 knife edge on the other, bore 1.5701 in.
The DN63 side has 8 through clearance holes (chamfered both ends) and two leak-check grooves; the DN40 side has
6 blind 1/4-28 holes (tap drill 0.2113 in. 0.4715 deep with a 118 degree point, full thread 0.375 in., 90 degree
entry countersink) and no leak-check grooves, as on Lesker's model. Both hole patterns straddle +x.
Frame: mm, axis z, the DN63 face at z = 0 facing +z, the DN40 face at z = -T facing -z.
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

VENDOR, PN = "kurt-j-lesker", "RF450X275"
BIG, SMALL = CF.SIZES["DN63CF"], CF.SIZES["DN40CF"]
T = BIG["t"]                            # 17.272 (0.680 in.)
BORE = CF._in(1.5701)
OD = BIG["od"]
TAP_DEPTH = SMALL["thread_depth"]       # 9.525 full thread (0.375 in.); drill 11.976 plus the point
DRILL_DEPTH = SMALL["drill_depth"]
DATUMS = dict(large_face=dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0],
                              note="DN63CF face, 8 clearance holes 8.433 on 92.151 straddle xref"),
              small_face=dict(origin=[0, 0, -T], normal=[0, 0, -1], xref=[1, 0, 0],
                              note="DN40CF face, 6 blind 1/4-28 on 58.725 straddle xref: full thread 9.525 deep, "
                                   "tap drill 5.367 to 11.976 plus a 118 degree point"))


def reconstruction() -> cq.Workplane:
    kb, ks = CF.knife("DN63CF"), CF.knife("DN40CF")
    body = CF.disc(OD, T, 0.0, BIG["chamfer"])
    body = body.cut(CF.recess_cutter(kb, BORE / 2, BIG["bore_round"]))
    body = body.cut(CF.flip(CF.recess_cutter(ks, BORE / 2, SMALL["bore_round"]), -T))
    body = body.cut(cq.Workplane("XY").circle(BORE / 2).extrude(T + 2).translate((0, 0, -T - 1)))
    body = body.cut(CF.od_groove(OD, T, BIG["od_groove_r"], BIG["od_groove_depth"]))
    body = body.cut(CF.clearance_holes("DN63CF", 0.0, -T))
    body = body.cut(CF.tapped_holes("DN40CF", z_face=-T, direction=1.0))
    return body.cut(CF.leak_slots("DN63CF", kb, OD))


def build(source: str = "auto", **kw):
    """(Workplane, source used). Lesker's STEP from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction. Options (kw) always use the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(HERE, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(sum(s.Volume() for s in build()[0].solids().vals()) / 1000, 2), "cm3")
