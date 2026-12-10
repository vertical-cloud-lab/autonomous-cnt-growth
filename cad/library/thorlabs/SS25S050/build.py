"""Thorlabs SS25S050, 1/4-20 stainless setscrew, 1/2 in. long, cup point, 1/8 in. hex (25 pack).

Part frame: +Z along the screw axis, origin at the hex end, cup point at z = 12.7. From Thorlabs drawing
SS25S050 (rev A).
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import libcad as L  # noqa: E402

D, LEN = 6.35, 12.7
DATUMS = {"hex_end": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0)},
          "point_end": {"origin": (0.0, 0.0, LEN), "normal": (0.0, 0.0, 1.0)}}


def drawing():
    return L.cyl(D / 2, 0.0, LEN).cut(L.cyl(1.8, -1.0, 3.2))


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
