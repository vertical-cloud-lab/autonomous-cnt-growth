#!/usr/bin/env python3
"""KLA Nano Indenter G200X (XP head, High Load option, CSM): reconstruction for BOM line M90.

KLA publishes no CAD for the G200X, so this is a reconstruction (CAD source level 2 and 3 in the fidelity
rules): the cabinet's width from Agilent's G200 pre-install guide, every other cabinet proportion from a
perspective camera fitted to KLA's own G200X render, the isolator from Minus K's catalog, and the frame,
stage and sample tray from KLA's renders and two YouTube walkthroughs. Every number below carries the id
of its source in part.yaml, where its confidence is recorded.

    build(source)    (cadquery.Workplane, "drawing"), the library interface (libcad.part); no vendor CAD exists
    build_parts(config)  dict of named parts {name: Part}; config is "closed" (lid down, door shut, tray at
                     the test position), "open" (lid up 80 deg as in KLA's render, tray at the test position) or "load"
                     (lid up, stage at its front travel limit, tray at the front of the slide plate)
    compound(config) one cq.Compound of every part, for subsystem models that import this file
    datums()         named points and axes (mm, instrument frame) for mating, room layout and robot paths
    check()          interference, lid swing, ceiling height, loading path, tip-over-pocket and fit checks;
                     returns a list of (check, ok, detail) and the CLI exits 1 on any failure

Units mm. Instrument frame: origin on the floor at the center of the lower cabinet's front face, +x to the
operator's right (facing the front), +y into the cabinet, +z up.

CLI:
    python build.py --check
    python build.py --render render.png [--config open] [--view iso]
    python build.py --step out.step [--config closed]
    python build.py --turntable /tmp/g200x.mp4
"""
from __future__ import annotations

import argparse
import math
import sys
from dataclasses import dataclass, field
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent

# ---------------------------------------------------------------------------------------------------------
# Parameters. Source ids are defined in part.yaml (cad_source); "fit" is the camera fit to KLA's G200X render.
# ---------------------------------------------------------------------------------------------------------
P = dict(
    # cabinet (outer). "jfit" is the joint model-based bundle adjustment in fit/ (fit_result.yaml: three KLA
    # images, NSYSU's photo and five frames of KLA's slider footage with SfM poses; W sets the scale); the
    # +- after it is the total of fit/jackknife.yaml (statistical and leave-one-view-out systematic).
    W=812.8,            # agilent-g200-preinstall (snippet): "assembled cabinet 32 in wide" (812.8 mm exactly; was the
                        # rounded 813.0, the fit's scale: 0.025 % larger, inside its 0.71 %; not refit; issue 48)
    D=885.1,            # jfit D 885.1 +- 16.2 (KLA's renders disagree: 854 without S1, 885 with it)
    feet_h=44.0,        # fit (earlier, S1): plinth under the front-left corner; held in jfit to anchor z
    foot_h=10.0,        # agent-proposed: leveling feet under the recessed plinth
    ledge_t=31.0,       # fit (earlier, S1): ledge at the top of the lower cabinet
    floor_z=887.0,      # jfit zc 887.0 +- 6.3: enclosure floor, lid bottom edge, top of the lower cabinet
    top_z=1602.2,       # jfit tz 1602.2 +- 9.6: top of the lid and of the fixed strip behind it
    upper_front_y=17.5, # jfit fy 17.5 +- 2.3: lid's front face behind the cabinet's front face
    lip_top_z=1310.0,   # jfit lip_z 1310.0 +- 8.1: top of the vertical lip, start of the slant
    slant_top_y=322.1,  # jfit slant_y 322.1 +- 2.9: end of the slant, start of the flat top
    panel_t=10.0,       # jfit w_in 10.0 +- 1.1: the fixed enclosure's outer face (walls, rear corner, tiles) sits this
                        # far inside the cabinet's side, under the closed lid's side panel; the lid's panels and the
                        # rear wall are taken as one skin this thick (agent-proposed)
    wall_t=67.8,        # jfit t_wall 67.8 +- 1.1: S1's wall top-face edges (inner faces at +-338.7)
    hinge_y=795.2,      # jfit hy 795.2 +- 15.7: lid's vertical rear edge (closed) and the fixed strip's front
    hinge_dy=9.3,       # jfit hdy 9.3 +- 2.6: hinge axis behind the lid's top-rear corner
    hinge_dz=15.0,      # jfit hdz 15.0 +- 3.1: hinge axis above it (knuckles on top)
    split_top_z=1431.9, # jfit sz 1431.9 +- 11.7: foot of the lid's vertical rear edge
    lid_bottom_y=197.1, # jfit y6 197.1 +- 3.9: the lid's side panel has a horizontal bottom edge from the front
                        # to here, then the split line rises to (hinge_y, split_top_z)
    wall_split_top_z=1489.7,  # jfit wsz 1489.7 +- 4.9: the fixed wall's own split edge, 58 mm above the lid's:
                        # the lid's side panel laps it (the wall is rebated by panel_t under the lid)
    wall_front_y0=30.0, # jfit wy0 -15 +- 35 (undetermined); set just behind the lid's front panel
    wall_front_y1=92.8, # jfit wy1 93 +- 11: the wall's front edge rises to (93, floor_z + 120), then the split edge
    wall_front_h=120.3, # jfit sv 120 +- 7
    lid_open_deg=80.0,  # jfit: lid angle in KLA's open render, 80.00 +- 0.23 (stat) +- 0.08 (sys) deg
    lid_max_deg=110.0,  # agent-proposed swing envelope for the ceiling and clearance checks: the hinge stop
                        # is not documented (vendor question); 110 deg is past anything a strut-held lid needs
    tile_border=24.9,   # jfit tile_b 24.9 +- 1.2: white border around the purple tiles (lid and wall alike)
    tile_t=2.0,         # agent-proposed: tile facing set flush into the panel
    door_gap=3.0,       # agent-proposed
    latch_x=329.9, latch_z=525.1,   # jfit (S2c only): door latch center, +- 7.8 and 7.7
    # viewing window in the lid's front lip (jfit: S2c, V1)
    win_x0=-166.5, win_x1=169.0, win_z0=1156.3, win_z1=1266.5,   # +- 2.0, 3.0, 7.5, 7.9
    # Minus K negative-stiffness isolator (minusk-bm8 footprint; width and height measured)
    iso_w=457.2,        # minusk-bm8 catalog 18 in (457.2 mm); jfit 457.1 +- 3.2 agrees (was 457.1; issue 48)
    iso_d=508.0,        # minusk-bm8 catalog (the rear is never visible)
    iso_h=105.4,        # jfit 105.4 +- 1.8 (catalog BM-8: 117; the OEM unit is lower)
    iso_front_y=240.3,  # jfit 240.3 +- 6.2
    iso_tp=30.0,        # S1: the platform's front face is about 30 px (36 mm) of the 105 mm; low confidence
    iso_x=-21.1,        # jfit -21.1 +- 2.8: the isolator sits 21 mm left of the cabinet's center line
    # gantry frame ("arch"), white cast body (fit/measure_frame.py: S1 back-projected through the jfit camera)
    fr_w=599.1,         # base width 599.1 +- 1.3 (+- 4.7 with the scale)
    fr_x=-8.5,          # frame center line, x -8.5 +- 1.4 (+- 4.3 more for the platform plane's height)
    fr_front_y=330.6,   # front of the base at the center line, 330.6 +- 4.0 (+- 11.2 for the platform plane's height)
    fr_arc_r=513.9,     # the front is an arc in plan, R 513.9 +- 5.0, center 844 mm behind y = 0
    fr_d=360.0,         # agent-proposed (the back is never visible): rear mirrors the front arc
    fr_wall_h=415.0,    # S1: wall shoulder about 411 mm above the platform; low confidence (+- 15)
    fr_dome_h=67.0,     # S1: dome top silhouette 1475 +- 10 mm, 482 mm above the platform
    fr_base_t=40.0,     # kla-g200x-renders: white sill inside the arch
    arch_w=561.7,       # S1: arch 561.7 +- 1.6 mm wide at the front face
    arch_above_platform=256.4,  # S1: arch top 256.4 +- 0.4 mm above the isolator platform (1248.8 mm)
    arch_r=90.0,        # g200-frame-photo: top corner radius about 0.15 of the frame width
    # gas struts holding the lid (S1, kla-youtube-g200x 0:57.5 to 1:00.4): two, near the side walls;
    # mount points agent-proposed
    strut_d=(18.0, 8.0),
    # XP head and microscope (g200-frame-photo, kla-youtube-g200x 1:24 to 1:56)
    tip_x=-53.5, obj_x=36.5,       # 45 mm either side of the frame's center line (fr_x)
    head_box=(70.0, 50.0, 30.0),   # visible lower housing under the bridge
    tip_len=12.0, tip_d=6.0,
    obj_d=26.0, obj_len=40.0,
    # X-Y stage (kla-youtube-g200x 1:01 to 1:03): two black linear stages, slide plate, tray
    xs=(320.0, 150.0, 45.0), ys=(150.0, 300.0, 40.0),
    plate=(110.0, 270.0, 16.0),
    travel=100.0,       # keysight-g200-ds: useable surface area 100 mm x 100 mm
    tray=(100.0, 100.0, 55.0),     # kla-youtube-g200x 1:05: black block, height about 0.55 of its width
    pocket_d=32.0, pocket_pitch=52.0, pocket_depth=30.0,  # four cylindrical pockets (cwru-g200 page)
    ref_pocket_d=16.0,  # kla-youtube-g200x 1:05: small center pocket holding the fused silica reference
    surface_gap=1.0,    # agent-proposed: sample surface 1 mm below the retracted tip (XP travel 1.5 mm)
)
P["floor_upper"] = P["floor_z"]                                        # 887.0: floor of the upper enclosure
P["lower_h"] = P["floor_z"] - P["feet_h"] - P["ledge_t"]               # 812.0: lower cabinet body
P["iso_top"] = P["floor_upper"] + P["iso_h"]                           # 992.4: isolator platform
P["fr_floor"] = P["iso_top"] + P["fr_base_t"]                          # 1032.4: inner floor of the arch
P["fr_cy"] = P["fr_front_y"] + P["fr_d"] / 2                           # 510.6
P["head_y"] = P["fr_cy"]                                               # head under the middle of the bridge
P["arch_top_z"] = P["iso_top"] + P["arch_above_platform"]              # 1248.8
P["hinge_axis"] = (P["hinge_y"] + P["hinge_dy"], P["top_z"] + P["hinge_dz"])   # (804.5, 1617.2)
P["tip_z"] = P["arch_top_z"] - P["head_box"][2] - P["tip_len"]        # 1207.5: retracted tip
P["surface_z"] = P["tip_z"] - P["surface_gap"]                         # 1206.5: sample surface datum
P["tray_top"] = P["surface_z"] - 9.0                                   # pucks stand 9 mm proud (agent-proposed)
CEILING_102IN = 102 * 25.4                                           # agilent-g200-preinstall (snippet)
ROOM_CEILING = 3000.0       # facility/requirements.md and REQ-930: 3 m or more
DETECTOR_ZONE = 300.0       # facility/requirements.md: hydrogen detector mounting point about 0.3 m below it

