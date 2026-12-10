"""Edmund Optics #19-346, SCHOTT KG3 heat-absorbing glass, 50 mm dia, 2 mm thick (unmounted).

Part frame: +Z along the optical axis, origin at the center of the face toward the lens (z = 0),
far face at z = 2.00. Reconstruction: Edmund page and drawing (50.00 dia, 2.00 +/- 0.2 thick).
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import libcad as L  # noqa: E402

D, T = 50.00, 2.00
DATUMS = {"face_lens_side": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0)},
          "face_object_side": {"origin": (0.0, 0.0, T), "normal": (0.0, 0.0, 1.0)},
          "edge": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, 1.0), "diameter": D}}


def drawing():
    return L.cyl(D / 2, 0.0, T)


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
