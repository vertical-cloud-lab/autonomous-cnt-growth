#!/usr/bin/env python3
"""MiR Charge 48V charging station (Mobile Industrial Robots), reconstructed from MiR's renders and operating guide,
the distributor's dimensioned image and the calibrated docked-robot render (reconstruction 16, 2026-12-10). Sized by
a silhouette fit of MiR's product render at the distributor's 622 mm width, which the guide's front view confirms.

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

K = dict(depth=179.0, width=622.0, height=345.0,   # MiR's product render and guide figures at IDEC's 622 width (see below)
         body_depth=179.0,                           # wall to the body's front face
         base_h=37.0,                                # body bottom above the floor
         plate_total=487.0,                          # IDEC "237 (with charging plate: 487)"; the silhouette fit gives 485 to 489
         plate_w=212.0, plate_y=192.0,               # plate width at the floor and its center right of the unit center
         plate_t=22.0, plate_chamfer=14.0,           # plate thickness and side bevels (renders; estimate)
         plate_ramp=85.0,                            # front ramp: top edge 85 mm behind the tip, down to a 2 mm lip
         # Envelope: the silhouette of MiR's product render (SAM 2.1 mask, camera fixed by three vanishing points) is
         # fitted with the width held at IDEC's 622: height 345.6, front face 177.9 from the wall, body bottom 38.6,
         # plate tip 485.1 (IDEC's 487), plate 213 wide centered at 190; IoU 0.968, 11.6 px contour error (with a 14 mm
         # chamfer for the ramp: 344.5, 178.9, 36.7, 488.7, 212, 192). This model: 0.962, 12.0 px. IDEC's 237 x 622 x 287
         # envelope (IDEC_ENVELOPE below) reaches only 0.846, or 0.891 if the camera is turned 9 deg off the vanishing points.
         # The operating guide's front view (Fig. 4.1), measured at the 622 width (1.517 mm/px), agrees: overall
         # height 347, body bottom 31, V window y -260 to 7 and z 131 to 257, its drawn scan line at z 178.
         v_side=150.0, v_angle=120.0,                # MiR VL-marker V: 120 deg, 150 mm sides (MiR user guides)
         v_apex_y=-125.0,                            # apex at the window's center, 186 mm from the left end
         recess=(-258.0, 8.0, 132.0, 259.0),         # V recess opening y0, y1, z0, z1: mean of Fig 4.1 (-260, 7, 131,
                                                     # 257) and the calibrated render (-257, 8, 133, 261); contains the
                                                     # MiR250 scan plane at z 191.4
         # contact strips (y from the plate center, length, width): two long outer (+ and -), two short inner (CAN H, L).
         # MiR's product render, calibrated (../recon/charger_render_calibration.json), as ratios of the plate's top
         # width (plate_w - 2 x plate_chamfer = 184; long: offset 0.316, length 0.868, width 0.178; short: 0.106,
         # 0.385, 0.144); front ends at the top edge of the plate's front ramp
         contacts=((-58.1, 159.7, 32.8), (-19.5, 70.8, 26.5), (19.5, 70.8, 26.5), (58.1, 159.7, 32.8)),
         contacts_front_x=402.0,                     # plate_total - plate_ramp
         contacts_x=322.0,                           # center of the long strips along x (charging_plate datum)
         foot=(-226.0, -192.0, 15.0),                # left foot y0, y1 and set-back from the front face: mean of the
                                                     # calibrated render (-230 to -206) and Fig 4.1 (-221 to -177)
         # wall brackets: vertical channels on the back face at both ends, inside the 622 width, with the four M8 holes
         # in the corners (guide Fig 3.1, rear view), reached from the front through notches in the end faces' back
         # corners (MiR's product render); channel width, notch depth and height read off the two figures (+/- 10)
         bracket=dict(t=4.0, width=45.0, notch_depth=40.0, notch_h=55.0, inset=10.0, hole=9.0),
         vent=dict(x0=45.0, x1=150.0, z0=75.0, z1=305.0, slots=8),  # vent panels on both ends (renders; estimate)
         mount="4 x M8 wall holes, one in each corner",  # operating guide v1.3 p. 13 (Fig 3.1)
         dock_front_from_wall=192.0,                 # docked MiR250's front from the wall: body_depth + 12.6 mm bumper gap,
                                                     # rounded (pads on contacts: design/robotics/cell/dock.py, DEC-716);
                                                     # the docked render allows 145 to 285 (calibrations in part.yaml): +/- 50
         dock_center_from_wall=592.0,                # docked MiR250's center from the wall (= front + 400)
         mass_kg=20.0)                               # IDEC
# IDEC's listed envelope (L x W x H 237 (487 with the plate) x 622 x 287 mm), the model before the silhouette check.
# MiR's renders and guide figures do not fit it; kept so integration can test the other reading: K.update(IDEC_ENVELOPE)
IDEC_ENVELOPE = dict(depth=237.0, height=287.0, body_depth=237.0, base_h=20.0, plate_w=198.0, plate_y=194.0,
                     v_apex_y=-111.0, recess=(-248.0, 17.0, 58.0, 204.0), dock_front_from_wall=250.0,
                     dock_center_from_wall=650.0)
DATUMS = {"wall_face": ((0, 0, 0), (-1, 0, 0)),
          "dock_face": ((K["body_depth"], K["plate_y"], 0), (1, 0, 0)),
          "charging_plate": ((K["contacts_x"], K["plate_y"], K["plate_t"]), (0, 0, 1)),
          "docked_robot_center": ((K["dock_center_from_wall"], K["plate_y"], 0), (1, 0, 0)),
          "vl_marker_apex": ((K["body_depth"] - 100.0, K["v_apex_y"], 191.4), (1, 0, 0))}   # at the MiR250 scan plane


def _box(x0, x1, y0, y1, z0, z1):
    import cadquery as cq
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0).translate(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))


def parts(markings: bool = False) -> dict:
    """Named solids {name: (Workplane, color)}; markings=True adds MiR's gray wordmark printed on the front face."""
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
            # flush with the end faces, 1.5 mm deep in a pocket of the body (issue 48: they stood 1 mm proud, so the
            # box was 624 wide against IDEC's 622)
            sl = _box(s["x0"], s["x1"], *sorted((sy * (Wd / 2 - 1.5), sy * Wd / 2)), zc - 4.0, zc + 4.0)
            vents = sl if vents is None else vents.union(sl)
    out["body"] = (out["body"][0].cut(vents), out["body"][1])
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
    fy0, fy1, fsb = K["foot"]
    base = _box(0.0, D - fsb, fy0, fy1, 0.0, bh).union(   # left foot under the V recess
        _box(0.0, D, K["plate_y"] - K["plate_w"] / 2 - 20.0, min(Wd / 2, K["plate_y"] + K["plate_w"] / 2 + 20.0), 0.0, bh))  # plate base
    out["base"] = (base, "#3a3c3e")
    pl0, pl1, pw, pt, pc, pr = K["body_depth"], K["plate_total"], K["plate_w"], K["plate_t"], K["plate_chamfer"], K["plate_ramp"]
    py0, py1 = K["plate_y"] - pw / 2, K["plate_y"] + pw / 2
    side = (cq.Workplane("XZ", origin=(0, py1, 0)).polyline([(pl0, 0), (pl1, 0), (pl1, 2.0), (pl1 - pr, pt), (pl0, pt)])
            .close().extrude(pw))                                    # side profile with the front ramp, swept across y
    front = (cq.Workplane("YZ", origin=(pl0, 0, 0)).polyline([(py0, 0), (py1, 0), (py1, pt - pc), (py1 - pc, pt), (py0 + pc, pt), (py0, pt - pc)])
             .close().extrude(pl1 - pl0))                            # front profile with the side bevels, swept along x
    plate = side.intersect(front)
    out["charging_plate"] = (plate, "#dfe1e3")
    con = None
    for yr, ln, wd in K["contacts"]:
        x1 = K["contacts_front_x"]
        c = _box(x1 - ln, x1, K["plate_y"] + yr - wd / 2, K["plate_y"] + yr + wd / 2, pt - 0.5, pt + 1.0)
        con = c if con is None else con.union(c)
    out["contacts"] = (con, "#c87533")
    if markings:
        out["logo"] = (_logo(), LOGO["color"])
    return out