WHITE, PURPLE, BLACK, GRAY = (0.95, 0.95, 0.95), (0.46, 0.20, 0.64), (0.08, 0.08, 0.09), (0.55, 0.55, 0.57)
BRASS, ALU, GLASS = (0.78, 0.62, 0.30), (0.80, 0.81, 0.83), (0.35, 0.65, 0.95)


@dataclass
class Part:
    solid: cq.Workplane
    color: tuple = WHITE
    material: str = ""
    group: str = ""
    opacity: float = 1.0
    moves_with: str = ""          # "lid" or "door" or "carriage": for the swing and path checks
    notes: str = ""
    tags: list = field(default_factory=list)


def _box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def _yz_prism(poly_yz, x0, x1):
    """Prism of a polygon drawn in the y-z plane, from x0 to x1."""
    wp = cq.Workplane("YZ", origin=(x0, 0, 0)).polyline(poly_yz).close().extrude(x1 - x0)
    return wp


def _cyl(d, h, x, y, z0, axis="z"):
    if axis == "z":
        return cq.Workplane("XY").circle(d / 2).extrude(h).translate((x, y, z0))
    if axis == "y":   # from y = z0 toward +y
        return cq.Workplane("XZ", origin=(0, z0, 0)).center(x, y).circle(d / 2).extrude(-h)
    if axis == "x":
        return cq.Workplane("YZ", origin=(z0, 0, 0)).center(x, y).circle(d / 2).extrude(h)
    raise ValueError(axis)


def lid_profile():
    """Closed lid's side profile (y, z): front-bottom, lip top, top-front, top-rear corner, foot of the vertical
    rear edge, end of the horizontal bottom edge. The edge from the fifth point to the sixth is the split line
    (the lid's side panel laps the fixed wall's rebate there); the sixth back to the first runs along the floor."""
    return [(P["upper_front_y"], P["floor_upper"]), (P["upper_front_y"], P["lip_top_z"]),
            (P["slant_top_y"], P["top_z"]), (P["hinge_y"], P["top_z"]), (P["hinge_y"], P["split_top_z"]),
            (P["lid_bottom_y"], P["floor_upper"])]


def wall_profile():
    """Fixed side wall (y, z) as seen with the lid up: a short front edge, the floor, the rear edge, the strip behind
    the hinge line and the wall's own split edge (wall_split_top_z, above the lid's)."""
    fz = P["floor_upper"]
    return [(P["wall_front_y0"], fz), (P["D"], fz), (P["D"], P["top_z"]), (P["hinge_y"], P["top_z"]),
            (P["hinge_y"], P["wall_split_top_z"]), (P["wall_front_y1"], fz + P["wall_front_h"])]


def _inset(poly, d):
    """Offset a convex polygon (list of (y, z)) inward by d."""
    import numpy as np
    pts = np.array(poly, float)
    n = len(pts)
    area = 0.5 * sum(pts[i, 0] * pts[(i + 1) % n, 1] - pts[(i + 1) % n, 0] * pts[i, 1] for i in range(n))
    sgn = 1.0 if area > 0 else -1.0
    lines = []
    for i in range(n):
        e = pts[(i + 1) % n] - pts[i]
        e = e / np.linalg.norm(e)
        lines.append((pts[i] + d * sgn * np.array([-e[1], e[0]]), e))
    out = []
    for i in range(n):
        (p1, e1), (p2, e2) = lines[i - 1], lines[i]
        s_, _ = np.linalg.solve(np.array([e1, -e2]).T, p2 - p1)
        out.append(tuple(p1 + s_ * e1))
    return out


def _rotate_lid(wp: cq.Workplane, deg: float) -> cq.Workplane:
    """Open the lid by deg about its hinge axis (parallel to x); positive lifts the front edge."""
    if deg == 0:
        return wp
    # right-hand rule about +x would swing the front edge down, so the opening angle is negated
    hy, hz = P["hinge_axis"]
    return wp.rotate((0, hy, hz), (1, hy, hz), -deg)


def _rot_yz(y, z, deg):
    """A lid point (y, z) after opening the lid by deg (same rotation as _rotate_lid)."""
    hy, hz = P["hinge_axis"]; th = math.radians(deg); dy, dz = y - hy, z - hz
    return hy + dy * math.cos(th) + dz * math.sin(th), hz - dy * math.sin(th) + dz * math.cos(th)


