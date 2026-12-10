#!/usr/bin/env python3
"""Sample carrier (BOM R8), a drawn part: fused quartz plate that every station and the gripper share.

    build()   CadQuery solid. Frame: origin at the center of the bottom face, +x along the 60 mm length, +z up.

The fingers close across the 30 mm width (y). Each finger's V-insert seats in one of the two 90° edge notches
at x = 0, which centers the carrier along x; the flat finger faces either side keep it square. A 25.6 mm
square pocket, 1.0 mm deep, holds a 25 mm substrate; the 2D code is laser-etched at the +x end.
"""
from __future__ import annotations

C = dict(
    l=60.0, w=30.0, t=3.0,          # agent-proposed; material and size are open with the growth task (IF-01)
    notch_depth=3.0,                # 90° V, 6.0 mm wide at the edge (DEC-704 grip on notches, never on the forest)
    pocket=25.6, pocket_depth=1.0,  # 25 mm substrate + 0.3 mm per side
    edge_chamfer=0.5,               # fused quartz edges chip; ground chamfer
    code=8.0, code_x=24.0,          # Data Matrix 8 x 8 mm, centered 24 mm from the center toward +x
    density_g_cm3=2.2,
)
DATUMS = {"bottom_face": ((0, 0, 0), (0, 0, -1)),
          "notch_pos_y": ((0, C["w"] / 2, C["t"] / 2), (0, 1, 0)),
          "notch_neg_y": ((0, -C["w"] / 2, C["t"] / 2), (0, -1, 0)),
          "substrate_pocket": ((0, 0, C["t"] - C["pocket_depth"]), (0, 0, 1))}


def build():
    import cadquery as cq

    s = cq.Workplane("XY").box(C["l"], C["w"], C["t"], centered=(True, True, False))
    s = s.edges("|Z").chamfer(C["edge_chamfer"])
    s = s.faces(">Z").workplane().rect(C["pocket"], C["pocket"]).cutBlind(-C["pocket_depth"])
    d = C["notch_depth"]
    for sy in (1, -1):
        v = (cq.Workplane("XY").polyline([(-d, sy * C["w"] / 2 + sy * 0.01), (0, sy * (C["w"] / 2 - d)),
                                           (d, sy * C["w"] / 2 + sy * 0.01)]).close().extrude(C["t"]))
        s = s.cut(v)
    code = (cq.Workplane("XY").workplane(offset=C["t"] - 0.05).center(C["code_x"], 0).rect(C["code"], C["code"])
            .extrude(0.05))
    return s.cut(code)


def mass_g() -> float:
    return build().val().Volume() / 1000.0 * C["density_g_cm3"]


if __name__ == "__main__":
    bb = build().val().BoundingBox()
    print("carrier bbox", round(bb.xlen, 2), round(bb.ylen, 2), round(bb.zlen, 2), "mass", round(mass_g(), 1), "g")
