#!/usr/bin/env python3
"""Swagelok SS-SS4: S series metering valve, 316 SS, 1/4 in. Swagelok tube fittings, straight pattern, vernier-free
regulating stem, Cv 0.004 to 0.04 (straight pattern).

Sources (MS-01-142, en and zh editions, page 5, read 2026-12-10):
- B 2.04 in. (51.8 mm) end to end with the nuts finger-tight. Exact.
- A 2.34 in. (59.4 mm), flow centerline to the top of the handle (straight pattern; the angle pattern's A minus
  its D, 85.3 - 25.9). Exact.
- E 0.38 in. (9.6 mm) handle diameter; G 0.45 in. (11.4 mm) panel hole; N 0.92 in. (23.4 mm) from the flow
  centerline to the panel's back face (the top of the bonnet hex). Exact.
- 0.16 in. (4.1 mm) maximum panel thickness for the S series (page 4, ordering information). Exact; it sets how
  far the panel thread runs above the hex (panel plus the 4.6 mm nut plus 0.6 mm).
- The catalog drawing (angle pattern) is not to scale (its N, D and A give 8.3, 7.8 and 6.7 px/mm), so the
  stack between the body and the handle is read from the exact product photo (swagelok.com product image
  SS-SS4, 1024 px, cited by URL in part.yaml), scaled to A at the stem axis (12.3 px/mm): forged body boss to
  z 9, round bonnet neck 12.7 mm to z 17.3, 9/16 in. bonnet hex to N, 7/16-20 panel thread with a 9/16 in.
  panel nut 4.6 mm thick, a seal ring, the stem and the knurled handle (knurl 17 mm, plain cap 9 mm with a
  rounded top). About +-1.5 mm on those heights. The knurl is drawn as 36 straight grooves (the real one is
  diamond). Medium.
Frame: flow axis X (inlet -X, outlet +X), stem and handle +Z; panel back face at z = N. Units: mm.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import _swagelok as S  # noqa: E402

B = 2.04 * S.IN
A = 2.34 * S.IN
E = 0.38 * S.IN
G = 0.45 * S.IN
N = 0.92 * S.IN
STOP = B / 2 - S.INSERT_D        # 10.66
BODY_X = 8.0                     # body face from the center (photo and old drawing scale)
FACE = BODY_X - STOP             # -2.66
Z_BOSS, NECK_D, Z_NECK = 9.0, 12.7, 17.3
HEX_AF = 9 / 16 * S.IN
NUT_T = 4.6
PANEL_MAX = 0.16 * S.IN          # 4.06: S series maximum panel thickness (MS-01-142 p. 4)
PANEL_T = 3.175                  # default panel: 1/8 in. sheet (the gas panel's metering-valve bracket, groups/gas.py BRACKET_T)
Z_THREAD_TOP = N + PANEL_MAX + NUT_T + 0.6
Z_HANDLE = A - 26.0              # handle bottom: knurl 17 + cap 9
KNURL_L = 17.0
AXES = {"inlet": (-1, 0, 0), "outlet": (1, 0, 0)}


def _body(threads: bool = False):
    blk = cq.Workplane("XY").box(2 * BODY_X, 12.7, 12.7).edges("|X").fillet(3.0).val()
    boss = S.zcyl(11.0, 0.0, Z_BOSS + 0.1)
    neck = S.zcyl(NECK_D, Z_BOSS, Z_NECK - Z_BOSS + 0.1)
    hexb = S.body_hex(HEX_AF, Z_NECK, N)
    thread = (S.ext_thread_helix if threads else S.ext_thread)(N - 0.05, Z_THREAD_TOP, 0.7)
    ring = S.zcyl(8.0, Z_THREAD_TOP - 0.1, 0.8)
    stem = S.zcyl(5.0, Z_THREAD_TOP + 0.6, Z_HANDLE - Z_THREAD_TOP)
    knurl = S.zcyl(E, Z_HANDLE, KNURL_L)
    for k in range(36):
        a = 2 * math.pi * k / 36
        g = S.box(-0.25, 0.25, -0.6, 0.6, Z_HANDLE - 0.1, Z_HANDLE + KNURL_L + 0.1).rotate((0, 0, 0), (0, 0, 1), 45)
        knurl = knurl.cut(g.translate(cq.Vector(E / 2 * math.cos(a), E / 2 * math.sin(a), 0)))
    cap = cq.Workplane("XY").workplane(offset=Z_HANDLE + KNURL_L).circle(E / 2 - 0.1).extrude(A - Z_HANDLE - KNURL_L) \
        .faces(">Z").edges().fillet(2.0).val()
    return S.fuse([blk, boss, neck, hexb, thread, ring, stem, knurl, cap])


def drawing(panel_t: float = PANEL_T, advance: float = 0.0, threads: bool = False) -> cq.Workplane:
    """threads=True: the panel thread and its nut (as the rings: 7/16-20) and both ports' 7/16-20 threads on the body
    and nuts as right-hand helices (S.ext_thread_helix, S.locknut_helix, S.tube_port); much heavier, for close-ups
    and fit checks."""
    nut = (S.locknut_helix if threads else S.locknut)(HEX_AF, N + panel_t, NUT_T, 0.7)
    c = S.assemble(_body(threads), [S.tube_port(STOP, ax, face=FACE, advance=advance, threads=threads)
                                    for ax in AXES.values()])
    return cq.Workplane().add(cq.Compound.makeCompound(list(c.Solids()) + [nut]))


def datums(panel_t: float = PANEL_T) -> dict:
    return {"ports": {k: S.port_datum(STOP, ax, face=FACE) for k, ax in AXES.items()},
            "panel_back_face": {"point": (0.0, 0.0, N), "normal": (0.0, 0.0, 1.0)}, "panel_hole_d": G,
            "panel_max": PANEL_MAX, "panel_nut": [N + panel_t, N + panel_t + NUT_T],
            "handle": {"axis": (0.0, 0.0, 1.0), "bottom": Z_HANDLE, "top": A, "diameter": E},
            "handle_top": A}


def build(source: str = "auto", threads: bool = False):
    """(cadquery.Workplane, source used) in the part frame, per cad/library/libcad.py. threads=True: helical threads
    (see drawing); the default keeps the rings."""
    return S.lib_build(HERE, lambda: drawing(threads=threads), source)


DATUMS = datums()


if __name__ == "__main__":
    S.cli(drawing, "Swagelok SS-SS4 metering valve, 1/4 in. (reconstruction from MS-01-142)", datums)
