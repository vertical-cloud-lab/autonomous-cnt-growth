#!/usr/bin/env python3
"""Camera bracket (BOM R5), a drawn part: holds the RealSense D405 on the Hand-E's +Y flat, looking along +Z
(toward the fingertips), clear of the fingers.

Part frame = the Hand-E frame (robotiq/hnd-grp). Bent from 1/8 in. 5052-H32 sheet (an offcut of BOM R7a;
5052 bends without cracking, 6061-T6 does not): an L with a 34 mm wide leg on the flat and a 46 mm wide shelf
under the camera.

Joints:
  - to the Hand-E: 2 x M4x0.7 x 8 socket head cap screws into the flat's accessory holes (x = +/-9, z = 76,
    M4 tapped 6 deep, manual Fig. 5-1): 3.18 plate + 4.8 mm thread engagement, Ø4.5 clearance holes;
  - to the D405: 2 x M3x0.5 x 6 socket head cap screws through the shelf into the camera's back pair
    (x = +/-10, 4 deep in the camera; 3.18 shelf + 2.8 engagement), Ø3.4 clearance;
  - cable: the D405's USB-C exits on its +x side, away from the fingers.
camera_pose() gives the D405's frame (origin = front glass center, +z optical axis) in the Hand-E frame.
"""
from __future__ import annotations

B = dict(
    t=3.175, flat_y=31.0,                       # Hand-E flats 62 across
    leg_w=34.0, leg_z=(66.0, 96.0), m4=((9.0, 76.0), (-9.0, 76.0)), m4_clear=4.5,
    shelf_y=(31.0, 80.0), shelf_w=46.0,          # shelf along +Y under the camera
    cam_gap=1.0, cam_w=42.0, cam_d=23.0, m3_x=(-10.0, 10.0), m3_clear=3.4,
)
B["shelf_z"] = B["leg_z"][1]                     # shelf's +Z face = top of the leg + t
B["cam_y"] = B["flat_y"] + B["t"] + B["cam_gap"] + B["cam_w"] / 2
B["cam_back_z"] = B["shelf_z"] + B["t"]
DATUMS = {"handE_flat": ((0.0, B["flat_y"], 76.0), (0.0, -1.0, 0.0)),
          "camera_back": ((0.0, B["cam_y"], B["cam_back_z"]), (0.0, 0.0, 1.0))}


def camera_pose():
    """(origin, x_dir, z_dir) of the D405 part frame in the Hand-E frame: back on the shelf, glass toward +Z."""
    return (0.0, B["cam_y"], B["cam_back_z"] + B["cam_d"]), (1.0, 0.0, 0.0), (0.0, 0.0, 1.0)


def build():
    import cadquery as cq

    t = B["t"]
    leg = (cq.Workplane("XY").box(B["leg_w"], t, B["leg_z"][1] - B["leg_z"][0] + t, centered=(True, False, False))
           .translate((0, B["flat_y"], B["leg_z"][0])))
    for x, z in B["m4"]:
        leg = leg.cut(cq.Workplane("XZ").center(x, z).circle(B["m4_clear"] / 2).extrude(-t - 1).translate((0, B["flat_y"] - 0.5, 0)))
    shelf = (cq.Workplane("XY").box(B["shelf_w"], B["shelf_y"][1] - B["shelf_y"][0], t, centered=(True, False, False))
             .translate((0, B["shelf_y"][0], B["shelf_z"])))
    for x in B["m3_x"]:
        shelf = shelf.cut(cq.Workplane("XY").circle(B["m3_clear"] / 2).extrude(t + 1).translate((x, B["cam_y"], B["shelf_z"] - 0.5)))
    s = leg.union(shelf)
    try:
        s = s.edges("|X").edges(">Z").fillet(1.0)
    except Exception:
        pass
    return s


def mass_g(rho=2.70):
    return build().val().Volume() / 1000 * rho


if __name__ == "__main__":
    bb = build().val().BoundingBox()
    print([round(v, 2) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)], round(mass_g(), 1), "g",
          camera_pose())
