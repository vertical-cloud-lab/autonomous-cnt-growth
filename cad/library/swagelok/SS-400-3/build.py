#!/usr/bin/env python3
"""Swagelok SS-400-3: union tee, 316 SS, 1/4 in. Swagelok tube fitting on all three ends.

Reconstruction from MS-01-140 rev AJ (read 2026-12-10). Table ('Tees', p. 40): A 2.12 in. end to end, Ax
1.06 in. center to branch nut back face, D 0.60 in., E 0.19 in., F 1/2 in. body flats; nuts finger-tight.
Body from the p. 40 tee cutaway (vector art, axial scale 2.335 pt/mm fitted to Ax): forged T of 1/2 x 1/2 in.
section, each arm ending 8.3 mm from the center (3.38 mm behind the tube stop), 1.5 mm inner fillets,
0.4 mm edge chamfers. Joint (nut, ferrules, mouth, stop, threads) from _swagelok.py.
Frame: run along X (ports 'a' at -X, 'b' at +X), branch 'c' along +Z, body flats normal to Y. Units: mm.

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
F = 0.50 * S.IN          # body thickness across the flats (Y), and the arms' height
STOP = AX - S.INSERT_D   # center to each tube stop: 11.68
ARM = 8.3                # center to each arm's end face (art, +-0.5)
FACE = ARM - STOP        # arm end face relative to the stop: -3.38
FILLET = 1.5             # inner fillet at the T (art, +-0.5)
AXES = {"a": (-1, 0, 0), "b": (1, 0, 0), "c": (0, 0, 1)}


def _body():
    h, a, r = F / 2, ARM, FILLET
    m = r * (1 - 2 ** -0.5)                       # inset of a 90 deg fillet's midpoint from the corner
    path = [(-a, -h), (a, -h), (a, h), (h + r, h), ((h + m, h + m), (h, h + r)), (h, a), (-h, a), (-h, h + r),
            ((-h - m, h + m), (-h - r, h)), (-a, h)]
    return S.forged_body(path, F, [("x", -a), ("x", a), ("z", a)])


def ports():
    return {k: S.port_datum(STOP, ax, face=FACE) for k, ax in AXES.items()}


def drawing(advance: float = 0.0) -> cq.Workplane:
    # the branch bore stops at the run's axis: the far wall under it is solid (p. 40 cutaway)
    ps = [S.tube_port(STOP, ax, face=FACE, advance=advance, depth=STOP if k == "c" else 30.0) for k, ax in AXES.items()]
    return cq.Workplane().add(S.assemble(_body(), ps))


def datums() -> dict:
    return {"ports": ports(), "center": (0.0, 0.0, 0.0)}


def build(source: str = "auto"):
    """(cadquery.Workplane, source used) in the part frame, per cad/library/libcad.py."""
    return S.lib_build(HERE, drawing, source)


DATUMS = datums()


if __name__ == "__main__":
    S.cli(drawing, "Swagelok SS-400-3 union tee, 1/4 in. (reconstruction from MS-01-140)", datums)
