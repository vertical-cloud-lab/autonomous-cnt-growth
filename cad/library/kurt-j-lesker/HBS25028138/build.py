"""Kurt J. Lesker HBS25028138: hex bolt set for 2-3/4" CF flanges, 1/4-28 x 1.375" bolt, nut and two washers.

Reconstruction 11 (2026-12-10) from Lesker's own tessellated model (inline 3D viewer, check-only, not committed):
1.375 in. (34.925) under the head, 0.375 in. plain shank then 1.000 in. of thread (drawn at the 0.250 in.
major diameter, as Lesker's model draws it), hex head 3/8 in. across flats x 0.156 in., nut 7/16 in. x 7/32 in.,
washers 0.500 x 0.265 x 0.032 in. (not the 0.065 in. USS washers the growth cell currently adds). Between two
0.500 in. DN40 flanges with faces meeting (Lesker: tighten until the faces meet), 2.34 mm of thread shows past
the nut, 2.6 threads.
Frame: mm, the head's bearing face at z = 0, head toward -z, shank toward +z (tip at LEN).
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
import math  # noqa: E402

VENDOR, PN = "kurt-j-lesker", "HBS25028138"
THREAD = "1/4-28"
H = CF.HARDWARE[THREAD]
D, LEN = H["d"], CF._in(1.375)
AF, HEAD_H = H["head_af"], H["head_h"]
NUT_AF, NUT_H = H["nut_af"], H["nut_h"]
WASHER_OD, WASHER_ID, WASHER_T = H["washer"]
PLAIN = CF._in(0.375)                   # unthreaded shank under the head
PITCH = H["pitch"]
GRIP = 2 * CF.SIZES["DN40CF"]["t"]      # two fixed DN40 flanges, faces meeting
DATUMS = {"head_bearing": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0), "xref": (1.0, 0.0, 0.0)},
          "tip": {"origin": (0.0, 0.0, LEN), "normal": (0.0, 0.0, 1.0), "xref": (1.0, 0.0, 0.0)},
          "washer_seat": {"origin": (0.0, 0.0, WASHER_T), "normal": (0.0, 0.0, -1.0), "xref": (1.0, 0.0, 0.0),
                          "note": "made-up set: the head-side flange's back face (washer under the head)"}}


def hexagon(af: float, z0: float, z1: float) -> cq.Workplane:
    return cq.Workplane("XY").polygon(6, af / math.cos(math.pi / 6)).extrude(z1 - z0).translate((0, 0, z0))


HEAD_TURN = 5.89                        # head clocked as on Lesker's VacuCAD STEP (cosmetic; issue 48)
# Threads (cad/library/standards/THREADS.md). threads=True: the real 1/4-28 UNF right-hand thread, ASME B1.1 basic
# profile (crest flat P/8 at the major diameter, root flat P/4 at the basic minor), from the end of the plain shank to the
# point, its groove running out along a 45 degree cone where the shank ends; the nut gets the mating internal thread
# (the basic internal profile on the same helix). Lesker's model draws no helix, so nothing fixes the phase: the crest's
# middle crosses +X at z = 0 of the bolt. thread_mark=True: the 60 degree V-groove ring, 0.025 mm wide and 0.022 deep,
# with which Lesker's model marks where the thread starts (0.01 mm short of the plain shank's end); the fidelity check
# compares the file with it (part.yaml build_kwargs).
THREAD_FORM = TH.unified_basic(0.25, 28)
NUT_FORM = TH.unified_basic(0.25, 28, external=False)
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


def _place(shape):
    return shape.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), HEAD_TURN)


def bolt(length: float = LEN, threads: bool = False, thread_mark: bool = False) -> cq.Workplane:
    return _bolt_local(length, threads, thread_mark).rotate((0, 0, 0), (0, 0, 1), HEAD_TURN)


NUT_TURN = 5.43                         # nut clocked from the head as on Lesker's VacuCAD STEP (cosmetic; issue 48)


def nut(z: float, threads: bool = False) -> cq.Workplane:
    n = CF.hex_nut(THREAD, z, turn=NUT_TURN)
    return _nut_thread(n, z, _place) if threads else n


def washer(z: float) -> cq.Workplane:
    return CF.washer(THREAD, z)


def protrusion(grip: float = GRIP, washers: int = 2) -> float:
    """mm of bolt past the nut's outer face for a joint `grip` thick."""
    return CF.through_bolt(LEN, grip, WASHER_T, NUT_H, washers)


def reconstruction(grip: float = GRIP, washers: bool = True, threads: bool = False,
                   thread_mark: bool = False) -> cq.Workplane:
    """The set made up on a joint `grip` mm thick (flanges not drawn): bolt with its head bearing face at z = 0,
    washer from 0 to WASHER_T, the flanges, washer, nut. threads, thread_mark: see THREAD_FORM above."""
    wt = WASHER_T if washers else 0.0
    parts = [bolt(threads=threads, thread_mark=thread_mark), nut(2 * wt + grip, threads)]
    if washers:
        parts += [washer(0.0), washer(wt + grip)]
    return CF._wp([p.val() for p in parts])


def drawing(nut_z: float | None = None):
    if nut_z is None:
        return reconstruction()
    return CF._wp([bolt().val(), nut(nut_z).val()])


def build(source: str = "auto", **kw):
    """(Workplane, source used). Lesker's STEP from cad/vendor-cache/ when part.yaml lists it and the hash
    matches, otherwise the reconstruction. Options (kw) always use the reconstruction."""
    if kw:
        return reconstruction(**kw), "drawing"
    return libcad.choose(HERE, reconstruction, source)


if __name__ == "__main__":
    print(PN, round(sum(s.Volume() for s in build()[0].solids().vals()) / 1000, 2), "cm3")
