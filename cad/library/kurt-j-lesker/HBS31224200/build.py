"""Kurt J. Lesker HBS31224200: hex bolt set for 4-1/2" CF flanges, 5/16-24 x 2.00" bolt, nut and two washers.

Reconstruction 11 (2026-12-10) from Lesker's own tessellated model (inline 3D viewer, check-only, not committed):
2.000 in. (50.8) under the head, 1.125 in. plain shank then 0.875 in. of thread (drawn at a cosmetic diameter near
the pitch diameter, as Lesker's models do), hex head 1/2 in. across flats x 0.203 in., nut 1/2 in. x 7/32 in.,
washers 0.5625 x 0.328 x 0.032 in. Between two 0.680 in. fixed DN63 flanges with faces meeting, 9.07 mm of thread
shows past the nut; through a 0.750 in. rotatable bolt ring and a fixed flange, 7.30 mm.
Frame (unchanged, the growth cell's): mm, z = 0 on the back face of the flange under the head, +z toward the
head; the shank runs along -z through the joint. reconstruction(grip) draws the set made up on that grip.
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

VENDOR, PN = "kurt-j-lesker", "HBS31224200"
SIZE, LENGTH_IN = "5/16", 2.0
THREAD = "5/16-24"
H = CF.HARDWARE[THREAD]
LEN = CF._in(LENGTH_IN)
PLAIN = CF._in(1.125)
AF, HEAD_H, NUT_AF, NUT_H = H["head_af"], H["head_h"], H["nut_af"], H["nut_h"]
WASHER_OD, WASHER_ID, WASHER_T = H["washer"]
PITCH = H["pitch"]
NUT_TURN = 37.2                         # nut clocked from the head as on Lesker's model (cosmetic)
DATUMS = dict(head_seat=dict(origin=[0, 0, 0], normal=[0, 0, 1], xref=[1, 0, 0],
                             note="back face of the flange under the head; shank runs along -z through the joint"))


def protrusion(grip: float) -> float:
    """mm of thread past the nut for a joint `grip` mm thick (washer under the head and under the nut)."""
    return CF.through_bolt(LEN, grip, WASHER_T, NUT_H, 2)


def reconstruction(grip: float = 0.0) -> cq.Workplane:
    """One set (bolt, two washers, nut) made up on a joint `grip` mm thick; grip 0 draws it on a grip that
    leaves 6 mm past the nut."""
    if grip <= 0:
        grip = LEN - 2 * WASHER_T - NUT_H - 6.0
    wt = WASHER_T
    bolt = CF.hex_bolt(THREAD, LEN, PLAIN).rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, wt))
    parts = [bolt, CF.washer(THREAD, 0.0), CF.washer(THREAD, -grip - wt),
             CF.hex_nut(THREAD, -grip - wt - NUT_H, turn=NUT_TURN)]
    return CF._wp([p.val() for p in parts])


def build(source: str = "auto", **kw):
    """(Workplane, source used). Lesker's STEP from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction. Options (kw) always use the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(HERE, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(sum(s.Volume() for s in build()[0].solids().vals()) / 1000, 2), "cm3")
