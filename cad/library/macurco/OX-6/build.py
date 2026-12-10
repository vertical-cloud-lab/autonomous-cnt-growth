"""Macurco OX-6: fixed oxygen-deficiency detector, controller and transducer (19.5 % alarm).

Part frame and housing are the GD-6's (macurco/GD-6): the OX-6 manual gives the same size line
(4 1/2 x 4 x 2 1/8 in.) and the same 4 in. square box mounting, and its photo shows the same housing
with the display reading 20.9. Macurco publishes no CAD or dimensioned drawing.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import libcad as L  # noqa: E402

_GD6 = L.load_module("macurco/GD-6")
DATUMS = dict(_GD6.DATUMS)
DATUMS["sensor_vent"] = dict(DATUMS["sensor_vent"], note="mount at breathing height (4 to 6 ft); keep unobstructed")


def drawing():
    return _GD6.drawing()


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    print(used, [round(x, 2) for x in L.bbox_dims(wp)])
