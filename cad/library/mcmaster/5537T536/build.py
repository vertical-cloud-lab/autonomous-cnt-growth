"""McMaster-Carr 5537T536: open gusset corner bracket for 30 mm T-slotted rail, 1-3/16 in. long, with its two
M6 x 12 mm button-head screws and drop-in T-nuts (included with the bracket).

Reconstruction from McMaster's drawing (27 mm wide, 1.2 in. legs, holes 15 mm from the other leg's face,
2X M6, 12 mm thread length) with the leg and wall thicknesses, the gusset window and the nut size measured
from McMaster's 3-D viewer model (part.yaml). The viewer model draws each nut's spring tab uncompressed,
reaching 2.7 mm past the slot floor; it is left out here, and each nut is drawn seated against the
underside of the slot lip (2.0 mm below the rail face), where it sits once the screw is tight.

Local frame (as the vendor model): leg A's mounting face on z = -15 (its screw points to -Z, into member A),
leg B's on y = -15 (its screw points to -Y, into member B); legs reach y = +15 and z = +15; width x = -13.5 to
+13.5. The corner (0, -15, -15) sits in the inside corner of members A and B.

    build(source="auto", with_fasteners=True) -> (cq.Workplane, source used)
    body() -> cq.Solid; fasteners(nut_a, nut_b) -> list of solids; solids(nut_a, nut_b) -> body + fasteners
"""
from __future__ import annotations

import cadquery as cq

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import libcad  # noqa: E402

WIDTH = 27.0          # drawing
LEG = 30.0            # 1.2 in. on the drawing; viewer model 30.0
T_LEG = 5.5           # leg thickness at the walls (viewer model)
T_SEAT = 5.0          # leg under each screw head: counterbore floor 10 mm from the corner face (viewer model)
WALL = 6.5            # each side wall, |x| from 7.0 to 13.5 (viewer model)
TRUNC = 3.0           # the triangle's acute corners are cut square 3 mm from the tips (viewer model)
WINDOW_OFF = 4.6      # gusset window: inset from the hypotenuse (viewer model)
HOLE_D = 6.6          # M6 clearance (agent-proposed, medium fit; not dimensioned on the drawing)
CB_D = 11.0           # counterbore for the 10.5 mm button head (viewer model: head 10.5)
SCREW_L, HEAD_D, HEAD_H = 12.0, 10.5, 3.3     # M6 x 12 button head (drawing; ISO 7380 head)
NUT_W, NUT_L, NUT_T = 11.6, 16.0, 4.6         # drop-in T-nut body (viewer model)
LIP = 2.0             # rail face to the underside of the lip (5537T902)


def _tri(y0, z0, size, trunc):
    """Right triangle with the right angle at (y0, z0), legs `size` toward +y and +z, tips truncated."""
    s = size
    return [(y0, z0), (y0 + s, z0), (y0 + s, z0 + trunc), (y0 + trunc, z0 + s), (y0, z0 + s)]


def body() -> cq.Solid:
    h = LEG / 2
    leg_b = cq.Workplane("XY").box(WIDTH, LEG, T_LEG, centered=(True, False, False)).translate((0, -h, -h))
    leg_s = cq.Workplane("XY").box(WIDTH, T_LEG, LEG, centered=(True, False, False)).translate((0, -h, -h))
    b = leg_b.union(leg_s)
    outer = _tri(-h, -h, LEG, TRUNC)
    inner_size = LEG - T_LEG - WINDOW_OFF * 2 ** 0.5 - T_LEG * (2 ** 0.5 - 1)
    for x0 in (7.0, -13.5):
        wall = (cq.Workplane("YZ", origin=(x0, 0, 0)).polyline(outer).close().extrude(WALL))
        win = (cq.Workplane("YZ", origin=(x0 - 1, 0, 0))
               .polyline(_tri(-h + T_LEG, -h + T_LEG, inner_size, 0.0)[:2] + [_tri(-h + T_LEG, -h + T_LEG, inner_size, 0.0)[4]])
               .close().extrude(WALL + 2))
        b = b.union(wall.cut(win))
    # screw holes with counterbores (screw axes at y = 0 on the bottom leg, z = 0 on the side leg)
    zc = -h + T_SEAT
    b = b.cut(cq.Workplane("XY").circle(HOLE_D / 2).extrude(LEG).translate((0, 0, -h - 1)))
    b = b.cut(cq.Workplane("XY").circle(CB_D / 2).extrude(LEG).translate((0, 0, zc)))
    b = b.cut(cq.Workplane("XZ").circle(HOLE_D / 2).extrude(-LEG).translate((0, -h - 1, 0)))
    b = b.cut(cq.Workplane("XZ").circle(CB_D / 2).extrude(-LEG).translate((0, zc, 0)))
    return b.val()


