#!/usr/bin/env python3
"""MiR Charge 48V charging station (Mobile Industrial Robots), reconstructed from MiR's renders and operating guide,
the distributor's dimensioned image and the calibrated docked-robot render (reconstruction 16, 2026-12-10).

    build()   CadQuery solid: wall unit (body on a base, wall brackets on the back face with M8 holes reached through
              notches in the end faces, vents), the VL-marker V recess
              in the left part of the front face, and the floor charging plate under the right part with its
              four contacts (+, CAN H, CAN L, -)
    parts()   the same as named, colored solids for renders and checks

Units mm. Frame: origin on the floor at the center of the wall unit's back face (against the wall), +x out of
the wall toward the robot, +z up, +y to the right when facing the unit. No public CAD (MiR's support portal needs
a sign-in; not used). Per-feature sources and confidence are in part.yaml.
"""
from __future__ import annotations

K = dict(depth=237.0, width=622.0, height=287.0,   # IDEC: 237 x 622 x 286 (text 287)
         body_depth=237.0,                           # wall to the body's front face: IDEC's 237 read as the body depth
         base_h=20.0,                                # body bottom above the floor (docked render, end panel)
         plate_total=487.0,                          # IDEC "237 (with charging plate: 487)"
         plate_w=198.0, plate_y=194.0,               # plate width and its center right of the unit center (MiR render)
         plate_t=22.0, plate_chamfer=14.0,           # plate thickness and edge chamfer (renders; estimate)
         v_side=150.0, v_angle=120.0,                # MiR VL-marker V: 120 deg, 150 mm sides (MiR user guides)
         v_apex_y=-111.0,                            # apex 200 mm from the left end (operating guide Fig 4.1)
         recess=(-248.0, 17.0, 58.0, 204.0),         # V recess opening y0, y1, z0, z1 (Fig 4.1, scaled by the 622 width)
         # contact strips (y from the plate center, length, width): two long outer (+ and -), two short inner (CAN H, L).
         # MiR's product render, calibrated (../recon/charger_render_calibration.json), as ratios of the plate's top width
         # (long: offset 0.316, length 0.868, width 0.178; short: 0.106, 0.385, 0.144) applied to plate_w; front ends
         # at the top edge of the plate's front chamfer
         contacts=((-62.6, 171.9, 35.2), (-21.0, 76.2, 28.5), (21.0, 76.2, 28.5), (62.6, 171.9, 35.2)),
         contacts_front_x=473.0,                     # plate_total - plate_chamfer
         contacts_x=387.0,                           # center of the long strips along x (charging_plate datum)
         # wall brackets: vertical channels on the back face at both ends, inside the 622 width, with the four M8 holes
         # in the corners (guide Fig 3.1, rear view), reached from the front through notches in the end faces' back
         # corners (MiR's product render); channel width, notch depth and height read off the two figures (+/- 10)
         bracket=dict(t=4.0, width=45.0, notch_depth=40.0, notch_h=55.0, inset=10.0, hole=9.0),
         vent=dict(x0=70.0, x1=175.0, z0=60.0, z1=250.0, slots=8),  # vent panels on both ends (docked render)
         mount="4 x M8 wall holes, one in each corner",  # operating guide v1.3 p. 13 (Fig 3.1)
         dock_front_from_wall=250.0,                 # docked MiR250's front from the wall: 237 + 13 (design/robotics); the
                                                     # docked render allows 145 to 285 (calibrations in part.yaml): +/- 50
         dock_center_from_wall=650.0,                # docked MiR250's center from the wall (= front + 400)
         mass_kg=20.0)
DATUMS = {"wall_face": ((0, 0, 0), (-1, 0, 0)),
          "dock_face": ((K["body_depth"], K["plate_y"], 0), (1, 0, 0)),
          "charging_plate": ((K["contacts_x"], K["plate_y"], K["plate_t"]), (0, 0, 1)),
          "docked_robot_center": ((K["dock_center_from_wall"], K["plate_y"], 0), (1, 0, 0)),
          "vl_marker_apex": ((K["body_depth"] - 75.0, K["v_apex_y"], 131.0), (1, 0, 0))}


def _box(x0, x1, y0, y1, z0, z1):
    import cadquery as cq
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0).translate(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))


