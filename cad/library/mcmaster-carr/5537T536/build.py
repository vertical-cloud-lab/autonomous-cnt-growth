"""McMaster-Carr 5537T536: open gusset corner bracket for 30 mm T-slotted rail, 1-3/16 in. long, with its two
M6 x 12 mm button-head screws and drop-in T-nuts (included with the bracket).

Reconstruction from McMaster's drawing (27 mm wide, 1.2 in. legs, holes 15 mm from the other leg's face,
2X M6, 12 mm thread length) with the body profile, the holes, the screws and the nuts measured on McMaster's
STEP (issue 48; part.yaml). The STEP draws each nut hanging free, its shoulders 0.9 mm below the slot lip and
its spring tab uncompressed, reaching 2.7 mm past the slot floor. The tab is left out here, and each nut is
drawn with its shoulders against the underside of the slot lip (2.0 mm below the rail face), where it sits
once the screw is tight; nut_drop=NUT_FREE_DROP draws it where the STEP does (the fidelity comparison).

Local frame (as the vendor model): leg A's mounting face on z = -15 (its screw points to -Z, into member A),
leg B's on y = -15 (its screw points to -Y, into member B); legs reach y = +15 and z = +15; width x = -13.5 to
+13.5. The corner (0, -15, -15) sits in the inside corner of members A and B.

    build(source="auto", with_fasteners=True, nut_drop=0.0) -> (cq.Workplane, source used)
    body() -> cq.Solid; fasteners(nut_a, nut_b) -> list of solids; solids(nut_a, nut_b) -> body + fasteners
"""
from __future__ import annotations

import math
import sys

import cadquery as cq
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
sys.path.insert(0, str(HERE.parent))
import libcad  # noqa: E402
import _bhcs  # noqa: E402

WIDTH = 27.0          # drawing
LEG = 30.0            # 1.2 in. on the drawing; viewer model 30.0
T_SEAT = 5.0          # each leg 5 mm thick: the counterbore floor (screw head seat) 10 mm from the corner face
END_R = 5.0           # the legs' far ends rounded r 5 into the web
WEB_IN, WEB_OUT = -2.0711, 5.0   # the gusset web between y + z = WEB_IN and y + z = WEB_OUT (5 mm thick)
POCKET_R = 0.5        # corners of the open pocket inside the corner
HOLE_D = 7.0          # M6 clearance
CB_D = 14.0           # counterbore, from the leg's inner face out through the web
# measured on McMaster's STEP (issue 48); the earlier side walls and window, read off the 3-D viewer model, are not in it
SCREW_L, HEAD_D, HEAD_H = 12.0, 10.5, 3.3     # M6 x 12 button head (drawing; ISO 7380 head)
BHCS_M6 = (0.495, 6.0, 4.0, 2.31, 0.75)       # rim_h, top_d, key, socket_depth, tip_chamfer: as 92095A226 (mcmaster-carr/_bhcs.py)
# drop-in T-nut, measured on McMaster's STEP (issue 48): one profile across the slot, 16 mm long along it
NUT_W, NUT_L, NUT_T = 11.6, 16.0, 4.6         # across the slot, along it, boss top to bottom
NUT_BOSS_W, NUT_BOSS_H = 7.9, 1.0             # boss that enters the 8 mm slot opening, above the shoulders
NUT_SHOULDER_X, NUT_ROUND = 5.6, 0.2          # shoulders' outer edge, rounded r 0.2 into the flanks
NUT_ARC_X, NUT_ARC_R = 1.375, 4.0             # bottom: r 4 arcs centered 1.375 off the axis, 4 mm above the bottom
NUT_FLANK = ((4.645, 1.6967), (5.764, 3.2848))  # flank ends (x, height above the bottom), tangent to arc and round
NUT_V_W, NUT_V_D = 1.4912, 0.4305             # 120 deg V groove along the boss top: width at the top, depth
NUT_CSK_D = (7.2165, 6.2165)                  # 45 deg countersinks: diameter at the bottom face, at the top face
NUT_FREE_DROP = 0.9                           # the STEP draws each nut hanging 0.9 mm below the lip (shoulders 2.9 down)
LIP = 2.0             # rail face to the underside of the lip (5537T902)


def body() -> cq.Solid:
    """McMaster's STEP (issue 48): one profile across the full width, two 5 mm legs whose ends are rounded r 5 into a 5 mm
    gusset web at 45 deg, an open triangular pocket in the corner (r 0.5 corners), and on each leg a 7 mm hole with a
    14 mm counterbore from the leg's inner face out through the web (the screw head's seat and the key's way in)."""
    h, t = LEG / 2, T_SEAT
    a, e = END_R, END_R * 2 ** -0.5
    yc = h - a                                   # end-round centers: (yc, -h + t + ...) chosen so the web is t thick
    zc = WEB_OUT - yc - e - e                    # the round meets the web's outer face y + z = WEB_OUT at 45 deg
    outer = (cq.Workplane("YZ", origin=(-WIDTH / 2, 0, 0)).moveTo(-h, -h).lineTo(h, -h).lineTo(h, zc)
             .threePointArc((yc + a * 0.92388, zc + a * 0.38268), (yc + e, zc + e))
             .lineTo(zc + e, yc + e)
             .threePointArc((zc + a * 0.38268, yc + a * 0.92388), (zc, h))
             .lineTo(-h, h).close().extrude(WIDTH))
    f = POCKET_R
    p0, p1 = -h + t, WEB_IN - (-h + t)           # pocket: legs' inner faces and the web's inner face y + z = WEB_IN
    pocket = (cq.Workplane("YZ", origin=(-WIDTH / 2 - 1, 0, 0)).polyline([(p0, p0), (p1, p0), (p0, p1)]).close()
              .extrude(WIDTH + 2).edges("|X").fillet(f))
    b = outer.cut(pocket)
    b = b.cut(cq.Workplane("XY").circle(HOLE_D / 2).extrude(t + 2).translate((0, 0, -h - 1)))
    b = b.cut(cq.Workplane("XY").circle(CB_D / 2).extrude(LEG + 1).translate((0, 0, -h + t)))
    b = b.cut(cq.Workplane("XZ").circle(HOLE_D / 2).extrude(-(t + 2)).translate((0, -h - 1, 0)))
    b = b.cut(cq.Workplane("XZ").circle(CB_D / 2).extrude(-(LEG + 1)).translate((0, -h + t, 0)))
    return b.val()


