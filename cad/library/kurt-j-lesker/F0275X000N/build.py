"""Kurt J. Lesker F0275X000N: FLANGE, BLANK, SS, 2-3/4" OD (DN40CF), non-bored.

Reconstruction 11 (2026-12-10) from Lesker's own tessellated model (inline 3D viewer, check-only, not committed)
and ISO/TS 3669-2:2007; profile in ../_cf.py, every number's source and uncertainty in part.yaml.
Frame: mm, axis z, the knife-edge face at z = 0, the back face at z = -12.7. The 6 clearance holes straddle +x
(Lesker's own model has one on +x: a 30 degree turn, which no mating part depends on); the two leak-check
grooves are on +-x, halfway between holes.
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

VENDOR, PN = "kurt-j-lesker", "F0275X000N"
SIZE = "DN40CF"
T = CF.SIZES[SIZE]["t"]
DATUMS = dict(face=dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0],
                        note="DN40CF knife-edge face; 6 clearance holes 6.731 (chamfered) on 58.725 straddle xref; "
                             "leak-check grooves on +-xref"),
              back=dict(origin=[0, 0, -T], normal=[0, 0, -1], xref=[1, 0, 0],
                        note="back face: bolt heads or nuts with washers seat here"))


def reconstruction() -> cq.Workplane:
    return CF.fixed(SIZE, blank=True)


def build(source: str = "auto", **kw):
    """(Workplane, source used). Lesker's STEP from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction. Options (kw) always use the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(HERE, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(sum(s.Volume() for s in build()[0].solids().vals()) / 1000, 2), "cm3")
