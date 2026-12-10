#!/usr/bin/env python3
"""Transport pod (BOM R10), a drawn part: six carrier pockets on the ER-FLEX load deck, so the robot can carry
a batch between stations with the arm stowed; same pocket, relief and finger clearances as the hotel (R9).

Frame: origin at the center of the plate's bottom face (on the ER-FLEX deck), +x = robot forward, carriers'
long axes along x. In the robot frame the pod sits at POD_XY on the deck top (z = 357, enabled-robotics/102450).

Joints: 4 x M6 x 20 socket head cap screws (part number in bom.csv) in counterbores at (+/-100, +/-75), on the
deck's 50 mm grid of M6 threads (ER-FLEX "fixing plate with M6 threads"; grid pitch assumed, see
enabled-robotics/102450 part.yaml); a 1/4 in. polycarbonate lid on two hinges at the back edge (-x), held shut
by its own weight while driving (the arm opens it with the fingers' outer face).
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _hotel():
    name = "robotics_part_hotel_rack"
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, HERE.parent / "hotel_rack" / "build.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


POD = dict(nx=3, ny=2, lx=3 * 75.0 + 34.0, ly=200.0, bolts=[(100.0, 75.0), (100.0, -75.0), (-100.0, 75.0), (-100.0, -75.0)],
           lid_t=6.35)
POD_XY = (-142.0, 0.0)      # center of the ER-FLEX load space (x = -tower_l / 2), on a deck hole column
DATUMS = {"deck_face": ((0, 0, 0), (0, 0, -1))}


def pockets():
    return _hotel().pockets(POD["nx"], POD["ny"])


def build(which: str = "plate"):
    import cadquery as cq

    h = _hotel()
    if which == "plate":
        return h.plate(POD["nx"], POD["ny"], POD["lx"], POD["ly"], POD["bolts"])
    if which == "lid":   # closed, 2 mm above the carriers (3 mm carriers 1.5 proud of the plate)
        return (cq.Workplane("XY").box(POD["lx"], POD["ly"], POD["lid_t"], centered=(True, True, False))
                .translate((0, 0, h.H["t"] + 1.5 + 2.0 + 12.0)))
    raise ValueError(which)


if __name__ == "__main__":
    bb = build().val().BoundingBox()
    print("pod plate", round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 2), "pockets", len(pockets()))