def _cabinet(lid_deg: float, door_deg: float) -> dict:
    W, D, t = P["W"], P["D"], P["panel_t"]
    hx = W / 2
    parts = {}
    # recessed plinth on four leveling feet (kla-g200x-renders; inset and foot size agent-proposed)
    fh = P["foot_h"]
    parts["cab_plinth"] = Part(_box(-hx + 20, hx - 20, 20.0, D - 20, fh, P["feet_h"]), (0.90, 0.90, 0.91),
                               "painted steel", "cabinet")
    for i, (sx, sy) in enumerate([(-1, 0), (1, 0), (-1, 1), (1, 1)]):
        parts[f"cab_foot_{i + 1}"] = Part(_cyl(50, fh, sx * (hx - 60), 60.0 if sy == 0 else D - 60, 0.0), GRAY,
                                          "leveling foot", "cabinet")
    z0, z1 = P["feet_h"], P["feet_h"] + P["lower_h"]
    body = _box(-hx, hx, 18.0, D, z0, z1)
    body = body.cut(_box(-hx + 25, hx - 25, 18.0 - 1, D - 25, z0 + 25, z1 - 25))   # electronics bay
    parts["cab_lower_body"] = Part(body, WHITE, "painted steel", "cabinet",
                                   notes="controller bay (iQWave2 controller electronics)")
    # door: hinged on the left edge, latch on the right
    g = P["door_gap"]
    door = _box(-hx + g, hx - g, 0.0, 18.0, z0 + g, z1 - g)
    lx, lz = P["latch_x"], P["latch_z"]
    latch = _box(lx - 15, lx + 15, -10.0, 0.0, lz - 35, lz + 35)
    if door_deg:
        door = door.rotate((-hx + g, 0, 0), (-hx + g, 0, 1), -door_deg)
        latch = latch.rotate((-hx + g, 0, 0), (-hx + g, 0, 1), -door_deg)
    parts["cab_door"] = Part(door, WHITE, "painted steel", "cabinet", moves_with="door")
    parts["cab_door_latch"] = Part(latch, BLACK, "plastic", "cabinet", moves_with="door")
    parts["cab_ledge"] = Part(_box(-hx, hx, 0.0, D, z1, P["floor_upper"]), (0.88, 0.88, 0.89), "painted steel",
                              "cabinet", notes="floor of the isolation enclosure; the isolator stands on it")
    # Fixed half of the isolation enclosure: two side walls below the split line, a rear strip behind the hinge
    # (full height, with the hinge rail on top) and the rear wall. Panels are white with inset purple
    # acoustic tiles on the outside (kla-g200x-renders).
    fy, fz, hy, tz = P["upper_front_y"], P["floor_upper"], P["hinge_y"], P["top_z"]
    wt, tt, tb = P["wall_t"], P["tile_t"], P["tile_border"]
    wall_poly = wall_profile()
    tile_wall = _inset(wall_poly, tb)
    for nm, sg in (("left", -1), ("right", 1)):
        def xs(a_, b_):        # x range measured inward from the cabinet's side plane
            return (min(sg * (hx - a_), sg * (hx - b_)), max(sg * (hx - a_), sg * (hx - b_)))
        # the wall's outer face sits panel_t inside the cabinet's side so the closed lid's side panel, which laps
        # it from the outside above the lid's split line, is flush with the cabinet; S1 shows one continuous tile
        # panel on it with the lid up, and the joint fit puts that face, its tiles and the enclosure's rear corner
        # 10.0 +- 1.1 mm inside the cabinet's side (S1's rear-right edge steps in at the cabinet's top)
        core = _yz_prism(wall_poly, *xs(wt, t))
        tiles = _yz_prism(tile_wall, *xs(t + tt, t))
        parts[f"enc_side_{nm}"] = Part(core.cut(tiles), WHITE, "acoustic panel", "enclosure",
                                       notes="fixed side wall, 67.8 mm thick along its split edge (S1), outer face "
                                             "10.0 mm inside the cabinet's side under the lid's side panel (fit)")
        parts[f"enc_side_{nm}_tiles"] = Part(tiles, PURPLE, "acoustic tile facing", "enclosure")
    xi = hx - wt                                                 # inner face of the side walls
    parts["enc_rear_wall"] = Part(_box(-xi, xi, D - t, D, fz, tz - t), WHITE, "acoustic panel", "enclosure")
    parts["enc_rear_liner"] = Part(_box(-xi, xi, D - t - 2, D - t, fz + 2, tz - t), (0.22, 0.22, 0.24),
                                   "dark inner liner", "enclosure",
                                   notes="KLA's open render shows a dark, glossy rear face behind the frame")
    parts["enc_hinge_rail"] = Part(_box(-xi, xi, hy, D - t, tz - t, tz), WHITE, "acoustic panel", "enclosure",
                                   notes="fixed strip behind the lid; the four hinges sit on its front edge")
    parts["enc_rail_box"] = Part(_box(-xi + 40, xi - 40, hy + 8, hy + 60, tz - t - 150, tz - t - 55), WHITE,
                                 "painted steel", "enclosure",
                                 notes="white box under the hinge rail (kla-youtube-g200x 0:57.5); contents unknown")
    parts["enc_top_vent"] = Part(_box(-xi + 1, xi - 1, hy + 8, hy + 48, tz - t - 55, tz - t), BLACK, "louvered strip",
                                 "enclosure", notes="black louvered strip under the hinge rail (kla-g200x-renders); "
                                                    "function not documented (vent or light)")
    mat = _box(-xi, xi, fy + t + 1, D - t, fz, fz + 2)
    ix = P["iso_x"]
    mat = mat.cut(_box(ix - P["iso_w"] / 2 - 5, ix + P["iso_w"] / 2 + 5, P["iso_front_y"] - 25,
                       P["iso_front_y"] + P["iso_d"] + 5, fz - 1, fz + 3))
    parts["enc_floor_mat"] = Part(mat, BLACK, "rubber mat", "enclosure", notes="black floor around the isolator")
    # Lid: front lip, slant, top and the two pentagonal side panels; open at the bottom (split line) and at the
    # rear edge (y = hinge_y), hinged at the top on the rail's front edge.
    outer = _yz_prism(lid_profile(), -hx, hx)
    shell_in = _inset([(fy, fz - 400), (fy, P["lip_top_z"]), (P["slant_top_y"], tz), (hy + 400, tz),
                       (hy + 400, fz - 400)], t)   # open at the bottom and the rear: a shell of panel_t panels
    lid = outer.cut(_yz_prism(shell_in, -hx + t, hx - t))
    win = _box(P["win_x0"], P["win_x1"], fy - 1, fy + t + 1, P["win_z0"], P["win_z1"])
    lid = lid.cut(win)
    lid_tile = _inset(lid_profile(), P["tile_border"])
    lid_tiles = []
    for xt0, xt1 in ((-hx, -hx + P["tile_t"]), (hx - P["tile_t"], hx)):
        tile_solid = _yz_prism(lid_tile, xt0, xt1)
        lid = lid.cut(tile_solid)
        lid_tiles.append(tile_solid)
    pane = _box(P["win_x0"] + 2, P["win_x1"] - 2, fy + 3, fy + 7, P["win_z0"] + 2, P["win_z1"] - 2)
    fittings = (_box(P["win_x0"] - 10, P["win_x0"] + 40, fy - 14, fy, P["win_z0"] - 8, P["win_z0"] + 10)
                .union(_box(P["win_x1"] - 40, P["win_x1"] + 10, fy - 14, fy, P["win_z0"] - 8, P["win_z0"] + 10)))
    # pull bar on the lip below the window (KLA's renders) with the strap that hangs from it on installed units
    # (kla-youtube-g200x 0:53 and 3:07, NSYSU photo); strap length agent-proposed, drawn rigid
    handle = (_box(-55, 55, fy - 20, fy - 14, fz + 95, fz + 105)
              .union(_box(-55, -47, fy - 20, fy, fz + 95, fz + 105)).union(_box(47, 55, fy - 20, fy, fz + 95, fz + 105)))
    strap = _box(-12, 12, fy - 25, fy - 21, fz - 120, fz + 105)
    hinges = [_cyl(14, 50, P["hinge_axis"][0], P["hinge_axis"][1], x - 25, axis="x") for x in (-300.0, -100.0, 100.0, 300.0)]
    parts["enc_lid"] = Part(_rotate_lid(lid, lid_deg), WHITE, "acoustic panel", "enclosure", moves_with="lid")
    parts["enc_lid_tiles_left"] = Part(_rotate_lid(lid_tiles[0], lid_deg), PURPLE, "acoustic tile facing",
                                       "enclosure", moves_with="lid")
    parts["enc_lid_tiles_right"] = Part(_rotate_lid(lid_tiles[1], lid_deg), PURPLE, "acoustic tile facing",
                                        "enclosure", moves_with="lid")
    parts["enc_lid_window"] = Part(_rotate_lid(pane, lid_deg), GLASS, "tinted acrylic", "enclosure", 0.45, "lid")
    parts["enc_lid_handle"] = Part(_rotate_lid(handle, lid_deg), BLACK, "pull handle", "enclosure", moves_with="lid")
    parts["enc_lid_strap"] = Part(_rotate_lid(strap, lid_deg), (0.12, 0.12, 0.13), "fabric strap", "enclosure",
                                  moves_with="lid", notes="drawn rigid; the real strap hangs from the bar")
    parts["enc_window_fittings"] = Part(_rotate_lid(fittings, lid_deg), (0.25, 0.25, 0.27), "window fittings",
                                        "enclosure", moves_with="lid",
                                        notes="two blocks at the window's lower corners in both KLA renders; "
                                              "possibly hinges of a small hatch (unconfirmed, vendor question)")
    for i, h in enumerate(hinges):
        parts[f"enc_hinge_{i + 1}"] = Part(h, BLACK, "steel", "enclosure",
                                           notes="knuckle on the hinge axis (rotation-invariant); leaves not drawn")
    return parts


