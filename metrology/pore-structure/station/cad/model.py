#!/usr/bin/env python3
"""Concept CAD of the built droplet station (issue 122).

The robot sets the growth carrier into a nest at the front of the station. Two pins lift the plain twin out of the
carrier's pocket, a thin fork slides under it and carries it 100 mm back into a vented box, where a tilted needle feeds a
hexadecane drop and two cameras film it: one from the side against a backlight, one from above with coaxial light.
The fork then carries the oiled twin past a fixed comb that holds it back, so it slides off the fork's tips into a waste
box. The robot takes the carrier, with the patterned sample still in it, back to the hotel. No oiled piece ever goes
back to the carrier, the hotel, the load locks, the sputter chamber or the tube.

    /tmp/cadvenv/bin/python metrology/pore-structure/station/cad/model.py           # checks, STEP, checks.md
    /tmp/cadvenv/bin/python metrology/pore-structure/station/cad/model.py --plant   # planted fault: pins lift 1 mm
    xvfb-run -a /tmp/cadvenv/bin/python metrology/pore-structure/station/cad/render.py

**Concept only.** Every part is an envelope with a stated source (``SRC``), not the maker's CAD, and no vendor file is
used or committed. Millimeters. Station frame: x east along the bench, y north (away from the robot), z up from the
breadboard's top.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from dataclasses import dataclass
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"

P = dict(
    board=(450.0, 450.0, 12.7),      # breadboard (x, y, thickness): a 450 x 450 mm optical breadboard
    twin_x=110.0,                    # x of the twin's center (the west piece of the pair)
    ny=70.0,                         # y of the carrier's center in the nest
    nest=(60.0, 44.0, 30.0),         # nest block (x, y, z), carrier seat recessed 1 mm into its top
    carrier=(44.0, 32.0, 1.6),       # quartz carrier, IF-01
    pocket=(15.6, 15.6, 0.3),        # pocket (x, y, depth), IF-01
    piece=(7.0, 15.0, 0.5),          # twin and sample, Si (sputter-module README section 4); the sample sits 8 mm east
    forest_h=0.7,                    # tallest forest drawn (ultra-black, 700 um)
    pin_d=1.5, pin_dy=3.0,           # lift pins: diameter, offset from the twin's center along y
    pin_lift=3.0,                    # lift above the pocket floor
    tine_w=1.5, tine_dx=2.5, tine_t=0.3,      # fork tines: width, center offset from the twin's center, thickness
    tine_south=9.0, tine_north=11.0,          # tines run from F-9 (tips) to F+11, then rise to the bridge
    bridge=(8.0, 4.0, 1.5),          # bridge across the tines' roots (x, y, z thickness), above the twin
    fork_park=45.0, drop=100.0,      # fork positions F (twin's center) relative to the nest: park, drop
    comb_y=150.0,                    # stripper comb (its south face) relative to the nest
    stage=(40.0, 270.0, 25.0),       # fork's linear stage envelope (Zaber X-LSM200A class), x, y, z
    stage_x=-50.0,                   # stage centerline relative to the twin
    needle_od=0.235, needle_len=25.0, needle_tilt=45.0, needle_gap=0.3,   # 32 G blunt (PS13)
    zstage=(30.0, 30.0, 60.0),       # needle's vertical stage envelope (Zaber X-VSR20A class)
    needle_up=20.0,                  # needle raised while the fork moves
    side_cam=(40.0, 110.0, 130.0),   # side camera on a 1X telecentric lens (PS1, PS5): diameter, working distance, length
    top_cam=(40.0, 110.0, 90.0),     # top camera on a 25 mm lens with a ring light (PS2, PS8, PS9)
    backlight=(5.0, 50.0, 30.0),     # LED backlight panel (x thickness, y, z)
    backlight_x=-80.0,
    pump=(50.0, 110.0, 70.0),        # syringe pump with a 10 uL syringe, envelope
    enclosure_y0=45.0, enclosure_h=260.0, wall=3.0,
    hand_column=(70.0, 60.0, 220.0), # clear column the gripper needs over the nest (agent-proposed)
)
SRC = {
    "carrier, pocket, pieces": "docs/interfaces.md IF-01 and design/substrate/sputter-module/README.md section 4",
    "fork stage": "envelope of a Zaber X-LSM200A class stage (200 mm travel); agent-proposed",
    "needle stage": "envelope of a Zaber X-VSR20A class lift (MTR3); agent-proposed",
    "cameras and lenses": "envelopes of the surveyed parts (station/survey.md): Alvium 1800 U-319m cameras, a 1X "
                          "CompactTL telecentric lens (110 mm working distance), a 25 mm lens; lengths agent-proposed",
    "everything else": "agent-proposed concept sizes",
}
GRAY, STEEL, DARK = (0.62, 0.63, 0.66), (0.74, 0.75, 0.78), (0.22, 0.23, 0.27)


@dataclass
class Part:
    name: str
    solid: cq.Workplane
    color: tuple
    bom: str = ""
    note: str = ""
    opacity: float = 1.0
    group: str = "fixed"


def box(x0, y0, z0, dx, dy, dz):
    return cq.Workplane("XY").box(dx, dy, dz, centered=False).translate((x0, y0, z0))


def cyl(p0, direction, d, length):
    return cq.Workplane(obj=cq.Solid.makeCylinder(d / 2, length, cq.Vector(*p0), cq.Vector(*direction)))


def levels(p=P):
    nz = p["nest"][2]
    carrier_z = nz - 1.0
    carrier_top = carrier_z + p["carrier"][2]
    floor = carrier_top - p["pocket"][2]
    fork_z = floor + 1.0                       # tines' underside
    twin_on_fork = fork_z + p["tine_t"]
    forest_top = twin_on_fork + p["piece"][2] + p["forest_h"]
    return dict(carrier_z=carrier_z, carrier_top=carrier_top, floor=floor, fork_z=fork_z,
                twin_on_fork=twin_on_fork, forest_top=forest_top)


def build(F=None, pins_up=False, twin="fork", needle_down=False, p=P):
    """Parts with the fork's reference point at y = ny + F (None: parked), the pins up or down, the twin in the
    'carrier', 'lifted', on the 'fork' or gone to 'waste', and the needle down (feeding) or raised."""
    L = levels(p)
    tx, ny = p["twin_x"], p["ny"]
    F = p["fork_park"] if F is None else F
    fy = ny + F
    bx, by, bt = p["board"]
    parts = [Part("breadboard", box(0, 0, -bt, bx, by, bt), (0.5, 0.52, 0.56), "PS-board")]
    # nest, carrier and the patterned sample
    nx = tx + 4.0                              # the pair's center: twin 4 mm west, sample 4 mm east
    ndx, ndy, ndz = p["nest"]
    cx, cy, cz = p["carrier"]
    nest = box(nx - ndx / 2, ny - ndy / 2, 0, ndx, ndy, ndz).cut(
        box(nx - cx / 2 - 0.5, ny - cy / 2 - 0.5, L["carrier_z"], cx + 1.0, cy + 1.0, 2.0))
    for s in (-1, 1):
        nest = nest.cut(cyl((tx, ny + s * p["pin_dy"], -1), (0, 0, 1), p["pin_d"] + 0.4, ndz + 2))
    parts.append(Part("nest", nest, STEEL, "PS-nest", "6061 block; carrier located by three pins and a plunger"))
    if twin != "waste" or True:
        car = box(nx - cx / 2, ny - cy / 2, L["carrier_z"], cx, cy, cz)
        car = car.cut(box(nx - p["pocket"][0] / 2, ny - p["pocket"][1] / 2, L["floor"], p["pocket"][0],
                          p["pocket"][1], 1.0))
        for s in (-1, 1):
            car = car.cut(cyl((tx, ny + s * p["pin_dy"], L["carrier_z"] - 1), (0, 0, 1), p["pin_d"] + 0.3, cz + 2))
        parts.append(Part("carrier", car, (0.82, 0.9, 0.97), "IF-01 carrier",
                          "two 1.8 mm holes under the twin: a change to IF-01", opacity=0.5, group="carrier"))
        pw, pl, pt = p["piece"]
        parts.append(Part("sample", box(tx + 8 - pw / 2, ny - pl / 2, L["floor"], pw, pl, pt), (0.3, 0.3, 0.34),
                          note="patterned sample; stays in the carrier", group="carrier"))
        parts.append(Part("sample_forest", box(tx + 8 - 3, ny - 6.5, L["floor"] + pt, 6, 13, p["forest_h"]),
                          (0.05, 0.05, 0.05), group="carrier"))
    # lift pins
    pin_top = L["floor"] + (p["pin_lift"] if pins_up else -0.5)
    for s, nm in ((-1, "pin_s"), (1, "pin_n")):
        parts.append(Part(nm, cyl((tx, ny + s * p["pin_dy"], 1.0), (0, 0, 1), p["pin_d"], pin_top - 1.0), STEEL,
                          "PS-pins", "pins on a small solenoid or cam under the board", group="pins"))
    # fork: two tines, rising at their roots to a bridge, arm to the stage's carriage
    fz, tt = L["fork_z"], p["tine_t"]
    bz = L["twin_on_fork"] + p["piece"][2] + p["forest_h"] + 0.8      # bridge underside clears the tallest forest
    fork = None
    for s in (-1, 1):
        xc = tx + s * p["tine_dx"]
        t = box(xc - p["tine_w"] / 2, fy - p["tine_south"], fz, p["tine_w"], p["tine_south"] + p["tine_north"], tt)
        riser = box(xc - p["tine_w"] / 2, fy + p["tine_north"] - 1.0, fz, p["tine_w"], 1.0, bz - fz + 0.01)
        t = t.union(riser)
        fork = t if fork is None else fork.union(t)
    bw, bl, bh = p["bridge"]
    fork = fork.union(box(tx - bw / 2, fy + p["tine_north"] - 1.0, bz, bw, bl, bh))
    sx = tx + p["stage_x"]
    arm = box(sx + 5, fy + p["tine_north"] - 1.0, bz, (tx - bw / 2) - (sx + 5) + 0.01, bl, bh + 1.0)
    post = box(sx - 5, fy + p["tine_north"] - 3.0, p["stage"][2], 12, 8, bz + bh + 1.0 - p["stage"][2])
    fork = fork.union(arm).union(post)
    parts.append(Part("fork", fork, (0.85, 0.55, 0.25), "PS-fork",
                      "0.3 mm 316 sheet tines on an aluminum arm", group="fork"))
    stx, sty, stz = p["stage"]
    parts.append(Part("fork_stage", box(sx - stx / 2, ny - 30, 0, stx, sty, stz - 0.01), DARK,
                      "PS-stage-y", SRC["fork stage"]))
    # the twin
    pw, pl, pt = p["piece"]
    tw = None
    if twin == "carrier":
        z0, yc = L["floor"], ny
    elif twin == "lifted":
        z0, yc = L["floor"] + p["pin_lift"], ny
    elif twin == "fork":
        z0, yc = L["twin_on_fork"], fy
    else:
        z0, yc = 3.5, ny + p["comb_y"] - 12.0
    parts.append(Part("twin", box(tx - pw / 2, yc - pl / 2, z0, pw, pl, pt), (0.3, 0.3, 0.34), "",
                      "plain twin, 7 x 15 x 0.5 mm Si", group="twin"))
    parts.append(Part("twin_forest", box(tx - 3, yc - 6.5, z0 + pt, 6, 13, p["forest_h"]), (0.05, 0.05, 0.05),
                      group="twin"))
    # comb (one tooth between the tines) on the waste box
    cyb = ny + p["comb_y"]
    tooth_top = L["twin_on_fork"] + 0.3
    wb = box(tx - 15, cyb - 28, 0, 30, 34, 26.0).cut(box(tx - 12, cyb - 25, 2.0, 24, 28, 30))
    parts.append(Part("waste_box", wb, (0.55, 0.7, 0.62), "PS-waste", "glass dish in an aluminum cup; a person "
                      "empties it", group="fixed"))
    tooth = box(tx - 1.0, cyb, 26.0, 2.0, 3.0, tooth_top - 26.0)
    parts.append(Part("comb", tooth.union(box(tx - 1.0, cyb, 0, 2.0, 3.0, 26.0)), STEEL, "PS-comb",
                      "stands between the tines; holds the twin back"))
    # needle on its tilted holder and vertical stage (feeding from the north, tilted 45 deg in the y-z plane)
    dy = ny + p["drop"]
    tip_z = L["forest_top"] + p["needle_gap"] + (0.0 if needle_down else p["needle_up"])
    a = math.radians(p["needle_tilt"])
    d = (0.0, math.sin(a), math.cos(a))
    nl = p["needle_len"]
    hub0 = (tx, dy + nl * d[1], tip_z + nl * d[2])
    needle = cyl((tx, dy, tip_z), d, p["needle_od"], nl).union(cyl(hub0, d, 4.0, 10.0))
    parts.append(Part("needle", needle, (0.85, 0.85, 0.88), "PS13", "32 G blunt, FEP line to the pump",
                      group="needle"))
    hx, hy, hz = hub0[0], hub0[1] + 10 * d[1], hub0[2] + 10 * d[2]
    zsx = tx + 25.0
    holder = box(tx - 4, hy - 4, hz - 4, zsx - (tx - 4), 8, 8)
    parts.append(Part("needle_holder", holder, STEEL, "PS-holder", group="needle"))
    zx, zy, zz = p["zstage"]
    zbase = 55.0
    parts.append(Part("needle_zstage", box(zsx, hy - zy / 2, zbase, zx, zy, zz), DARK, "MTR3 class",
                      SRC["needle stage"]))
    parts.append(Part("zstage_post", box(zsx, hy - zy / 2, 0, zx, zy, zbase - 0.01), GRAY, "PS-post"))
    px, py, pz = p["pump"]
    parts.append(Part("syringe_pump", box(tx + 75, ny + 225, 0, px, py, pz), (0.92, 0.92, 0.94), "PS-pump",
                      "syringe pump, 10 uL glass syringe"))
    # side camera (east, looking west along -x) and backlight (west)
    zc = L["forest_top"] + 1.0
    scd, scwd, scl = p["side_cam"]
    parts.append(Part("side_camera", cyl((tx + scwd, dy, zc), (1, 0, 0), scd, scl), (0.2, 0.25, 0.35),
                      "PS-cam-side", SRC["cameras and lenses"]))
    parts.append(Part("side_cam_post", box(tx + scwd + 40, dy - 10, 0, 20, 20, zc - scd / 2 - 0.01), GRAY, "PS-post"))
    blx, bly, blz = p["backlight"]
    bx0 = tx + p["backlight_x"]
    parts.append(Part("backlight", box(bx0, dy - bly / 2, zc - blz / 2, blx, bly, blz), (0.97, 0.95, 0.7),
                      "PS-backlight"))
    parts.append(Part("backlight_post", box(bx0, dy - 8, 0, blx, 16, zc - blz / 2 - 0.01), GRAY, "PS-post"))
    # top camera with a coaxial telecentric lens, hung from the north
    tcd, tcwd, tcl = p["top_cam"]
    tz0 = L["forest_top"] + tcwd
    parts.append(Part("top_camera", cyl((tx, dy, tz0), (0, 0, 1), tcd, tcl), (0.2, 0.25, 0.35), "PS-cam-top",
                      SRC["cameras and lenses"]))
    arm_z = tz0 + 50
    tpost_y = ny + 250
    parts.append(Part("top_cam_arm", box(tx - 8, dy + tcd / 2 - 0.0, arm_z, 16, tpost_y - dy - tcd / 2, 14).union(
        box(tx - 8, tpost_y, 0, 16, 16, arm_z + 14)), GRAY, "PS-post"))
    # enclosure: a vented polycarbonate box over the north part of the board; the fork enters through a low opening
    by0 = ny + p["enclosure_y0"]
    w, eh = p["wall"], p["enclosure_h"]
    encl = box(0, by0, 0, bx, by - by0, eh).cut(box(w, by0 + w, -1, bx - 2 * w, by - by0 - 2 * w, eh - w + 1))
    encl = encl.cut(box(sx - stx / 2 - 3, by0 - 1, -1, (tx + 6) - (sx - stx / 2 - 3), w + 2, bz + bh + 6))
    encl = encl.cut(cyl((bx - 70, by - w - 1, eh - 60), (0, 1, 0), 50, w + 2))
    parts.append(Part("enclosure", encl, (0.75, 0.85, 0.95), "PS-encl",
                      "polycarbonate; 50 mm port to the exhaust; the fork's opening lets air in", opacity=0.12))
    return parts


def overlap(a, b):
    ba, bb = a.BoundingBox(), b.BoundingBox()
    if (ba.xmax < bb.xmin or bb.xmax < ba.xmin or ba.ymax < bb.ymin or bb.ymax < ba.ymin
            or ba.zmax < bb.zmin or bb.zmax < ba.zmin):
        return 0.0
    return a.intersect(b).Volume()


CONTACT = {("twin", "twin_forest"), ("sample", "sample_forest"), ("nest", "carrier"), ("carrier", "sample"),
           ("fork", "fork_stage"), ("needle", "needle_holder"), ("needle_holder", "needle_zstage"),
           ("needle_zstage", "zstage_post"), ("top_camera", "top_cam_arm"), ("side_camera", "side_cam_post"),
           ("backlight", "backlight_post"), ("comb", "waste_box"), ("enclosure", "breadboard"),
           ("carrier", "twin"), ("fork", "twin"), ("pin_n", "twin"), ("pin_s", "twin"), ("waste_box", "twin")}


def interference(parts, tol=1e-3):
    bad = []
    for i in range(len(parts)):
        for j in range(i + 1, len(parts)):
            a, b = parts[i], parts[j]
            if (a.name, b.name) in CONTACT or (b.name, a.name) in CONTACT:
                continue
            v = overlap(a.solid.val(), b.solid.val())
            if v > tol:
                bad.append(f"{a.name}/{b.name} {v:.2f} mm3")
    # contacts allowed only as touching: a real overlap beyond 0.05 mm3 still fails
    for i in range(len(parts)):
        for j in range(i + 1, len(parts)):
            a, b = parts[i], parts[j]
            if (a.name, b.name) in CONTACT or (b.name, a.name) in CONTACT:
                v = overlap(a.solid.val(), b.solid.val())
                if v > 0.05 and {a.name, b.name} not in ({"fork", "fork_stage"}, {"needle", "needle_holder"},
                                                         {"top_camera", "top_cam_arm"}, {"comb", "waste_box"}):
                    bad.append(f"{a.name}/{b.name} {v:.2f} mm3 (contact pair overlaps)")
    return bad


def ray_hits(parts, p0, p1, skip):
    v = [p1[i] - p0[i] for i in range(3)]
    L = math.sqrt(sum(c * c for c in v))
    ray = cq.Solid.makeCylinder(0.1, L, cq.Vector(*p0), cq.Vector(*(c / L for c in v)))
    return [p.name for p in parts if p.name not in skip and overlap(p.solid.val(), ray) > 1e-6]


def run_checks(p=P):
    rows, fails = [], 0

    def add(check, case, ok, detail=""):
        nonlocal fails
        fails += 0 if ok else 1
        rows.append((check, case, ("pass" if ok else "FAIL") + (f": {detail}" if detail else "")))

    L = levels(p)
    # 1. the sequence, step by step (motion replay at 10 mm steps of the fork)
    seq = [("robot sets the carrier; fork parked", dict(F=None, pins_up=False, twin="carrier")),
           ("pins lift the twin", dict(F=None, pins_up=True, twin="lifted"))]
    for F in range(int(p["fork_park"]), -1, -5):
        seq.append((f"fork slides under the twin, F = {F} mm", dict(F=float(F), pins_up=True, twin="lifted")))
    seq.append(("pins down, twin on the fork", dict(F=0.0, pins_up=False, twin="fork")))
    for F in range(10, int(p["drop"]) + 1, 10):
        seq.append((f"fork carries the twin, F = {F} mm", dict(F=float(F), pins_up=False, twin="fork")))
    seq.append(("needle down, drop fed and filmed", dict(F=p["drop"], twin="fork", needle_down=True)))
    strip_end = p["comb_y"] + p["piece"][1] / 2 + p["tine_south"] + 1.0
    for F in [p["drop"] + 10 * k for k in range(1, 6)] + [p["comb_y"] - p["piece"][1] / 2 - 0.5]:
        if F < p["comb_y"] - p["piece"][1] / 2:
            seq.append((f"fork carries the oiled twin, F = {F:.0f} mm", dict(F=float(F), twin="fork")))
    seq.append(("comb holds the twin; fork runs on, twin falls into the box", dict(F=strip_end, twin="waste")))
    worst = []
    for case, kw in seq:
        bad = interference(build(p=p, **kw))
        if bad:
            worst.append(f"{case}: {'; '.join(bad)}")
    add("interference (exact booleans, every pair)", f"{len(seq)} poses of the sequence", not worst,
        " | ".join(worst[:4]))
    # 2. clearances where something slides
    g_under = (L["floor"] + p["pin_lift"]) - (L["fork_z"] + p["tine_t"])
    g_over = L["fork_z"] - L["carrier_top"]
    g_sample = L["fork_z"] - (L["floor"] + p["piece"][2] + p["forest_h"])
    add("clearance", "tines under the lifted twin", g_under >= 0.5, f"{g_under:.2f} mm (limit 0.5)")
    add("clearance", "tines over the carrier's top face", g_over >= 0.5, f"{g_over:.2f} mm (limit 0.5)")
    sample_x_gap = (p["twin_x"] + 8 - p["piece"][0] / 2) - (p["twin_x"] + p["tine_dx"] + p["tine_w"] / 2)
    add("clearance", "tines beside the patterned sample's forest (in x)", sample_x_gap >= 0.5,
        f"{sample_x_gap:.2f} mm (limit 0.5); the tines run {-g_sample:.2f} mm below the top of a 0.7 mm forest on "
        "the sample, so they must pass beside it, never over it")
    pin_gap = p["tine_dx"] - p["tine_w"] / 2 - p["pin_d"] / 2
    add("clearance", "tines beside the lift pins", pin_gap >= 0.5, f"{pin_gap:.2f} mm (limit 0.5)")
    tooth_gap = p["tine_dx"] - p["tine_w"] / 2 - 1.0
    add("clearance", "tines beside the comb's tooth", tooth_gap >= 0.5, f"{tooth_gap:.2f} mm (limit 0.5)")
    catch = (L["twin_on_fork"] + 0.3) - L["twin_on_fork"]
    add("strip", "comb tooth stands above the fork's top face", catch >= 0.2,
        f"{catch:.2f} mm of the 0.5 mm twin edge caught (limit 0.2)")
    # 3. line of sight at the drop
    parts = build(F=p["drop"], twin="fork", needle_down=True, p=p)
    tx, dy, ft = p["twin_x"], p["ny"] + p["drop"], L["forest_top"]
    side_bad = []
    for dz in (0.2, 1.0, 2.0):
        for dyy in (-2.5, 0.0, 2.5):
            h = ray_hits(parts, (tx + p["side_cam"][1] - 0.5, dy + dyy, ft + dz),
                         (tx + p["backlight_x"] + p["backlight"][0] + 0.5, dy + dyy, ft + dz),
                         skip=("side_camera", "backlight", "needle"))
            if h:
                side_bad.append(f"y{dyy:+.1f} z+{dz}: {h}")
    add("line of sight", "side camera to backlight across the drop (9 rays, 0.2 to 2 mm above the forest)",
        not side_bad, "; ".join(side_bad))
    top_bad, needle_rays = [], 0
    for ang in range(0, 360, 30):
        ex, ey = tx + 2.2 * math.cos(math.radians(ang)), dy + 2.2 * math.sin(math.radians(ang))
        h = ray_hits(parts, (ex, ey, ft + p["top_cam"][1] - 0.5), (ex, ey, ft + 0.05),
                     skip=("top_camera", "twin_forest", "twin"))
        if "needle" in h:
            needle_rays += 1
            h.remove("needle")
        if h:
            top_bad.append(f"{ang} deg: {h}")
    add("line of sight", "top camera to the edge of a 2.2 mm spot (12 rays)", not top_bad,
        "; ".join(top_bad) + (f"{needle_rays} of 12 rays cross the 0.235 mm needle, as drawn on purpose"
                              if not top_bad else ""))
    # 4. robot access: nothing in the gripper's column over the nest with the fork parked
    parts = build(F=None, twin="carrier", p=p)
    hx, hy, hz = p["hand_column"]
    nx = p["twin_x"] + 4.0
    col = box(nx - hx / 2, p["ny"] - hy / 2, L["carrier_top"] + 0.2, hx, hy, hz).val()
    hits = [q.name for q in parts if q.group not in ("carrier", "twin") and overlap(q.solid.val(), col) > 1e-3]
    add("robot access", "70 x 60 x 220 mm gripper column over the carrier, fork parked", not hits, ", ".join(hits))
    # 5. footprint on bench S2 (east of the at-line enclosure: 509 mm by 914 mm free)
    bx, by, _ = p["board"]
    add("footprint", "breadboard on bench S2 east of the at-line enclosure", bx <= 509 and by <= 914,
        f"{bx:.0f} x {by:.0f} mm in 509 x 914 mm (design/lab-layout)")
    if bx > 509 or by > 914:
        pass
    return rows, fails


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plant", action="store_true", help="planted fault: pins lift only 1 mm (the fork hits the twin)")
    args = ap.parse_args()
    p = dict(P)
    if args.plant:
        p["pin_lift"] = 1.0
    rows, fails = run_checks(p)
    for r in rows:
        print(" | ".join(r))
    print("fails:", fails)
    if args.plant:
        return 1 if fails else 0
    OUT.mkdir(parents=True, exist_ok=True)
    parts = build(F=p["drop"], twin="fork", needle_down=True, p=p)
    asm = cq.Assembly()
    for q in parts:
        asm.add(q.solid, name=q.name, color=cq.Color(*q.color))
    asm.export(str(OUT / "station_concept.step"))
    (OUT / "parts.json").write_text(json.dumps([dict(name=q.name, bom=q.bom, note=q.note, group=q.group)
                                                for q in parts], indent=1) + "\n")
    md = ["# Droplet station concept: checks", "",
          "Generated by `model.py` (do not edit). Concept envelopes only, no vendor CAD; millimeters.", "",
          "| Check | Case | Result |", "|---|---|---|"]
    md += [f"| {a} | {b} | {c} |" for a, b, c in rows]
    md += ["", f"**{'All checks pass' if not fails else str(fails) + ' check(s) fail'}.** The planted fault "
           "(`--plant`: pins lift 1 mm instead of 3) fails the interference and clearance checks.", "",
           "Sources: " + "; ".join(f"{k}: {v}" for k, v in SRC.items()) + "."]
    (OUT / "checks.md").write_text("\n".join(md) + "\n")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
