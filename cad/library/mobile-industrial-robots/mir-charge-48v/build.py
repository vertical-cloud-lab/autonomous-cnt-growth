#!/usr/bin/env python3
"""MiR Charge 48V charging station (Mobile Industrial Robots), reconstructed from distributor dimensions.

    build()   CadQuery solid: wall unit 237 x 622 x 287 mm with the V-shaped docking recess and the front plate
              to its right (the station carries its own VL-marker), and the floor charging plate that brings
              the length to 487 mm

Units mm. Frame: origin on the floor at the center of the wall unit's back face (against the wall), +x out of
the wall toward the robot, +z up. No public CAD (MiR's support portal needs a sign-in; not used).
"""
from __future__ import annotations

K = dict(depth=237.0, width=622.0, height=287.0,   # IDEC and Phoenix Mecano listings: 237 x 622 x 287 mm (L x W x H)
         plate_total=487.0,                          # "237 (with charging plate: 487)"
         plate_t=12.0, plate_w=420.0,                # photo-based assumption (not dimensioned)
         v_side=150.0, v_angle=120.0, v_depth_in=60.0,  # MiR VL-marker V (UG 1.5 p. 157); recess depth assumed
         mount="4 x M8 wall holes",                  # operating guide v1.3 p. 13 (MiR500/1000 charger, same family)
         mass_kg=20.0)
DATUMS = {"wall_face": ((0, 0, 0), (-1, 0, 0)), "dock_face": ((K["depth"], 0, 0), (1, 0, 0)),
          "charging_plate": ((K["plate_total"] - (K["plate_total"] - K["depth"]) / 2, 0, K["plate_t"]), (0, 0, 1))}


def build():
    import cadquery as cq
    import math

    s = (cq.Workplane("XY").center(K["depth"] / 2, 0).rect(K["depth"], K["width"]).extrude(K["height"])
         .edges("|X").fillet(10.0))
    half = K["v_side"] * math.sin(math.radians(K["v_angle"] / 2))
    deep = K["v_side"] * math.cos(math.radians(K["v_angle"] / 2))
    v = (cq.Workplane("XY").polyline([(K["depth"] + 1, half + 40.0), (K["depth"] - deep + 0.0, 40.0),
                                      (K["depth"] + 1, -half + 40.0)]).close().extrude(K["height"] - 60.0)
         .translate((0, 0, 30.0)))
    s = s.cut(v)
    plate_l = K["plate_total"] - K["depth"]
    plate = (cq.Workplane("XY").center(K["depth"] + plate_l / 2, 0).rect(plate_l, K["plate_w"]).extrude(K["plate_t"])
             .edges("|Z").fillet(15.0).faces(">Z").edges().chamfer(4.0))
    return s.union(plate)


if __name__ == "__main__":
    bb = build().val().BoundingBox()
    print("charger bbox", round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1))
