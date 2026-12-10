#!/usr/bin/env python3
"""Swagelok SS-400-3: union tee, 316 SS, 1/4 in. Swagelok tube fitting on all three ends.

Reconstruction from MS-01-140 (Gaugeable Tube Fittings, 'Union Tee' table, read 2026-12-10): A 2.12 in.
end to end, Ax 1.06 in. center to branch end, D 0.60 in., E 0.19 in., F 1/2 in. body flats, nuts
finger-tight. Frame: run along X (ports 'a' at -X, 'b' at +X), branch 'c' along +Z, body flats normal
to Y. Units: mm.

    python build.py --step /tmp/SS-400-3.step --render render.png
"""
from __future__ import annotations

import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import _swagelok as S  # noqa: E402

A = 2.12 * S.IN          # end to end, nuts finger-tight
AX = 1.06 * S.IN         # center to branch nut back face
F = 0.50 * S.IN          # body thickness across the flats (Y)
STOP = AX - S.INSERT_D   # center to each tube stop: 11.66


def _body():
    arm = STOP + S.HEX_TOP                       # body face where each nut's front sits
    run = S.box(-arm, arm, -F / 2, F / 2, -F / 2, F / 2)
    br = S.box(-F / 2, F / 2, -F / 2, F / 2, 0, arm)
    return S.fuse([run, br])


def ports():
    return {"a": S.port_datum(STOP, (-1, 0, 0)), "b": S.port_datum(STOP, (1, 0, 0)),
            "c": S.port_datum(STOP, (0, 0, 1))}


def drawing() -> cq.Workplane:
    ps = [S.tube_port(STOP, ax) for ax in ((-1, 0, 0), (1, 0, 0), (0, 0, 1))]
    return cq.Workplane().add(S.assemble(_body(), ps))


def datums() -> dict:
    return {"ports": ports(), "center": (0.0, 0.0, 0.0)}


def build(source: str = "auto"):
    """(cadquery.Workplane, source used) in the part frame, per cad/library/libcad.py."""
    return S.lib_build(HERE, drawing, source)


DATUMS = datums()


if __name__ == "__main__":
    S.cli(drawing, "Swagelok SS-400-3 union tee, 1/4 in. (reconstruction from MS-01-140)", datums)
