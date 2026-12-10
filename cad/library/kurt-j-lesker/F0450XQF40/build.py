"""Kurt J. Lesker F0450XQF40: ADAPTER, 4-1/2" CF (DN63CF) TO QF40 (KF40), 1.5" TUBE.

Reconstruction 11 (2026-12-10) from Lesker's own tessellated model (inline 3D viewer, check-only, not committed)
and ISO/TS 3669-2:2007 for the CF face (Lesker's model leaves this part's knife edge out; its other DN63 models
have it, so the shared profile in ../_cf.py is used). CF face to KF face 49.657 mm (1.955 in.); the spec table's
Dim A 1.95 in. is this rounded. A 1.500 x 0.083 in. tube (bore 1.335 in., the KF flange's bore) runs from the CF
flange's 0.305 in. socket into the KF40 flange; the KF40 end is Lesker's: OD 2.165 in., rim 0.120 in., 15 degree
taper, centering-ring counterbore 1.630 x 0.105 in. (Lesker's KF technical note, Figure 6C, says 1.63 in.).
Frame: mm, axis z, the CF face at z = 0 facing +z (holes straddle +x), the KF40 face at z = -A facing -z.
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
import math  # noqa: E402

VENDOR, PN = "kurt-j-lesker", "F0450XQF40"
S = CF.SIZES["DN63CF"]
A = CF._in(1.955)                       # 49.657 CF face to KF face, measured
TUBE_OD, WALL = CF._in(1.500), CF._in(0.0825)
BORE = CF._in(1.335)                    # tube and KF bore
CF_BORE, CF_SOCKET = CF._in(1.440), (CF._in(1.5101), CF._in(0.305))
HOLE_CH = CF._in(0.010)                 # 0.254 x 45 deg at both ends of each clearance hole, measured on this
                                        # part's model (Lesker's other DN63 flanges have 0.020 in.)
KF_OD, KF_RIM, KF_CB, KF_CB_DEPTH, KF_TAPER = CF._in(2.165), CF._in(0.120), CF._in(1.630), CF._in(0.105), 15.0
DATUMS = dict(cf_face=dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0],
                           note="DN63CF fixed flange, 8 clearance holes straddle xref; back face at z = -17.272"),
              kf_face=dict(origin=[0, 0, -A], normal=[0, 0, -1], xref=[1, 0, 0],
                           note="KF40 face; centering-ring counterbore 41.402 x 2.667"))


def reconstruction(lesker_simplified: bool = False) -> cq.Workplane:
    """lesker_simplified draws the CF flange the way Lesker's own model of this part does (flat recess floor, no
    knife edge, square OD edges), only to compare with it."""
    cf = CF.fixed("DN63CF", bore=CF_BORE, socket=CF_SOCKET, simplified=lesker_simplified, hole_ch=HOLE_CH)
    z_top = -S["t"] + CF_SOCKET[1]                           # tube end in the CF socket
    R, rt, rb = KF_OD / 2, TUBE_OD / 2, BORE / 2
    z_taper = -A + KF_RIM + (R - rt) * math.tan(math.radians(KF_TAPER))
    kf = CF._rev([(rb, -A + KF_CB_DEPTH), (KF_CB / 2, -A + KF_CB_DEPTH), (KF_CB / 2, -A), (R, -A), (R, -A + KF_RIM),
                  (rt, z_taper), (rt, z_top), (rb, z_top)])
    return cf.union(kf)


def build(source: str = "auto", **kw):
    """(Workplane, source used). Lesker's STEP from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction. Options (kw) always use the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(HERE, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(sum(s.Volume() for s in build()[0].solids().vals()) / 1000, 2), "cm3")
