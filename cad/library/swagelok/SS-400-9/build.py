#!/usr/bin/env python3
"""Swagelok SS-400-9: union elbow, 316 SS, 1/4 in. Swagelok tube fitting both ends.

Reconstruction from MS-01-140 ('Union Elbow' table, read 2026-12-10): A 1.06 in. center to each nut back
face, D 0.60 in., E 0.19 in., F 1/2 in. body flats; nuts finger-tight. Frame: port 'a' along +X, port 'b'
along +Z, body flats normal to Y. Units: mm.
"""
from __future__ import annotations

import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import _swagelok as S  # noqa: E402

A = 1.06 * S.IN
F = 0.50 * S.IN
STOP = A - S.INSERT_D


def drawing() -> cq.Workplane:
    arm = STOP + S.HEX_TOP
    body = S.fuse([S.box(-F / 2, arm, -F / 2, F / 2, -F / 2, F / 2), S.box(-F / 2, F / 2, -F / 2, F / 2, -F / 2, arm)])
    return cq.Workplane().add(S.assemble(body, [S.tube_port(STOP, (1, 0, 0)), S.tube_port(STOP, (0, 0, 1))]))


def datums() -> dict:
    return {"ports": {"a": S.port_datum(STOP, (1, 0, 0)), "b": S.port_datum(STOP, (0, 0, 1))}}


def build(source: str = "auto"):
    """(cadquery.Workplane, source used) in the part frame, per cad/library/libcad.py."""
    return S.lib_build(HERE, drawing, source)


DATUMS = datums()


if __name__ == "__main__":
    S.cli(drawing, "Swagelok SS-400-9 union elbow, 1/4 in. (reconstruction from MS-01-140)", datums)