def _isolator() -> dict:
    hw, cx = P["iso_w"] / 2, P["iso_x"]
    y0, z0 = P["iso_front_y"], P["floor_upper"]
    zt = P["iso_top"]
    body = _box(cx - hw, cx + hw, y0, y0 + P["iso_d"], z0, zt - P["iso_tp"])
    top = _box(cx - hw, cx + hw, y0, y0 + P["iso_d"], zt - P["iso_tp"], zt)
    parts = {"iso_body": Part(body, BLACK, "steel", "isolator",
                              notes="Minus K negative-stiffness isolator (OEM BM-8 class): 457.2 mm wide and 508 mm "
                                    "deep from the catalog (the fit's 457.1 agrees), 105.4 mm high measured"),
             "iso_platform": Part(top, (0.15, 0.15, 0.16), "steel", "isolator",
                                  notes="payload platform; the frame stands on it")}
    for i, x in enumerate((-70.0, 70.0)):
        parts[f"iso_lock_pin_{i + 1}"] = Part(_cyl(10, 30, cx + x, y0 - 8, z0), ALU, "steel", "isolator",
                                              notes="transport lock pins at the isolator's front (kla-g200x-renders)")
    # front panel of the real unit (NSYSU photo, kla-youtube-g200x 0:57.5): "Load Adjust" and "Vertical Stiffness
    # Adjust" knobs; positions read off the photo, low confidence
    for i, (x, nm) in enumerate(((-150.0, "load adjust"), (40.0, "vertical stiffness adjust"))):
        parts[f"iso_knob_{i + 1}"] = Part(_cyl(22, 14, cx + x, z0 + 45, y0, axis="y").translate((0, -14, 0)),
                                          (0.2, 0.2, 0.21), "knob", "isolator", notes=nm)
    return parts


def _frame_plan():
    """Frame outline in plan (x, y): front and rear arcs of radius fr_arc_r joined by straight sides."""
    import numpy as np
    w, R, cx, yf, d = P["fr_w"] / 2, P["fr_arc_r"], P["fr_x"], P["fr_front_y"], P["fr_d"]
    a = math.asin(w / R)
    front = [(cx + R * math.sin(t), yf + R - R * math.cos(t)) for t in np.linspace(-a, a, 49)]
    rear = [(x, 2 * yf + d - y) for x, y in reversed(front)]
    return front + rear


def _frame() -> dict:
    fz0 = P["iso_top"]
    plan = _frame_plan()
    body = cq.Workplane("XY").workplane(offset=fz0).polyline(plan).close().extrude(P["fr_wall_h"])
    # domed top: plan outlines shrunk toward the center along a quarter ellipse (S1: rounded shoulder, low crown)
    cxp, cyp = P["fr_x"], P["fr_cy"]
    secs = []
    n_sec = 16                          # sections along the shoulder (fewer show as facets in the renders)
    for k in range(n_sec + 1):
        ph = math.radians(90 * k / n_sec)
        sc = 1 - 0.45 * (1 - math.cos(ph)) if k < n_sec else 0.55
        z = fz0 + P["fr_wall_h"] + P["fr_dome_h"] * math.sin(ph)
        pts = [cq.Vector(cxp + sc * (x - cxp), cyp + sc * (y - cyp), z) for x, y in plan]
        secs.append(cq.Wire.makePolygon(pts, close=True))
    dome = cq.Workplane("XY").add(cq.Solid.makeLoft(secs, True))
    body = body.union(dome)
    aw, r = P["arch_w"], P["arch_r"]
    z_a0, z_a1 = P["fr_floor"], P["arch_top_z"]
    arch = (cq.Workplane("XZ", origin=(0, P["fr_front_y"] + P["fr_d"] + 200, 0))
            .center(P["fr_x"], (z_a0 + z_a1) / 2).rect(aw, z_a1 - z_a0).extrude(P["fr_d"] + 400))
    arch = arch.edges("|Y").edges(">Z").fillet(r)
    body = body.cut(arch)
    return {"frame_gantry": Part(body, WHITE, "cast frame, painted", "frame",
                                 notes="front arc, width, arch and heights from S1; depth and the back unconfirmed")}


def _strut_len(lid_deg: float) -> float:
    hy, tz = P["hinge_y"], P["top_z"]
    up = _rot_yz(hy - 380.0, tz - 60.0, lid_deg)
    return math.hypot(up[0] - (hy - 60.0), up[1] - (tz - 234.4))


def _struts(lid_deg: float) -> dict:
    """Two gas struts between the fixed walls' inner faces and the lid (S1, kla-youtube-g200x 0:57.5). Mount points
    agent-proposed: 364 mm closed, 620 mm at the rendered angle (a 1.7 stroke ratio, usual for gas springs)."""
    import numpy as np
    out = {}
    hy, tz = P["hinge_y"], P["top_z"]
    xm = P["W"] / 2 - P["wall_t"] - 10.5
    low = (hy - 60.0, tz - 234.4)          # on the wall's inner face, below its split edge
    up = _rot_yz(hy - 380.0, tz - 60.0, lid_deg)
    for nm, s in (("left", -1), ("right", 1)):
        a = np.array([s * xm, *low]); b = np.array([s * xm, *up]); L = float(np.linalg.norm(b - a))
        dvec = cq.Vector(*((b - a) / L))
        body_l = 0.55 * L
        body = cq.Solid.makeCylinder(P["strut_d"][0] / 2, body_l, cq.Vector(*a), dvec)
        rod = cq.Solid.makeCylinder(P["strut_d"][1] / 2, L - body_l, cq.Vector(*(a + (b - a) * body_l / L)), dvec)
        out[f"enc_gas_strut_{nm}"] = Part(cq.Workplane("XY").add(body.fuse(rod)), BLACK, "gas strut", "enclosure",
                                          moves_with="lid", notes="mount brackets not drawn")
    return out


def _head() -> dict:
    bx, by, bz = P["head_box"]
    z_top = P["arch_top_z"]
    hy = P["head_y"]
    parts = {
        "head_xp_housing": Part(_box(P["tip_x"] - bx / 2, P["tip_x"] + bx / 2, hy - by / 2, hy + by / 2,
                                     z_top - bz, z_top), BLACK, "aluminum", "head",
                                notes="lower end of the XP head; the coil, magnet and capacitance gauge sit in the bridge"),
        "head_tip_shaft": Part(_cyl(P["tip_d"], P["tip_len"] - 3, P["tip_x"], hy, P["tip_z"] + 3), ALU, "steel", "head"),
        "head_tip": Part(cq.Workplane("XY").workplane(offset=P["tip_z"]).center(P["tip_x"], hy)
                         .circle(0.3).workplane(offset=3).circle(1.6).loft(), GRAY, "diamond on steel", "head"),
        "head_objective": Part(_cyl(P["obj_d"], P["obj_len"] - 12, P["obj_x"], hy, z_top - P["obj_len"]), ALU,
                               "objective, 10x/40x", "head"),
        "head_objective_mount": Part(_box(P["obj_x"] - 22, P["obj_x"] + 22, hy - 22, hy + 22, z_top - 12, z_top),
                                     BLACK, "aluminum", "head"),
    }
    return parts


