#!/usr/bin/env python3
"""Swagelok SS-SS4: S series metering valve, straight pattern, 316 SS, 1/4 in. Swagelok tube fittings,
regulating stem, Cv 0.004 to 0.04 (straight pattern).

Sources (catalog MS-01-142, zh edition, page 5, read 2026-12-10):
- B 2.04 in. (51.8 mm) end to end with the nuts finger-tight. Exact.
- A 2.34 in. (59.4 mm), flow centerline to the top of the handle (straight pattern; equals the angle
  pattern's A minus D, 85.3 - 25.9). Exact.
- E 0.38 in. (9.6 mm) handle diameter; G 0.45 in. (11.4 mm) panel hole; N 0.92 in. (23.4 mm) from the flow
  centerline to the panel's back face (top of the bonnet hex). Exact.
- Body block, bonnet hex, panel nut and thread lengths: scaled from the drawing. Medium.
Frame: flow axis X (inlet -X, outlet +X), stem and handle +Z; panel back face at z = N. Units: mm.
"""
from __future__ import annotations

import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import _swagelok as S  # noqa: E402

B = 2.04 * S.IN
A = 2.34 * S.IN
E = 0.38 * S.IN
G = 0.45 * S.IN
N = 0.92 * S.IN
STOP = B / 2 - S.INSERT_D        # 10.66
PANEL_MAX = 3.2                  # agent estimate (thread length above the hex); not in the catalog table


def drawing(panel_t: float = 3.2) -> cq.Workplane:
    body = S.box(-8.0, 8.0, -6.35, 6.35, -7.0, 9.5)
    stubs = S.box(-STOP - S.HEX_TOP, STOP + S.HEX_TOP, -5.5, 5.5, -5.5, 5.5)
    hexb = S.hex_prism(9 / 16 * S.IN, 9.5, N - 9.5)
    thread = S.zcyl(11.1, N - 0.1, 9.6)                    # 7/16 in. panel thread (G hole 11.4)
    stem = S.zcyl(6.0, N + 9.4, 6.0)
    handle = S.zcyl(E, N + 15.2, A - N - 15.2 - 1.2)
    cap = cq.Workplane("XY").workplane(offset=A - 1.3).circle(E / 2).extrude(1.3).edges(">Z").fillet(1.2).val()
    body = S.fuse([body, stubs, hexb, thread, stem, handle, cap])
    nut = S.hex_prism(9 / 16 * S.IN, N + panel_t, 3.2).cut(S.zcyl(11.2, N + panel_t - 1, 6))
    c = S.assemble(body, [S.tube_port(STOP, (-1, 0, 0)), S.tube_port(STOP, (1, 0, 0))])
    return cq.Workplane().add(cq.Compound.makeCompound(list(c.Solids()) + [nut]))


def datums(panel_t: float = 3.2) -> dict:
    return {"ports": {"inlet": S.port_datum(STOP, (-1, 0, 0)), "outlet": S.port_datum(STOP, (1, 0, 0))},
            "panel_back_face": {"point": (0.0, 0.0, N), "normal": (0.0, 0.0, 1.0)}, "panel_hole_d": G,
            "handle_top": A}


def build(source: str = "auto"):
    """(cadquery.Workplane, source used) in the part frame, per cad/library/libcad.py."""
    return S.lib_build(HERE, drawing, source)


DATUMS = datums()


if __name__ == "__main__":
    S.cli(drawing, "Swagelok SS-SS4 metering valve, 1/4 in. (reconstruction from MS-01-142)", datums)
