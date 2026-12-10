"""Load bought parts from the shared library, cad/library/<vendor-slug>/<part-number>/build.py.

    from library import part, datum, Pose
    p = Pose(rot=[((0, 0, 1), 90)], at=(10, 0, 0))   # rotations about the part origin, then a move
    shape = p.apply(part("thorlabs", "MTS25/M-Z8"))
    face = p.point(datum("thorlabs", "MTS25/M-Z8", "carriage_top")["origin"])

PREFER is "own" (our reconstructions, the default for checks, so every machine gets the same answer)
or "vendor" (the cached vendor STEP where there is one; model.py --cad vendor). See LIBRARY.md.
"""
from __future__ import annotations

import importlib.util
import inspect
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LIB = ROOT / "cad" / "library"
PREFER = "own"
_mods: dict = {}
_parts: dict = {}
USED: dict = {}          # (vendor, pn) -> "own" or "vendor": what the last build used


def folder(vendor: str, pn: str) -> Path:
    return LIB / vendor / pn.replace("/", "_")


def module(vendor: str, pn: str):
    key = (vendor, pn)
    if key not in _mods:
        path = folder(vendor, pn) / "build.py"
        name = "lib_" + "".join(c if c.isalnum() else "_" for c in f"{vendor}_{pn}")
        spec = importlib.util.spec_from_file_location(name, path)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        _mods[key] = m
    return _mods[key]


def part(vendor: str, pn: str, prefer: str | None = None, **kw):
    """The part in its own frame (a cq.Workplane), built once per (vendor, pn, prefer, kw).

    Parts with own()/vendor() (this module's convention) use them directly; any other library part
    (cad/library/libcad.py convention: build(source) -> (workplane, used)) goes through build().
    A vendor file is drawn at one fixed state, so arguments that move a part (stroke, travel) fall
    back to own() unless vendor() takes them too."""
    prefer = prefer or PREFER
    key = (vendor, pn, prefer, tuple(sorted(kw.items())))
    if key not in _parts:
        m = module(vendor, pn)
        if hasattr(m, "own"):
            shape = None
            if prefer == "vendor":
                takes = inspect.signature(m.vendor).parameters
                if not kw:
                    shape = m.vendor()
                elif all(k in takes for k in kw):
                    shape = m.vendor(**kw)
            USED[(vendor, pn)] = "vendor" if shape is not None else "own"
            _parts[key] = shape if shape is not None else m.own(**kw)
        else:
            shape, used = m.build("auto" if prefer == "vendor" else "drawing", **kw)
            USED[(vendor, pn)] = "vendor" if used == "vendor" else "own"
            _parts[key] = shape
    return _parts[key]


def datum(vendor: str, pn: str, name: str, **kw) -> dict:
    m = module(vendor, pn)
    d = m.datums(**kw) if hasattr(m, "datums") else m.DATUMS
    return d[name]


def _rot(v, axis, ang):
    x, y, z = v
    ax, ay, az = axis
    n = math.sqrt(ax * ax + ay * ay + az * az)
    ax, ay, az = ax / n, ay / n, az / n
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    dot = ax * x + ay * y + az * z
    cx, cy, cz = ay * z - az * y, az * x - ax * z, ax * y - ay * x
    return (x * c + cx * s + ax * dot * (1 - c), y * c + cy * s + ay * dot * (1 - c),
            z * c + cz * s + az * dot * (1 - c))


class Pose:
    """Rotations about the part's origin (axis, degrees), applied in order, then a translation."""

    def __init__(self, rot=(), at=(0.0, 0.0, 0.0)):
        self.rot = list(rot)
        self.at = tuple(at)

    def apply(self, wp):
        for axis, ang in self.rot:
            wp = wp.rotate((0, 0, 0), axis, ang)
        return wp.translate(self.at)

    def point(self, p):
        for axis, ang in self.rot:
            p = _rot(p, axis, ang)
        return (p[0] + self.at[0], p[1] + self.at[1], p[2] + self.at[2])

    def vector(self, v):
        for axis, ang in self.rot:
            v = _rot(v, axis, ang)
        return v
