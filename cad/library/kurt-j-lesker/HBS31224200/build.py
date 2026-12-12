"""Kurt J. Lesker HBS31224200: hex bolt set for 4-1/2" CF flanges, 5/16-24 x 2.00" bolt, nut and two washers.

Reconstruction 11 (2026-12-10) from Lesker's own tessellated model (inline 3D viewer, check-only, not committed):
2.000 in. (50.8) under the head, 1.125 in. plain shank then 0.875 in. of thread (drawn at the 0.3125 in. major
diameter, as Lesker's model draws it), hex head 1/2 in. across flats x 0.203 in., nut 1/2 in. x 7/32 in.,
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
sys.path.insert(0, str(HERE.parents[1] / "standards"))
import libcad  # noqa: E402
import threads as TH  # noqa: E402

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


# Threads (cad/library/standards/THREADS.md). threads=True: the real 5/16-24 UNF right-hand thread, ASME B1.1 basic
# profile (crest flat P/8 at the major diameter, root flat P/4 at the basic minor), from the end of the plain shank to the
# point, its groove running out along a 45 degree cone where the shank ends; the nut gets the mating internal thread
# (the basic internal profile on the same helix). Lesker's model draws no helix, so nothing fixes the phase: the crest's
# middle crosses +X at z = 0 of the bolt. thread_mark=True: the 60 degree V-groove ring, 0.025 mm wide and 0.022 deep,
# with which Lesker's model marks where the thread starts (0.01 mm short of the plain shank's end); the fidelity check
# compares the file with it (part.yaml build_kwargs).
THREAD_FORM = TH.unified_basic(0.3125, 24)
NUT_FORM = TH.unified_basic(0.3125, 24, external=False)
PHASE = 0.0
MARK_Z, MARK_W = PLAIN - 0.01, 0.025


def _bolt_local(length: float, threads: bool, thread_mark: bool) -> cq.Workplane:
    """The bolt in its own frame (head bearing face at z = 0, shank toward +z), with the options."""
    b = CF.hex_bolt(THREAD, length, PLAIN)
    if threads:
        b = TH.cut(b, TH.external_cutter(THREAD_FORM, PLAIN, length, PHASE, "right",
                                         runout=(PLAIN + THREAD_FORM.major / 2, 45.0, -1), limit=False))
    if thread_mark:
        b = TH.cut(b, TH.mark_ring(THREAD_FORM.major / 2, MARK_Z, MARK_W))
    return b


def _nut_thread(n: cq.Workplane, z0_local: float, place) -> cq.Workplane:
    """The nut (final frame) with its bore filled to the minor diameter and the internal thread cut on the bolt's
    helix: z0_local is the nut's lower face in the bolt's own frame, place() moves a shape from that frame to ours."""
    zl0, zl1 = z0_local, z0_local + NUT_H
    fill = place(TH.annulus(NUT_FORM.minor / 2, NUT_FORM.major / 2 + 0.05, zl0, zl1))
    n = n.union(cq.Workplane("XY").newObject([fill]))
    return TH.cut(n, place(TH.internal_cutter(NUT_FORM, zl0 - 1.0, zl1 + 1.0, PHASE, "right")))


def reconstruction(grip: float = 0.0, threads: bool = False, thread_mark: bool = False) -> cq.Workplane:
    """One set (bolt, two washers, nut) made up on a joint `grip` mm thick; grip 0 draws it on a grip that
    leaves 6 mm past the nut. threads, thread_mark: see THREAD_FORM above."""
    if grip <= 0:
        grip = LEN - 2 * WASHER_T - NUT_H - 6.0
    wt = WASHER_T

    def place(shape):                   # the bolt's own frame (head bearing face at z = 0, shank +z) to ours
        return shape.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 180).translate(cq.Vector(0, 0, wt))
    bolt = _bolt_local(LEN, threads, thread_mark).rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, wt))
    zn = -grip - wt - NUT_H
    nut = CF.hex_nut(THREAD, zn, turn=NUT_TURN)
    if threads:
        nut = _nut_thread(nut, wt - (zn + NUT_H), place)
    parts = [bolt, CF.washer(THREAD, 0.0), CF.washer(THREAD, -grip - wt), nut]
    return CF._wp([p.val() for p in parts])


def build(source: str = "auto", **kw):
    """(Workplane, source used). Lesker's STEP from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction. Options (kw) always use the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(HERE, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(sum(s.Volume() for s in build()[0].solids().vals()) / 1000, 2), "cm3")
