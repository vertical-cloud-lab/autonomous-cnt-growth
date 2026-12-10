"""McMaster-Carr 5537T983: antislip leveling mount for 30 and 40 mm T-slotted rail, M8 x 1.25 stem, 25 mm base.

Reconstruction (revolved profile) from McMaster's drawing: 52 mm overall, 25 mm base, 12 mm hex, M8 x 1.25 stem
32 mm above the hex, 7.5 degree swivel; the base, rubber pad and jam nut heights are read off the drawing at its
scale and checked against McMaster's 3-D viewer model (part.yaml). The stem threads into the rail end, tapped
M8 x 1.25 in the rail's 7 mm center hole, as McMaster's listing says ("tap a hole in the end of the rail").

Local frame: floor at z = 0, axis +Z. `gap` is the exposed thread between the hex and the jam nut, which sets the
height of the rail end: rail_end_z(gap) = HEX_TOP + gap + NUT_H.

    build(source="auto", gap=5.5) -> (cq.Workplane, source used)   mount with its jam nut snug against
                                      the rail end; solid(gap) -> cq.Compound (cached)
"""
from __future__ import annotations

import math

import cadquery as cq

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import libcad  # noqa: E402

OVERALL = 52.0      # drawing
BASE_D = 25.0       # drawing
PAD_H = 3.0         # rubber cushion (drawing scale; viewer model groove at 2 to 3 mm)
BASE_H = 8.0        # steel base cylinder top (drawing scale; viewer model 8.0)
CONE_TOP_H, CONE_TOP_D = 13.5, 15.0   # tapered top of the base (drawing scale, +-0.5 mm)
COLLAR_H, COLLAR_D = 15.5, 13.0       # collar under the hex (drawing scale)
HEX_AF, HEX_TOP = 12.0, 20.5          # 12 mm hex (drawing), top 20.5 mm above the floor (drawing: 52 - 32 + 0.5)
STEM_D = 8.0                          # M8 (drawing)
NUT_AF, NUT_H = 13.0, 6.5             # M8 jam nut (viewer model: corner radius 7.5 mm, 6.5 mm high)


def _hex(af, z0, h):
    r = af / 2 / math.cos(math.pi / 6)
    pts = [(r * math.cos(math.pi / 3 * k), r * math.sin(math.pi / 3 * k)) for k in range(6)]
    return cq.Workplane("XY").workplane(offset=z0).polyline(pts).close().extrude(h).val()


def rail_end_z(gap: float = 5.5) -> float:
    return HEX_TOP + gap + NUT_H


_CACHE: dict = {}


def solid(gap: float = 5.5) -> cq.Shape:
    key = round(gap, 3)
    if key not in _CACHE:
        _CACHE[key] = drawing(gap).val()
    return _CACHE[key]


def build(source: str = "auto", gap: float = 5.5):
    return libcad.choose(HERE, lambda: drawing(gap), source)


def drawing(gap: float = 5.5) -> cq.Workplane:
    prof = [(0, 0), (BASE_D / 2, 0), (BASE_D / 2, BASE_H), (CONE_TOP_D / 2, CONE_TOP_H),
            (COLLAR_D / 2, CONE_TOP_H), (COLLAR_D / 2, COLLAR_H), (0, COLLAR_H)]
    base = cq.Workplane("XZ").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0)).val()
    groove = cq.Solid.makeCylinder(BASE_D / 2, 1.0, cq.Vector(0, 0, PAD_H - 1.0)).cut(
        cq.Solid.makeCylinder(BASE_D / 2 - 0.9, 1.0, cq.Vector(0, 0, PAD_H - 1.0)))
    base = base.cut(groove)
    hexb = _hex(HEX_AF, COLLAR_H, HEX_TOP - COLLAR_H)
    stem = cq.Solid.makeCylinder(STEM_D / 2, OVERALL - HEX_TOP, cq.Vector(0, 0, HEX_TOP))
    nut = _hex(NUT_AF, HEX_TOP + gap, NUT_H).cut(cq.Solid.makeCylinder(STEM_D / 2, NUT_H + 2, cq.Vector(0, 0, HEX_TOP + gap - 1)))
    body = base.fuse(hexb).fuse(stem).clean()
    return cq.Workplane("XY").newObject([cq.Compound.makeCompound([body, nut])])


if __name__ == "__main__":
    s = build()[0].val()
    bb = s.BoundingBox()
    print(f"volume {s.Volume():.0f} mm3 (viewer model 8154 including its thread form); height {bb.zlen:.1f}; "
          f"base {bb.xlen:.1f}; rail end at {rail_end_z():.1f} mm above the floor")


# mating datums in the mount frame (part.yaml `datums`)
DATUMS = {
    "floor": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0)},
    "stem": {"origin": (0.0, 0.0, HEX_TOP), "axis": (0.0, 0.0, 1.0), "thread": "M8 x 1.25", "length": OVERALL - HEX_TOP},
    "rail_end": {"origin": (0.0, 0.0, HEX_TOP + 5.5 + NUT_H), "normal": (0.0, 0.0, 1.0),
                 "note": "jam nut top at the default 5.5 mm gap; rail_end_z(gap) for others"},
}