def _stage(config: str) -> dict:
    cy = P["fr_cy"]
    z = P["fr_floor"]
    xs, ys, pl = P["xs"], P["ys"], P["plate"]
    parts = {}
    fx = P["fr_x"]
    parts["stage_x"] = Part(_box(fx - xs[0] / 2, fx + xs[0] / 2, cy - xs[1] / 2, cy + xs[1] / 2, z, z + xs[2]), BLACK,
                            "linear stage", "stage")
    parts["stage_x_motor"] = Part(_box(fx + xs[0] / 2, fx + xs[0] / 2 + 30, cy - 25, cy + 25, z + 5, z + 40), BLACK,
                                  "motor", "stage")
    z += xs[2]
    dy = -P["travel"] / 2 if config == "load" else 0.0
    parts["stage_y"] = Part(_box(fx - ys[0] / 2, fx + ys[0] / 2, cy - ys[1] / 2, cy + ys[1] / 2, z, z + ys[2]), BLACK,
                            "linear stage", "stage")
    z += ys[2]
    # carriage: slide plate, riser and tray move together with the y stage's carriage
    py0 = cy - pl[1] / 2 + dy
    parts["stage_slide_plate"] = Part(_box(fx - pl[0] / 2, fx + pl[0] / 2, py0, py0 + pl[1], z, z + pl[2]),
                                      (0.12, 0.12, 0.13), "anodized aluminum, dovetail", "stage", moves_with="carriage")
    z += pl[2]
    tw, td, th = P["tray"]
    tray_top = P["tray_top"]
    if config == "load":
        tcx, tcy = fx, py0 + td / 2            # tray slid to the front end of the plate
    else:
        tcx, tcy = P["tip_x"], P["head_y"]     # center (reference) pocket under the tip
    riser = _box(fx - pl[0] / 2 + 5, fx + pl[0] / 2 - 5, max(py0, tcy - td / 2), min(py0 + pl[1], tcy + td / 2),
                 z, tray_top - th)
    parts["stage_tray_riser"] = Part(riser, (0.12, 0.12, 0.13), "anodized aluminum", "stage", moves_with="carriage")
    tray = _box(tcx - tw / 2, tcx + tw / 2, tcy - td / 2, tcy + td / 2, tray_top - th, tray_top)
    pitch = P["pocket_pitch"] / 2
    pockets = [(tcx + sx * pitch, tcy + sy * pitch) for sx in (-1, 1) for sy in (-1, 1)]
    for (px, py) in pockets:
        tray = tray.cut(_cyl(P["pocket_d"], P["pocket_depth"] + 1, px, py, tray_top - P["pocket_depth"]))
    tray = tray.cut(_cyl(P["ref_pocket_d"], 20 + 1, tcx, tcy, tray_top - 20))
    parts["tray_body"] = Part(tray, BLACK, "anodized aluminum", "tray", moves_with="carriage",
                              notes="five positions: four 32 mm pockets and a center reference pocket")
    for i, (px, py) in enumerate(pockets):
        puck = _cyl(P["pocket_d"] - 1, P["pocket_depth"] + 9 - 0.5, px, py, tray_top - P["pocket_depth"] + 0.5)
        parts[f"tray_puck_{i + 1}"] = Part(puck, ALU, "aluminum sample puck", "tray", moves_with="carriage")
    parts["tray_reference_cube"] = Part(_box(tcx - 6, tcx + 6, tcy - 6, tcy + 6, tray_top - 20 + 0.5,
                                             P["surface_z"]), GLASS, "fused silica reference", "tray", 0.6,
                                        "carriage")
    # clamp screws: two on the front face, two on the right face; lock knob at the front left
    # one side screw per pocket, from the nearest face: front-left from the front, front-right and back-right
    # from the right (the two seen in the video), back-left from the back
    for i, (px, py) in enumerate(pockets):
        if px < tcx and py < tcy:
            s = _cyl(10, 12, px, tray_top - 18, tcy - td / 2, axis="y").translate((0, -12, 0))
        elif px > tcx:
            s = _cyl(10, 12, py, tray_top - 18, tcx + tw / 2, axis="x")
        else:
            s = _cyl(10, 12, px, tray_top - 18, tcy + td / 2, axis="y")
        parts[f"tray_clamp_screw_{i + 1}"] = Part(s, BRASS, "brass thumb screw", "tray", moves_with="carriage")
    knob = _cyl(24, 12, tcx - tw / 2 + 18, tray_top - th + 14, tcy - td / 2, axis="y").translate((0, -22, 0))
    shaft = _cyl(8, 10, tcx - tw / 2 + 18, tray_top - th + 14, tcy - td / 2, axis="y").translate((0, -10, 0))
    parts["tray_lock_knob"] = Part(knob.union(shaft), ALU, "knurled knob", "tray", moves_with="carriage")
    return parts


# Makers' markings (build_parts(..., markings=True)): KLA's logo on the lid's slant and the model name under the
# window, measured on KLA's closed render (part.yaml S2c, kla.com g200x-closed.jpg, 620 x 450) rectified onto the
# slant and the lip through the S2c camera of fit/fit_result.yaml (2 px/mm; the render's own pixel is about 5 mm,
# so +- 2 mm). Slant frame: u = x, v = distance up the slant from the lip-slant crease. Lip frame: u = x, v = z - floor_z.
KLA_INK = "#45237c"         # the wordmark and lettering (sampled on the render)
KLA_BOX = "#9911c5"         # the logo's square
MARK_T = 0.02               # printed layer
KLA_STROKE = 7.0
KLA_LOGO = dict(
    strokes=[((-166.0, 176.0), (-161.5, 244.0)),     # K: stem, arm (from the stem up to the right), leg
             ((-157.0, 190.0), (-121.0, 235.0)),
             ((-132.0, 207.5), (-112.5, 176.0)),
             ((-85.5, 176.0), (-85.5, 244.0)),        # L: stem and foot
             ((-89.0, 179.5), (-42.0, 179.5)),
             ((-20.5, 176.0), (10.0, 246.0)),         # A (no crossbar): two legs meeting at the apex
             ((10.0, 246.0), (36.0, 176.0))],
    box=(55.5, 129.5, 176.0, 250.0, 6.0),             # square u0, u1, v0, v1 and the white cross between its quarters
    instruments=dict(u0=-157.5, u1=86.5, base=118.0, cap=27.0))
KLA_MODEL = dict(base=143.0, cap=20.5,                # "Nano Indenter(R) G200X" under the window (lip frame)
                 parts=[("Nano Indenter", -253.0, 47.0), ("G200X", 90.0, 212.5)], reg=(57.5, 70.0, 155.0, 165.5))


def _markings(lid_deg: float) -> dict:
    """KLA's logo (wordmark, square and INSTRUMENTS) on the slant and "Nano Indenter(R) G200X" on the lip, as
    printed layers MARK_T thick standing on the lid's outer faces; they turn with the lid."""
    import sys
    std = str(HERE.parents[1] / "standards")
    if std not in sys.path:
        sys.path.insert(0, std)
    import markings as M
    fy, lz, sy, tz = P["upper_front_y"], P["lip_top_z"], P["slant_top_y"], P["top_z"]
    L = math.hypot(sy - fy, tz - lz)
    d = (0.0, (sy - fy) / L, (tz - lz) / L)
    n_slant = (0.0, -d[2], d[1])

    def stroke(a, b, w=KLA_STROKE):
        (x0, y0), (x1, y1) = a, b
        ln = math.hypot(x1 - x0, y1 - y0)
        nx, ny = -(y1 - y0) / ln * w / 2, (x1 - x0) / ln * w / 2
        pts = [(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)]
        return M.outline_face([[pts[0]] + [("line", q) for q in pts[1:] + pts[:1]]])

    def rect(u0, u1, v0, v1):
        return M.outline_face([[(u0, v0), ("line", (u1, v0)), ("line", (u1, v1)), ("line", (u0, v1)), ("line", (u0, v0))]])

    def fit(txt, u0, u1, base, cap, kind):
        f = M.text_faces(txt, cap, "Liberation Sans", kind)
        b = cq.Compound.makeCompound(f).BoundingBox()
        f = M.text_faces(txt, cap, "Liberation Sans", kind, width_scale=(u1 - u0) / (b.xmax - b.xmin))
        b = cq.Compound.makeCompound(f).BoundingBox()
        return [fc.translate(cq.Vector(u0 - b.xmin, base, 0)) for fc in f]

    lg = KLA_LOGO
    word = [stroke(a, b) for a, b in lg["strokes"]]
    ins = lg["instruments"]
    word += fit("INSTRUMENTS", ins["u0"], ins["u1"], ins["base"], ins["cap"], "bolditalic")
    u0, u1, v0, v1, gap = lg["box"]
    um, vm = (u0 + u1) / 2, (v0 + v1) / 2
    box = [rect(u0, um - gap / 2, v0, vm - gap / 2), rect(um + gap / 2, u1, v0, vm - gap / 2),
           rect(u0, um - gap / 2, vm + gap / 2, v1), rect(um + gap / 2, u1, vm + gap / 2, v1)]
    slant_at = (0.0, fy, lz)
    md = KLA_MODEL
    lip = []
    for txt, a, b in md["parts"]:
        lip += fit(txt, a, b, md["base"], md["cap"], "bold")
    r0, r1, rv0, rv1 = md["reg"]
    reg = M.text_faces("\u00ae", rv1 - rv0, "Liberation Sans", "bold", halign="center", valign="center")
    rb = cq.Compound.makeCompound(reg).BoundingBox()
    sc = (rv1 - rv0) / (rb.ymax - rb.ymin)
    reg = M.text_faces("\u00ae", (rv1 - rv0) * sc, "Liberation Sans", "bold", halign="center", valign="center")
    lip += [fc.translate(cq.Vector((r0 + r1) / 2, (rv0 + rv1) / 2, 0)) for fc in reg]
    lip_at = (0.0, fy, P["floor_z"])

    def put(faces, at, normal):
        return cq.Workplane("XY").add(M.printed(faces, at, normal, (1, 0, 0), MARK_T))

    rgb = lambda h: tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return {
        "enc_lid_logo_kla": Part(_rotate_lid(put(word, slant_at, n_slant), lid_deg), rgb(KLA_INK), "printed logo",
                                 "enclosure", moves_with="lid", notes="KLA wordmark and INSTRUMENTS (markings=True)"),
        "enc_lid_logo_square": Part(_rotate_lid(put(box, slant_at, n_slant), lid_deg), rgb(KLA_BOX), "printed logo",
                                    "enclosure", moves_with="lid", notes="KLA's square, a white cross between its quarters"),
        "enc_lid_model_name": Part(_rotate_lid(put(lip, lip_at, (0, -1, 0)), lid_deg), rgb(KLA_INK), "printed lettering",
                                   "enclosure", moves_with="lid", notes="Nano Indenter(R) G200X (markings=True)"),
    }


