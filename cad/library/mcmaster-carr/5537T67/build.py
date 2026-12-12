"""McMaster-Carr 5537T67: end-feed single T-nut for 30 mm T-slotted rail, M6 x 1, offset hole, zinc-plated steel.

Reconstruction from McMaster's drawing (20.5 mm long, 15 mm wide, 0.177 in. overall, hole 12.5 mm from one end)
with the plate thickness and the locating boss measured from McMaster's 3-D viewer model: a 3.0 mm plate and a
7.8 mm boss 1.5 mm high that rides in the 8 mm slot opening. The ends are R16 arcs, measured from McMaster's STEP
(issue 48). By default the thread is drawn as a 6.0 mm hole so a screw drawn at its 6.0 mm major diameter touches it without
overlapping; build(threads=True) draws the helical thread.

McMaster's STEP draws the boss 9.0 mm across with a 0.254 mm round on its top edge, too wide for the rail's 8 mm slot
opening and 1.2 mm wider than the viewer model; the default keeps the viewer's 7.78 until a nut is measured on arrival,
and cad_true=True draws the STEP's boss, the variant check_fidelity.py compares with the file.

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
sys.path.insert(0, str(HERE.parents[1] / "standards"))
import libcad  # noqa: E402
import threads as TH  # noqa: E402

L, W = 20.5, 15.0          # drawing
T_PLATE, BOSS_H, BOSS_D = 3.0, 1.5, 7.78   # viewer model (overall 4.5 mm = 0.177 in., drawing)
HOLE_FROM_END = 12.5       # drawing: hole 12.5 mm from the -X end, so the body runs x = -12.5 .. +8.0
HOLE_D = 6.0
END_R = 16.0               # McMaster's STEP (issue 48): both 15 mm ends are R16 arcs (was an R30 estimate, not drawn)
STEP_BOSS_D, STEP_BOSS_R = 9.0, 0.254   # McMaster's STEP: boss diameter and its top-edge round (cad_true only)
# The thread (threads=True; cad/library/standards/THREADS.md): M6 x 1 right hand, internal, in McMaster's form (crest
# and root flats P/8, depth 3H/4, 60 degrees: the hole at the minor diameter 4.70), with 90 degree countersinks from the
# major diameter at both faces; the phase fitted to McMaster's STEP
THREAD = TH.Form(1.0, HOLE_D, 1.0 / 8, 1.0 / 8, 60.0, external=False)
PHASE = 0.3125                       # mm along +Z: the middle of the root flat (at the major diameter) at +X


def solid(cad_true: bool = False, threads: bool = False) -> cq.Solid:
    x0, x1 = -HOLE_FROM_END, L - HOLE_FROM_END
    z0 = -BOSS_H - T_PLATE
    plate = cq.Solid.makeBox(L, W, T_PLATE, cq.Vector(x0, -W / 2, z0))
    for xc in (x1 - END_R, x0 + END_R):
        plate = plate.intersect(cq.Solid.makeCylinder(END_R, T_PLATE + 2.0, cq.Vector(xc, 0, z0 - 1.0), cq.Vector(0, 0, 1)))
    if cad_true:
        boss = (cq.Workplane("XY").circle(STEP_BOSS_D / 2).extrude(BOSS_H).translate((0, 0, -BOSS_H))
                .faces(">Z").edges().fillet(STEP_BOSS_R).val())
    else:
        boss = cq.Solid.makeCylinder(BOSS_D / 2, BOSS_H, cq.Vector(0, 0, -BOSS_H), cq.Vector(0, 0, 1))
    s = plate.fuse(boss)
    if not threads:
        s = s.cut(cq.Solid.makeCylinder(HOLE_D / 2, 10, cq.Vector(0, 0, -6), cq.Vector(0, 0, 1)))
        return s.clean()
    s = s.cut(cq.Solid.makeCylinder(THREAD.minor / 2, 10, cq.Vector(0, 0, -6), cq.Vector(0, 0, 1)))
    e = 0.05                                    # the cones start outside the faces: no coincident faces
    r = HOLE_D / 2 + e
    for z, u in ((e, -1), (z0 - e, 1)):
        s = s.cut(cq.Solid.makeCone(r, 0.0, r, cq.Vector(0, 0, z), cq.Vector(0, 0, u)))
    return TH.cut(s, TH.internal_cutter(THREAD, z0 - 1.0, 1.0, PHASE, "right"))


def drawing(cad_true: bool = False, threads: bool = False) -> cq.Workplane:
    return cq.Workplane("XY").newObject([solid(cad_true, threads)])


def build(source: str = "auto", cad_true: bool = False, threads: bool = False):
    """threads=False (default): the hole at the major diameter, light enough for assemblies; True: the helical internal
    thread and its entry countersinks."""
    return libcad.choose(HERE, lambda: drawing(cad_true, threads), source)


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
