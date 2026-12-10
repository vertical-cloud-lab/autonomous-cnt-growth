"""Kurt J. Lesker FN-0275: NIPPLE, FULL, SS, 4.93" OAL, 2-3/4" OD UHV (DN40CF), 1-1/2" OD TUBE.

Reconstruction 11 (2026-12-10) from Lesker's own tessellated model (inline 3D viewer, check-only, not committed)
and ISO/TS 3669-2:2007; flange profiles in ../_cf.py, every number's source and uncertainty in part.yaml.
One fixed flange and one rotatable flange (Lesker's model and drawing), joined by a 1.500 x 0.065 in. tube
socket-welded into both. Overall 125.197 mm (4.929 in.); the spec table's 4.93 in. is this rounded.
Frame: mm, axis z, the fixed flange's knife-edge face at z = 0 facing +z, the rotatable flange's face at
z = -L facing -z. The rotatable flange is drawn made up: its knife ring seated on the bolt ring's step. Holes
of both flanges straddle +x. Solids: the welded body (fixed flange, tube, knife ring) and the loose bolt ring.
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

VENDOR, PN = "kurt-j-lesker", "FN-0275"
SIZE = "DN40CF"
S = CF.SIZES[SIZE]
L = CF._in(4.929)                       # 125.197: face to face, measured
TUBE_OD, TUBE_ID = CF._in(1.500), CF._in(1.3701)
T_FIXED, T_ROT = S["t"], S["rot"]["t"]   # flange thickness at the bolt holes (bolt grip)
DATUMS = dict(fixed_face=dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0],
                              note="DN40CF fixed flange, 6 clearance holes straddle xref; back face at z = -12.7"),
              rotatable_face=dict(origin=[0, 0, -L], normal=[0, 0, -1], xref=[1, 0, 0],
                                  note="DN40CF rotatable flange (bolt ring turns freely); back face at z = -L + 12.7"))


def reconstruction(parts: str = "all") -> cq.Workplane:
    fixed = CF.fixed(SIZE)
    z_top = -S["t"] + S["socket_l"]                            # tube end in the fixed flange's socket
    r = S["rot"]
    z_bot = -L + r["cb_l"] - r["sock_l"]                      # tube end in the knife ring's socket
    tb = CF.tube(TUBE_OD, TUBE_ID, z_top, z_bot)
    bolt_ring, ring = CF.rotatable(SIZE)
    bolt_ring, ring = CF.flip(bolt_ring, -L), CF.flip(ring, -L)
    body = fixed.union(tb).union(ring)
    if parts == "body":
        return body
    if parts == "bolt_ring":
        return bolt_ring
    return CF._wp(body.solids().vals() + bolt_ring.solids().vals())


def build(source: str = "auto", **kw):
    """(Workplane, source used). Lesker's STEP from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction. Options (kw) always use the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(HERE, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(sum(s.Volume() for s in build()[0].solids().vals()) / 1000, 2), "cm3")
