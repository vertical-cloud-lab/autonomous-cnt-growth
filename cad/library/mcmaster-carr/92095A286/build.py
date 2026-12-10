"""McMaster-Carr 92095A286 (and 92095A290): 18-8 stainless button head hex-drive screw, M8 x 1.25 mm.

ISO 7380 shape with McMaster's table values for M8 (listing read 2026-12-10): head 14 mm diameter, 4.4 mm
high, fully threaded; 5 mm hex socket (ISO 7380); length measured from under the head (McMaster).

    92095A286  M8 x 25 (pack of 10)    92095A290  M8 x 30 (pack of 10, its own folder, same builder)

The thread is drawn as an 8.0 mm cylinder (major diameter), so it touches the 8.0 mm tapped holes drawn in
the rail ends without overlapping them.

Local frame: head on top, bearing face at z = 0, shank along -Z to z = -length.

    build(source="auto", length=25.0) -> (cq.Workplane, source used); solid(length) -> cq.Solid
"""
from __future__ import annotations

import cadquery as cq

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import libcad  # noqa: E402

HEAD_D, HEAD_H, SOCKET_AF, D = 14.0, 4.4, 5.0, 8.0   # McMaster table (head, length) and ISO 7380 (socket)
LENGTHS = {"92095A286": 25.0, "92095A290": 30.0}
_CACHE: dict = {}


def solid(length: float = 25.0) -> cq.Solid:
    key = round(length, 3)
    if key not in _CACHE:
        head = (cq.Workplane("XZ").polyline([(0, 0), (HEAD_D / 2, 0), (HEAD_D / 2, 0.8), (3.4, HEAD_H), (0, HEAD_H)])
                .close().revolve(360, (0, 0, 0), (0, 1, 0)).val())
        sock = (cq.Workplane("XY").workplane(offset=HEAD_H - 3.0).polygon(6, SOCKET_AF / 0.8660254).extrude(4.0).val())
        shank = cq.Solid.makeCylinder(D / 2, length, cq.Vector(0, 0, -length))
        _CACHE[key] = head.cut(sock).fuse(shank).clean()
    return _CACHE[key]


def drawing(length: float = 25.0) -> cq.Workplane:
    return cq.Workplane("XY").newObject([solid(length)])


def build(source: str = "auto", length: float = 25.0):
    return libcad.choose(HERE, lambda: drawing(length), source)


def datums(length: float = 25.0) -> dict:
    return {"bearing_face": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0)},
            "tip": {"origin": (0.0, 0.0, -length)},
            "drive": {"origin": (0.0, 0.0, HEAD_H), "hex_af": SOCKET_AF, "axis": (0.0, 0.0, -1.0)}}


DATUMS = datums(25.0)

if __name__ == "__main__":
    for pn, L in LENGTHS.items():
        s = solid(L)
        bb = s.BoundingBox()
        print(f"{pn}: M8 x {L:g}, volume {s.Volume():.0f} mm3, overall {bb.zlen:.1f} mm, head {bb.xlen:.1f} mm")
