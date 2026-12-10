"""Load library parts and place them by their mating datums.

    from libload import get, place
    m = get("kurt-j-lesker", "C6-0450")      # the part's build.py as a module (libcad.load_module)
    shape, used = m.build()                    # CadQuery Workplane in the part's own frame, "vendor" or "drawing"
    m.DATUMS["port_+z"]                       # {"origin": [x, y, z], "normal": [nx, ny, nz], "xref": [..]}
    placed = place(shape, m.DATUMS["face"], at=(0, 0, 100), normal=(0, 0, -1), xref=(1, 0, 0))

A datum's normal points out of the part, toward what mates with it. place() turns the part so the datum's
normal becomes `normal` and its xref (a direction in the face, e.g. toward a bolt hole's half-pitch
line) becomes `xref`, then moves the datum origin to `at`. To mate two parts face to face, give the second
the first's origin and the opposite of its normal.

Parts follow cad/library/README.md: build(source="auto") uses the vendor's STEP from cad/vendor-cache/
(gitignored) when part.yaml lists it and its SHA-256 matches, and otherwise the reconstruction, so renders
and checks work without it. This module only adds datum-to-datum placement on top of libcad.
"""
from __future__ import annotations

import sys
from pathlib import Path

import cadquery as cq

LIB = Path(__file__).resolve().parents[1]           # cad/library
sys.path.insert(0, str(LIB))
import libcad  # noqa: E402


def get(vendor: str, pn: str):
    """The part's build.py as a module (the same module object libcad.part() uses)."""
    return libcad.load_module(f"{vendor}/{pn}")


def _ax3(origin, normal, xref) -> "gp_Ax3":
    from OCP.gp import gp_Ax3, gp_Dir, gp_Pnt
    n = cq.Vector(*normal).normalized()
    x = cq.Vector(*xref)
    x = x - n * x.dot(n)
    if x.Length < 1e-9:                      # xref along the normal: any perpendicular will do
        x = cq.Vector(*_any_perp((n.x, n.y, n.z)))
    x = x.normalized()
    return gp_Ax3(gp_Pnt(*origin), gp_Dir(n.x, n.y, n.z), gp_Dir(x.x, x.y, x.z))


def _trsf(datum: dict, at, normal, xref):
    from OCP.gp import gp_Trsf
    src = _ax3(datum["origin"], datum["normal"], datum.get("xref") or _any_perp(datum["normal"]))
    dst = _ax3(at, normal, xref)
    t = gp_Trsf()
    t.SetDisplacement(src, dst)
    return t


def place(shape: cq.Workplane, datum: dict, at, normal, xref=(1, 0, 0)) -> cq.Workplane:
    """Rigid transform taking datum (origin, normal, xref) to (at, normal, xref)."""
    loc = cq.Location(_trsf(datum, at, normal, xref))
    return shape.newObject([s.moved(loc) for s in shape.vals()])


def place_point(datum: dict, p, at, normal, xref=(1, 0, 0)) -> cq.Vector:
    """Where a point given in the part's frame ends up after place() with the same arguments."""
    from OCP.gp import gp_Pnt
    q = gp_Pnt(*p).Transformed(_trsf(datum, at, normal, xref))
    return cq.Vector(q.X(), q.Y(), q.Z())


def _any_perp(n):
    n = cq.Vector(*n)
    a = cq.Vector(1, 0, 0) if abs(n.x) < 0.9 else cq.Vector(0, 1, 0)
    v = a - n * a.dot(n)
    return (v.x, v.y, v.z)
