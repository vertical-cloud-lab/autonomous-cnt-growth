"""Kurt J. Lesker VZCUA38: fully annealed OFE copper gasket for 2.75 in. (DN35-DN40CF) flanges.

Part frame: +Z along the flange axis, origin at the gasket's mid-plane. ConFlat 2.75 in. gasket
1.895 in. OD x 1.543 in. ID x 0.080 in. (48.13 x 39.19 x 2.03 mm), from Lesker's spec table for
this part (read 2026-12-10).

"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import libcad as L  # noqa: E402

OD, ID, T = 48.13, 39.19, 2.03
DATUMS = {"mid_plane": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, 1.0), "od": OD, "id": ID, "t": T}}


def drawing():
    return L.ring(OD / 2, ID / 2, -T / 2, T / 2)


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
