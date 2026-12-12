"""Thorlabs SM2RR, SM2 (2.035-40) retaining ring for 2 in. lens tubes and mounts, anodized aluminum.

Part frame: +Z along the axis, origin at the center of the face that bears on the optic (z = 0),
spanner-slot face at z = 2.54. From Thorlabs drawing SM2RR (rev A): external SM2 thread (51.69
major dia), 2.5 thick (0.10 in.), 48.3 bore (1.90 in.), spanner slots for SPW801 and SPW604. Slot
width and depth agent-drawn (not dimensioned) until issue 48; now measured from Thorlabs' STEP: 0.030 in.
(0.762) wide and 0.025 in. (0.635) deep through the wall at x = 0, both sides, and 0.010 in. x 45 deg
chamfers on all four edges. The file draws the thread at its major diameter, as here.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import libcad as L  # noqa: E402

OD, ID, T = 51.689, 48.26, 2.54      # 2.035 in. major, 1.900 in. bore, 0.100 in.
CH = 0.254                          # 0.010 in. x 45 deg on all four edges
SLOT_W, SLOT_D = 0.762, 0.635       # spanner slots, through the wall at x = 0 (Thorlabs' STEP, issue 48)
DATUMS = {"bearing_face": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0), "thread": "SM2 2.035-40 external"},
          "spanner_face": {"origin": (0.0, 0.0, T), "normal": (0.0, 0.0, 1.0)}}


def drawing():
    ro, ri = OD / 2, ID / 2
    r = L.revolve_profile([(ri + CH, 0.0), (ro - CH, 0.0), (ro, CH), (ro, T - CH), (ro - CH, T), (ri + CH, T),
                           (ri, T - CH), (ri, CH)])
    return r.cut(L.box(-SLOT_W / 2, SLOT_W / 2, -ro - 1, ro + 1, T - SLOT_D, T + 1))


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