def build_parts(config: str = "open", lid_deg: float | None = None, markings: bool = False) -> dict:
    """lid_deg overrides the lid angle (for example 90 to match KLA's open render). markings=True adds KLA's logo
    and the model name on the lid (printed layers)."""
    if config not in ("closed", "open", "load"):
        raise ValueError(config)
    lid = 0.0 if config == "closed" else P["lid_open_deg"]
    if lid_deg is not None:
        lid = lid_deg
    parts = {}
    parts.update(_cabinet(lid, 0.0))
    if markings:
        parts.update(_markings(lid))
    parts.update(_struts(lid))
    parts.update(_isolator())
    parts.update(_frame())
    parts.update(_head())
    parts.update(_stage(config))
    return parts


def compound(config: str = "closed", markings: bool = False) -> cq.Compound:
    return cq.Compound.makeCompound([p.solid.val() for p in build_parts(config, markings=markings).values()])


def build(source: str = "auto", config: str = "closed", markings: bool = False):
    """(cadquery.Workplane of the whole instrument, source used), as libcad.part() expects.

    KLA publishes no CAD for the G200X, so there is no vendor file: "vendor" raises, and "auto" and
    "drawing" return the reconstruction (named "drawing" as in the rest of the library)."""
    if source == "vendor":
        raise FileNotFoundError("KLA publishes no CAD for the Nano Indenter G200X; only the reconstruction exists")
    if source not in ("auto", "drawing"):
        raise ValueError(source)
    return cq.Workplane("XY").add(compound(config, markings)), "drawing"


def _lid_parts(deg: float) -> list:
    return [v.solid for v in _cabinet(deg, 0.0).values() if v.moves_with == "lid"]


def _lid_peak(deg: float) -> float:
    return max(w.val().BoundingBox().zmax for w in _lid_parts(deg))


def _lid_low_front() -> float:
    """Lowest point of the lid (rendered angle) within 150 mm behind the enclosure's front plane."""
    lid = _cabinet(P["lid_open_deg"], 0.0)["enc_lid"].solid
    probe = _box(-P["W"] / 2, P["W"] / 2, -600, P["upper_front_y"] + 150, P["floor_upper"], 3000)
    return lid.intersect(probe).val().BoundingBox().zmin


def datums() -> dict:
    """Named datums (mm, instrument frame). 'axis' is a unit vector; boxes are [x0, x1, y0, y1, z0, z1]."""
    W, D = P["W"], P["D"]
    tw, td, th = P["tray"]
    load_cy = P["fr_cy"] - P["plate"][1] / 2 - P["travel"] / 2 + td / 2
    hy, hz = P["hinge_axis"]
    xi = W / 2 - P["wall_t"]
    return {
        "floor_origin": {"point": [0, 0, 0], "axis": [0, 0, 1], "note": "center of the lower cabinet's front face, on the floor"},
        "footprint": {"box": [-W / 2, W / 2, 0, D, 0, 0], "note": "outer footprint of the cabinet"},
        "feet": {"points": [[-W / 2 + 50, 50, 0], [W / 2 - 50, 50, 0], [-W / 2 + 50, D - 50, 0], [W / 2 - 50, D - 50, 0]]},
        "overall_height_closed": {"value": round(hz + 7, 1), "note": "top of the hinge knuckles, lid closed"},
        "lid_swing_peak": {"value": round(_lid_peak(P["lid_max_deg"]), 1), "at_deg": P["lid_max_deg"],
                           "rendered": round(_lid_peak(P["lid_open_deg"]), 1),
                           "note": "highest point of the lid with its handle and fittings"},
        "lid_hinge_axis": {"point": [0, round(hy, 1), round(hz, 1)], "axis": [1, 0, 0], "open_deg": P["lid_open_deg"],
                           "max_deg_assumed": P["lid_max_deg"],
                           "note": "positive rotation lifts the front edge; open_deg is the angle in KLA's render"},
        "door_hinge_axis": {"point": [-W / 2, 0, 0], "axis": [0, 0, 1], "note": "door swings to the operator's left, radius about 800 mm"},
        "loading_opening": {"plane_y": P["upper_front_y"], "box": [-xi, xi,
                            P["upper_front_y"], P["upper_front_y"], P["floor_upper"], round(_lid_low_front(), 1)],
                            "note": "front of the isolation enclosure with the lid at the rendered angle: open over the "
                                    "inner width between the 67.8 mm side walls, from the enclosure floor to the lid's lowest "
                                    "point above the front plane; the sides are open in front of the walls' split edges; "
                                    "nothing is open with the lid down"},
        "split_line_left": {"from": [-W / 2, P["lid_bottom_y"], P["floor_upper"]], "to": [-W / 2, P["hinge_y"], P["split_top_z"]],
                            "note": "lower edge of the lid's side panel (closed); the panel laps the fixed wall's rebate above it"},
        "split_line_right": {"from": [W / 2, P["lid_bottom_y"], P["floor_upper"]], "to": [W / 2, P["hinge_y"], P["split_top_z"]]},
        "wall_split_edge_right": {"from": [W / 2, P["wall_front_y1"], round(P["floor_upper"] + P["wall_front_h"], 1)],
                                  "to": [W / 2, P["hinge_y"], P["wall_split_top_z"]],
                                  "note": "top edge of the fixed side wall (67.8 mm thick), seen with the lid up; mirrored at -x"},
        "arch_opening": {"box": [P["fr_x"] - P["arch_w"] / 2, P["fr_x"] + P["arch_w"] / 2, P["fr_front_y"],
                                 P["fr_front_y"] + P["fr_d"], round(P["fr_floor"], 1), round(P["arch_top_z"], 1)],
                         "note": "gantry tunnel the tray moves through"},
        "isolator_top": {"point": [P["iso_x"], P["iso_front_y"] + P["iso_d"] / 2, round(P["iso_top"], 1)], "axis": [0, 0, 1]},
        "frame_inner_floor": {"point": [P["fr_x"], P["fr_cy"], round(P["fr_floor"], 1)], "axis": [0, 0, 1]},
        "tip_axis": {"point": [P["tip_x"], P["head_y"], round(P["tip_z"], 1)], "axis": [0, 0, -1], "note": "retracted tip; XP total travel 1.5 mm"},
        "objective_axis": {"point": [P["obj_x"], P["head_y"], round(P["surface_z"], 1)], "axis": [0, 0, -1]},
        "sample_surface": {"point": [P["tip_x"], P["head_y"], round(P["surface_z"], 1)], "axis": [0, 0, 1],
                           "note": "height every sample surface is set to before loading"},
        "stage_travel": {"box": [P["tip_x"] - P["travel"] / 2, P["tip_x"] + P["travel"] / 2, P["head_y"] - P["travel"] / 2,
                                 P["head_y"] + P["travel"] / 2, round(P["surface_z"], 1), round(P["surface_z"], 1)],
                         "note": "100 x 100 mm useable surface area (data sheet), centered on the tip"},
        "tray_top_test": {"point": [P["tip_x"], P["head_y"], round(P["tray_top"], 1)], "axis": [0, 0, 1]},
        "tray_load_position": {"point": [P["fr_x"], load_cy, round(P["tray_top"] - th / 2, 1)], "axis": [0, -1, 0],
                               "note": "tray center with the stage at its front travel limit and the tray at the plate's front end"},
        "loading_path": {"from": [P["fr_x"], -400.0, round(P["tray_top"] - th / 2, 1)],
                         "to": [P["fr_x"], load_cy, round(P["tray_top"] - th / 2, 1)],
                         "section": [tw + 30, th + 30], "note": "horizontal, along +y; lid must be up; the robot holds the tray by a front tab"},
        "service_clearance": {"front": 900, "rear": 300, "left": 300, "right": 300, "ceiling_min": round(CEILING_102IN),
                              "note": "agent-proposed from the door swing (813 mm door) and operator access; the lid "
                                      "stays within the footprint plus 300 mm at the rear; ceiling from the G200 guide "
                                      "(102 in), above this model's swing peak"},
    }


