"""McMaster-Carr 92095A226 (and its siblings): 18-8 stainless button head hex-drive screw, M6 x 1 mm.

ISO 7380 shape with McMaster's table values for M6: head 10.5 mm diameter, 3.3 mm high, 4 mm hex socket;
length measured from under the head (McMaster). The head's rim, dome and flat top, the socket's depth and corner
countersink and the point chamfer are measured from McMaster's STEP (cached privately, otherwise used only to check
the drawing; issue 48) and drawn by mcmaster-carr/_bhcs.py. One builder serves every length in this family:

    92095A226  M6 x 12   92095A240  M6 x 20   92095A242  M6 x 25

The thread is drawn as a 6.0 mm cylinder (major diameter), so it touches the 6.0 mm holes drawn in the
T-nuts and tapped parts without overlapping them.

Local frame: head on top, bearing face at z = 0, shank along -Z to z = -length.

    build(source="auto", length=12.0) -> (cq.Workplane, source used); solid(length) -> cq.Solid
    (92095A240 and 92095A242 have their own folders and call this builder with their length)
"""
from __future__ import annotations

import cadquery as cq

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parents[1]))
import _bhcs  # noqa: E402
import libcad  # noqa: E402

HEAD_D, HEAD_H, SOCKET_AF, D = 10.5, 3.3, 4.0, 6.0   # McMaster table (head) and ISO 7380 (socket)
# McMaster's STEP (issue 48): a 0.495 mm cylindrical rim, then a spherical dome to a 6.0 mm flat top; the socket 2.31
# deep to a flat floor, with a 90 degree countersink to its corners; a 0.75 mm x 45 degree point chamfer
RIM_H, TOP_D, SOCKET_DEPTH, TIP_CHAMFER = 0.495, 6.0, 2.31, 0.75
LENGTHS = {"92095A226": 12.0, "92095A240": 20.0, "92095A242": 25.0}
_CACHE: dict = {}


def solid(length: float = 12.0) -> cq.Solid:
    key = round(length, 3)
    if key not in _CACHE:
        _CACHE[key] = _bhcs.bhcs(D, length, HEAD_D, HEAD_H, RIM_H, TOP_D, SOCKET_AF, SOCKET_DEPTH, TIP_CHAMFER)
    return _CACHE[key]


def drawing(length: float = 12.0) -> cq.Workplane:
    return cq.Workplane("XY").newObject([solid(length)])


def build(source: str = "auto", length: float = 12.0):
    return libcad.choose(HERE, lambda: drawing(length), source)


def datums(length: float = 12.0) -> dict:
    return {"bearing_face": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0)},
            "tip": {"origin": (0.0, 0.0, -length)},
            "drive": {"origin": (0.0, 0.0, HEAD_H), "hex_af": SOCKET_AF, "axis": (0.0, 0.0, -1.0)}}


DATUMS = datums(12.0)


if __name__ == "__main__":
    for pn, L in LENGTHS.items():
        s = solid(L)
        bb = s.BoundingBox()
        print(f"{pn}: M6 x {L:g}, volume {s.Volume():.0f} mm3, overall {bb.zlen:.1f} mm, head {bb.xlen:.1f} mm")
