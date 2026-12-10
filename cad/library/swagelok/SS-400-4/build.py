#!/usr/bin/env python3
"""Swagelok SS-400-4: union cross, 316 SS, 1/4 in. Swagelok tube fitting on all four ends.

Reconstruction from MS-01-140 ('Cross' table, read 2026-12-10): A 2.12 in. end to end with the nuts
finger-tight (1.06 in. from the center to each nut's back face), D 0.60 in., E 0.19 in., F 1/2 in. body
flats. Frame: ports a (-X), b (+X), c (+Z), d (-Z); body flats normal to Y. Units: mm.
"""
from __future__ import annotations

import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import _swagelok as S  # noqa: E402

A = 2.12 * S.IN
AX = 1.06 * S.IN
F = 0.50 * S.IN
STOP = AX - S.INSERT_D     # 11.68
AXES = {"a": (-1, 0, 0), "b": (1, 0, 0), "c": (0, 0, 1), "d": (0, 0, -1)}


def _body():
    arm = STOP + S.HEX_TOP
    return S.fuse([S.box(-arm, arm, -F / 2, F / 2, -F / 2, F / 2), S.box(-F / 2, F / 2, -F / 2, F / 2, -arm, arm)])


def drawing() -> cq.Workplane:
    return cq.Workplane().add(S.assemble(_body(), [S.tube_port(STOP, ax) for ax in AXES.values()]))


def datums() -> dict:
    return {"ports": {k: S.port_datum(STOP, ax) for k, ax in AXES.items()}, "center": (0.0, 0.0, 0.0)}


def build(source: str = "auto"):
    """(cadquery.Workplane, source used) in the part frame, per cad/library/libcad.py."""
    return S.lib_build(HERE, drawing, source)


DATUMS = datums()


if __name__ == "__main__":
    S.cli(drawing, "Swagelok SS-400-4 union cross, 1/4 in. (reconstruction from MS-01-140)", datums)