def _screw_and_nut(axis: str) -> list[cq.Solid]:
    """Button-head screw seated in its counterbore and its nut against the lip, for the bottom ('z') or side ('y') leg."""
    h = LEG / 2
    seat = -h + T_SEAT
    head = cq.Solid.makeCylinder(HEAD_D / 2, HEAD_H, cq.Vector(0, 0, seat), cq.Vector(0, 0, 1))
    shank = cq.Solid.makeCylinder(3.0, SCREW_L, cq.Vector(0, 0, seat - SCREW_L), cq.Vector(0, 0, 1))
    z_nut_top = -h - LIP
    nut = cq.Solid.makeBox(NUT_W, NUT_L, NUT_T, cq.Vector(-NUT_W / 2, -NUT_L / 2, z_nut_top - NUT_T))
    nut = nut.cut(cq.Solid.makeCylinder(3.0, NUT_T + 2, cq.Vector(0, 0, z_nut_top - NUT_T - 1), cq.Vector(0, 0, 1)))
    out = [head.fuse(shank).clean(), nut]
    if axis == "y":   # rotate the z-leg set onto the y leg: z -> y, y -> -z (about X by -90 deg)
        out = [s.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), -90) for s in out]
    return out


def fasteners(nut_a: bool = True, nut_b: bool = True) -> list[cq.Solid]:
    """Screws and nuts. nut_a / nut_b False: that leg's screw goes into a tapped hole instead of a slot,
    so its nut is left out (kept as a spare)."""
    za, ya = _screw_and_nut("z"), _screw_and_nut("y")
    return [za[0]] + ([za[1]] if nut_a else []) + [ya[0]] + ([ya[1]] if nut_b else [])


_CACHE: dict = {}


def solids(nut_a: bool = True, nut_b: bool = True) -> list[cq.Solid]:
    """Body plus fasteners as bare solids (cached)."""
    key = (nut_a, nut_b)
    if key not in _CACHE:
        _CACHE[key] = [body()] + fasteners(nut_a, nut_b)
    return _CACHE[key]


def drawing(with_fasteners: bool = True) -> cq.Workplane:
    shapes = solids() if with_fasteners else [body()]
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound(shapes)])


def build(source: str = "auto", with_fasteners: bool = True):
    return libcad.choose(HERE, lambda: drawing(with_fasteners), source)


# mating datums in the bracket frame (part.yaml `datums`)
DATUMS = {
    "leg_a_face": {"origin": (0.0, 0.0, -15.0), "normal": (0.0, 0.0, -1.0), "screw_axis": (0.0, 0.0, -1.0),
                   "note": "seats on member A's slot face; screw A on the slot center line"},
    "leg_b_face": {"origin": (0.0, -15.0, 0.0), "normal": (0.0, -1.0, 0.0), "screw_axis": (0.0, -1.0, 0.0),
                   "note": "seats on member B's slot face; screw B on the slot center line"},
    "corner": {"origin": (0.0, -15.0, -15.0), "note": "inside corner of members A and B"},
}


if __name__ == "__main__":
    b = body()
    bb = b.BoundingBox()
    print(f"body volume {b.Volume():.0f} mm3 (viewer model 9838); bbox {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f}")
    f = build()[0].val().BoundingBox()
    print(f"with fasteners bbox x {f.xmin:.1f}..{f.xmax:.1f} y {f.ymin:.1f}..{f.ymax:.1f} z {f.zmin:.1f}..{f.zmax:.1f}")