def parts() -> dict:
    import math
    import cadquery as cq
    D, Wd, H, bh = K["body_depth"], K["width"], K["height"], K["base_h"]
    body = _box(4.0, D, -Wd / 2, Wd / 2, bh, H).edges("|Y").fillet(6.0)
    half = K["v_side"] * math.sin(math.radians(K["v_angle"] / 2))     # 129.9
    deep = K["v_side"] * math.cos(math.radians(K["v_angle"] / 2))     # 75
    y0, y1, z0, z1 = K["recess"]
    body = body.cut(_box(D - deep - 25.0, D + 1, y0, y1, z0, z1))     # recess box behind the opening
    ay = K["v_apex_y"]
    # the V itself: two walls inside the recess, apex 75 mm behind the plane of the opening's back (D - 25)
    vwall = (cq.Workplane("XY").polyline([(D - 25.0 - deep, ay), (D - 25.0, ay - half), (D - 25.0, ay - half - 5),
                                          (D - 25.0 - deep - 5, ay), (D - 25.0, ay + half + 5), (D - 25.0, ay + half)])
             .close().extrude(z1 - z0).translate((0, 0, z0)))
    b = K["bracket"]
    for sy in (1, -1):   # notches at the back corners of both end faces, top and bottom, over the M8 holes
        for z0 in (bh + b["inset"], H - b["inset"] - b["notch_h"]):
            y0, y1 = sorted((sy * (Wd / 2 - b["width"]), sy * (Wd / 2 + 1.0)))
            body = body.cut(_box(3.0, 4.0 + b["notch_depth"], y0, y1, z0, z0 + b["notch_h"]))
    out = {"body": (body.union(vwall), "#e9eaeb")}
    s = K["vent"]
    vents = None
    for sy in (1, -1):
        for k in range(s["slots"]):
            zc = s["z0"] + (k + 0.5) * (s["z1"] - s["z0"]) / s["slots"]
            sl = _box(s["x0"], s["x1"], sy * Wd / 2 - 0.5 if sy > 0 else -Wd / 2 - 1.0, sy * Wd / 2 + 1.0 if sy > 0 else -Wd / 2 + 0.5, zc - 4.0, zc + 4.0)
            vents = sl if vents is None else vents.union(sl)
    out["vents"] = (vents, "#b9bcbf")
    br = None
    for sy in (1, -1):   # channel on the back face: a 4 mm plate against the wall with two M8 holes (axis along x)
        y0, y1 = sorted((sy * (Wd / 2 - b["width"]), sy * Wd / 2))
        plate = _box(0.0, b["t"], y0, y1, bh, H)
        for zc in (bh + b["inset"] + b["notch_h"] / 2, H - b["inset"] - b["notch_h"] / 2):
            hole = cq.Workplane("YZ", origin=(-1.0, 0.5 * (y0 + y1), zc)).circle(b["hole"] / 2).extrude(b["t"] + 2)
            plate = plate.cut(hole)
        br = plate if br is None else br.union(plate)
    out["brackets"] = (br, "#c9cccf")
    base = _box(0.0, K["depth"], -Wd / 2 + 10.0, -Wd / 2 + 160.0, 0.0, bh).union(   # left foot under the V recess
        _box(0.0, K["depth"], K["plate_y"] - K["plate_w"] / 2 - 20.0, K["plate_y"] + K["plate_w"] / 2 + 20.0, 0.0, bh))  # plate base
    out["base"] = (base, "#3a3c3e")
    pl0, pl1, pw, pt, pc = K["body_depth"], K["plate_total"], K["plate_w"], K["plate_t"], K["plate_chamfer"]
    plate = _box(pl0, pl1, K["plate_y"] - pw / 2, K["plate_y"] + pw / 2, 0.0, pt)
    plate = plate.faces(">Z").edges("not(<X)").chamfer(pc)
    out["charging_plate"] = (plate, "#dfe1e3")
    con = None
    for yr, ln, wd in K["contacts"]:
        x1 = K["contacts_front_x"]
        c = _box(x1 - ln, x1, K["plate_y"] + yr - wd / 2, K["plate_y"] + yr + wd / 2, pt - 0.5, pt + 1.0)
        con = c if con is None else con.union(c)
    out["contacts"] = (con, "#c87533")
    return out


def build():
    body = None
    for _n, (s, _c) in parts().items():
        body = s if body is None else body.union(s)
    return body


if __name__ == "__main__":
    bb = build().val().BoundingBox()
    print("charger bbox", round(bb.xmin, 1), round(bb.xmax, 1), round(bb.ymin, 1), round(bb.ymax, 1), round(bb.zmax, 1))
