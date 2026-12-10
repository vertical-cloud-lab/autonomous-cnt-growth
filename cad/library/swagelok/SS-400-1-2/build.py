#!/usr/bin/env python3
"""Swagelok SS-400-1-2: male connector, 316 SS, 1/4 in. Swagelok tube fitting x 1/8 in. male NPT.

Reconstruction from MS-01-140 ('Male Connectors' table, read 2026-12-10): A 1.29 in. from the thread end
to the nut back face, D 0.60 in., E 0.19 in., F 1/2 in. hex. Thread per ASME B1.20.1 (1/8-27 NPT: OD
0.405 in., overall thread L4 0.392 in.; hand-tight engagement L1 0.180 in. plus 3 turns wrench makeup).
Frame: axis Z; thread end at z = 0 pointing -Z, tube port at +Z. Units: mm.
"""
from __future__ import annotations

import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import _swagelok as S  # noqa: E402

A = 1.29 * S.IN
HEX = 0.50 * S.IN
L4 = 0.392 * S.IN                  # thread length
ENGAGE = 0.180 * S.IN + 3 / 27 * S.IN   # L1 + 3 turns = 7.39 mm made up into a female NPT port
STOP = A - S.INSERT_D              # 17.53 from the thread end


def drawing() -> cq.Workplane:
    thread = S.npt_male().translate(cq.Vector(0, 0, L4))   # z 0..L4
    hexb = S.hex_prism(HEX, L4, STOP + S.HEX_TOP - L4)
    body = S.fuse([thread, hexb])
    body = body.cut(S.zcyl(S.BORE, -1, STOP + 1))
    return cq.Workplane().add(S.assemble(body, [S.tube_port(STOP, (0, 0, 1))]))


def datums() -> dict:
    return {"ports": {"tube": S.port_datum(STOP, (0, 0, 1))},
            "npt_end": {"point": (0.0, 0.0, 0.0), "axis": (0.0, 0.0, -1.0), "thread": "1/8-27 NPT male"},
            "engagement_mm": ENGAGE,
            "seat_face_offset": L4 - ENGAGE}   # female port face sits this far from the thread end


def build(source: str = "auto"):
    """(cadquery.Workplane, source used) in the part frame, per cad/library/libcad.py."""
    return S.lib_build(HERE, drawing, source)


DATUMS = datums()


if __name__ == "__main__":
    S.cli(drawing, "Swagelok SS-400-1-2 male connector, 1/4 in. x 1/8 NPT (reconstruction from MS-01-140)", datums)
