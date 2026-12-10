#!/usr/bin/env python3
"""Swagelok SS-4FW-7: FW series all-welded inline filter, 316L SS, 1/4 in. Swagelok tube fittings, 7 um
nominal pleated element.

Reconstruction from MS-01-92 (Filters, FW series, read 2026-12-10): A 2.15 in. end to end with nuts
finger-tight, orifice 0.187 in., body 1 in. (25.4 mm) across the wrench flats. Body diameter and shoulder
shapes are estimates from the catalog drawing. Frame: axis Z, flow from 'inlet' (-Z) to 'outlet' (+Z).
Units: mm.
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
BODY_D = 28.0                    # round body with two 25.4 mm flats (agent estimate from the drawing)
BODY_L = 17.0                    # (agent estimate)


def drawing() -> cq.Workplane:
    z0, z1 = -STOP - S.HEX_TOP, STOP + S.HEX_TOP
    body = S.zcyl(BODY_D, -BODY_L / 2, BODY_L)
    body = body.cut(S.box(FLAT / 2, 40, -40, 40, -40, 40)).cut(S.box(-40, -FLAT / 2, -40, 40, -40, 40))
    sh = S.hex_prism(5 / 8 * S.IN, z0, z1 - z0)
    body = S.fuse([body, sh])
    return cq.Workplane().add(S.assemble(body, [S.tube_port(STOP, (0, 0, -1)), S.tube_port(STOP, (0, 0, 1))]))


def datums() -> dict:
    return {"ports": {"inlet": S.port_datum(STOP, (0, 0, -1)), "outlet": S.port_datum(STOP, (0, 0, 1))},
            "flow": (0.0, 0.0, 1.0), "wrench_flats": FLAT}


def build(source: str = "auto"):
    """(cadquery.Workplane, source used) in the part frame, per cad/library/libcad.py."""
    return S.lib_build(HERE, drawing, source)


DATUMS = datums()


if __name__ == "__main__":
    S.cli(drawing, "Swagelok SS-4FW-7 inline filter, 7 um, 1/4 in. (reconstruction from MS-01-92)", datums)
