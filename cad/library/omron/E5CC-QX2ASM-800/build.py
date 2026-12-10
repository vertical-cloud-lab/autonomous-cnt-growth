"""Omron E5CC-QX2ASM-800: 48 x 48 mm (1/16 DIN) temperature controller, used as an independent over-temperature limit (DigiKey E5CC-QX2ASM-800-ND). Door mounted.

Reconstruction from the maker's drawing and data (part.yaml lists every number with its source and
confidence). Frame: Panel frame: the door's outer face at z = 0, +Z out of the door (toward the operator), the body behind the panel at z < 0; X, Y across the face.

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

BEZEL, BEZEL_T = 48.0, 4.0    # front 48 x 48 (Omron); bezel thickness agent estimate
BODY, DEPTH = 44.8, 72.1      # body through the 45 mm cutout (agent: cutout 45 +0.6); depth behind the panel 72.1 (RS listing;
                              #   Omron quotes a 60 mm body, the larger figure is kept for clearance)
CUTOUT = 45.0                 # panel cutout, square (Omron family, 45 +0.6/0)


def drawing() -> cq.Workplane:
    return box(-BEZEL / 2, BEZEL / 2, -BEZEL / 2, BEZEL / 2, 0.0, BEZEL_T).union(
        box(-BODY / 2, BODY / 2, -BODY / 2, BODY / 2, -DEPTH, 0.01))


DATUMS = {"panel_face": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0), "cutout": CUTOUT, "panel_t": "1 to 8 mm"}}


def build(source: str = "auto"):
    return libcad.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    bb = wp.val().BoundingBox()
    v = sum(s.Volume() for s in wp.vals()[0].Solids())
    print(f"{HERE.parent.name}/{HERE.name} ({used}): {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, {v:.0f} mm3")
