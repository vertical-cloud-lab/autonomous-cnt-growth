"""McMaster-Carr 92095A240: 18-8 stainless button head hex-drive screw, M6 x 1 mm x 20 mm.

Same family and drawing as 92095A226 (ISO 7380 head 10.5 x 3.3 mm, 4 mm hex socket); that folder's builder
draws it at this length. Local frame: bearing face at z = 0, shank along -Z.

    build(source="auto") -> (cq.Workplane, source used); solid() -> cq.Solid
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import libcad  # noqa: E402

_FAMILY = libcad.load_module("mcmaster-carr/92095A226")
LENGTH = 20.0


def solid():
    return _FAMILY.solid(LENGTH)


def build(source: str = "auto", threads: bool = False):
    """threads=True: the helical thread (the family's builder)."""
    return libcad.choose(HERE, lambda: _FAMILY.drawing(LENGTH, threads), source)


DATUMS = _FAMILY.datums(LENGTH)

if __name__ == "__main__":
    s = solid()
    print(f"92095A240: M6 x {LENGTH:g}, volume {s.Volume():.0f} mm3, overall {s.BoundingBox().zlen:.1f} mm")
