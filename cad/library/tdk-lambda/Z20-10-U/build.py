"""TDK-Lambda Z20-10-U (Z+ series): programmable bench DC supply, 0-20 V, 0-10 A, 200 W, RS-232/RS-485/USB (DigiKey 285-2199-ND). Stage (button) heater supply.

Reconstruction from the maker's drawing and data (part.yaml lists every number with its source and
confidence). Frame: X across the width, Y front to back (front panel at y = 0, back at y = 350), Z up from the feet (z = 0).

    build(source="auto") -> (cq.Workplane, source used); drawing() -> cq.Workplane; DATUMS
"""
from __future__ import annotations

import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import libcad  # noqa: E402
from libcad import box  # noqa: E402

W, D, H = 70.0, 350.0, 83.0     # DigiKey size: 350 L x 70 W x 83 H mm


def drawing() -> cq.Workplane:
    body = box(-W / 2, W / 2, 3.0, D, 0.0, H)                       # case
    front = box(-W / 2 + 2, W / 2 - 2, 0.0, 3.01, 2.0, H - 2.0)       # front panel (agent: 3 mm proud of the case)
    return body.union(front)


DATUMS = {"front_panel": {"origin": (0.0, 0.0, H / 2), "normal": (0.0, -1.0, 0.0), "note": "display, keys and output terminals"},
          "feet": {"origin": (0.0, D / 2, 0.0), "normal": (0.0, 0.0, -1.0)}}


def build(source: str = "auto"):
    return libcad.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    bb = wp.val().BoundingBox()
    v = sum(s.Volume() for s in wp.vals()[0].Solids())
    print(f"{HERE.parent.name}/{HERE.name} ({used}): {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, {v:.0f} mm3")
