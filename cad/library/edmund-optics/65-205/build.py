"""Edmund Optics #65-205, 470 nm CWL, 10 nm FWHM, OD 4.0 hard-coated bandpass filter, 50 mm dia.

Part frame: +Z along the optical axis, origin at the center of the mount ring's face toward the lens,
ring face toward the object at z = 5.00. Reconstruction from the Edmund page and drawing: black
anodized ring 50.00 (+0.0/-0.1) dia x 5.0 (+/-0.1) thick, clear aperture 45 mm, glass 3.5 +/- 0.5 mm.
The ring's lip depth and the glass position inside the ring are agent-drawn (not dimensioned).
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import libcad as L  # noqa: E402

D, T, CA, GLASS_T = 50.00, 5.00, 45.0, 3.5
DATUMS = {"face_lens_side": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, -1.0)},
          "face_object_side": {"origin": (0.0, 0.0, T), "normal": (0.0, 0.0, 1.0)},
          "edge": {"origin": (0.0, 0.0, 0.0), "normal": (0.0, 0.0, 1.0), "diameter": D, "clear_aperture": CA}}


def drawing():
    ring = L.ring(D / 2, CA / 2, 0.0, T)
    glass = L.cyl(CA / 2 + 0.5, (T - GLASS_T) / 2, (T + GLASS_T) / 2)
    return ring.union(glass)


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)
