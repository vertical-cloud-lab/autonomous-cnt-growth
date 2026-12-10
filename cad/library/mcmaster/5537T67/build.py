"""McMaster-Carr 5537T67: end-feed single T-nut for 30 mm T-slotted rail, M6 x 1, offset hole, zinc-plated steel.

Reconstruction from McMaster's drawing (20.5 mm long, 15 mm wide, 0.177 in. overall, hole 12.5 mm from one end)
with the plate thickness and the locating boss measured from McMaster's 3-D viewer model: a 3.0 mm plate and a
7.8 mm boss 1.5 mm high that rides in the 8 mm slot opening. The thread is drawn as a 6.0 mm hole so a screw
drawn at its 6.0 mm major diameter touches it without overlapping.

Local frame: boss up (+Z), boss top at z = 0 (the rail face side is +Z), plate from z = -1.5 to -4.5;
length along X, hole at x = 0, the long end toward +X.

    build(source="auto") -> (cq.Workplane, source used); solid() -> cq.Solid
"""
from __future__ import annotations

import cadquery as cq

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import libcad  # noqa: E402

L, W = 20.5, 15.0          # drawing
T_PLATE, BOSS_H, BOSS_D = 3.0, 1.5, 7.78   # viewer model (overall 4.5 mm = 0.177 in., drawing)
HOLE_FROM_END = 12.5       # drawing: hole 12.5 mm from the -X end, so the body runs x = -12.5 .. +8.0
HOLE_D = 6.0
END_R = 30.0               # the 15 mm ends are shallow arcs on the drawing (radius agent-estimated)


def solid() -> cq.Solid:
    x0, x1 = -HOLE_FROM_END, L - HOLE_FROM_END
    plate = cq.Solid.makeBox(L, W, T_PLATE, cq.Vector(x0, -W / 2, -BOSS_H - T_PLATE))
    boss = cq.Solid.makeCylinder(BOSS_D / 2, BOSS_H, cq.Vector(0, 0, -BOSS_H), cq.Vector(0, 0, 1))
    s = plate.fuse(boss)
    s = s.cut(cq.Solid.makeCylinder(HOLE_D / 2, 10, cq.Vector(0, 0, -6), cq.Vector(0, 0, 1)))
    return s.clean()


def drawing() -> cq.Workplane:
    return cq.Workplane("XY").newObject([solid()])


def build(source: str = "auto"):
    return libcad.choose(HERE, drawing, source)


# mating datums in the nut frame (part.yaml `datums`)
DATUMS = {
    "boss_top": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, 1.0), "note": "faces the slot opening"},
    "plate_top": {"origin": (0.0, 0.0, -BOSS_H), "normal": (0.0, 0.0, 1.0),
                  "note": "bears on the underside of the slot lip when the screw is tight"},
    "thread": {"origin": (0.0, 0.0, 0.0), "axis": (0.0, 0.0, -1.0), "size": "M6 x 1"},
}


if __name__ == "__main__":
    s = solid()
    bb = s.BoundingBox()
    print(f"volume {s.Volume():.0f} mm3 (viewer model 857); bbox {bb.xlen:.2f} x {bb.ylen:.2f} x {bb.zlen:.2f}")
