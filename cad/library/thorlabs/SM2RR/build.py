"""Thorlabs SM2RR, SM2 (2.035-40) retaining ring for 2 in. lens tubes and mounts, anodized aluminum.

Part frame: +Z along the axis, origin at the center of the face that bears on the optic (z = 0),
spanner-slot face at z = 2.54. From Thorlabs drawing SM2RR (rev A): external SM2 thread (51.69
major dia), 2.5 thick (0.10 in.), 48.3 bore (1.90 in.), spanner slots for SPW801 and SPW604. Slot
width and depth agent-drawn (not dimensioned).
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import libcad as L  # noqa: E402

OD, ID, T = 51.69, 48.26, 2.54
DATUMS = {"bearing_face": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0), "thread": "SM2 2.035-40 external"},
          "spanner_face": {"origin": (0.0, 0.0, T), "normal": (0.0, 0.0, 1.0)}}


def drawing():
    r = L.ring(OD / 2, ID / 2, 0.0, T)
    for s in (-1, 1):
        r = r.cut(L.box(-1.0, 1.0, s * ID / 2 - (1.6 if s > 0 else 0), s * ID / 2 + (0 if s > 0 else 1.6), T - 1.2, T + 1))
    return r


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
