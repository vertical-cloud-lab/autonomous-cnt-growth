"""Macurco OX-6: fixed oxygen-deficiency detector, controller and transducer (19.5 % alarm).

Same housing, raised cover, plugs and part frame as the GD-6 (macurco/GD-6/build.py draws the family): the OX-6
manual gives the same size line (4 1/2 x 4 x 2 1/8 in.) and 4 in. square box mounting, and Macurco's OX-6 photo
shows the same housing. What differs here: the model text "OX-6" and the display, which reads 20.9 (% O2) in
Macurco's photo. The O2 cell's size is not published; the sensor drawn inside is the family's 20 mm can (low
confidence). Reconstruction record: ../GD-6/RECONSTRUCTION.md.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import libcad as L  # noqa: E402

_GD6 = L.load_module("macurco/GD-6")
DATUMS = {k: dict(v) for k, v in _GD6.DATUMS.items()}
DATUMS["sensor_vent"]["note"] = ("grille center; gas also enters through the 10 side and 5 bottom slots; keep unobstructed. "
                                 "Mount at breathing level, about 5 ft (1.5 m) above the floor (OX-6 manual p. 7)")
PART_STYLE = _GD6.PART_STYLE


def parts(with_graphics: bool = True, with_chassis: bool = True, with_box: bool = False):
    return _GD6.parts("OX-6", with_graphics=with_graphics, with_chassis=with_chassis, with_box=with_box)


def drawing():
    return _GD6.drawing("OX-6")


def build(source: str = "auto"):
    return L.choose(HERE, drawing, source)


if __name__ == "__main__":
    wp, used = build()
    print(used, [round(x, 2) for x in L.bbox_dims(wp)])
