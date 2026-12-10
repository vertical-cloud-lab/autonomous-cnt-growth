"""Kurt J. Lesker HCUU2528-175S4: stainless socket set screw, 1/4-28 UNF x 1-3/4 in., used as a CF stud.

Part frame: +Z along the stud; origin at the socket end; tip at z = 44.45. 1/8 in. hex socket 3.2 deep
(ASME B18.3 nominal, agent-applied; Lesker's page gives only thread and length).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

D, LEN, KEY = 6.35, 44.45, 3.18
DATUMS = {"socket_end": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0)}, "tip": {"origin": (0.0, 0.0, LEN), "normal": (0.0, 0.0, 1.0)}}


def drawing():
    sock = cq.Workplane("XY").polygon(6, KEY / math.cos(math.pi / 6)).extrude(3.2).translate((0, 0, -0.01))
    return L.cyl(D / 2, 0.0, LEN).cut(sock)


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
