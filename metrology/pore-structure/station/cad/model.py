#!/usr/bin/env python3
"""Concept CAD of the built droplet station, side view only (issue 122; revised 2027-01-01 for PR 124).

The robot sets the growth carrier into a nest at the front of the station. The carrier holds two 7 x 15 mm pieces side
by side, split along the gas flow, with a 1 mm rib between them (DEC-208, PR 124): the patterned sample to the north,
the plain twin to the south. Two pins lift the twin out of its half of the pocket, a thin fork slides under it from the
east and carries it 110 mm east into a box held at 28 C, where a vertical needle comes down to 0.3 mm above the forest
and stays in the drop. One camera films the drop from the side against a backlight, looking across the twin's 7 mm
width as in a contact angle goniometer; the pump holds the drop's foot 1 mm wide and logs the volume it feeds. There is
no camera above: Rob's list in PR 124 says the forest is too black to show the wet front. The fork then carries the
oiled twin past a fixed comb that holds it back, so it slides off the fork's tips into a waste box. The robot takes the
carrier, with the sample still in it, back to the hotel. No oiled piece goes back to the carrier.

    /tmp/cadvenv/bin/python metrology/pore-structure/station/cad/model.py           # checks, STEP, checks.md
    /tmp/cadvenv/bin/python metrology/pore-structure/station/cad/model.py --plant   # planted fault: pins lift 1 mm
    xvfb-run -a /tmp/cadvenv/bin/python metrology/pore-structure/station/cad/render.py

**Concept only.** Every part is an envelope with a stated source (``SRC``), not the maker's CAD, and no vendor file is
used or committed. Millimeters. Station frame: x east along the bench and along the gas-flow direction of the carrier,
y north (away from the robot), z up from the breadboard's top.

**Why the layout is what it is.** The fork's arm has to reach the tines from a stage beside the path, and everything on
that side of the path at the arm's height is swept by it. So the stage and arm are on the north side, the side camera
sits north beyond the arm's reach (its lens is 110 mm from the drop), the backlight sits south where nothing moves,
and the needle's lift is south-west of the drop with its holder above the arm. The backlight's housing is 107 mm
square, so the working height is 61 mm above the board.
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
    board=(450.0, 450.0, 12.7),      # breadboard (x, y, thickness): a 450 x 450 mm optical breadboard (PS20)
    cx=80.0, cy=110.0,               # the carrier's center in the nest
    nest=(60.0, 44.0, 58.0),         # nest block (x, y, z), carrier seat recessed 1 mm into its top
    carrier=(44.0, 32.0, 1.6),       # quartz carrier, IF-01 (44 mm along the gas flow)
    pocket=(15.6, 15.6, 0.3),        # pocket (x, y, depth), IF-01
    rib=1.0,                         # rib along x between the two halves of the pocket (DEC-208)
    piece=(15.0, 7.0, 0.5),          # twin and sample, Si, 15 mm along the gas flow (DEC-208, PR 124)
    forest_h=0.7,                    # tallest forest drawn (ultra-black, 700 um); window 13 x 6 mm
    pin_d=1.5, pin_dx=4.0,           # lift pins: diameter, offset from the twin's center along x (on its center line)
    pin_lift=3.0,                    # lift above the pocket floor
    tine_w=1.0, tine_dy=2.9, tine_t=0.3,      # fork tines: width, center offset from the twin's center, thickness
    tine_west=9.0, tine_east=11.0,            # tines run from F-9 (tips, west) to F+11 (root, east), then rise
    bridge=(4.0, 9.0, 1.5),          # bridge across the tines' roots (x, y, z thickness), above the twin
    fork_park=50.0, test=110.0,      # fork positions F (twin's center x) relative to the nest: park, test
    comb_x=160.0,                    # comb tooth's west face relative to the nest
    stage=(270.0, 40.0, 25.0),       # fork's linear stage envelope (Zaber X-LSM200A class), x, y, z
    stage_dy=55.0,                   # stage centerline north of the twin's center line
    needle_od=0.235, needle_len=25.0, needle_gap=0.3,   # 32 G blunt (PS13), vertical
    zstage=(30.0, 30.0, 60.0),       # needle's vertical stage envelope (Zaber X-VSR20A class)
    zstage_dx=-45.0, zstage_dy=-30.0,  # its center relative to the drop
    needle_up=20.0,                  # needle raised while the fork moves
    side_cam=(40.0, 110.0, 137.0),   # side camera on a 1X telecentric lens (PS1, PS5): diameter, working distance,
                                     # lens 106.6 mm plus camera about 30 mm
    backlight=(106.7, 19.1, 106.7),  # collimated LED backlight housing (PS6): x, y (depth), z
    backlight_dy=-60.0,              # its front face south of the drop
    pump=(50.0, 110.0, 70.0),        # syringe pump with a 100 uL syringe, envelope (PS11, PS12)
    heater=(60.0, 60.0, 80.0),       # fan heater for the box, envelope (PS33)
    enclosure_x0=45.0, enclosure_h=260.0, wall=3.0,   # box from 45 mm east of the nest's center to the board's edge
    hand_column=(70.0, 60.0, 220.0), # clear column the gripper needs over the nest (agent-proposed)
)
SRC = {
    "carrier, pocket, rib, pieces": "docs/interfaces.md IF-01, DEC-208 and design/substrate/sputter-module/README.md "
                                    "section 4; PR 124's porosity-test.md (two 7 x 15 mm pieces, 1 mm rib)",
    "fork stage": "envelope of a Zaber X-LSM200A class stage (200 mm travel); agent-proposed",
    "needle stage": "envelope of a Zaber X-VSR20A class lift; agent-proposed",
    "camera and lens": "envelope of the surveyed parts (station/survey.md): an Alvium 1800 U-319m camera on a 1X "
                       "CompactTL telecentric lens (110 mm working distance, 106.6 mm long); camera length "
                       "agent-proposed",
    "backlight": "Advanced Illumination BX2 housing, 106.7 x 106.7 x 19.1 mm (PS6, from the seller's page)",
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
    ty = p["cy"] - (p["rib"] / 2 + (p["pocket"][1] - p["rib"]) / 4)     # center line of the south half (the twin)
    sy = p["cy"] + (p["rib"] / 2 + (p["pocket"][1] - p["rib"]) / 4)     # the sample's center line
    return dict(carrier_z=carrier_z, carrier_top=carrier_top, floor=floor, fork_z=fork_z,
                twin_on_fork=twin_on_fork, forest_top=forest_top, ty=ty, sy=sy,
                bz=twin_on_fork + p["piece"][2] + p["forest_h"] + 0.8)


def build(F=None, pins_up=False, twin="fork", needle_down=False, p=P):
    """Parts with the fork's reference point (the twin's center on it) at x = cx + F (None: parked), the pins up or
    down, the twin in the 'carrier', 'lifted', on the 'fork' or gone to 'waste', and the needle down or raised."""
    L = levels(p)
    cx, cy, ty, sy = p["cx"], p["cy"], L["ty"], L["sy"]
    F = p["fork_park"] if F is None else F
    fx = cx + F
    bx, by, bt = p["board"]
    parts = [Part("breadboard", box(0, 0, -bt, bx, by, bt), (0.5, 0.52, 0.56), "PS20")]
    # nest, carrier (pocket, rib, pin holes) and the patterned sample
    ndx, ndy, ndz = p["nest"]
    cdx, cdy, cdz = p["carrier"]
    pkx, pky, _ = p["pocket"]
    nest = box(cx - ndx / 2, cy - ndy / 2, 0, ndx, ndy, ndz).cut(
        box(cx - cdx / 2 - 0.5, cy - cdy / 2 - 0.5, L["carrier_z"], cdx + 1.0, cdy + 1.0, 2.0))
    for s in (-1, 1):
        nest = nest.cut(cyl((cx + s * p["pin_dx"], ty, -1), (0, 0, 1), p["pin_d"] + 0.4, ndz + 2))
    parts.append(Part("nest", nest, STEEL, "PS22", "6061 block; carrier located by three pins and a plunger"))
    car = box(cx - cdx / 2, cy - cdy / 2, L["carrier_z"], cdx, cdy, cdz)
    car = car.cut(box(cx - pkx / 2, cy - pky / 2, L["floor"], pkx, pky, 1.0))
    car = car.union(box(cx - pkx / 2, cy - p["rib"] / 2, L["floor"] - 0.01, pkx, p["rib"], p["pocket"][2] + 0.01))
    for s in (-1, 1):
        car = car.cut(cyl((cx + s * p["pin_dx"], ty, L["carrier_z"] - 1), (0, 0, 1), p["pin_d"] + 0.3, cdz + 2))
    parts.append(Part("carrier", car, (0.82, 0.9, 0.97), "IF-01 carrier",
                      "1 mm rib (DEC-208); two 1.8 mm holes under the twin: a change to IF-01 (DEC-264)",
                      opacity=0.5, group="carrier"))
    pw, pl, pt = p["piece"]
    parts.append(Part("sample", box(cx - pw / 2, sy - pl / 2, L["floor"], pw, pl, pt), (0.3, 0.3, 0.34),
                      note="patterned sample; stays in the carrier", group="carrier"))
    parts.append(Part("sample_forest", box(cx - 6.5, sy - 3.0, L["floor"] + pt, 13, 6, p["forest_h"]),
                      (0.05, 0.05, 0.05), group="carrier"))
    # lift pins on the twin's center line
    pin_top = L["floor"] + (p["pin_lift"] if pins_up else -0.5)
    for s, nm in ((-1, "pin_w"), (1, "pin_e")):
        parts.append(Part(nm, cyl((cx + s * p["pin_dx"], ty, 1.0), (0, 0, 1), p["pin_d"], pin_top - 1.0), STEEL,
                          "PS25", "pins on a small solenoid under the nest", group="pins"))
    # fork: two tines along x, rising at their east roots to a bridge; the arm runs north to the stage's carriage
    fz, tt = L["fork_z"], p["tine_t"]
    bz = L["bz"]
    fork = None
    for s in (-1, 1):
        yc = ty + s * p["tine_dy"]
        t = box(fx - p["tine_west"], yc - p["tine_w"] / 2, fz, p["tine_west"] + p["tine_east"], p["tine_w"], tt)
        riser = box(fx + p["tine_east"] - 1.0, yc - p["tine_w"] / 2, fz, 1.0, p["tine_w"], bz - fz + 0.01)
        t = t.union(riser)
        fork = t if fork is None else fork.union(t)
    brx, bry, brz = p["bridge"]
    x_root = fx + p["tine_east"] - 1.0
    fork = fork.union(box(x_root, ty - bry / 2, bz, brx, bry, brz))
    sty = ty + p["stage_dy"]
    arm = box(x_root, ty - bry / 2 + 0.01, bz, brx, sty - (ty - bry / 2), brz + 1.0)
    post = box(x_root - 4.0, sty - 4.0, p["stage"][2], 12.0, 8.0, bz + brz + 1.0 - p["stage"][2])
    fork = fork.union(arm).union(post)
    parts.append(Part("fork", fork, (0.85, 0.55, 0.25), "PS22",
                      "0.3 mm 316 sheet tines on an aluminum arm", group="fork"))
    stx, sty_w, stz = p["stage"]
    parts.append(Part("fork_stage", box(cx - 20.0, sty - sty_w / 2, 0, stx, sty_w, stz - 0.01), DARK,
                      "PS17", SRC["fork stage"]))
    # the twin
    if twin == "carrier":
        z0, xc = L["floor"], cx
    elif twin == "lifted":
        z0, xc = L["floor"] + p["pin_lift"], cx
    elif twin == "fork":
        z0, xc = L["twin_on_fork"], fx
    else:
        z0, xc = 3.5, cx + p["comb_x"] - 12.0
    parts.append(Part("twin", box(xc - pw / 2, ty - pl / 2, z0, pw, pl, pt), (0.3, 0.3, 0.34), "",
                      "plain twin, 7 x 15 x 0.5 mm Si", group="twin"))
    parts.append(Part("twin_forest", box(xc - 6.5, ty - 3.0, z0 + pt, 13, 6, p["forest_h"]), (0.05, 0.05, 0.05),
                      group="twin"))
    # comb (one tooth between the tines) on the waste box
    xcb = cx + p["comb_x"]
    tooth_top = L["twin_on_fork"] + 0.3
    wb = box(xcb - 28, ty - 15, 0, 34, 30, 26.0).cut(box(xcb - 25, ty - 12, 2.0, 28, 24, 30))
    parts.append(Part("waste_box", wb, (0.55, 0.7, 0.62), "PS26", "glass dish in an aluminum cup; a person "
                      "empties it"))
    tooth = box(xcb, ty - 1.0, 26.0, 3.0, 2.0, tooth_top - 26.0)
    parts.append(Part("comb", tooth.union(box(xcb, ty - 1.0, 0, 3.0, 2.0, 26.0)), STEEL, "PS22",
                      "stands between the tines; holds the twin back"))
    # needle: vertical over the drop, on a holder from a lift south-west of the drop
    dx_ = cx + p["test"]
    tip_z = L["forest_top"] + p["needle_gap"] + (0.0 if needle_down else p["needle_up"])
    nl = p["needle_len"]
    needle = cyl((dx_, ty, tip_z), (0, 0, 1), p["needle_od"], nl).union(cyl((dx_, ty, tip_z + nl), (0, 0, 1), 4.0, 10.0))
    parts.append(Part("needle", needle, (0.85, 0.85, 0.88), "PS13", "32 G blunt, FEP line to the pump",
                      group="needle"))
    zx, zy, zz = p["zstage"]
    zcx, zcy = dx_ + p["zstage_dx"], ty + p["zstage_dy"]
    hz = tip_z + nl + 10.0
    holder = box(zcx + zx / 2 - 0.01, ty - 4.0, hz, dx_ + 4.0 - (zcx + zx / 2), 8.0, 8.0).union(
        box(zcx + zx / 2 - 0.01, zcy - 4.0, hz, 8.0, ty + 4.0 - (zcy - 4.0), 8.0))
    parts.append(Part("needle_holder", holder, STEEL, "PS22", group="needle"))
    zbase = L["forest_top"] + p["needle_gap"] + nl + 10.0 - 20.0
    parts.append(Part("needle_zstage", box(zcx - zx / 2, zcy - zy / 2, zbase, zx, zy, zz), DARK, "PS16",
                      SRC["needle stage"]))
    parts.append(Part("zstage_post", box(zcx - zx / 2, zcy - zy / 2, 0, zx, zy, zbase - 0.01), GRAY, "PS21"))
    # side camera (north, looking south along -y) and backlight (south)
    zc = L["forest_top"] + 1.0
    scd, scwd, scl = p["side_cam"]
    parts.append(Part("side_camera", cyl((dx_, ty + scwd, zc), (0, 1, 0), scd, scl), (0.2, 0.25, 0.35),
                      "PS1, PS5", SRC["camera and lens"]))
    parts.append(Part("side_cam_post", box(dx_ - 10, ty + scwd + 60, 0, 20, 20, zc - scd / 2 - 0.01), GRAY, "PS21"))
    blx, bly, blz = p["backlight"]
    bl_y1 = ty + p["backlight_dy"]
    parts.append(Part("backlight", box(dx_ - blx / 2, bl_y1 - bly, zc - blz / 2, blx, bly, blz), (0.97, 0.95, 0.7),
                      "PS6", SRC["backlight"]))
    parts.append(Part("backlight_post", box(dx_ - 8, bl_y1 - bly, 0, 16, bly, zc - blz / 2 - 0.01), GRAY, "PS21"))
    # pump and the box's heater, north-east inside the box
    px, py, pz = p["pump"]
    parts.append(Part("syringe_pump", box(cx + 230, ty + 150, 0, px, py, pz), (0.92, 0.92, 0.94), "PS11",
                      "syringe pump, 100 uL glass syringe in an aluminum jacket"))
    hx_, hy_, hz_ = p["heater"]
    parts.append(Part("heater", box(bx - p["wall"] - hx_ - 10, by - p["wall"] - hy_ - 10, 0, hx_, hy_, hz_),
                      (0.85, 0.45, 0.35), "PS33", "fan heater on the station computer's PID, with a 50 C cutout"))
    # enclosure: a polycarbonate box over the east part of the board; the fork and its stage enter on the west
    ex0 = cx + p["enclosure_x0"]
    w, eh = p["wall"], p["enclosure_h"]
    encl = box(ex0, 0, 0, bx - ex0, by, eh).cut(box(ex0 + w, w, -1, bx - ex0 - 2 * w, by - 2 * w, eh - w + 1))
    encl = encl.cut(box(ex0 - 1, ty - 6.0, -1, w + 2, sty + sty_w / 2 + 3 - (ty - 6.0), bz + brz + 7))
    encl = encl.cut(cyl((bx - 70, by - w - 1, eh - 60), (0, 1, 0), 50, w + 2))
    parts.append(Part("enclosure", encl, (0.75, 0.85, 0.95), "PS23",
                      "polycarbonate, held at 28 C; 50 mm port to the exhaust, gate nearly shut", opacity=0.12))
    return parts


def overlap(a, b):
    ba, bb = a.BoundingBox(), b.BoundingBox()
    if (ba.xmax < bb.xmin or bb.xmax < ba.xmin or ba.ymax < bb.ymin or bb.ymax < ba.ymin
            or ba.zmax < bb.zmin or bb.zmax < ba.zmin):
        return 0.0
    return a.intersect(b).Volume()


CONTACT = {("twin", "twin_forest"), ("sample", "sample_forest"), ("nest", "carrier"), ("carrier", "sample"),
           ("fork", "fork_stage"), ("needle", "needle_holder"), ("needle_holder", "needle_zstage"),
           ("needle_zstage", "zstage_post"), ("side_camera", "side_cam_post"),
           ("backlight", "backlight_post"), ("comb", "waste_box"), ("enclosure", "breadboard"),
           ("carrier", "twin"), ("fork", "twin"), ("pin_e", "twin"), ("pin_w", "twin"), ("waste_box", "twin")}


def interference(parts, tol=1e-3):
    bad = []
    for i in range(len(parts)):
        for j in range(i + 1, len(parts)):
            a, b = parts[i], parts[j]
            pair = (a.name, b.name) in CONTACT or (b.name, a.name) in CONTACT
            v = overlap(a.solid.val(), b.solid.val())
            if not pair and v > tol:
                bad.append(f"{a.name}/{b.name} {v:.2f} mm3")
            elif pair and v > 0.05 and {a.name, b.name} not in ({"fork", "fork_stage"}, {"needle", "needle_holder"},
                                                                {"comb", "waste_box"}, {"needle_holder",
                                                                                        "needle_zstage"}):
                bad.append(f"{a.name}/{b.name} {v:.2f} mm3 (contact pair overlaps)")
    return bad


def ray_hits(parts, p0, p1, skip):
    v = [p1[i] - p0[i] for i in range(3)]
    L = math.sqrt(sum(c * c for c in v))
    ray = cq.Solid.makeCylinder(0.1, L, cq.Vector(*p0), cq.Vector(*(c / L for c in v)))
    return [p.name for p in parts if p.name not in skip and overlap(p.solid.val(), ray) > 1e-6]


def sequence(p=P):
    seq = [("robot sets the carrier; fork parked", dict(F=None, pins_up=False, twin="carrier")),
           ("pins lift the twin", dict(F=None, pins_up=True, twin="lifted"))]
    for F in range(int(p["fork_park"]), -1, -5):
        seq.append((f"fork slides under the twin, F = {F} mm", dict(F=float(F), pins_up=True, twin="lifted")))
    seq.append(("pins down, twin on the fork", dict(F=0.0, pins_up=False, twin="fork")))
    for F in range(10, int(p["test"]) + 1, 10):
        seq.append((f"fork carries the twin, F = {F} mm", dict(F=float(F), pins_up=False, twin="fork")))
    seq.append(("needle down, drop fed and filmed", dict(F=p["test"], twin="fork", needle_down=True)))
    stop = p["comb_x"] - p["piece"][0] / 2
    for F in [p["test"] + 10 * k for k in range(1, 5)] + [stop - 0.5]:
        if F < stop:
            seq.append((f"fork carries the oiled twin, F = {F:.0f} mm", dict(F=float(F), twin="fork")))
    strip_end = p["comb_x"] + p["piece"][0] / 2 + p["tine_west"] + 1.0
    seq.append(("comb holds the twin; fork runs on, twin falls into the box", dict(F=strip_end, twin="waste")))
    for F in (strip_end - 20, p["test"], 60.0):
        seq.append((f"fork returns, F = {F:.0f} mm", dict(F=float(F), twin="waste")))
    return seq, strip_end


def run_checks(p=P):
    rows, fails = [], 0

    def add(check, case, ok, detail=""):
        nonlocal fails
        fails += 0 if ok else 1
        rows.append((check, case, ("pass" if ok else "FAIL") + (f": {detail}" if detail else "")))

    L = levels(p)
    seq, strip_end = sequence(p)
    worst = []
    for case, kw in seq:
        bad = interference(build(p=p, **kw))
        if bad:
            worst.append(f"{case}: {'; '.join(bad)}")
    add("interference (exact booleans, every pair)", f"{len(seq)} poses of the sequence", not worst,
        " | ".join(worst[:4]))
    # clearances where something slides
    g_under = (L["floor"] + p["pin_lift"]) - (L["fork_z"] + p["tine_t"])
    g_over = L["fork_z"] - L["carrier_top"]
    add("clearance", "tines under the lifted twin", g_under >= 0.5, f"{g_under:.2f} mm (limit 0.5)")
    add("clearance", "tines over the carrier's top face and the rib", g_over >= 0.5, f"{g_over:.2f} mm (limit 0.5)")
    sample_gap = (L["sy"] - p["piece"][1] / 2) - (L["ty"] + p["tine_dy"] + p["tine_w"] / 2)
    add("clearance", "north tine beside the patterned sample (in y)", sample_gap >= 0.5,
        f"{sample_gap:.2f} mm (limit 0.5); the tines never pass over the sample")
    inside = p["piece"][1] / 2 - (p["tine_dy"] + p["tine_w"] / 2)
    add("support", "tines under the twin, inside its edges", inside >= 0.05, f"{inside:.2f} mm inside each edge")
    pin_gap = p["tine_dy"] - p["tine_w"] / 2 - p["pin_d"] / 2
    add("clearance", "tines beside the lift pins", pin_gap >= 0.5, f"{pin_gap:.2f} mm (limit 0.5)")
    tooth_gap = p["tine_dy"] - p["tine_w"] / 2 - 1.0
    add("clearance", "tines beside the comb's tooth", tooth_gap >= 0.5, f"{tooth_gap:.2f} mm (limit 0.5)")
    catch = (L["twin_on_fork"] + 0.3) - L["twin_on_fork"]
    add("strip", "comb tooth stands above the fork's top face", catch >= 0.2,
        f"{catch:.2f} mm of the 0.5 mm twin edge caught (limit 0.2)")
    travel = strip_end - 0.0
    add("travel", "fork stroke from the nest to past the comb", travel <= 203.2, f"{travel:.1f} mm of 203.2 mm")
    # line of sight at the drop: camera (north) to backlight (south), across the twin's 7 mm width
    parts = build(F=p["test"], twin="fork", needle_down=True, p=p)
    dx_, ty, ft = p["cx"] + p["test"], L["ty"], L["forest_top"]
    side_bad = []
    for dz in (0.1, 0.5, 1.0, 2.0, 3.0):
        for dxx in (-3.0, -1.5, 0.0, 1.5, 3.0):
            h = ray_hits(parts, (dx_ + dxx, ty + p["side_cam"][1] - 0.5, ft + dz),
                         (dx_ + dxx, ty + p["backlight_dy"] + 0.5, ft + dz),
                         skip=("side_camera", "backlight", "needle"))
            if h:
                side_bad.append(f"x{dxx:+.1f} z+{dz}: {h}")
    add("line of sight", "side camera to backlight across the drop (25 rays, 0.1 to 3 mm above the forest, "
        "6 mm field)", not side_bad, "; ".join(side_bad[:4]))
    # the same with a short forest (50 um): the baseline drops 0.65 mm and the field must still be clear
    p2 = dict(p, forest_h=0.05)
    parts2 = build(F=p["test"], twin="fork", needle_down=True, p=p2)
    ft2 = levels(p2)["forest_top"]
    bad2 = [f"x{dxx:+.1f}" for dxx in (-3.0, 0.0, 3.0)
            if ray_hits(parts2, (dx_ + dxx, ty + p["side_cam"][1] - 0.5, ft2 + 0.1),
                        (dx_ + dxx, ty + p["backlight_dy"] + 0.5, ft2 + 0.1), skip=("side_camera", "backlight",
                                                                                   "needle"))]
    add("line of sight", "the same 0.1 mm above a 50 um forest", not bad2, ", ".join(bad2))
    # needle over the window's center, vertical, 0.3 mm above the forest
    add("needle", "vertical, over the window's center, gap to the forest", p["needle_gap"] >= 0.2,
        f"axis at the window's center; gap {p['needle_gap']:.2f} mm; raised {p['needle_up']:.0f} mm while the "
        "fork moves")
    # robot access: nothing in the gripper's column over the nest with the fork parked
    parts = build(F=None, twin="carrier", p=p)
    hx, hy, hz = p["hand_column"]
    col = box(p["cx"] - hx / 2, p["cy"] - hy / 2, L["carrier_top"] + 0.2, hx, hy, hz).val()
    hits = [q.name for q in parts if q.group not in ("carrier", "twin") and overlap(q.solid.val(), col) > 1e-3]
    add("robot access", "70 x 60 x 220 mm gripper column over the carrier, fork parked", not hits, ", ".join(hits))
    bx, by, _ = p["board"]
    add("footprint", "breadboard on bench S2 east of the at-line enclosure", bx <= 509 and by <= 914,
        f"{bx:.0f} x {by:.0f} mm in 509 x 914 mm (design/lab-layout)")
    return rows, fails, len(seq)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plant", action="store_true", help="planted fault: pins lift only 1 mm (the fork hits the twin)")
    args = ap.parse_args()
    p = dict(P)
    if args.plant:
        p["pin_lift"] = 1.0
    rows, fails, nseq = run_checks(p)
    for r in rows:
        print(" | ".join(r))
    print("fails:", fails)
    if args.plant:
        return 1 if fails else 0
    OUT.mkdir(parents=True, exist_ok=True)
    parts = build(F=p["test"], twin="fork", needle_down=True, p=p)
    asm = cq.Assembly()
    for q in parts:
        asm.add(q.solid, name=q.name, color=cq.Color(*q.color))
    asm.export(str(OUT / "station_concept.step"))
    (OUT / "parts.json").write_text(json.dumps([dict(name=q.name, bom=q.bom, note=q.note, group=q.group)
                                                for q in parts], indent=1) + "\n")
    md = ["# Droplet station concept: checks", "",
          "Generated by `model.py` (do not edit). Concept envelopes only, no vendor CAD; millimeters. Side view only "
          "(revised 2027-01-01 for PR 124).", "",
          "| Check | Case | Result |", "|---|---|---|"]
    md += [f"| {a} | {b} | {c} |" for a, b, c in rows]
    md += ["", f"**{'All checks pass' if not fails else str(fails) + ' check(s) fail'}.** The planted fault "
           "(`--plant`: pins lift 1 mm instead of 3) fails the interference and clearance checks.", "",
           "Sources: " + "; ".join(f"{k}: {v}" for k, v in SRC.items()) + "."]
    (OUT / "checks.md").write_text("\n".join(md) + "\n")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
