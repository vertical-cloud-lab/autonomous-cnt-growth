#!/usr/bin/env python3
"""Transport pod (BOM R10), a drawn part: six carrier pockets on the ER-FLEX load deck, so the robot can carry
a batch between stations with the arm stowed; same pocket, relief and finger clearances as the hotel (R9).

Frame: origin at the center of the plate's bottom face (on the ER-FLEX deck), +x = robot forward, carriers'
long axes along x. In the robot frame the pod sits at POD_XY on the deck top (z = 357, enabled-robotics/102450).

Joints: 4 x M6 x 20 socket head cap screws (part number in bom.csv) in counterbores at (+/-100, +/-100), into the
deck's M6 fixing grid (ER-FLEX "fixing plate with M6 threads"): reconstruction 16 measured a 100 mm pitch, columns
x = -65 ... 335 and rows y = -200 ... 200 in the robot frame, absolute position +/- 15 mm (enabled-robotics/102450
part.yaml deck_grid), so the bolts go into the holes at x 135 and 335, y +/-100. The plate is 218 wide (was 200) so
the y = +/-100 counterbores keep the hotel's 9 mm from the edge. A 1/4 in. polycarbonate lid on two hinges (R9c) along
the +y long edge, held shut by its own weight while driving; the arm swings it up to vertical with the fingers' outer
face before a pick. A lid hinged at the back edge (-x) would stand 55 mm behind the back column's pockets, where the
camera (77 mm off the tool axis) meets it; on a long edge it stands 76 mm from the nearer row, away from the camera.
It is on the +y edge because, with the arm on the tower behind the pod, the elbow and forearm pass over the -y side
when the wrist folds down to the far column: a lid open on -y stood 5 to 9 mm inside the forearm there
(design/robotics/out/checks.md, pockets).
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


POD = dict(nx=3, ny=2, lx=3 * 75.0 + 34.0, ly=218.0,
           bolts=[(100.0, 100.0), (100.0, -100.0), (-100.0, 100.0), (-100.0, -100.0)], lid_t=6.35)
POD_XY = (235.0, 0.0)       # robot frame: on the ER-FLEX load deck in front of the tower (load area x -92.3 to 390.1,
                            # reconstruction 16), centered on the grid column x = 235, so the bolts at +/-100 land on
                            # the columns at 135 and 335; the plate spans x 105.5 to 364.5 (198 mm clear of the tower,
                            # 26 mm from the deck's front edge). Nearer the tower (x 135 or 185) the forearm met the
                            # top module folding the wrist down to the near column, and the IK missed it by
                            # 23 mm at x 135. The old (-250, 0) is inside the tower now that the tower is at the rear.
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
    if which == "lid_open":   # swung up 90 deg about the hinge line on the +y long edge, standing beside the plate
        z0 = h.H["t"] + 1.5 + 2.0 + 12.0
        return (cq.Workplane("XY").box(POD["lx"], POD["lid_t"], POD["ly"], centered=(True, False, False))
                .translate((0, POD["ly"] / 2, z0)))
    raise ValueError(which)


if __name__ == "__main__":
    bb = build().val().BoundingBox()
    print("pod plate", round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 2), "pockets", len(pockets()))