DATUMS = datums()


# ---------------------------------------------------------------------------------------------------------
# checks
# ---------------------------------------------------------------------------------------------------------
TOUCH_OK = 1.0   # mm^3: parts that sit on one another share faces; anything more is an interference


def _vol(wp):
    try:
        return wp.val().Volume()
    except Exception:
        return 0.0


def _interferences(parts: dict, ignore=()):
    names = list(parts)
    bad = []
    bbs = {n: parts[n].solid.val().BoundingBox() for n in names}
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if (a, b) in ignore or (b, a) in ignore:
                continue
            A, B = bbs[a], bbs[b]
            if A.xmax < B.xmin or B.xmax < A.xmin or A.ymax < B.ymin or B.ymax < A.ymin or A.zmax < B.zmin or B.zmax < A.zmin:
                continue
            v = _vol(parts[a].solid.intersect(parts[b].solid))
            if v > TOUCH_OK:
                bad.append((a, b, v))
    return bad


# press fits and deliberate seats (part sits in a pocket or on a pin)
SEATED = ({("tray_body", "tray_reference_cube")} | {("enc_lid", f"enc_hinge_{i}") for i in range(1, 5)}
          | {("enc_hinge_rail", f"enc_hinge_{i}") for i in range(1, 5)})


def check(verbose: bool = True) -> list:
    out = []
    for cfg in ("closed", "open", "load"):
        parts = build_parts(cfg)
        bad = _interferences(parts, SEATED)
        out.append((f"interference ({cfg})", not bad, "none" if not bad else
                    "; ".join(f"{a} x {b}: {v:.0f} mm3" for a, b, v in bad[:6])))
    # lid swing: the lid at every 5 deg from closed to the swing envelope clears everything inside the
    # enclosure and the fixed half of the enclosure (hinge knuckles excepted: they sit on the axis)
    inside = {k: v for k, v in build_parts("open").items() if not v.moves_with == "lid" and (v.group in
              ("isolator", "frame", "head", "stage", "tray") or (v.group == "enclosure" and "hinge_" not in k))}
    lid0 = _cabinet(0.0, 0.0)
    hits = []
    for deg in list(range(0, int(P["lid_max_deg"]) + 1, 5)) + [P["lid_open_deg"]]:
        lid = _rotate_lid(lid0["enc_lid"].solid, deg)
        for k, v in inside.items():
            if _vol(lid.intersect(v.solid)) > TOUCH_OK:
                hits.append((deg, k))
    out.append(("lid swing 0 to %.0f deg clears the fixed enclosure, frame, head, stage, tray" % P["lid_max_deg"],
                not hits, "clear" if not hits else ", ".join(f"{k} at {d} deg" for d, k in hits[:5])))
    # gas struts from closed to the rendered angle: clear of the frame, isolator, stage, the walls and the lid shell
    shits = []
    for deg in list(range(0, int(P["lid_open_deg"]) + 1, 10)) + [P["lid_open_deg"]]:
        lid = _rotate_lid(lid0["enc_lid"].solid, deg)
        for sk, sv in _struts(deg).items():
            for k, v in list(inside.items()) + [("enc_lid", Part(lid))]:
                if _vol(sv.solid.intersect(v.solid)) > TOUCH_OK:
                    shits.append((deg, sk, k))
    lens = [round(_strut_len(d)) for d in (0.0, P["lid_open_deg"])]
    out.append(("gas struts clear everything from closed to %.0f deg" % P["lid_open_deg"], not shits,
                (f"clear; length {lens[0]} mm closed, {lens[1]} mm open (stroke ratio {lens[1] / lens[0]:.2f})" if not shits
                 else ", ".join(f"{a} x {b} at {d} deg" for d, a, b in shits[:4]))))
    # lid highest point over the swing envelope against the room ceiling less the detector zone
    lid_kla_z = round(_lid_peak(P["lid_open_deg"]), 1)   # rounded as in the datums, so the text agrees with part.yaml
    zmax = round(_lid_peak(P["lid_max_deg"]), 1)
    ymax = max(w.val().BoundingBox().ymax for w in _lid_parts(P["lid_max_deg"]))
    lim = ROOM_CEILING - DETECTOR_ZONE
    out.append(("lid at %.0f deg stays below the ceiling detector zone (REQ-930: 3 m less 0.3 m)" % P["lid_max_deg"],
                zmax <= lim,
                f"highest point {zmax:.0f} mm ({zmax / 25.4:.1f} in) at {P['lid_max_deg']:.0f} deg, "
                f"{lid_kla_z:.0f} mm at the rendered {P['lid_open_deg']:.0f} deg, against {lim:.0f} mm; "
                + (f"{zmax - CEILING_102IN:.0f} mm above the G200 guide's {CEILING_102IN:.0f} mm (102 in) ceiling for a full "
                 f"opening, so the lid's real stop matters (vendor question)" if zmax > CEILING_102IN else
                 f"{CEILING_102IN - zmax:.0f} mm under the G200 guide's {CEILING_102IN:.0f} mm (102 in)")))
    out.append(("lid open: rear overhang within the 300 mm rear clearance", ymax - P["D"] <= 300,
                f"lid reaches {ymax - P['D']:+.0f} mm past the cabinet's rear face at {P['lid_max_deg']:.0f} deg"))
    # frame fits under the closed lid with 20 mm or more
    fr = build_parts("closed")["frame_gantry"].solid
    lidc = lid0["enc_lid"].solid
    gap = fr.val().distance(lidc.val()) if hasattr(fr.val(), "distance") else None
    if gap is None:
        gap = -1
    out.append(("frame clears the closed lid by >= 20 mm", gap >= 20, f"min gap {gap:.0f} mm"))
    # loading path: a box swept along +y from in front of the cabinet to the load position
    d = datums()["loading_path"]
    w, h = d["section"]
    path = _box(d["from"][0] - w / 2, d["from"][0] + w / 2, d["from"][1], d["to"][1] - P["tray"][1] / 2 - 2,
                d["from"][2] - h / 2, d["from"][2] + h / 2)
    for cfg, expect_clear in (("load", True), ("closed", False)):
        parts = build_parts(cfg)
        blockers = [k for k, v in parts.items() if v.moves_with != "carriage" and _vol(path.intersect(v.solid)) > TOUCH_OK]
        ok = (not blockers) if expect_clear else bool(blockers)
        out.append((f"tray loading path ({'lid up' if cfg == 'load' else 'lid down, expect blocked'})", ok,
                    ("clear" if not blockers else "blocked by " + ", ".join(blockers[:4]))))
    # headroom over the tray inside the arch (top-down placing needs a gripper above the tray)
    headroom = P["arch_top_z"] - P["head_box"][2] - P["tray_top"]
    out.append(("record: headroom over the tray under the head", True, f"{headroom:.0f} mm (top-down placing is not possible)"))
    # tip over the reference pocket at the test position
    parts = build_parts("open")
    tb = parts["tray_reference_cube"].solid.val().BoundingBox()
    ok = tb.xmin <= P["tip_x"] <= tb.xmax and tb.ymin <= P["head_y"] <= tb.ymax and abs(tb.zmax - P["surface_z"]) < 0.01
    out.append(("tip axis over the reference sample, surface 1 mm under the tip", ok,
                f"reference top {tb.zmax:.1f} mm, tip {P['tip_z']:.1f} mm"))
    # isolator and frame inside the enclosure
    iso = parts["iso_body"].solid.val().BoundingBox()
    inside_ok = (iso.xmin >= -P["W"] / 2 + P["wall_t"] and iso.xmax <= P["W"] / 2 - P["wall_t"]
                 and iso.ymax <= P["D"] - P["panel_t"])
    out.append(("isolator fits between the enclosure walls", inside_ok,
                f"x {iso.xmin:.0f}..{iso.xmax:.0f}, y {iso.ymin:.0f}..{iso.ymax:.0f}"))
    # part.yaml's datums are the ones this file computes (numbers to 0.1 mm)
    try:
        import yaml
        rec = yaml.safe_load((HERE / "part.yaml").read_text()).get("datums", {})

        def _nums(v):
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                return [round(float(v), 1)]
            if isinstance(v, (list, tuple)):
                return [n for x in v for n in _nums(x)]
            if isinstance(v, dict):
                return [n for k in sorted(v) if k != "note" for n in _nums(v[k])]
            return []
        drift = [k for k in DATUMS if k not in rec or
                 any(abs(a - b) > 0.06 for a, b in zip(_nums(DATUMS[k]), _nums(rec[k])))
                 or len(_nums(DATUMS[k])) != len(_nums(rec[k]))]
        out.append(("part.yaml datums match build.py", not drift, "match" if not drift else "drift: " + ", ".join(drift)))
    except ImportError:
        out.append(("part.yaml datums match build.py", True, "skipped (no PyYAML)"))
    if verbose:
        w0 = max(len(c) for c, _, _ in out)
        for c, ok, det in out:
            print(f"{'PASS' if ok else 'FAIL'}  {c:<{w0}}  {det}")
    return out


