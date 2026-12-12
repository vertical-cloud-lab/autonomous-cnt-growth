#!/usr/bin/env python3
"""Swagelok SS-CHS8-1/3: CH series poppet check valve, 316 SS, 1/2 in. Swagelok tube fitting ends, 1/3 psig
nominal cracking pressure. Process exhaust check valve (safety BOM SF25, an alternative; qty 0).

Reconstruction from MS-01-176 rev N p. 12 (read 2026-12-10): A 2.96 in. (75.2 mm) end to end with the nuts
finger-tight, B 1 in. body flats. MS-01-140 rev AJ: 1/2 in. D 0.90 in., E 0.41 in. (union -810-6), nut -812-1
7/8 in. hex, L 0.69 in.; 3/4-20 body thread. Body from the CH side view (p. 12 art at 500 dpi): inlet hex
7.5 mm long, barrel 25.1 mm dia, step 23.5 mm dia, outlet hex 7.2 mm long; hex faces 2.64 mm in front of the
tube stops (the CH nut nearly meets the hex). The 1/2 in. joint is the calibrated 1/4 in. joint (_swagelok.py)
mapped by z' = 1.5 z, r' = 6.35 + 1.5 (r - 3.175) for the ferrules, camming mouth, socket and the nut's
counterbore, drive cone and back bore (an affine map keeps their fit, with no overlaps); threads (3/4-20 rings,
ASME B1.1 diameters) and the nut's hex use the 1/2 in. sizes directly. No 1/2 in. cutaway was read.
Part frame: origin on the flow axis at the middle of the valve; +X along the flow arrow (inlet at -X, outlet
at +X); +Z up through the arrow on the barrel; +Y = Z x X. Units: mm.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import _swagelok as S  # noqa: E402

IN = S.IN
A = 2.96 * IN            # 75.2 end to end, nuts finger-tight
B_AF = 1.0 * IN          # body hexes
D_TUBE = 0.5 * IN        # 12.7 tube OD
D8 = 0.90 * IN           # nut back face to tube stop, finger-tight (22.86)
NUT_AF = 7 / 8 * IN      # 22.225
NUT_L = 0.69 * IN        # 17.53
E8 = 0.41 * IN           # minimum bore (10.41)
STOP = A / 2 - D8        # 14.73 from the center to each tube stop
FACE = 2.64              # hex face relative to the stop (art: in front of it)
SOCKET8 = 1.5 * S.SOCKET_L   # body end face (12.0)
NUT_FRONT8 = D8 - NUT_L      # 5.33
HEXES = ((-STOP - FACE, -9.87), (10.17, STOP + FACE))   # inlet 7.5 long, outlet 7.2 long (art)
BARREL = (25.1, -9.87, 3.5)  # dia, z range (art)
STEP = (23.5, 3.5, 10.17)
MAJ = 0.75 * IN / 2          # 3/4-20 UNEF
EXT_MAJ, EXT_MIN = MAJ - 0.03, MAJ - 0.796
INT_MAJ, INT_MIN = MAJ + 0.044, MAJ - 0.681
PHASE = 0.70 + 8 * S.PITCH
INSERT = D8                  # tube insertion from the nut's back face (catalog D)


def m(z, r):
    """The 1/4 -> 1/2 in. map of joint (z, r) profiles about the tube stop and the tube surface."""
    return (1.5 * z, D_TUBE / 2 + 1.5 * (r - S.TUBE_OD / 2))


def port_parts(s: float, advance: float = 0.0, threads: bool = False):
    """Body stub, bore and [nut, front ferrule, back ferrule] of a 1/2 in. port along +Z, stop at z = s. threads=True:
    the stub's and the nut's 3/4-20 threads as right-hand helices (cad/library/standards/threads.py) with the rings'
    own profile (crest flat P/8, 60 deg, the same diameters) and phase (crests at s + PHASE where the helix crosses the
    port's local +X; the nut's root flats on the same helix)."""
    if threads:
        TH = S.threads_module()
        ext, inn = S.thread_forms(S.PITCH, (EXT_MAJ, EXT_MIN), (INT_MIN, INT_MAJ))
        phase = round((s + PHASE) % S.PITCH, 6)
        stub = S.revolve([(s + FACE - 0.6, 0.0), (s + FACE - 0.6, EXT_MIN), (s + FACE, EXT_MIN), (s + FACE, EXT_MAJ),
                          (s + SOCKET8, EXT_MAJ), (s + SOCKET8, 0.0)])
        stub = stub.cut(TH.external_cutter(ext, round(s + FACE, 6), round(s + SOCKET8, 6), phase, "right", limit=False))
    else:
        th = S.thread_profile(s + FACE, s + SOCKET8, EXT_MAJ, EXT_MIN, S.PITCH, s + PHASE, external=True)
        stub = S.revolve([(s + FACE - 0.6, 0.0), (s + FACE - 0.6, EXT_MIN)] + sorted(th, key=lambda p: p[0]) +
                         [(s + SOCKET8, 0.0)])
    big, r_end = 20.0, EXT_MIN - 0.1
    stub = stub.intersect(S.revolve([(s, 0.0), (s, big), (s + SOCKET8 - (big - r_end), big), (s + SOCKET8, r_end),
                                     (s + SOCKET8, 0.0)]))
    (zm, rm), k = S.MOUTH
    zm8, rm8 = m(zm, rm)
    r_sock = D_TUBE / 2 + S.CLR
    z_mouth = zm8 + (r_sock - rm8) / k
    bore = S.revolve([(s - 30, 0.0), (s - 30, E8 / 2), (s, E8 / 2), (s, r_sock), (s + z_mouth, r_sock),
                      (s + SOCKET8 + 0.01, rm8 + k * (SOCKET8 - zm8) + 0.003), (s + SOCKET8 + 0.01, 0.0)])
    a = -advance
    f, b = s + NUT_FRONT8 + a, s + D8 + a
    ac = NUT_AF / math.sqrt(3.0)
    rf, rc, t60 = 0.881 * ac, ac + 0.35, math.tan(math.radians(60))
    z_hex_end = s + NUT_FRONT8 + 0.733 * NUT_L + a
    outer = [(f, 0.0), (f, rf), (f + (rc - rf) / t60, rc), (z_hex_end - 0.35 / t60, rc),
             (z_hex_end + (ac - NUT_AF / 2) / t60, NUT_AF / 2), (b - 0.6, NUT_AF / 2), (b - 0.18, NUT_AF / 2 - 0.18),
             (b, NUT_AF / 2 - 0.6), (b, 0.0)]
    nut = S.revolve(outer).intersect(S.hex_prism(NUT_AF, f - 1, NUT_L + 2))
    z_thr = s + NUT_FRONT8 + 0.587 * NUT_L + a
    th_n = S.thread_profile(f - 0.01, z_thr, INT_MIN, INT_MAJ, S.PITCH, s + PHASE + S.PITCH / 2, external=False)
    zc, rb = m(S.NUT_SHOULDER, 3.26)
    zc += s + a
    cav = [(f - 0.02, 0.0)] + sorted(th_n, key=lambda p: p[0]) + [
        (z_thr, INT_MIN), (zc - 0.26 * (INT_MIN - rb), INT_MIN), (zc, rb), (b - 0.87, rb), (b + 0.01, rb + 0.75),
        (b + 0.01, 0.0)]
    nut = nut.cut(S.revolve(cav)).cut(S.zcone(2 * INT_MAJ + 0.2, 2 * INT_MIN, f - 0.01, 0.55))
    fr = S.revolve([(s + z, r) for z, r in (m(*p) for p in S.FRONT_FERRULE)])
    bk = S.revolve([(s + z, r) for z, r in (m(*p) for p in S.BACK_FERRULE)])
    if advance > 0:
        fr, bk = fr.cut(nut), bk.cut(nut)
    if threads:                     # rings filled back to the minor diameter, countersink again, helical groove
        nut = nut.fuse(TH.annulus(INT_MIN, INT_MAJ + 0.05, f, z_thr))
        nut = nut.cut(S.zcone(2 * INT_MAJ + 0.2, 2 * INT_MIN, f - 0.01, 0.55))
        nut = nut.cut(TH.internal_cutter(inn, round(f - 1.0, 6), round(z_thr, 6), phase, "right")).clean()
    return stub, bore, [nut, fr, bk]


def drawing_z(advance: float = 0.0, threads: bool = False):
    """The valve along Z (inlet -Z, outlet +Z), before the turn into the part frame."""
    parts = [S.body_hex(B_AF, *HEXES[0]), S.body_hex(B_AF, *HEXES[1]),
             S.zcyl(BARREL[0], BARREL[1] - 0.1, BARREL[2] - BARREL[1] + 0.2), S.zcyl(STEP[0], STEP[1] - 0.1, STEP[2] - STEP[1] + 0.2)]
    body = S.fuse(parts).cut(S.engraved_arrow(BARREL[0] / 2, length=9.0, width=4.0).rotate((0, 0, 0), (0, 0, 1), 180).translate(cq.Vector(0, 0, -3.2)))
    ports = []
    for ax in ((0, 0, -1), (0, 0, 1)):
        stub, bore, nfs = port_parts(STOP, advance, threads)
        ports.append((S._rot_to(stub, ax), S._rot_to(bore, ax), cq.Compound.makeCompound([S._rot_to(x, ax) for x in nfs])))
    return S.assemble(body, ports)


def drawing(advance: float = 0.0, threads: bool = False) -> cq.Workplane:
    """threads=True: both ports' 3/4-20 UNEF threads on the body and nuts as right-hand helices (port_parts); much
    heavier, for close-ups and fit checks."""
    return cq.Workplane().add(drawing_z(advance, threads).rotate((0, 0, 0), (0, 1, 0), 90))


def _port(sign: int) -> dict:
    ax = (float(sign), 0.0, 0.0)

    def at(d):
        return (sign * (STOP + d), 0.0, 0.0)
    return {"stop": at(0.0), "axis": ax, "kind": "swagelok-1/2", "nut_back": at(D8), "nut_front": at(NUT_FRONT8),
            "body_face": at(FACE), "gap_finger_tight": NUT_FRONT8 - FACE,
            "gap_made_up": NUT_FRONT8 - FACE - S.MAKEUP_ADVANCE, "makeup_advance": S.MAKEUP_ADVANCE,
            "thread_engagement": {"finger_tight": SOCKET8 - NUT_FRONT8, "made_up": SOCKET8 - NUT_FRONT8 + S.MAKEUP_ADVANCE}}


DATUMS = {
    "inlet_port": {"origin": (-A / 2, 0.0, 0.0), "normal": (-1.0, 0.0, 0.0), "tube_od": D_TUBE,
                   "insertion_depth_est": INSERT, "note": "nut back face, finger-tight; tube stop at insertion depth"},
    "outlet_port": {"origin": (A / 2, 0.0, 0.0), "normal": (1.0, 0.0, 0.0), "tube_od": D_TUBE,
                    "insertion_depth_est": INSERT},
    "flow_direction": {"origin": (0.0, 0.0, 0.0), "axis": (1.0, 0.0, 0.0), "note": "flow arrow on the barrel at +Z"},
    "ports": {"inlet": _port(-1), "outlet": _port(1)},
}


def build(source: str = "auto", threads: bool = False):
    """(cadquery.Workplane, source used) in the part frame, per cad/library/libcad.py. threads=True: helical threads
    (see drawing); the default keeps the rings."""
    return S.lib_build(HERE, lambda: drawing(threads=threads), source)


if __name__ == "__main__":
    S.cli(drawing, "Swagelok SS-CHS8-1/3 check valve, 1/2 in. (reconstruction from MS-01-176)", lambda: DATUMS)
