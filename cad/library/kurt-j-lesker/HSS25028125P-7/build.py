"""Kurt J. Lesker HSS25028125P-7: stud set for blind-tapped 2-3/4" CF flanges, 1/4-28 x 1.25" studs with nuts
and washers.

Reconstruction 11 (2026-12-10). Lesker has no 3D model of this part; its drawing is the generic bolt picture.
The stud is drawn as a 1/4-28 x 1.25 in. socket set screw (1/8 in. hex socket, cup point) at the thread's major
diameter (0.250 in.), as Lesker's bolt models draw threads, with Lesker's 1/4-28 nut (7/16 x 7/32 in.) and washer (0.500 x 0.265 x
0.032 in.) from HBS25028138. The tapped flange (RF450X275) has 0.375 in. (9.525) of full thread, so the 9.0 mm
engagement the growth cell uses is 1.42 diameters and leaves 0.53 mm to the end of the thread.
Frame (unchanged): mm, z = 0 on the tapped face (normal +z); the stud goes into the tapped flange along -z.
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

VENDOR, PN = "kurt-j-lesker", "HSS25028125P-7"
SIZE, LENGTH_IN = "1/4", 1.25
THREAD = "1/4-28"
H = CF.HARDWARE[THREAD]
LEN = CF._in(LENGTH_IN)
NUT_H, WASHER_T = H["nut_h"], H["washer"][2]
PITCH = H["pitch"]
FULL_THREAD = CF.SIZES["DN40CF"]["thread_depth"]          # 9.525 in RF450X275's blind holes
MIN_ENGAGE = H["d"]                                         # 1 x D, steel stud in a stainless flange
DATUMS = dict(tapped_face=dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0],
                               note="face of the tapped flange; the stud goes into it along -z"))


def protrusion(engage: float, grip: float) -> float:
    return CF.stud(LEN, engage, grip, WASHER_T, NUT_H)


def engagement(engage: float) -> dict:
    """Thread engagement of a stud screwed `engage` mm into a 0.375 in. full-thread blind hole."""
    return dict(engage=engage, diameters=round(engage / H["d"], 2), threads=round(engage / PITCH, 1),
                to_thread_end=round(FULL_THREAD - engage, 3), ok=MIN_ENGAGE <= engage <= FULL_THREAD)


def reconstruction(engage: float = 9.0, grip: float = 12.7) -> cq.Workplane:
    """One stud screwed `engage` mm into the tapped flange, through a `grip` mm flange, washer and nut."""
    stud = CF.set_screw(THREAD, LEN).rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, LEN - engage))
    parts = [stud, CF.washer(THREAD, grip), CF.hex_nut(THREAD, grip + WASHER_T)]
    return CF._wp([p.val() for p in parts])


def build(source: str = "auto", **kw):
    """(Workplane, source used). Lesker's STEP from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction. Options (kw) always use the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(HERE, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(sum(s.Volume() for s in build()[0].solids().vals()) / 1000, 2), "cm3")