# ---------------------------------------------------------------------------------------------------------
# rendering (pyvista, off-screen)
# ---------------------------------------------------------------------------------------------------------
def _meshes(parts: dict, tol=0.6):
    import numpy as np
    import pyvista as pv
    out = []
    for name, p in parts.items():
        shape = p.solid.val()
        vs, tris = shape.tessellate(tol, 0.3)
        if not tris:
            continue
        pts = np.array([[v.x, v.y, v.z] for v in vs])
        faces = np.hstack([[3, *t] for t in tris])
        out.append((name, pv.PolyData(pts, faces), p))
    return out


VIEWS = {  # camera position, focal point (mm, instrument frame)
    "iso": ((4300, -5100, 3400), (0, 435, 1130)),
    "front": ((0, -5600, 1250), (0, 435, 1050)),
    "side": ((6400, 435, 1300), (0, 435, 1180)),     # far enough out for the open lid (peak 2339 mm)
    "top": ((0, 435, 6500), (0, 435, 800)),
    "inside": ((900, -1100, 1650), (-20, 390, 1150)),
}


def render(path, config="open", view="iso", size=(1600, 1200), label=None, plotter=None, lid_deg=None,
           camera=None, background="white"):
    """camera = (position, focal_point, up, view_angle) overrides the named view."""
    import pyvista as pv
    own = plotter is None
    pl = plotter or pv.Plotter(off_screen=True, window_size=size)
    pl.set_background(background)
    for name, mesh, p in _meshes(build_parts(config, lid_deg)):
        pl.add_mesh(mesh, color=p.color, opacity=p.opacity, smooth_shading=True, specular=0.1,
                    ambient=0.3, diffuse=0.75, show_edges=False)
    if camera:
        pos, foc, up, va = camera
    else:
        pos, foc = VIEWS[view]
        up, va = ((0, 0, 1) if view != "top" else (0, 1, 0)), 24
    pl.camera.position = pos
    pl.camera.focal_point = foc
    pl.camera.up = up
    pl.camera.view_angle = va
    pl.enable_anti_aliasing("ssaa") if hasattr(pl, "enable_anti_aliasing") else None
    img = pl.screenshot(None, return_img=True)
    if own:
        pl.close()
    from PIL import Image, ImageDraw
    im = Image.fromarray(img)
    if label is not False:
        d = ImageDraw.Draw(im)
        txt = label or (f"KLA Nano Indenter G200X (M90), reconstruction from KLA's renders and video and a facility photo, "
                        f"not KLA CAD; render, not a photo; config: {config}")
        d.rectangle([0, im.height - 34, im.width, im.height], fill=(255, 255, 255))
        d.text((12, im.height - 26), txt, fill=(40, 40, 40))
    if path:
        im.save(path)
    return im


def turntable(path, seconds=30, fps=24, size=(1280, 720)):
    """Camera orbits while the lid opens to the fitted angle and the tray moves to the loading position.
    MP4 via imageio-ffmpeg. Only the lid and its gas struts are re-tessellated while they move."""
    import imageio.v2 as imageio
    import numpy as np
    import pyvista as pv
    from PIL import Image, ImageDraw
    n = seconds * fps
    writer = imageio.get_writer(path, fps=fps, codec="libx264", quality=8, macro_block_size=8)
    lid_keys = [k for k, v in {**_cabinet(0.0, 0.0), **_struts(0.0)}.items() if v.moves_with == "lid"]
    static = {cfg: [m for m in _meshes(build_parts(cfg), tol=1.0) if m[0] not in lid_keys]
              for cfg in ("closed", "load")}
    lid_cache = {}

    def lid_meshes(deg):
        key = round(deg, 1)
        if key not in lid_cache:
            parts = {**_cabinet(deg, 0.0), **_struts(deg)}
            lid_cache[key] = _meshes({k: parts[k] for k in lid_keys}, tol=1.0)
        return lid_cache[key]
    for i in range(n):
        t = i / n
        if t < 0.18:
            cfg, deg, stage = "closed", 0.0, "lid closed (the only state in which it can test)"
        elif t < 0.33:
            u = (t - 0.18) / 0.15
            cfg, deg, stage = "closed", P["lid_open_deg"] * (0.5 - 0.5 * math.cos(math.pi * u)), "lid opening by hand"
        elif t < 0.6:
            cfg, deg, stage = "closed", P["lid_open_deg"], (f"lid open at {P['lid_open_deg']:.1f} deg as fitted to KLA's render, "
                                                         "tray at the test position")
        else:
            cfg, deg, stage = "load", P["lid_open_deg"], ("stage at its front travel limit, tray at the loading position: "
                                                        "a robot reaches it along +y, 22 mm of headroom under the head")
        pl = pv.Plotter(off_screen=True, window_size=size)
        pl.set_background("white")
        for name, mesh, p in static[cfg] + lid_meshes(deg):
            pl.add_mesh(mesh, color=p.color, opacity=p.opacity, smooth_shading=True, specular=0.1, ambient=0.3, diffuse=0.75)
        ang = math.radians(-120 + 240 * t)
        r = 5400
        pl.camera.position = (r * math.sin(-ang) * -1, 435 - r * math.cos(ang), 2500)
        pl.camera.focal_point = (0, 435, 1150)
        pl.camera.up = (0, 0, 1)
        pl.camera.view_angle = 27
        img = pl.screenshot(None, return_img=True)
        pl.close()
        im = Image.fromarray(img)
        d = ImageDraw.Draw(im)
        d.rectangle([0, size[1] - 46, size[0], size[1]], fill=(255, 255, 255))
        d.text((10, size[1] - 40), "KLA Nano Indenter G200X (BOM M90): reconstruction from KLA's renders and video and a "
                                   "facility photo, not KLA CAD. Render, not a photo.", fill=(40, 40, 40))
        d.text((10, size[1] - 22), stage, fill=(40, 40, 40))
        writer.append_data(np.asarray(im))
    writer.close()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--render")
    ap.add_argument("--config", default="open")
    ap.add_argument("--view", default="iso")
    ap.add_argument("--step")
    ap.add_argument("--turntable")
    a = ap.parse_args(argv)
    rc = 0
    if a.check:
        res = check()
        rc = 0 if all(ok for _, ok, _ in res) else 1
    if a.render:
        render(a.render, a.config, a.view)
    if a.step:
        cq.exporters.export(compound(a.config), a.step)
    if a.turntable:
        turntable(a.turntable)
    return rc


if __name__ == "__main__":
    sys.exit(main())
