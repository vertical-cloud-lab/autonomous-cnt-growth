#!/usr/bin/env python3
"""Swagelok SS-400-61: bulkhead union, 316 SS, 1/4 in. Swagelok tube fitting both ends, with its locknut.

Reconstruction from MS-01-140 rev AJ (read 2026-12-10). Table ('Bulkhead Union', p. 16): A 2.27 in. end to
end, D 0.60 in., E 0.19 in., F 5/8 in. body hex and locknut, panel hole 29/64 in., panel 0.06 (min.) to
0.40 in. (max.); nuts finger-tight. Body from the p. 16 cutaway (vector art, axial scale 2.3334 pt/mm fitted to
A, radial 2.2830 to the nut corners): a 7/16-20 thread from 1.67 mm past the center to 9.85 mm on the
locknut side, an undercut, a 0.88 mm pilot collar, the 5/8 in. hex (5.51 mm long with 30 deg chamfers) and the
two port stubs. The art draws the collar at 11.9 mm, larger than the 11.5 mm panel hole; it is modeled at
11.43 mm so it pilots in the hole (the 0.06 in. minimum panel covers its 0.88 mm), and the hex face is the
panel face. Locknut 5.62 mm thick (art). Frame: axis Z; port 'top' at +Z, 'bottom' at -Z; the body hex's panel
face at z = PANEL_FACE (the panel lies on the +Z side of it, up to PANEL_FACE + panel thickness, clamped by
the locknut). Units: mm.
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
PANEL_MIN = 0.06 * S.IN
PANEL_MAX = 0.40 * S.IN
STOP = A / 2 - S.INSERT_D  # 13.59
HEX_Z = (-10.60, -5.09)    # body hex (art)
PANEL_FACE = HEX_Z[1]      # hex face toward the panel
COLLAR = (-5.09, -4.21, 11.43 / 2)        # pilot collar z range and radius
UNDERCUT = (-4.21, -2.38, 4.62)           # thread undercut (art)
THREAD_Z = (-2.38, 9.85)                  # panel thread (art -1.67 to 9.85, runouts included)
RELIEF_TOP = (9.85, 4.66)                 # relief between the panel thread and the top port's stub
NUT_T = 5.62                              # locknut thickness (art)
FACE_TOP = 10.63 - STOP                   # top stub's relief starts here relative to its stop (-2.96)
FACE_BOT = -HEX_Z[0] - STOP               # hex face toward the bottom port, relative to its stop (-2.99)
PHASE = 0.7                               # panel thread crest phase (a free section azimuth)


def _body(threads: bool = False):
    hexb = S.body_hex(F, HEX_Z[0], HEX_Z[1])
    core = S.revolve([(HEX_Z[1] - 0.2, 0.0), (HEX_Z[1] - 0.2, COLLAR[2]), (COLLAR[1], COLLAR[2]),
                      (COLLAR[1], UNDERCUT[2]), (UNDERCUT[1] + 0.05, UNDERCUT[2]), (UNDERCUT[1] + 0.05, 0.0)])
    thread = (S.ext_thread_helix if threads else S.ext_thread)(THREAD_Z[0], THREAD_Z[1], PHASE)
    relief = S.zcyl(2 * RELIEF_TOP[1], THREAD_Z[1] - 0.05, STOP + FACE_TOP - THREAD_Z[1] + 0.1)
    return S.fuse([hexb, core, thread, relief])


def drawing(panel_t: float = 6.35, advance: float = 0.0, threads: bool = False) -> cq.Workplane:
    """threads=True: the panel thread and the locknut (7/16-20, as the rings) and both ports' 7/16-20 threads on the
    body and nuts as right-hand helices (S.ext_thread_helix, S.locknut_helix, S.tube_port); much heavier, for
    close-ups and fit checks."""
    nut = (S.locknut_helix if threads else S.locknut)(F, PANEL_FACE + panel_t, NUT_T, PHASE)
    c = S.assemble(_body(threads), [S.tube_port(STOP, (0, 0, 1), face=FACE_TOP, advance=advance, threads=threads),
                                    S.tube_port(STOP, (0, 0, -1), face=FACE_BOT, advance=advance, threads=threads)])
    return cq.Workplane().add(cq.Compound.makeCompound(list(c.Solids()) + [nut]))


def datums(panel_t: float = 6.35) -> dict:
    return {"ports": {"top": S.port_datum(STOP, (0, 0, 1), face=FACE_TOP),
                      "bottom": S.port_datum(STOP, (0, 0, -1), face=FACE_BOT)},
            "panel_face": PANEL_FACE, "panel_far_face": PANEL_FACE + panel_t, "panel_hole_d": PANEL_HOLE,
            "panel_min": PANEL_MIN, "panel_max": PANEL_MAX,
            "locknut": [PANEL_FACE + panel_t, PANEL_FACE + panel_t + NUT_T],
            "hex_flats": [(0.0, 0.0, HEX_Z[0]), (0.0, 0.0, HEX_Z[1])],
            "thread_engaged_by_locknut": min(NUT_T, THREAD_Z[1] - (PANEL_FACE + panel_t))}


def build(source: str = "auto", threads: bool = False):
    """(cadquery.Workplane, source used) in the part frame, per cad/library/libcad.py. threads=True: helical threads
    (see drawing); the default keeps the rings."""
    return S.lib_build(HERE, lambda: drawing(threads=threads), source)


DATUMS = datums()


if __name__ == "__main__":
    S.cli(drawing, "Swagelok SS-400-61 bulkhead union, 1/4 in. (reconstruction from MS-01-140)", datums)
