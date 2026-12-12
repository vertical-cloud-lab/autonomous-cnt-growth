#!/usr/bin/env python3
"""Swagelok SS-4C-1/3: C series poppet check valve, 316 SS, 1/4 in. Swagelok tube fitting ends, 1/3 psig
(0.03 bar) nominal cracking pressure. (Folder name uses '_' for the '/' in the ordering number.)

Reconstruction from MS-01-176 rev N (Check Valves, read 2026-12-10). Table (C series): A 2.35 in. end to end,
B 5/8 in. body hex, C 9/16 in. nuts. Body from the C series side view (p. 11 art rendered at 500 dpi, 17.98 px/mm
along the axis fitted to A, 17.27 px/mm across fitted to the nut corners): inlet hex -11.8 to -7.15 mm, barrel
15.75 mm dia to +6.76, a 0.4 mm joint groove where the outlet half screws in, outlet hex +7.15 to +11.8, and a
cone from each hex face to its thread stub. Hex faces 2.8 mm behind the stops. Joint from _swagelok.py; the
cracking spring and poppet are inside and not modeled. Frame: axis Z, flow from 'inlet' (-Z) to 'outlet'
(+Z); the flow arrow is engraved on the barrel at +X. Units: mm.
"""
from __future__ import annotations

import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import _swagelok as S  # noqa: E402

A = 2.35 * S.IN
B = 5 / 8 * S.IN
STOP = A / 2 - S.INSERT_D        # 14.61
HEX = (7.15, 11.8)               # body hexes, |z| range (art, +-0.3)
BARREL_D = 15.75                 # (art, +-0.3)
JOINT = (6.76, 7.15, 6.6)        # groove z range and root radius where the outlet half screws in (art)
FACE = HEX[1] - STOP             # -2.81
CONE = (6.2, 4.75, 2.0)          # cone from r 6.2 at the hex face to r 4.75, 2.0 mm long (art)
AXES = {"inlet": (0, 0, -1), "outlet": (0, 0, 1)}


def _body():
    parts = [S.body_hex(B, -HEX[1], -HEX[0] + 0.05), S.body_hex(B, HEX[0] - 0.05, HEX[1]),
             S.zcyl(BARREL_D, -HEX[0] - 0.2, JOINT[0] + HEX[0] + 0.2), S.zcyl(2 * JOINT[2], JOINT[0] - 0.1, JOINT[1] - JOINT[0] + 0.2)]
    for ax in AXES.values():
        parts.append(S._rot_to(S.hex_cone(STOP, FACE, *CONE), ax))
    body = S.fuse(parts)
    return body.cut(S.engraved_arrow(BARREL_D / 2, length=9.0, width=3.6))


def drawing(advance: float = 0.0, threads: bool = False) -> cq.Workplane:
    """threads=True: both ports' 7/16-20 threads on the body and nuts as right-hand helices (S.tube_port);
    much heavier, for close-ups and fit checks. The joint where the outlet half screws in stays a groove."""
    return cq.Workplane().add(S.assemble(_body(), [S.tube_port(STOP, ax, face=FACE, advance=advance, threads=threads)
                                                   for ax in AXES.values()]))


def datums() -> dict:
    return {"ports": {k: S.port_datum(STOP, ax, face=FACE) for k, ax in AXES.items()},
            "flow": (0.0, 0.0, 1.0), "body_hexes": [[-HEX[1], -HEX[0]], [HEX[0], HEX[1]]]}


def build(source: str = "auto", threads: bool = False):
    """(cadquery.Workplane, source used) in the part frame, per cad/library/libcad.py. threads=True: helical threads
    (see drawing); the default keeps the rings."""
    return S.lib_build(HERE, lambda: drawing(threads=threads), source)


DATUMS = datums()


if __name__ == "__main__":
    S.cli(drawing, "Swagelok SS-4C-1/3 check valve, 1/4 in. (reconstruction from MS-01-176)", datums)
