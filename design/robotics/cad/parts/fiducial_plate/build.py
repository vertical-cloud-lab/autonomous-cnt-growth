#!/usr/bin/env python3
"""Station fiducial plate (BOM R6), a drawn part: AprilTag 36h11 on black-anodized 6061, one per hand-off.

    build()   CadQuery solid. Frame: origin at the center of the back face, +z out of the tag face.

The tag (40 mm black square, 5 mm cells, white border to 50 mm) is laser-etched through the anodize, so it is
flat to the plate. Two M4 flat-head screws (McMaster 92125A190, ISO 10642) fix it to the station at a pose the
station's CAD records; the arm touches it off once per station (POC-702).
"""
from __future__ import annotations

F = dict(l=70.0, w=54.0, t=3.175,        # 1/8 in. 6061 sheet (stock thickness)
         tag=40.0, tag_border=50.0,      # AprilTag 36h11: 8-cell black square 40 mm, 10-cell field 50 mm
         hole_x=30.0, csk_d=8.4, csk_angle=90.0, clear_d=4.5,  # 92125A190: head Ø8, 90°; M4 close-fit clearance
         etch=0.02)
DATUMS = {"tag_center": ((0, 0, F["t"]), (0, 0, 1)), "mount_face": ((0, 0, 0), (0, 0, -1)),
          "screw_left": ((-F["hole_x"], 0, 0), (0, 0, -1)), "screw_right": ((F["hole_x"], 0, 0), (0, 0, -1))}


def build():
    import cadquery as cq

    s = cq.Workplane("XY").box(F["l"], F["w"], F["t"], centered=(True, True, False)).edges("|Z").fillet(3.0)
    s = (s.faces(">Z").workplane().pushPoints([(-F["hole_x"], 0), (F["hole_x"], 0)])
         .cskHole(F["clear_d"], F["csk_d"], F["csk_angle"]))
    ring = (cq.Workplane("XY").workplane(offset=F["t"] - F["etch"]).rect(F["tag_border"], F["tag_border"])
            .rect(F["tag"], F["tag"]).extrude(F["etch"]))
    return s.cut(ring)


if __name__ == "__main__":
    bb = build().val().BoundingBox()
    print("fiducial plate bbox", round(bb.xlen, 2), round(bb.ylen, 2), round(bb.zlen, 3))
