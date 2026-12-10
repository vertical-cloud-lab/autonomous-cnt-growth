#!/usr/bin/env python3
"""MiR VL-marker (BOM R7), a drawn part built to MiR's description: a V with a 120° interior angle and 150 mm
sides, and a 350 mm plate attached to the right of the V (MiR250 User Guide 1.5, p. 157).

    build()   CadQuery solid. Frame: origin on the floor at the V's apex, +x from the apex out of the V's mouth
              (toward the docked robot), +z up; "right of the V" is -y as the robot faces the marker.

Bent from 1/8 in. 5052 aluminum sheet (three bends), 300 mm tall so it covers the laser scanners' plane at
200 mm (MiR250 spec, 2025-04-14, p. 12) with margin; two folded feet with M6 floor anchors.
"""
from __future__ import annotations

import math

V = dict(side=150.0, angle=120.0, plate=350.0, height=300.0, t=3.175,   # MiR description; t = 1/8 in. sheet
         foot=40.0)                                                      # folded foot depth (agent-proposed)
_h = math.radians(V["angle"] / 2)
V["mouth_x"] = V["side"] * math.cos(_h)          # 75.0
V["mouth_half"] = V["side"] * math.sin(_h)       # 129.9
V["developed_length"] = 2 * V["side"] + V["plate"]
DATUMS = {"apex": ((0, 0, 0), (1, 0, 0)), "mouth_center": ((V["mouth_x"], 0, 0), (1, 0, 0))}


def build():
    import cadquery as cq

    mx, mh, t = V["mouth_x"], V["mouth_half"], V["t"]
    path = [(mx, mh), (0.0, 0.0), (mx, -mh), (mx, -mh - V["plate"])]
    s = None
    for (x0, y0), (x1, y1) in zip(path[:-1], path[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
        seg = (cq.Workplane("XY").rect(L, t).extrude(V["height"]).rotate((0, 0, 0), (0, 0, 1), ang)
               .translate(((x0 + x1) / 2, (y0 + y1) / 2, 0)))
        s = seg if s is None else s.union(seg)
    # feet behind the V's apex and at the plate's end, folded toward -x (away from the robot)
    for (x, y) in ((0.0, 0.0), (mx, -mh - V["plate"] + 30.0)):
        s = s.union(cq.Workplane("XY").center(x - V["foot"] / 2, y).rect(V["foot"], 60.0).extrude(t))
    return s


if __name__ == "__main__":
    bb = build().val().BoundingBox()
    print("VL-marker bbox", round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1),
          "developed length", round(V["developed_length"], 1))
