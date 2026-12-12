#!/usr/bin/env python3
"""Swagelok SS-400-1-2: male connector, 316 SS, 1/4 in. Swagelok tube fitting x 1/8 in. male NPT.

Reconstruction from MS-01-140 rev AJ (read 2026-12-10). Table ('Male Connectors', p. 17): A 1.29 in. from the
thread end to the nut back face, D 0.60 in., E 0.19 in., F 1/2 in. hex. The p. 17 cutaway (vector art,
calibrated in _swagelok.py) puts the hex's port face 2.48 mm behind the tube stop and its NPT face 7.3 mm
behind it (+-0.25 mm), with a short neck to the thread. Thread per ASME B1.20.1 (1/8-27 NPT: OD 0.405 in.,
overall thread L4 0.392 in.; hand-tight engagement L1 0.180 in. plus 3 turns wrench makeup), drawn as rings
on the 1:16 taper. Frame: axis Z; thread end at z = 0 pointing -Z, tube port at +Z. Units: mm.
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
L4 = 0.392 * S.IN                  # overall NPT thread length (9.96)
ENGAGE = 0.180 * S.IN + 3 / 27 * S.IN   # L1 + 3 turns = 7.39 mm made up into a female NPT port
STOP = A - S.INSERT_D              # 17.53 from the thread end
FACE = -2.48                       # hex port face relative to the stop (art)
HEX_LO = STOP - 7.30               # hex NPT-side face (art: 7.30 behind the stop): 10.23
NECK_R = 4.75                      # neck between the thread and the hex (below the NPT root at the large end)


def drawing(advance: float = 0.0, threads: bool = False) -> cq.Workplane:
    """threads=True: the 1/8-27 NPT end as a right-hand tapered helix (S.npt_male_helix: ASME B1.20.1 basic form,
    pitch diameter 0.36351 in. at the thread's end, 1:16 taper, z 0..L4) and the tube port's 7/16-20 threads on the
    body and nut as helices (S.tube_port threads=True); much heavier, for close-ups and fit checks."""
    if threads:
        thread = S.npt_male_helix(L4).translate(cq.Vector(0, 0, L4))   # z 0..L4, large end up
    else:
        thread = S.npt_male().translate(cq.Vector(0, 0, L4))   # z 0..L4, large end up
    neck = S.zcyl(2 * NECK_R, L4 - 0.1, HEX_LO - L4 + 0.2)
    hexb = S.body_hex(HEX, HEX_LO, STOP + FACE)
    body = S.fuse([thread, neck, hexb]).cut(S.zcyl(S.BORE, -1, STOP + 1))
    return cq.Workplane().add(S.assemble(body, [S.tube_port(STOP, (0, 0, 1), face=FACE, advance=advance,
                                                            threads=threads)]))


def datums() -> dict:
    return {"ports": {"tube": S.port_datum(STOP, (0, 0, 1), face=FACE)},
            "npt_end": {"point": (0.0, 0.0, 0.0), "axis": (0.0, 0.0, -1.0), "thread": "1/8-27 NPT male"},
            "hex_flats": [(0.0, 0.0, HEX_LO), (0.0, 0.0, STOP + FACE)],
            "engagement_mm": ENGAGE,
            "seat_face_offset": L4 - ENGAGE}   # female port face sits this far from the thread end


def build(source: str = "auto", threads: bool = False):
    """(cadquery.Workplane, source used) in the part frame, per cad/library/libcad.py. threads=True: helical threads
    (see drawing); the default keeps the rings."""
    return S.lib_build(HERE, lambda: drawing(threads=threads), source)


DATUMS = datums()


if __name__ == "__main__":
    S.cli(drawing, "Swagelok SS-400-1-2 male connector, 1/4 in. x 1/8 NPT (reconstruction from MS-01-140)", datums)
