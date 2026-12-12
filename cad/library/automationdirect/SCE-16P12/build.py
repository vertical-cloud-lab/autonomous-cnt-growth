"""Saginaw SCE-16P12: subpanel for 16 x 12 in. enclosures, 13 x 9 in., 12 gauge carbon steel, white powder coat (AutomationDirect).

Reconstruction from the maker's drawing and data (part.yaml lists every number with its source and
confidence). Frame: Vendor STEP frame: X across (+-114.3), Y up (+-165.1), back face z = -2.64, front (component) face z = 0.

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

W, H, T = 228.6, 330.2, 2.64   # 9 x 13 in., 12 gauge (page; vendor STEP)
SLOT = 12.7                    # mounting holes on the 7.25 x 11.25 in. studs: drawing SCE-16P12, dia. .50 typ. (issue 48; was 7.1, an estimate)
GROUND_HOLE = (7.112, 31.75)   # drawing: dia. .28 hole 1.25 in. above the lower-left mounting hole


def drawing() -> cq.Workplane:
    p = box(-W / 2, W / 2, -H / 2, H / 2, -T, 0.0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = p.cut(cq.Workplane("XY").circle(SLOT / 2).extrude(T + 2).translate((sx * 92.075, sy * 142.875, -T - 1)))
    p = p.cut(cq.Workplane("XY").circle(GROUND_HOLE[0] / 2).extrude(T + 2).translate((-92.075, -142.875 + GROUND_HOLE[1], -T - 1)))
    return p


DATUMS = {"back": {"origin": (0.0, 0.0, -T), "normal": (0.0, 0.0, -1.0), "mates": "automationdirect/SCE-16H1208LP subpanel_seat"},
          "front": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, 1.0), "note": "DIN rails and components"}}


def build(source: str = "auto"):
    return libcad.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    bb = wp.val().BoundingBox()
    v = sum(s.Volume() for s in wp.vals()[0].Solids())
    print(f"{HERE.parent.name}/{HERE.name} ({used}): {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, {v:.0f} mm3")
