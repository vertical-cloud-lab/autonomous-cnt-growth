#!/usr/bin/env python3
"""Custom Hand-E fingers (BOM R3), a drawn part: a 6061 finger that bolts to one Hand-E rack with the rack's
own pattern, and a PEEK V-insert that seats in the carrier's 90° side notch.

Part frame = the Hand-E frame (robotiq/hnd-grp): origin at the pilot face, +Z toward the fingertips, +X along
the stroke. build(side, stroke) draws the finger for the +X (side=+1) or -X (side=-1) rack with its hole-group
center at |x| = stroke; the -X finger is the +X one turned 180° about Z (one drawing, two parts).

Joint to the rack (Hand-E manual Fig. 5-4): the rack has 3 x M3 holes on 9 mm pitch and 2 x Ø2 dowel holes at
+/-4.5. The finger uses the two outer M3 holes (M3x0.5 x 8 socket head cap screws, R3c) and both dowels (R3d):
the blade's web stands over the middle hole, and a screw head there (Ø5.5) would meet the blade 0.5 mm before
seating. Both outer screws have a straight vertical hex-key path (the blade ends 4.2 mm short of the nearer
head, 1.4 mm short of its edge). The foot is 6.0 thick with Ø5.7 x 3.1 counterbores, so an 8 mm screw engages
5 mm of the rack's 6 mm thread. Open: Robotiq's own fingertips use all three screws; check the two-screw joint
against the Hand-E's 185 N grip force in POC-703, or move the blade off the middle hole.
V-insert: PEEK, 90° V with a 0.3 mm flat, 3.2 proud of its 2.0 mm boss; each finger holds one, fixed by an
M3 flat-head screw from the back of the blade (McMaster 92125A128 class, part number in bom.csv).
Grip: blade faces 17.5 from the carrier center, V apex 12.3 (the notch apex is at 12.0); hole-group center
19.0, inside the 1.51 to 26.51 stroke; at full open each V apex clears the carrier edge by 4.8 mm.
"""
from __future__ import annotations

F = dict(
    rack_top=100.7, rack_line=14.25,        # robotiq/hnd-grp
    foot_l=26.0, foot_w=13.9, foot_t=6.0,   # over the rack's 13.9 mm bar
    m3=(-9.0, 9.0), pins=(-4.5, 4.5),        # the rack's outer M3 holes; the middle one (0.0) sits under the web
    cb_d=5.7, cb_depth=3.1, clear_d=3.4, pin_d=2.0,
    blade_t=6.35, blade_w=24.0, length=45.0,   # mount face to fingertip; 1/4 in. 6061-T6 plate
    face_offset=1.51,                        # blade inner face = hole-group center - 1.51 (like Robotiq's fingers)
    insert_w=12.0, insert_h=14.0, insert_boss=2.0, v_proud=3.2, v_flat=0.6,
    grip_stroke=19.0, carrier_half=15.0, notch_depth=3.0,
)
F["tip_z"] = F["rack_top"] + F["length"]
DATUMS = {"rack_face": ((0.0, 0.0, F["rack_top"]), (0.0, 0.0, -1.0)),
          "fingertip": ((0.0, 0.0, F["tip_z"]), (0.0, 0.0, 1.0))}


def grip_geometry():
    """Positions along X (from the carrier center) at the grip stroke."""
    face = F["grip_stroke"] - F["face_offset"]
    apex = face - F["insert_boss"] - F["v_proud"]
    return {"blade_face": face, "v_apex": apex, "notch_apex": F["carrier_half"] - F["notch_depth"],
            "open_apex_clearance": (F["grip_stroke"] + 7.51 - F["face_offset"] - F["insert_boss"] - F["v_proud"]) - F["carrier_half"]}


def build(side: int = 1, stroke: float = 19.0, insert: bool = True):
    import cadquery as cq

    cx, cy = stroke, -F["rack_line"]
    face = cx - F["face_offset"]
    z0 = F["rack_top"]
    foot = (cq.Workplane("XY").box(F["foot_l"], F["foot_w"], F["foot_t"], centered=(True, True, False))
            .translate((cx, cy, z0)))
    for dx in F["m3"]:
        foot = foot.cut(cq.Workplane("XY").circle(F["clear_d"] / 2).extrude(F["foot_t"]).translate((cx + dx, cy, z0)))
        foot = foot.cut(cq.Workplane("XY").circle(F["cb_d"] / 2).extrude(F["cb_depth"])
                        .translate((cx + dx, cy, z0 + F["foot_t"] - F["cb_depth"])))
    for dx in F["pins"]:
        foot = foot.cut(cq.Workplane("XY").circle(F["pin_d"] / 2).extrude(4.0).translate((cx + dx, cy, z0)))
    # blade: from the foot's top to the tip, inner face at `face`, centered on Y = 0; a web joins it to the foot
    blade = (cq.Workplane("XY").box(F["blade_t"], F["blade_w"], F["length"] - F["foot_t"], centered=(False, True, False))
             .translate((face, 0, z0 + F["foot_t"])))
    web = (cq.Workplane("XY").box(F["blade_t"], F["blade_w"] / 2 + F["foot_w"] / 2 + 2.0, F["foot_t"], centered=False)
           .translate((face, cy - F["foot_w"] / 2, z0)))
    s = foot.union(blade).union(web)
    s = s.cut(cq.Workplane("YZ").center(0, F["tip_z"] - F["insert_h"] / 2 - 1.0).rect(F["insert_w"] + 0.2, F["insert_h"] + 0.2)
              .extrude(1.0).translate((face, 0, 0)))          # 1 mm pocket for the insert's boss
    out = s
    if insert:
        out = out.union(v_insert(face))
    if side < 0:
        out = out.rotate((0, 0, 0), (0, 0, 1), 180)
    return out


def v_insert(face: float):
    import cadquery as cq

    zc = F["tip_z"] - F["insert_h"] / 2 - 1.0
    boss = (cq.Workplane("YZ").center(0, zc).rect(F["insert_w"], F["insert_h"]).extrude(-(F["insert_boss"] + 1.0))
            .translate((face + 1.0, 0, 0)))
    half_base = F["v_proud"] + F["v_flat"] / 2
    v = (cq.Workplane("XY").polyline([(0, -half_base), (-F["v_proud"], -F["v_flat"] / 2), (-F["v_proud"], F["v_flat"] / 2),
                                       (0, half_base)]).close().extrude(F["insert_h"])
         .translate((face - F["insert_boss"], 0, zc - F["insert_h"] / 2)))
    return boss.union(v)


def mass_g(rho=2.70):
    s = build(1, F["grip_stroke"], insert=False)
    return s.val().Volume() / 1000 * rho


if __name__ == "__main__":
    print(grip_geometry(), round(mass_g(), 1), "g")
    bb = build(1).val().BoundingBox()
    print([round(v, 2) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)])
