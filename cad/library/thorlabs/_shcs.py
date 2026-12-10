"""Socket-head cap screw drawn from its standard (ASME B18.3 inch, ISO 4762 metric): head, shank, hex socket.

Part frame: +Z along the screw from the head toward the tip; origin at the bearing face under the head.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402


def shcs(d: float, length: float, head_d: float, head_h: float, key: float) -> cq.Workplane:
    head = L.cyl(head_d / 2, -head_h, 0.0)
    sock = cq.Workplane("XY").polygon(6, key / math.cos(math.pi / 6)).extrude(head_h * 0.6).translate((0, 0, -head_h - 0.01))
    return head.cut(sock).union(L.cyl(d / 2, 0.0, length))


def datums(length: float) -> dict:
    return {"head_bearing": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0)},
            "tip": {"origin": (0.0, 0.0, length), "normal": (0.0, 0.0, 1.0)}}