def _nut(z_shoulder: float) -> cq.Solid:
    """Drop-in T-nut on the z axis, its shoulders (which bear on the lip's underside) at z_shoulder, its length along y.
    The M6 thread is drawn at its major diameter (library convention); the 0.1 mm edge rounds are left off."""
    zt = z_shoulder + NUT_BOSS_H
    zb = zt - NUT_T
    ac = zb + NUT_ARC_R
    (f0x, f0h), (f1x, f1h) = NUT_FLANK
    a1 = math.atan2(zb + f0h - ac, f0x - NUT_ARC_X)
    am = (-math.pi / 2 + a1) / 2
    rx, rz = NUT_SHOULDER_X, z_shoulder - NUT_ROUND        # the round's center
    prof = (cq.Workplane("XZ").moveTo(0, zb).lineTo(NUT_ARC_X, zb)
            .threePointArc((NUT_ARC_X + NUT_ARC_R * math.cos(am), ac + NUT_ARC_R * math.sin(am)), (f0x, zb + f0h))
            .lineTo(f1x, zb + f1h).threePointArc((rx + NUT_ROUND, rz), (rx, z_shoulder))
            .lineTo(NUT_BOSS_W / 2, z_shoulder).lineTo(NUT_BOSS_W / 2, zt)
            .lineTo(NUT_V_W / 2, zt).lineTo(0, zt - NUT_V_D).mirrorY()
            .extrude(NUT_L / 2, both=True))
    e = 0.05
    r0, r1 = NUT_CSK_D[0] / 2 + e, NUT_CSK_D[1] / 2 + e
    cut = [cq.Solid.makeCylinder(3.0, NUT_T + 2, cq.Vector(0, 0, zb - 1), cq.Vector(0, 0, 1)),
           cq.Solid.makeCone(r0, 0.0, r0, cq.Vector(0, 0, zb - e), cq.Vector(0, 0, 1)),
           cq.Solid.makeCone(r1, 0.0, r1, cq.Vector(0, 0, zt + e), cq.Vector(0, 0, -1))]
    for c in cut:
        prof = prof.cut(cq.Workplane("XY").newObject([c]))
    return prof.val().clean()


def _screw_and_nut(axis: str, nut_drop: float = 0.0) -> list[cq.Solid]:
    """Button-head screw seated in its counterbore and its nut with its shoulders against the lip (as tightened), for
    the bottom ('z') or side ('y') leg; nut_drop lowers the nut (NUT_FREE_DROP: where McMaster's STEP draws it)."""
    h = LEG / 2
    seat = -h + T_SEAT
    screw = (_bhcs.bhcs(6.0, SCREW_L, HEAD_D, HEAD_H, *BHCS_M6)        # socket flats turned to face +-x, as in the STEP
             .rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 90).translate(cq.Vector(0, 0, seat)))
    nut = _nut(-h - LIP - nut_drop)
    out = [screw, nut]
    if axis == "y":   # rotate the z-leg set onto the y leg: z -> y, y -> -z (about X by -90 deg)
        out = [s.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), -90) for s in out]
    return out


def fasteners(nut_a: bool = True, nut_b: bool = True, nut_drop: float = 0.0) -> list[cq.Solid]:
    """Screws and nuts. nut_a / nut_b False: that leg's screw goes into a tapped hole instead of a slot,
    so its nut is left out (kept as a spare)."""
    za, ya = _screw_and_nut("z", nut_drop), _screw_and_nut("y", nut_drop)
    return [za[0]] + ([za[1]] if nut_a else []) + [ya[0]] + ([ya[1]] if nut_b else [])


_CACHE: dict = {}


def solids(nut_a: bool = True, nut_b: bool = True, nut_drop: float = 0.0) -> list[cq.Solid]:
    """Body plus fasteners as bare solids (cached)."""
    key = (nut_a, nut_b, nut_drop)
    if key not in _CACHE:
        _CACHE[key] = [body()] + fasteners(nut_a, nut_b, nut_drop)
    return _CACHE[key]


def drawing(with_fasteners: bool = True, nut_drop: float = 0.0) -> cq.Workplane:
    """nut_drop=NUT_FREE_DROP draws the nuts where McMaster's STEP does (the fidelity comparison only)."""
    shapes = solids(nut_drop=nut_drop) if with_fasteners else [body()]
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound(shapes)])


def build(source: str = "auto", with_fasteners: bool = True, nut_drop: float = 0.0):
    return libcad.choose(HERE, lambda: drawing(with_fasteners, nut_drop), source)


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
    print(f"body volume {b.Volume():.0f} mm3 (STEP 9835.6); bbox {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f}")
    f = build()[0].val().BoundingBox()
    print(f"with fasteners bbox x {f.xmin:.1f}..{f.xmax:.1f} y {f.ymin:.1f}..{f.ymax:.1f} z {f.zmin:.1f}..{f.zmax:.1f}")
