#!/usr/bin/env python3
"""Swagelok SS-400-61: bulkhead union, 316 SS, 1/4 in. Swagelok tube fitting both ends.

Reconstruction from MS-01-140 ('Bulkhead Union' table, read 2026-12-10): A 2.27 in. end to end, D 0.60 in.,
E 0.19 in., F 5/8 in. body hex and locknut, panel hole 29/64 in., max panel 0.40 in.; nuts finger-tight.
Frame: axis Z; port 'top' at +Z, 'bottom' at -Z; the body hex's panel face at z = PANEL_FACE (the panel
lies on the +Z side of it, up to PANEL_FACE + panel thickness, clamped by the locknut). Units: mm.
"""
from __future__ import annotations

import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import _swagelok as S  # noqa: E402

A = 2.27 * S.IN
F = 5 / 8 * S.IN           # body hex and locknut
PANEL_HOLE = 29 / 64 * S.IN
PANEL_MAX = 0.40 * S.IN
STOP = A / 2 - S.INSERT_D  # 13.61
HEX_L = 6.4                # body hex length (agent estimate from the catalog drawing)
NUT_T = 4.8                # locknut thickness (agent estimate)
SHANK_D = 11.1             # bulkhead thread through the panel (fits the 11.5 mm hole)
PANEL_FACE = -STOP - S.HEX_TOP + HEX_L   # body hex top face = panel contact face


def drawing(panel_t: float = 6.35) -> cq.Workplane:
    z0, z1 = -STOP - S.HEX_TOP, STOP + S.HEX_TOP
    body = S.fuse([S.hex_prism(F, z0, HEX_L), S.zcyl(SHANK_D, z0 + HEX_L - 0.1, z1 - z0 - HEX_L + 0.1)])
    nut = S.hex_prism(F, PANEL_FACE + panel_t, NUT_T).cut(S.zcyl(SHANK_D + 0.2, PANEL_FACE + panel_t - 1, NUT_T + 2))
    c = S.assemble(body, [S.tube_port(STOP, (0, 0, 1)), S.tube_port(STOP, (0, 0, -1))])
    return cq.Workplane().add(cq.Compound.makeCompound(list(c.Solids()) + [nut]))


def datums(panel_t: float = 6.35) -> dict:
    return {"ports": {"top": S.port_datum(STOP, (0, 0, 1)), "bottom": S.port_datum(STOP, (0, 0, -1))},
            "panel_face": PANEL_FACE, "panel_far_face": PANEL_FACE + panel_t, "panel_hole_d": PANEL_HOLE,
            "panel_max": PANEL_MAX}


def build(source: str = "auto"):
    """(cadquery.Workplane, source used) in the part frame, per cad/library/libcad.py."""
    return S.lib_build(HERE, drawing, source)


DATUMS = datums()


if __name__ == "__main__":
    S.cli(drawing, "Swagelok SS-400-61 bulkhead union, 1/4 in. (reconstruction from MS-01-140)", datums)