# MiR's wordmark printed in gray on the front face, right of the VL-marker window: traced from MiR's product render
# (charger-48v.png), rectified onto the front face by a homography from five corners of the face and the window
# (residuals 0.6 mm or less); 178 x 80 mm, its bottom-left corner at y 24.9, z 184.2 (+/-2 mm); print as a 0.02 mm ink
# layer so a renderer can color it (part.yaml reconstruction)
LOGO = dict(y0=24.9, z0=184.2, height=80.0, color="#9d9fa1")


def _logo():
    import sys
    from pathlib import Path
    std = str(Path(__file__).resolve().parents[2] / "standards")
    if std not in sys.path:
        sys.path.insert(0, std)
    import cadquery as cq
    import logos
    import markings as M
    faces = logos.mir(LOGO["height"])
    ink = M.printed(faces, (K["body_depth"], LOGO["y0"], LOGO["z0"]), (1, 0, 0), (0, 1, 0))
    return cq.Workplane("XY").newObject([ink])


def build(source: str = "drawing", markings: bool = False):
    """The charger as one solid. `source` takes the library's build("drawing") call (check_dimensions.py and the other
    library tools); there is no vendor CAD, so it is always this reconstruction. markings=True adds MiR's wordmark."""
    body = None
    for _n, (s, _c) in parts(markings=markings).items():
        body = s if body is None else body.union(s)
    return body


if __name__ == "__main__":
    bb = build().val().BoundingBox()
    print("charger bbox", round(bb.xmin, 1), round(bb.xmax, 1), round(bb.ymin, 1), round(bb.ymax, 1), round(bb.zmax, 1))
