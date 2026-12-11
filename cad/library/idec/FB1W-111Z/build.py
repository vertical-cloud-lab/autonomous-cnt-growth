"""IDEC FB1W-111Z: one-hole beige control box (76 type) for the reset pushbutton (idec/HW1B-M1F10-S).

Same molding as the yellow FB1W-111Y in a non-E-stop color; IDEC's FB one-hole boxes come only in
yellow (Y) and beige (Z), so there is no gray one. Geometry, frame and datums are FB1W-111Y's (origin
at the center of the rear (wall) face, +Z out of the wall toward the operator, +Y up); only the
operator-hole datum is renamed and points at the reset button. Reconstruction 15 rebuilt the
FB1W-111Y geometry from IDEC's vector drawing (see ../FB1W-111Y/build.py and recon/); this module
re-exports its dimension constants so the same drawing check runs on it (recon/fit.py).
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import cadquery as cq  # noqa: E402
import libcad as L  # noqa: E402

_Y = L.load_module("idec/FB1W-111Y")
globals().update({k: v for k, v in vars(_Y).items() if k.isupper() and k not in ("DATUMS", "HERE")})
_half = _Y._half

DATUMS = {k: v for k, v in _Y.DATUMS.items() if k != "estop_hole"}
DATUMS["operator_hole"] = {**_Y.DATUMS["estop_hole"], "mates": "idec/HW1B-M1F10-S panel_front"}


def drawing() -> cq.Workplane:
    return _Y.drawing()


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    print(used, [round(x, 2) for x in L.bbox_dims(wp)])
