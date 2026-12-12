#!/usr/bin/env python3
"""Swagelok SS-400-9: union elbow (90 deg), 316 SS, 1/4 in. Swagelok tube fitting on both ends.

Reconstruction from MS-01-140 rev AJ (read 2026-12-10). Table ('90 deg Elbows, Unions', p. 33): A 1.06 in.
center to each nut back face, D 0.60 in., E 0.19 in., F 1/2 in. body flats; nuts finger-tight. Body from the
p. 33 cutaway (vector art, scales 2.320 and 2.288 pt/mm fitted to A): forged L of 1/2 x 1/2 in. section,
arms ending 8.9 mm from the center (2.78 mm behind the stops), back corner turned to R 6.35 about the center,
1.5 mm inner fillet, 0.4 mm chamfers. Joint from _swagelok.py.
Frame: port 'a' along +X, port 'b' along +Z, body flats normal to Y. Units: mm.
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
STOP = A - S.INSERT_D      # 11.68
ARM = 8.9                  # center to each arm end face (art, +-0.5)
FACE = ARM - STOP          # -2.78
FILLET = 1.5
AXES = {"a": (1, 0, 0), "b": (0, 0, 1)}


def _body():
    h, a, r = F / 2, ARM, FILLET
    m = r * (1 - 2 ** -0.5)
    q = h * 2 ** -0.5
    path = [(0.0, -h), (a, -h), (a, h), (h + r, h), ((h + m, h + m), (h, h + r)), (h, a), (-h, a), (-h, 0.0),
            ((-q, -q), (0.0, -h))]
    return S.forged_body(path, F, [("x", a), ("z", a)])


def drawing(advance: float = 0.0, threads: bool = False) -> cq.Workplane:
    """threads=True: both ports' 7/16-20 threads on the body and nuts as right-hand helices (S.tube_port);
    much heavier, for close-ups and fit checks."""
    # each drilled bore runs to the far side of the other (p. 33 cutaway), not out through the back corner
    return cq.Workplane().add(S.assemble(_body(), [S.tube_port(STOP, ax, face=FACE, advance=advance, depth=STOP + S.BORE / 2,
                                                               threads=threads)
                                                   for ax in AXES.values()]))


def datums() -> dict:
    return {"ports": {k: S.port_datum(STOP, ax, face=FACE) for k, ax in AXES.items()}, "center": (0.0, 0.0, 0.0)}


def build(source: str = "auto", threads: bool = False):
    """(cadquery.Workplane, source used) in the part frame, per cad/library/libcad.py. threads=True: helical threads
    (see drawing); the default keeps the rings."""
    return S.lib_build(HERE, lambda: drawing(threads=threads), source)


DATUMS = datums()


if __name__ == "__main__":
    S.cli(drawing, "Swagelok SS-400-9 union elbow, 1/4 in. (reconstruction from MS-01-140)", datums)
