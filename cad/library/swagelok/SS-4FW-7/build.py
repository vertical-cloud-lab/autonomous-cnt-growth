#!/usr/bin/env python3
"""Swagelok SS-4FW-7: FW series all-welded in-line filter, 316L SS, 1/4 in. Swagelok tube fitting ends, 7 um
nominal pleated element.

Reconstruction from MS-01-92 rev N (Filters, read 2026-12-10). Table (FW series): A 2.15 in. end to end with
the nuts finger-tight, orifice 0.187 in., body 1 in. (25.4 mm) across the wrench flats. Body from the FW side
view (p. 6 art rendered at 500 dpi, 16.00 px/mm along the axis fitted to A, about 15.2 px/mm across): two 1 in.
hexes from +-2.75 to +-9.5 mm, a 24.0 mm waist between them (the weld line of the two halves), and a 45 deg
cone from each hex face (r 6.45) to its thread stub (r 4.9). Hex faces 2.57 mm behind the stops. The pleated
element is inside and not modeled. Frame: axis Z, flow from 'inlet' (-Z) to 'outlet' (+Z). Units: mm.
"""
from __future__ import annotations

import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import _swagelok as S  # noqa: E402

A = 2.15 * S.IN
FLAT = 1.0 * S.IN
STOP = A / 2 - S.INSERT_D        # 12.07
HEX = (2.75, 9.5)                # body hexes, |z| range (art, +-0.3)
WAIST_D = 24.0                   # (art, +-0.5)
FACE = HEX[1] - STOP             # -2.57
CONE = (6.45, 4.9, 1.55)         # 45 deg cone from the hex face (art)
ORIFICE = 0.187 * S.IN           # 4.75: the table's orifice, the ports' flow bore (the tube fittings' E 0.19 in. is 4.83)
AXES = {"inlet": (0, 0, -1), "outlet": (0, 0, 1)}


def _body():
    parts = [S.body_hex(FLAT, -HEX[1], -HEX[0] + 0.05), S.body_hex(FLAT, HEX[0] - 0.05, HEX[1]),
             S.zcyl(WAIST_D, -HEX[0] - 0.2, 2 * HEX[0] + 0.4)]
    for ax in AXES.values():
        parts.append(S._rot_to(S.hex_cone(STOP, FACE, *CONE), ax))
    body = S.fuse(parts)
    return body.cut(S.engraved_arrow(WAIST_D / 2, length=4.4, width=3.4))


def drawing(advance: float = 0.0, threads: bool = False) -> cq.Workplane:
    """threads=True: both ports' 7/16-20 threads on the body and nuts as right-hand helices (S.tube_port);
    much heavier, for close-ups and fit checks."""
    return cq.Workplane().add(S.assemble(_body(), [S.tube_port(STOP, ax, face=FACE, advance=advance, bore=ORIFICE,
                                                               threads=threads)
                                                   for ax in AXES.values()]))


def datums() -> dict:
    return {"ports": {k: S.port_datum(STOP, ax, face=FACE) for k, ax in AXES.items()},
            "flow": (0.0, 0.0, 1.0), "wrench_flats": FLAT, "body_hexes": [[-HEX[1], -HEX[0]], [HEX[0], HEX[1]]]}


def build(source: str = "auto", threads: bool = False):
    """(cadquery.Workplane, source used) in the part frame, per cad/library/libcad.py. threads=True: helical threads
    (see drawing); the default keeps the rings."""
    return S.lib_build(HERE, lambda: drawing(threads=threads), source)


DATUMS = datums()


if __name__ == "__main__":
    S.cli(drawing, "Swagelok SS-4FW-7 in-line filter, 1/4 in., 7 um (reconstruction from MS-01-92)", datums)
