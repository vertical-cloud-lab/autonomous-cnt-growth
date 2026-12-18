#!/usr/bin/env python3
"""Swagelok SS-400-4: union cross, 316 SS, 1/4 in. Swagelok tube fitting on all four ends.

Reconstruction from MS-01-140 rev AJ (read 2026-12-10). Table ('Crosses'): A 2.12 in. end to end with the nuts
finger-tight (1.06 in. from the center to each nut's back face), D 0.60 in., E 0.19 in., F 1/2 in. body
flats. The catalog has no cross cutaway; the body is the p. 40 tee body (forged, 1/2 x 1/2 in. section,
arms ending 8.3 mm from the center, 1.5 mm inner fillets, 0.4 mm chamfers) with a fourth arm, which the
shared A and F support. Joint from _swagelok.py.
Frame: ports a (-X), b (+X), c (+Z), d (-Z); body flats normal to Y. Units: mm.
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
ARM = 8.3                  # as the tee (guessed from it)
FACE = ARM - STOP
FILLET = 1.5
AXES = {"a": (-1, 0, 0), "b": (1, 0, 0), "c": (0, 0, 1), "d": (0, 0, -1)}


def _body():
    h, a, r = F / 2, ARM, FILLET
    m = r * (1 - 2 ** -0.5)
    path = [(-a, -h), (-h - r, -h), ((-h - m, -h - m), (-h, -h - r)), (-h, -a), (h, -a), (h, -h - r),
            ((h + m, -h - m), (h + r, -h)), (a, -h), (a, h), (h + r, h), ((h + m, h + m), (h, h + r)), (h, a),
            (-h, a), (-h, h + r), ((-h - m, h + m), (-h - r, h)), (-a, h)]
    return S.forged_body(path, F, [("x", -a), ("x", a), ("z", a), ("z", -a)])


def drawing(advance: float = 0.0, threads: bool = False) -> cq.Workplane:
    """threads=True: the four ports' 7/16-20 threads on the body and nuts as right-hand helices (S.tube_port);
    much heavier, for close-ups and fit checks."""
    return cq.Workplane().add(S.assemble(_body(), [S.tube_port(STOP, ax, face=FACE, advance=advance, threads=threads)
                                                   for ax in AXES.values()]))


def datums() -> dict:
    return {"ports": {k: S.port_datum(STOP, ax, face=FACE) for k, ax in AXES.items()}, "center": (0.0, 0.0, 0.0)}


def build(source: str = "auto", threads: bool = False):
    """(cadquery.Workplane, source used) in the part frame, per cad/library/libcad.py. threads=True: helical threads
    (see drawing); the default keeps the rings."""
    return S.lib_build(HERE, lambda: drawing(threads=threads), source)


DATUMS = datums()


if __name__ == "__main__":
    S.cli(drawing, "Swagelok SS-400-4 union cross, 1/4 in. (reconstruction from MS-01-140)", datums)
