#!/usr/bin/env python3
"""Swagelok SS-4C-1/3: C series poppet check valve, 316 SS, 1/4 in. Swagelok tube fittings, 1/3 psig
(0.03 bar) nominal cracking pressure. (Folder name uses '_' for the '/' in the ordering number.)

Reconstruction from MS-01-176 (Check Valves, C series dimensions, read 2026-12-10): A 2.35 in. end to end,
B 5/8 in. body hex, C 9/16 in. nuts; Cv 0.47; flow arrow on the body. Frame: axis Z, flow from 'inlet'
(-Z) to 'outlet' (+Z). Units: mm.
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


def drawing() -> cq.Workplane:
    z0, z1 = -STOP - S.HEX_TOP, STOP + S.HEX_TOP
    body = S.fuse([S.zcyl(B, z0, (z1 - z0) * 0.68), S.hex_prism(B, z0 + (z1 - z0) * 0.68 - 0.1, (z1 - z0) * 0.32 + 0.1)])
    # body-half joint groove (two threaded halves): cosmetic
    body = body.cut(S.zcyl(B + 2, z0 + (z1 - z0) * 0.52, 0.6).cut(S.zcyl(B - 1.0, z0 + (z1 - z0) * 0.52 - 1, 3)))
    return cq.Workplane().add(S.assemble(body, [S.tube_port(STOP, (0, 0, -1)), S.tube_port(STOP, (0, 0, 1))]))


def datums() -> dict:
    return {"ports": {"inlet": S.port_datum(STOP, (0, 0, -1)), "outlet": S.port_datum(STOP, (0, 0, 1))},
            "flow": (0.0, 0.0, 1.0)}


def build(source: str = "auto"):
    """(cadquery.Workplane, source used) in the part frame, per cad/library/libcad.py."""
    return S.lib_build(HERE, drawing, source)


DATUMS = datums()


if __name__ == "__main__":
    S.cli(drawing, "Swagelok SS-4C-1/3 check valve, 1/4 in. (reconstruction from MS-01-176)", datums)
