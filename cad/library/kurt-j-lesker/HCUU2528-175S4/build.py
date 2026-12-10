"""Kurt J. Lesker HCUU2528-175S4: 1/4-28 x 1.75" socket set screw, used as a stud in blind-tapped CF flanges.

Reconstruction 11 (2026-12-10). Lesker's page for this part has no drawing, spec table or 3D model, so the shape
is a 1/4-28 x 1.75 in. socket set screw (ASME B18.3: 1/8 in. hex socket, cup point) drawn at the thread's major
diameter (0.250 in.), as Lesker's bolt models draw threads. Low confidence on the end details; the length and thread
are in the part number.
Frame (unchanged, the in-situ model's): mm, the socket end at z = 0, the stud along +z to the cup point at LEN.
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

VENDOR, PN = "kurt-j-lesker", "HCUU2528-175S4"
THREAD = "1/4-28"
H = CF.HARDWARE[THREAD]
D, LEN, KEY = H["d"], CF._in(1.75), H["key"]
DATUMS = {"socket_end": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0), "xref": (1.0, 0.0, 0.0)},
          "tip": {"origin": (0.0, 0.0, LEN), "normal": (0.0, 0.0, 1.0), "xref": (1.0, 0.0, 0.0)}}


def reconstruction() -> cq.Workplane:
    return CF.set_screw(THREAD, LEN)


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
