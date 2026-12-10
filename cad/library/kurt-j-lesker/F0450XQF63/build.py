"""Kurt J. Lesker F0450XQF63: ADAPTER, 4-1/2" CF (DN63CF) TO ISO63-K, 2.5" TUBE, full nipple.

Reconstruction 11 (2026-12-10) from Lesker's own tessellated model (inline 3D viewer, check-only, not committed)
and ISO/TS 3669-2:2007; CF profile in ../_cf.py, every number's source and uncertainty in part.yaml.
CF face to ISO face 109.601 mm (4.315 in.); the spec table's 4.31 in. is this rounded. A 2.500 x 0.065 in. tube
runs from the CF flange's 0.305 in. socket into a 0.220 in. socket on the back of the ISO63-K flange. The ISO-K
flange is Lesker's: OD 3.740 in., 0.470 in. thick, centering-ring counterbore 2.7561 x 0.110 in., and the
groove the claw clamps hook into is on its back face (r 40.0 to 45.0, 2.03 deep), not on its rim.
Frame: mm, axis z, the CF face at z = 0 facing +z (holes straddle +x), the ISO-K face at z = -A facing -z.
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

VENDOR, PN = "kurt-j-lesker", "F0450XQF63"
S = CF.SIZES["DN63CF"]
A = CF._in(4.315)                       # 109.601 CF face to ISO face, measured
TUBE_OD, WALL = CF._in(2.500), CF._in(0.065)
HOLE_CH = CF._in(0.010)                 # 0.254 x 45 deg at both ends of each clearance hole, measured on this
                                        # part's model (Lesker's other DN63 flanges have 0.020 in.)
ISO_OD, ISO_T, ISO_CB, ISO_CB_DEPTH = CF._in(3.740), CF._in(0.470), CF._in(2.7561), CF._in(0.110)
ISO_BORE, ISO_SOCKET = CF._in(2.440), (CF._in(2.5101), CF._in(0.220))
CLAW_GROOVE = (CF._in(1.575), CF._in(1.771), CF._in(0.080))   # back-face groove: inner r, outer r, depth
DATUMS = dict(cf_face=dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0],
                           note="DN63CF fixed flange, 8 clearance holes straddle xref; back face at z = -17.272"),
              iso_face=dict(origin=[0, 0, -A], normal=[0, 0, -1], xref=[1, 0, 0],
                            note="ISO63-K face; centering-ring counterbore 70.004 x 2.794"),
              iso_back=dict(origin=[0, 0, -A + ISO_T], normal=[0, 0, 1], xref=[1, 0, 0],
                            note="ISO63-K back face: claw clamps hook into the groove r 40.0 to 45.0, 2.03 deep"))


def reconstruction() -> cq.Workplane:
    cf = CF.fixed("DN63CF", hole_ch=HOLE_CH)
    z_top = -S["t"] + S["socket_l"]                          # tube end in the CF socket
    z0 = -A
    ri, ro, gd = CLAW_GROOVE
    rr = 0.38                                                 # groove corner rounds, drawn as chamfers
    sr, sl = ISO_SOCKET[0] / 2, ISO_SOCKET[1]
    iso = CF._rev([(ISO_BORE / 2, z0 + ISO_CB_DEPTH), (ISO_CB / 2, z0 + ISO_CB_DEPTH), (ISO_CB / 2, z0),
                   (ISO_OD / 2, z0), (ISO_OD / 2, z0 + ISO_T), (ro + rr, z0 + ISO_T), (ro, z0 + ISO_T - rr),
                   (ro, z0 + ISO_T - gd + rr), (ro - rr, z0 + ISO_T - gd), (ri + rr, z0 + ISO_T - gd),
                   (ri, z0 + ISO_T - gd + rr), (ri, z0 + ISO_T - rr), (ri - rr, z0 + ISO_T), (sr, z0 + ISO_T),
                   (sr, z0 + ISO_T - sl), (ISO_BORE / 2, z0 + ISO_T - sl)])
    tb = CF.tube(TUBE_OD, TUBE_OD - 2 * WALL, z_top, z0 + ISO_T - sl)
    return cf.union(tb).union(iso)


def build(source: str = "auto", **kw):
    """(Workplane, source used). Lesker's STEP from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction. Options (kw) always use the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(HERE, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(sum(s.Volume() for s in build()[0].solids().vals()) / 1000, 2), "cm3")
