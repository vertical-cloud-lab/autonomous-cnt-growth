#!/usr/bin/env python3
"""Mechanical-testing module, revision B: built from the vendor part library (cad/library/) with real
joints (CadQuery). Every dimension is in millimeters.

    python model.py --out /tmp/mech-cad              build, export STEP, run the checks
    xvfb-run -a -s "-screen 0 1920x1080x24" python model.py --out out --render
                                                     also write stills and an animation (MP4, GIF)
    python model.py --cad vendor                     use every cached vendor STEP (cad/vendor-cache/)
    python model.py --out /tmp/x --fault narrow-sheath    plant a fault: the checks must fail (also long-cell,
                                                     low-pressure, short-reach, fat-nose, short-bolt, tc-bend)
    python model.py --out /tmp/x --qf50x cad         the reducers at Lesker's 3D-model length (checks only; fails as
                                                     drawn: the 3.30 mm shorter hub's lug meets its shaft screws)

What is mine and what is context: the reactor tube, furnace and end cap (with its KF40 port) are
PLACEHOLDERS for the growth child's reactor; they are drawn only so the probe has something to mount
on. Every bought part comes from cad/library/<vendor>/<part>/ (see LIBRARY.md): our reconstruction
from the maker's drawing by default (--cad own, so every machine gets the same answer), or the maker's
STEP from the gitignored cache (--cad vendor). Custom parts (brackets, the cell hub and plate, the push
pad, the pushrod, tips, carriers) are drawn here; their BOM lines are machining or glasswork.

In-situ probe (x along the reactor axis, +x outward): the end cap's KF40 port, a QF50XQF40 reducer, a
KF50 tee (QF50-200-T) that houses the 1 N GSO-100 load cell (its 34 mm length reaches into the tee's
branch), a second reducer and the PHTL-K40-1 bellows push-pull feedthrough, pushed by a DRV225 against
a 1986K22 return spring; the branch carries a reducer and the 9D-K40 electrical feedthrough with the
PEEK 9D cable inside and the air cable outside. Every KF joint is a centering ring with its O-ring and
a hinged clamp. The quartz pushrod runs from the cell's overload cartridge through the reference sheath
to the alumina flat punch over the forest; the KMQIN-062U-24 thermocouple runs beside it, bent at 5 x its
diameter, and its plug mates an SMPW-K-F jack in the tee whose leads run to the PEEK cable's ribbon. Both
GSO-100 cells take load on the inner block's face inside the U-notch, through a 5 mm nose on the overload
cartridge (in situ) and on the punch holder (at line); each is bolted down by a 6-32 x 3/4 in. cap screw
seated on the counterbore floor.

At-line station (local frame on the MB3060/M breadboard's top, placed by atline_at): column, MTS25/M-Z8
vertical stage, arm, PAS005 piezo, GSO-100 cell on its bracket, punch holder and alumina punch, flag
and HL-G103-S-J displacement sensor; the specimen on a KB25/M kinematic base on a riser; the 63-729
telecentric lens on the CS165MU/M camera (SM1A10Z), the M530L4 LED with the SM2F32-A collimator
opposite; four AV4/M feet.

Checks (exit 1 on any failure): exact pairwise interference in the retracted, loaded and transfer
configurations (thread engagement of a screw in its tapped part and the intended punch contacts are
the only allowed overlaps), the moving probe clear of the tee and reducers over the actuator's whole
reach, KF clamps bearing on both flanges, the reference sheath and cup clearances, the load cell's
distance from the heated length, the bellows pressure load, the return spring preload, the stroke,
lines of sight (reed readout, camera, backlight, displacement sensor and its range), the lens's object
plane on the forest, the thermocouple's bends (library bent_route and check_route at 5 x D, first bend
>= 10 mm from the junction) and tip, its mated jack and leads, the load noses (GSO-100 LOAD_NOSE_MAX_D_MM and
LOAD_NOSE_MIN_LEN_MM, clear of the housing), the bolt-down screws' thread engagement, tool access for the
screws fastened in place, and the robot corridor.
"""
from __future__ import annotations

import argparse
import itertools
import math
import subprocess
import sys
from dataclasses import asdict, dataclass
from importlib import metadata
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import library as L  # noqa: E402
from library import Pose  # noqa: E402

IN = 25.4
LESKER, AG, TT, TH = "kurt-j-lesker", "accu-glass", "transducer-techniques", "thorlabs"


@dataclass
class Params:
    # Reactor context: placeholders for the growth child's reactor (design/growth/), not this module's.
    tube_od: float = 50.8        # placeholder: 2 in. fused quartz tube
    tube_wall: float = 2.5       # placeholder
    tube_len: float = 900.0      # placeholder
    furnace_len: float = 450.0   # placeholder: heated length of a clamshell furnace
    furnace_w: float = 250.0     # placeholder
    furnace_bore: float = 60.0   # placeholder
    sight_hole_d: float = 12.0   # placeholder: a view port over the reeds (in-situ child's port)
    sight_hole_x: float = -40.0  # agent-proposed: over the reed tips
    cap_od: float = 80.0         # placeholder end cap
    cap_len: float = 35.0        # placeholder
    cap_recess: float = 17.0     # placeholder
    cap_bore: float = 34.8       # KF40 on 1 1/2 in. tube (0.065 in. wall)
    cap_port_len: float = 10.0   # placeholder: the cap's KF40 port face this far beyond the cap
    # In-situ probe (this module).
    cell_reach: float = 11.6     # agent-proposed: cell mount face past the tee center at stroke 0 (centers the travel in the KF50 branch)
    stroke_ret: float = 5.0      # agent-proposed working start: tip tip_gap above the forest (PHTL stroke, 0..25.4)
    drv_contact_ext: float = 17.0  # agent-proposed: DRV225 extension at which its ball meets the push pad (stroke 0); leaves 13.5 mm of reach, all the KF50 branch allows
    drv_ext_max: float = 30.5    # DRV225 drawing: tip 5.5 to 30.5 mm ahead of the front face
    bellows_axial_max_N: float = 22.2   # Accu-Glass PHTL-K40-1: 5 lb axial load (parts lookup 2026-12-09)
    min_reactor_kPa: float = 80.0       # agent-proposed: probe rated for near-atmospheric growth only
    ambient_kPa: float = 86.0           # Provo, about 1400 m (typical barometric pressure)
    spring_free: float = 2.656 * IN     # McMaster 1986K22 (search listing 2026-12-10): free length
    spring_solid: float = 1.183 * IN    # McMaster 1986K22: compressed (solid) length
    spring_rate: float = 4.7 * 4.448 / IN   # McMaster 1986K22: 4.7 lb/in (listing; confirm on the page)
    spring_od: float = 0.625 * IN
    spring_id: float = 0.517 * IN
    spring_seat: float = 14.8    # agent-proposed: push pad boss length, sets the preload
    min_preload_margin_N: float = 3.0   # agent-proposed: spring force beyond the pressure load at stroke 0
    sheath_od: float = 14.0      # agent-proposed fused quartz tube 14/10 mm (reference sheath)
    sheath_id: float = 10.0      # agent-proposed
    cup_od: float = 24.0         # agent-proposed sample cup at the sheath's hot end
    cup_id: float = 20.0         # agent-proposed
    cup_len: float = 34.0        # agent-proposed
    cup_bottom_x: float = -14.0  # agent-proposed: cup bottom just upstream of the hot-zone center
    pushrod_d: float = 6.0       # fused quartz rod (BOM M24), custom length
    tip_d: float = 1.0           # REQ-504: 1 mm flat punch, ground on the 5/64 in. alumina rod (M25)
    tip_len: float = 1.5         # agent-proposed
    shank_d: float = 0.078 * IN  # McMaster 8446K22: 5/64 in. alumina rod
    shank_out: float = 2.0       # agent-proposed exposed shank between the punch and the rod
    shank_in: float = 4.5        # agent-proposed: cemented into a 2 mm hole in the rod's end
    cart_d: float = 9.5          # BOM M42: overload cartridge OD under 10 mm
    cart_len: float = 24.0       # agent-proposed
    cart_socket: float = 10.0    # agent-proposed: rod socket depth
    # The GSO cells take load only on the inner block's face (load_seat_top), 2.29 mm inside the housing's top
    # face, through a 6.35 mm U-notch (transducer-techniques/GSO-100). The cartridge (in situ) and the punch
    # holder (at line) bear on it with a nose:
    load_nose_d: float = 5.0     # agent-proposed: <= GSO-100 LOAD_NOSE_MAX_D_MM (5.24), so it clears the notch
    load_nose_len: float = 3.0   # agent-proposed: >= LOAD_NOSE_MIN_LEN_MM (2.29) + min_nose_clear: shoulder 0.71 mm off the housing
    min_nose_clear: float = 0.25  # GSO-100 build.py: 0.25 mm radial clearance in the notch; also the shoulder's gap
    cell_screw: str = "92196A151"  # 6-32 x 3/4 in. SHCS through the GSO's counterbored bolt-down hole (fault short-bolt: 1/2 in.)
    min_engage_d: float = 1.5    # agent-applied rule (as design/in-situ): thread engagement >= 1.5 x the screw diameter
    spider_x: float = 400.0      # agent-proposed: sheath mount inside the cold end
    shield_x: float = 300.0      # agent-proposed: radiation shield between hot zone and load cell
    substrate: float = 8.0       # agent-proposed: 8 mm square silicon chip
    substrate_t: float = 0.5     # silicon wafer thickness
    forest_side: float = 4.0     # agent-proposed patterned catalyst square
    forest_h: float = 1.0        # agent-proposed forest height drawn
    tip_gap: float = 0.3         # agent-proposed retracted gap above the forest
    indent: float = 0.3          # agent-proposed indentation depth in the loaded configuration
    tc_y: float = 12.8           # agent-proposed: thermocouple run beside the sheath and cup
    tc_y2: float = 16.0          # agent-proposed: thermocouple run inside the tee, clear of the moving hub
    tc_tip: tuple = (-4.0, 4.0)  # agent-proposed (x, y): junction beside the forest, through the cup's window
    tc_leg_dx: float = 15.0      # agent-proposed: the first leg runs out through the cup's window diagonally, 15 mm along
                                 # x, so the first bend is a 30 deg turn well away from the junction (0 = the old square leg)
    tc_bend_d: float = 5.0       # bend radius in sheath diameters: WIKA's minimum for sheathed thermocouples (KMQIN part.yaml S7)
    tc_tip_clear: float = 10.0   # KMQIN hand-off: the first bend starts >= 10 mm from the junction (18 mm leg for a square bend)
    tc_lead_d: float = 2.0       # agent-proposed: the SMPW-K-F jack's two leads as one 2 mm bundle (M26b)
    tc_lead_z: float = 16.0      # agent-proposed: the leads' run over the moving cell (its top at z 11.5) and down the branch
    tc_lead_run_y: float = 8.0   # agent-proposed: ... at this y over the hub, 4.8 mm inside the tee's 47.5 mm bore
    tc_lead_y: float = -56.0     # agent-proposed: the leads drop toward the PEEK ribbon's end below the cell's cable stub (y -56.1)
    tc_lead_bend_r: float = 4.0  # agent-proposed: bend radius of the lead bundle (2 x its diameter)
    qf50x_cad_true: bool = False  # QF50XQF40 at Lesker's 3D-model length 39.878 (CAD_TRUE) instead of the drawing's 43.18:
                                  # each reducer 3.30 shorter. As drawn this fails: the hub, cut 3.30 shorter, puts its
                                  # lug on its shaft screws; keeping the hub instead puts the cell on the branch wall at
                                  # full stroke. So measure the reducers before the hub is machined (report, M5)
    reed_len: float = 15.0       # sizing.py: 15 mm reed
    reed_w: float = 4.0          # agent-proposed
    reed_t_draw: float = 0.1     # drawn thicker than the real 0.025 mm foil so it shows
    reed_patch: float = 5.0      # agent-proposed forest patch near the active reed's root
    reed_sensor_gap: float = 40.0  # agent-proposed: sensor face above the furnace top
    min_rod_clearance: float = 1.0     # agent-proposed: quartz rod must not rub the sheath
    min_cup_wall_clearance: float = 5.0  # agent-proposed: gas flow and expansion around the cup
    min_cell_from_hot: float = 150.0   # agent-proposed: load cell this far outside the heated length
    min_bore_margin: float = 2.5       # agent-proposed: moving probe parts clear the tee and reducers by this much
    min_wall_clear: float = 1.0        # agent-proposed: the thermocouple jack and leads clear the tee and reducer walls
    # At-line station (this module). Local origin: MB3060/M top face, center; placed by atline_at.
    x_spec: float = -87.5        # a tap of the breadboard (i = 8): the load axis and the lens's object point
    y_spec: float = -37.5        # a tap (j = 4)
    opt_z: float = 60.0          # agent-proposed: optical axis (forest mid-height) above the breadboard
    carrier_d: float = 25.4      # agent-proposed specimen carrier disc on a KB25/M (BOM M16)
    carrier_t: float = 5.0       # agent-proposed
    pillar: float = 1.5          # agent-proposed at-line forest pillar side (patterned catalyst)
    pillar_h: float = 1.0        # agent-proposed
    punch_d: float = 0.078 * IN  # REQ-504: 2 mm flat punch; McMaster 8446K22 5/64 in. alumina rod (1.98 mm)
    punch_out: float = 6.0       # agent-proposed exposed punch length
    atline_gap: float = 2.0      # agent-proposed retracted gap
    atline_squash: float = 0.5   # agent-proposed compression in the loaded configuration
    atline_park: float = 10.0    # agent-proposed: punch raised this much before a robot transfer
    stage_mid: float = 12.5      # MTS25/M-Z8 travel at the retracted configuration (0..25)
    laser_range: tuple = (26.0, 34.0)  # HL-G103-S-J: 30 +- 4 mm (datasheet)
    flag_dx: float = -25.0       # agent-proposed: flag and laser beam this far from the load axis in x
    lens_obj_tol: float = 0.95   # 63-729: half its 1.9 mm depth of field
    backlight_gap: float = 55.0  # agent-proposed: collimator output face to the forest
    robot_lift: float = 3.0      # agent-proposed lift before the carrier slides out
    robot_reach: float = 160.0   # agent-proposed slide-out distance toward the robot
    atline_at: tuple = (250.0, -430.0, -150.0)  # agent-proposed placement beside the reactor end
    # Legacy names the integration pass reads (design/integrated/check_interfaces.py)
    base: float = 600.0          # MB3060/M length (x); 300 wide
    base_t: float = 12.7         # MB3060/M


DENSITY = {"fused quartz": 2.2, "stainless 304": 8.0, "stainless 18-8": 8.0, "silicon": 2.33,
           "aluminum 6061": 2.7, "alumina": 3.9, "CNT forest": 0.03, "Inconel 600": 8.47, "PEEK": 1.3}
TRANSPARENT = {"reactor_tube"}   # light passes through quartz for the line-of-sight checks
# Pairs that touch or overlap on purpose: (a, b) -> configurations where allowed ("*" = all).
ALLOWED = {
    frozenset(("probe_tip", "forest_insitu")): {"loaded"},
    frozenset(("atline_punch", "forest_atline")): {"loaded"},
    # the collimator's SM1 external thread runs into the LED's SM1 internal thread (drawn at the bore)
    frozenset(("atline_collimator", "atline_backlight")): {"*"},
    # the lens's C-mount thread runs into the SM1A10Z's internal C-mount thread (drawn at the bore)
    frozenset(("atline_lens", "atline_camera")): {"*"},
    # the KB25/M's 3 balls rest on its dowel pins (the maker's design; drawn touching)
    frozenset(("kinematic_base", "specimen_carrier")): {"*"},
    # the stage's own moving carriage modeled in one solid with the base (MTS25/M-Z8 library part)
}
RECESS_9D = 1.9         # the PEEK D's face sits 1.9 mm into the 9D's 2.0 mm pin recess
RIBBON = 40.0           # mm of the PEEK cable's ribbon drawn (the rest of its 19 in. is coiled in the branch)
# Joints the last build placed, for the checks: each GSO cell's pose, its load nose and its bolt-down screw.
SEATS: dict = {}
_TC_PARTS: dict = {}


def tc_bend_r(p: Params) -> float:
    return p.tc_bend_d * L.module("omega", "KMQIN-062U-24").SHEATH_D


def tc_parts(p: Params) -> dict:
    """The thermocouple's named solids on its route (sheath, plug, pins, mated SMPW-K-F jack), from the library
    part's own parts(), cached per route."""
    route, r = tc_route(p), tc_bend_r(p)
    key = (route, round(r, 6))
    if key not in _TC_PARTS:
        _TC_PARTS[key] = L.module("omega", "KMQIN-062U-24").parts(path=list(route), bend_r=r)
    return _TC_PARTS[key]


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cyl_x(r, x0, x1, y=0.0, z=0.0):
    return cq.Workplane("YZ").circle(r).extrude(x1 - x0).translate((x0, y, z))


def cyl_z(r, z0, z1, x=0.0, y=0.0):
    return cq.Workplane("XY").circle(r).extrude(z1 - z0).translate((x, y, z0))


def cyl_y(r, y0, y1, x=0.0, z=0.0):
    return cq.Workplane("XY").circle(r).extrude(y1 - y0).rotate((0, 0, 0), (1, 0, 0), -90).translate((x, y0, z))


def tube_x(ro, ri, x0, x1):
    return cyl_x(ro, x0, x1).cut(cyl_x(ri, x0 - 1, x1 + 1))


def part(shape, material, color, bom, group, opacity=1.0, moves=None, explode=(0, 0, 0), threads_into=None,
         source=None):
    return dict(shape=shape, material=material, color=color, bom=bom, group=group, opacity=opacity,
                moves=moves, explode=explode, threads_into=threads_into, source=source)


def lib(vendor, pn, pose, **kw):
    """A library part posed in the model frame, and its source tag (vendor/pn)."""
    return pose.apply(L.part(vendor, pn, **kw))


# axis-aligned poses that send a part's local +z along a model axis
TO = {"+z": [], "-z": [((1, 0, 0), 180)], "+x": [((0, 1, 0), 90)], "-x": [((0, 1, 0), -90)],
      "+y": [((1, 0, 0), -90)], "-y": [((1, 0, 0), 90)]}

SCREW_LIB = {"92196A146": "mcmaster-carr", "92196A148": "mcmaster-carr", "92196A151": "mcmaster-carr",
             "91292A113": "mcmaster-carr", "SH4MS06": TH, "SH4MS10": TH, "SH4MS16": TH, "SH4MS40": TH,
             "SH4MS30": TH, "SH6MS16": TH, "SH6MS20": TH, "SH6MS10": TH}


def screw(pn, at, axis, into, bom, group, moves=None, color="#6b6f73"):
    """A socket head cap screw from the library: bearing face under the head at `at`, shank along `axis`."""
    s = lib(SCREW_LIB[pn], pn, Pose(rot=TO[axis], at=at))
    return part(s, "stainless 18-8", color, bom, group, moves=moves, threads_into=into, source=f"{SCREW_LIB[pn]}/{pn}")


# ---------------------------------------------------------------------------------------- layout
def qf50x_kw(p: Params) -> dict:
    """Build options for the three QF50XQF40 reducers: {} (the drawing's 43.18) or the library's CAD_TRUE."""
    return dict(L.module(LESKER, "QF50XQF40").CAD_TRUE) if p.qf50x_cad_true else {}


def chain(p: Params) -> dict:
    """Positions along the in-situ KF chain (x on the probe axis; the branch along -y)."""
    tee_a = L.datum(LESKER, "QF50-200-T", "face_run_pos")["origin"][2]          # 70.104
    r_draw = L.datum(LESKER, "QF50XQF40", "face_kf40")["origin"][2]           # 43.18 (drawing)
    r_len = qf50x_kw(p).get("length") or r_draw
    gap = 2 * L.datum(LESKER, "QF40-150-SRV", "face_b")["origin"][2]            # 4.0 (face to face)
    c = dict(tee_a=tee_a, r_len=r_len, gap=gap)
    c["x_in"] = p.tube_len / 2 - p.cap_recess + 2.0
    c["x_cap_out"] = c["x_in"] + p.cap_len
    c["x_port"] = c["x_cap_out"] + p.cap_port_len
    c["j1"] = c["x_port"] + gap / 2
    c["r1_kf40"] = c["x_port"] + gap
    c["r1_kf50"] = c["r1_kf40"] + r_len
    c["j2"] = c["r1_kf50"] + gap / 2
    c["xT"] = c["r1_kf50"] + gap + tee_a
    c["j3"] = c["xT"] + tee_a + gap / 2
    c["r2_kf50"] = c["xT"] + tee_a + gap
    c["r2_kf40"] = c["r2_kf50"] + r_len
    c["j4"] = c["r2_kf40"] + gap / 2
    c["xB"] = c["r2_kf40"] + gap                      # PHTL-K40-1 seal face (facing -x)
    c["yj5"] = -(tee_a + gap / 2)
    c["y_r3_kf50"] = -(tee_a + gap)
    c["y_r3_kf40"] = c["y_r3_kf50"] - r_len
    c["yj6"] = c["y_r3_kf40"] - gap / 2
    c["y9d"] = c["y_r3_kf40"] - gap                   # 9D-K40 seal face (facing +y)
    shaft_min = L.datum(AG, "112056", "shaft_end", stroke=0.0)["origin"][2]   # 91.44
    c["shaft_min"] = shaft_min
    c["xm0"] = c["xT"] + p.cell_reach                 # cell mount face at stroke 0
    c["la"] = (c["xB"] - shaft_min) - c["xm0"]        # shaft end to the cell's mount face
    c["s_max"] = p.drv_ext_max - p.drv_contact_ext    # the DRV225 can push no further than this
    return c


def forest_top_insitu(p: Params) -> float:
    floor = p.cup_bottom_x + 4.0
    return floor + 4.0 + p.substrate_t + p.forest_h


def stroke_of(p: Params, config: str) -> float:
    return {"loaded": p.stroke_ret + p.tip_gap + p.indent, "park": 0.0}.get(config, p.stroke_ret)


# ---------------------------------------------------------------------------------------- in-situ
def build_reactor(p: Params, c: dict) -> dict:
    parts = {}
    r_o, r_i = p.tube_od / 2, p.tube_od / 2 - p.tube_wall
    half = p.tube_len / 2
    parts["reactor_tube"] = part(tube_x(r_o, r_i, -half, half), "fused quartz", "#cfe8f3",
                                 "growth child (placeholder)", "context", opacity=0.25)
    fur = box(-p.furnace_len / 2, p.furnace_len / 2, -p.furnace_w / 2, p.furnace_w / 2,
              -p.furnace_w / 2, p.furnace_w / 2)
    fur = fur.cut(cyl_x(p.furnace_bore / 2, -p.furnace_len, p.furnace_len))
    fur = fur.cut(cyl_z(p.sight_hole_d / 2, 0, p.furnace_w, x=p.sight_hole_x))
    parts["reactor_furnace"] = part(fur, None, "#9a9a9a", "growth child (placeholder)", "context", opacity=0.18)
    x_in = c["x_in"]
    cap = cyl_x(p.cap_od / 2, x_in, c["x_cap_out"])
    cap = cap.cut(cyl_x(r_o + 0.3, x_in - 1, x_in + p.cap_recess))
    # the cap's KF40 port (placeholder): a 1 1/2 in. tube stub and a KF40 flange, seal face at x_port
    kf = L.module(LESKER, "QF50XQF40")      # reuse the library's ISO-KF flange profile
    flange = kf.kf.flange("KF40", bore=p.cap_bore, neck_r=19.05, neck_len=p.cap_port_len)
    cap = cap.union(Pose(rot=TO["+x"], at=(c["x_port"], 0, 0)).apply(flange))
    cap = cap.cut(cyl_x(p.cap_bore / 2, x_in, c["x_port"] + 1))
    parts["reactor_end_cap"] = part(cap, "stainless 304", "#b8c4ce", "growth child (placeholder)", "context")
    return parts


def kf_joint(name, size, at, axis, wing_up_rot, group="insitu"):
    """Centering ring (with its O-ring) and hinged clamp on a joint plane; wing nut turned by wing_up_rot."""
    ring_pn, clamp_pn = ("QF40-150-SRV", "QF40-150-C") if size == "KF40" else ("QF50-200-SRV", "QF50-200-C")
    rot = [((0, 0, 1), wing_up_rot)] + TO[axis]
    pose = Pose(rot=rot, at=at)
    m = L.module(LESKER, ring_pn)
    metal, oring = m.own_parts()
    out = {
        f"kf_ring_{name}": part(pose.apply(metal), "stainless 304", "#c0c8d0", f"{LESKER}/{ring_pn}", group,
                                source=f"{LESKER}/{ring_pn}"),
        f"kf_oring_{name}": part(pose.apply(oring), None, "#202020", f"{LESKER}/{ring_pn}", group,
                                 source=f"{LESKER}/{ring_pn}"),
        f"kf_clamp_{name}": part(lib(LESKER, clamp_pn, pose), "aluminum 6061", "#9fb3c8", f"{LESKER}/{clamp_pn}",
                                 group, source=f"{LESKER}/{clamp_pn}"),
    }
    return out


def build_insitu(p: Params, c: dict, config: str, fault: str | None = None) -> dict:
    parts: dict[str, dict] = {}
    s = stroke_of(p, config)
    xT, xB = c["xT"], c["xB"]
    # ---- static KF chain (outside the gas envelope's walls) ----
    # wing nuts up (+z) on the run joints, so a hand reaches them from above; branch joints wing nut +z too
    for name, size, at, axis in (("j1", "KF40", (c["j1"], 0, 0), "+x"), ("j2", "KF50", (c["j2"], 0, 0), "+x"),
                                 ("j3", "KF50", (c["j3"], 0, 0), "+x"), ("j4", "KF40", (c["j4"], 0, 0), "+x")):
        # the clamp's wing nut is on its local +y: a +90 turn about z, then the +x turn, puts it on +z
        parts.update(kf_joint(name, size, at, axis, 90.0))
    parts.update(kf_joint("j5", "KF50", (xT, c["yj5"], 0), "-y", 0.0))     # the -y turn sends local +y to +z
    parts.update(kf_joint("j6", "KF40", (xT, c["yj6"], 0), "-y", 0.0))
    parts["probe_reducer_reactor"] = part(lib(LESKER, "QF50XQF40", Pose(rot=TO["-x"], at=(c["r1_kf50"], 0, 0)), **qf50x_kw(p)),
                                          "stainless 304", "#b8c4ce", f"{LESKER}/QF50XQF40", "insitu",
                                          source=f"{LESKER}/QF50XQF40")
    parts["probe_kf_tee"] = part(lib(LESKER, "QF50-200-T", Pose(rot=TO["+x"], at=(xT, 0, 0))), "stainless 304",
                                 "#b8c4ce", f"{LESKER}/QF50-200-T", "insitu", source=f"{LESKER}/QF50-200-T")
    parts["probe_reducer_bellows"] = part(lib(LESKER, "QF50XQF40", Pose(rot=TO["+x"], at=(c["r2_kf50"], 0, 0)), **qf50x_kw(p)),
                                          "stainless 304", "#b8c4ce", f"{LESKER}/QF50XQF40", "insitu",
                                          source=f"{LESKER}/QF50XQF40")
    parts["probe_reducer_branch"] = part(lib(LESKER, "QF50XQF40", Pose(rot=TO["-y"], at=(xT, c["y_r3_kf50"], 0)), **qf50x_kw(p)),
                                         "stainless 304", "#b8c4ce", f"{LESKER}/QF50XQF40", "insitu",
                                         source=f"{LESKER}/QF50XQF40")
    parts["probe_feedthrough"] = part(lib(AG, "100201", Pose(rot=TO["+y"], at=(xT, c["y9d"], 0))), "stainless 304",
                                      "#7f8c8d", f"{AG}/100201", "insitu", source=f"{AG}/100201")
    parts["probe_vac_cable"] = part(lib(AG, "100330", Pose(rot=TO["-y"], at=(xT, c["y9d"] - RECESS_9D, 0)), ribbon=RIBBON),
                                    "PEEK", "#d8c9a3", f"{AG}/100330", "insitu", source=f"{AG}/100330")
    d9 = L.module(AG, "100201").DEPTH_TOTAL
    parts["probe_air_cable"] = part(lib(AG, "101040", Pose(rot=TO["+y"], at=(xT, c["y9d"] - d9, 0)), cable=60.0),
                                    None, "#2b2b2b", f"{AG}/101040", "insitu", source=f"{AG}/101040")
    # ---- bellows feedthrough, push pad, return spring, DRV225, frame ----
    phtl = Pose(rot=TO["-x"], at=(xB, 0, 0))
    parts["probe_bellows"] = part(lib(AG, "112056", phtl, stroke=s, knob=False), "stainless 304", "#c9d1d8",
                                  f"{AG}/112056", "insitu", moves="probe", source=f"{AG}/112056")
    m112 = L.module(AG, "112056")
    x_stem = phtl.point(L.datum(AG, "112056", "stem_end", stroke=s)["origin"])[0]
    x_body = xB + m112.BODY_END
    pad_in, pad_t = 6.0, 10.0
    x_pad = x_stem - pad_in + pad_t                        # the pad's +x face, where the DRV225's ball pushes
    pad = box(x_pad - pad_t, x_pad, -14, 14, -14, 14).edges("|X").fillet(3.0)
    pad = pad.union(cyl_x(10.0, x_pad - pad_t - p.spring_seat, x_pad - pad_t))       # spring seat boss
    pad = pad.cut(cyl_x(m112.STEM_D / 2 + 0.05, x_pad - pad_t - p.spring_seat - 1, x_stem))   # threaded onto the stem
    parts["probe_push_pad"] = part(pad, "stainless 304", "#e0a040", "XM1 (custom: push pad)", "insitu", moves="probe")
    x_seat = x_pad - pad_t - p.spring_seat
    sp_len = x_seat - x_body
    coil = tube_x(p.spring_od / 2, p.spring_id / 2, x_body, x_seat)
    parts["probe_return_spring"] = part(coil, "stainless 304", "#8c99a6", "mcmaster-carr/1986K22", "insitu",
                                        moves="probe", source="mcmaster-carr/1986K22 (envelope: coil OD/ID)")
    ext = p.drv_contact_ext + s
    drv_x = x_pad + ext                                    # front face of the DRV225 (its tip points -x)
    drv = Pose(rot=[((0, 0, 1), 180)], at=(drv_x, 0, 0))
    if ext <= p.drv_ext_max + 1e-9:       # beyond its reach only at assembly, before the DRV225 is fitted
        parts["probe_stage"] = part(lib(TH, "DRV225", drv, extension=ext), None, "#2f3640", f"{TH}/DRV225",
                                    "insitu", source=f"{TH}/DRV225")
    # frame: one 6061 plate under the probe, with a split collar on the PHTL body and cheeks for the DRV225
    zf = -70.0
    col_x0, col_x1 = xB + 50, xB + 70
    body_r = m112.BODY_D / 2
    z_ear = body_r + 7.0                                   # clamp screw height in the collar's ears
    collar = cyl_x(body_r + 9, col_x0, col_x1).union(box(col_x0, col_x1, -12, 12, zf + 12, 0))
    collar = collar.union(box(col_x0, col_x1, -12, 12, body_r, body_r + 13))            # ears for the clamp screw
    collar = collar.cut(cyl_x(body_r + 0.05, col_x0 - 1, col_x1 + 1))
    collar = collar.cut(box(col_x0 - 1, col_x1 + 1, -1.0, 1.0, 0, body_r + 14))       # the split, closed by one M4
    xc = (col_x0 + col_x1) / 2
    collar = collar.cut(cyl_y(2.25, 0.5, 13, xc, z_ear)).cut(cyl_y(3.7, 6.0, 13, xc, z_ear))   # clearance, counterbore
    collar = collar.cut(cyl_y(2.0, -13, -0.5, xc, z_ear))                                  # M4 tapped (major dia)
    frame = box(col_x0 - 10, drv_x + 40, -45, 45, zf, zf + 12).union(collar)
    holes = [L.datum(TH, "DRV225", n)["origin"] for n in ("mount_hole_1", "mount_hole_2")]   # fixed on the body
    hx = [drv.point(h)[0] for h in holes]
    hz = holes[0][2]
    for y0, y1 in ((16.4, 22.4), (-22.4, -16.4)):
        cheek = box(min(hx) - 7, max(hx) + 7, y0, y1, zf + 12, hz + 8)
        frame = frame.union(cheek)
    for x in hx:
        frame = frame.cut(cyl_y(2.25, 16.4 - 0.1, 22.5, x, hz))                    # M4 clearance in the near cheek
        frame = frame.cut(cyl_y(2.0, -22.5, -16.3, x, hz))                         # M4 tapped (major dia) in the far cheek
        frame = frame.cut(cyl_y(3.7, 18.4, 22.5, x, hz))                           # counterbore, head 2 mm into the cheek
    parts["probe_frame"] = part(frame, "aluminum 6061", "#d0d4d8", "XM1 (custom: probe frame)", "insitu")
    for i, x in enumerate(hx):
        parts[f"screw_drv_{i + 1}"] = screw("SH4MS40", (x, 18.4, hz), "-y", "probe_frame", "SH4MS40", "insitu")
    parts["screw_collar"] = screw("SH4MS16", (xc, 6.0, z_ear), "-y", "probe_frame", "SH4MS16", "insitu")
    # ---- inside the tee: hub on the shaft, cell plate, GSO-100, overload cartridge ----
    x_se = xB - c["shaft_min"] - s
    xm = c["xm0"] - s
    tp = 8.0                                               # cell plate thickness (the 3/4 in. bolt-down ends inside it)
    hub = cyl_x(8.0, xm + 1 + tp, x_se + 20)
    hub = hub.cut(cyl_x(m112.SHAFT_D / 2 + 0.05, x_se, x_se + 21))                         # shaft bore
    hub = hub.cut(box(x_se + 1, x_se + 19, -9, -7, -9, 9))                                   # spot face for the 2 heads
    hub = hub.cut(box(xm + tp, xm + 9 + tp, -9, -6, -9, 9))                                  # flat for the plate's lug
    xh = [x_se + m112.HOLE_1, x_se + m112.HOLE_1 + m112.HOLE_PITCH]
    for x in xh:
        hub = hub.cut(cyl_y(1.85, -9, 9, x, 0))                                              # No. 6 clearance
    for z in (-3.5, 3.5):
        hub = hub.cut(cyl_y(1.76, -7, -1.0, xm + 5 + tp, z))                                 # 6-32 tapped (major dia)
    parts["probe_cell_hub"] = part(hub, "stainless 304", "#a7b3bf", "XM1 (custom: cell hub)", "insitu", moves="probe")
    plate = box(xm + 1, xm + 1 + tp, -31.1, 4.0, -5, 5)
    plate = plate.union(box(xm, xm + 1, -31.1, -22.2, -5, 5))                                # pad under the cell's fixed end
    plate = plate.union(box(xm + 1 + tp, xm + 9 + tp, -14, -6, -6, 6))                       # lug on the hub's flat
    for z in (-3.5, 3.5):
        plate = plate.cut(cyl_y(1.85, -15, -5, xm + 5 + tp, z))
    plate = plate.cut(cyl_x(1.76, xm - 1, xm + 2 + tp, -26.67, 0))                           # bolt-down, 6-32 tapped
    parts["probe_cell_plate"] = part(plate, "stainless 304", "#a7b3bf", "XM1 (custom: cell plate)", "insitu",
                                     moves="probe")
    cell = Pose(rot=[((1, 0, 0), -90), ((0, 0, 1), 90)], at=(xm, -31.11, 0))
    parts["probe_load_cell"] = part(lib(TT, "GSO-100", cell), None, "#3c78d8", f"{TT}/GSO-100", "insitu",
                                    moves="probe", source=f"{TT}/GSO-100")
    seat = cell.point(L.datum(TT, "GSO-100", "bolt_down_seat")["origin"])
    parts["screw_cell_insitu"] = screw(p.cell_screw, seat, "+x", "probe_cell_plate", p.cell_screw, "insitu", moves="probe")
    # the screw runs +x from the counterbore floor through the mount face (x = xm) into the 1 mm pad and the
    # 8 mm plate, tapped through to x = xm + 1 + tp
    SEATS["insitu"] = dict(pose=cell, offset=(0.0, 0.0, 0.0), holder="probe_overload_cartridge",
                           screw=p.cell_screw, seat_ax=seat[0], mount_ax=xm, tapped_end_ax=xm + 1 + tp,
                           tapped_in="probe_cell_plate (stainless 304)")
    for i, x in enumerate(xh):
        parts[f"screw_hub_{i + 1}"] = screw("92196A146", (x, -7.0, 0), "+y", "probe_bellows", "92196A146",
                                            "insitu", moves="probe")
    for i, z in enumerate((-3.5, 3.5)):
        parts[f"screw_lug_{i + 1}"] = screw("92196A148", (xm + 5 + tp, -14.0, z), "+y", "probe_cell_hub", "92196A148",
                                            "insitu", moves="probe")
    # the cartridge's nose reaches through the U-notch to the inner block's face (load_seat_top, 2.29 mm inside the
    # housing's top face); its 9.5 mm shoulder stands load_nose_len - 2.29 off the housing; a 6-32 stud into the tap
    x_seat = xm - L.datum(TT, "GSO-100", "load_seat_top")["origin"][2]
    x_sh = x_seat - p.load_nose_len
    cart = cyl_x(p.cart_d / 2, x_sh - p.cart_len, x_sh).union(cyl_x(p.load_nose_d / 2, x_sh, x_seat))
    cart = cart.union(cyl_x(1.70, x_seat, x_seat + 6.0))
    cart = cart.cut(cyl_x(p.pushrod_d / 2 + 0.05, x_sh - p.cart_len - 1, x_sh - p.cart_len + p.cart_socket))
    parts["probe_overload_cartridge"] = part(cart, "stainless 304", "#b0a080", "M42", "insitu", moves="probe")
    # ---- pushrod, tip ----
    x_tip = forest_top_insitu(p) + p.tip_gap - (s - p.stroke_ret)
    x_rod0 = x_tip + p.tip_len + p.shank_out
    x_rod1 = x_sh - p.cart_len + p.cart_socket
    rod = cyl_x(p.pushrod_d / 2, x_rod0, x_rod1).cut(cyl_x(1.0, x_rod0 - 1, x_rod0 + p.shank_in))
    parts["probe_pushrod"] = part(rod, "fused quartz", "#e8f4fa", "M24", "insitu", moves="probe")
    tip = cyl_x(p.tip_d / 2, x_tip, x_tip + p.tip_len).union(
        cyl_x(p.shank_d / 2, x_tip + p.tip_len, x_rod0 + p.shank_in))
    parts["probe_tip"] = part(tip, "alumina", "#f4f1e8", "M25", "insitu", moves="probe")
    # ---- reference sheath, spider, shield, specimen, reeds (custom; unchanged concept) ----
    sheath_id = p.sheath_id if fault != "narrow-sheath" else p.pushrod_d + 0.4
    x_spider = p.spider_x
    sheath = tube_x(p.sheath_od / 2, sheath_id / 2, p.cup_bottom_x + p.cup_len, x_spider + 10)
    cup = cyl_x(p.cup_od / 2, p.cup_bottom_x, p.cup_bottom_x + p.cup_len)
    cup = cup.cut(cyl_x(p.cup_id / 2, p.cup_bottom_x + 4.0, p.cup_bottom_x + p.cup_len - 3))
    cup = cup.cut(cyl_x(sheath_id / 2, p.cup_bottom_x + p.cup_len - 4, p.cup_bottom_x + p.cup_len + 1))
    cup = cup.cut(box(p.cup_bottom_x + 8, p.cup_bottom_x + p.cup_len - 6, -p.cup_od, p.cup_od, -5, 5))
    parts["probe_sheath"] = part(sheath.union(cup), "fused quartz", "#d6eef7", "M30", "insitu", opacity=0.55)
    spool_ro = p.cap_bore / 2 - 0.05
    sp = tube_x(spool_ro - 2.5, p.sheath_od / 2, x_spider, x_spider + 10)
    for ang in (60, 180, 300):
        y, z = 11.0 * math.cos(math.radians(ang)), 11.0 * math.sin(math.radians(ang))
        sp = sp.cut(cyl_x(2.0, x_spider - 1, x_spider + 11, y, z))       # gas holes
    sp = sp.cut(cyl_x(1.0, x_spider - 1, x_spider + 11, p.tc_y, 0))      # thermocouple pass-through
    sp = sp.union(tube_x(spool_ro, spool_ro - 2.5, x_spider, c["x_cap_out"] - 5))
    parts["probe_spider"] = part(sp, "stainless 304", "#a7b3bf", "M29", "insitu")
    r_i = p.tube_od / 2 - p.tube_wall
    sh = tube_x(r_i - 1.5, p.sheath_od / 2 + 0.25, p.shield_x, p.shield_x + 3)
    for ang in range(30, 360, 60):
        sh = sh.cut(cyl_x(3.0, p.shield_x - 1, p.shield_x + 4, 15 * math.cos(math.radians(ang)),
                          15 * math.sin(math.radians(ang))))
    sh = sh.cut(cyl_x(1.0, p.shield_x - 1, p.shield_x + 4, p.tc_y, 0))
    parts["probe_heat_shield"] = part(sh, "alumina", "#efe9dc", "M31", "insitu")
    floor = p.cup_bottom_x + 4.0
    parts["probe_substrate_post"] = part(box(floor, floor + 4.0, -2.5, 2.5, -2.5, 2.5), "alumina", "#efe9dc",
                                         "M31", "insitu")
    s0 = floor + 4.0
    parts["substrate_insitu"] = part(box(s0, s0 + p.substrate_t, -p.substrate / 2, p.substrate / 2,
                                         -p.substrate / 2, p.substrate / 2), "silicon", "#3a4a8a", "specimen", "insitu")
    f = p.forest_side / 2
    parts["forest_insitu"] = part(box(s0 + p.substrate_t, forest_top_insitu(p), -f, f, -f, f), "CNT forest",
                                  "#1d1d1d", "specimen", "insitu")
    cl_x0 = p.cup_bottom_x - 8
    parts["reed_clamp"] = part(box(cl_x0, p.cup_bottom_x, -6, 6, -9, -3), "alumina", "#efe9dc", "M31", "insitu")
    rx0 = cl_x0 - p.reed_len
    parts["reed_active"] = part(box(rx0, cl_x0, 0.5, 0.5 + p.reed_w, -3, -3 + p.reed_t_draw), "stainless 304",
                                "#c0c8d0", "M40", "insitu")
    parts["reed_reference"] = part(box(rx0, cl_x0, -0.5 - p.reed_w, -0.5, -3, -3 + p.reed_t_draw), "stainless 304",
                                   "#c0c8d0", "M40", "insitu")
    parts["forest_reed"] = part(box(cl_x0 - p.reed_patch, cl_x0, 0.5, 0.5 + p.reed_w, -3 + p.reed_t_draw,
                                    -3 + p.reed_t_draw + 0.5), "CNT forest", "#1d1d1d", "specimen", "insitu")
    zs = p.furnace_w / 2 + p.reed_sensor_gap
    parts["reed_sensor"] = part(box(p.sight_hole_x - 25, p.sight_hole_x + 25, -10, 30, zs, zs + 65), None,
                                "#d9822b", "M36", "insitu")
    # ---- thermocouple: junction beside the forest, out through the cup's window, along the sheath ----
    # bent at tc_bend_d x D by the library part; the plug mates the SMPW-K-F jack (M26b) in the tee, whose two
    # leads go to the PEEK 9D cable (M23b)
    parts["probe_thermocouple"] = part(L.part("omega", "KMQIN-062U-24", path=tc_route(p), bend_r=tc_bend_r(p)),
                                       "Inconel 600", "#8a7f6a", "omega/KMQIN-062U-24", "insitu",
                                       source="omega/KMQIN-062U-24")
    parts["probe_tc_jack"] = part(tc_parts(p)["jack"], "glass-filled nylon", "#e3c84a", "M26b", "insitu",
                                  source="omega/KMQIN-062U-24 jack() (SMPW-K-F)")
    parts["probe_tc_leads"] = part(tc_leads(p, c), "Kapton-insulated type K wire", "#b03a2e",
                                   "M26b (its two leads, spliced to two M23b conductors)", "insitu")
    return parts


def tc_route(p: Params):
    """The thermocouple's polyline: junction beside the forest, a diagonal first leg out through the cup's
    window to the run at tc_y beside the sheath and cup, a jog to tc_y2 inside the tee (clear of the moving
    cell hub), then straight until the 24 in. sheath ends (the last point is set so the bent route, at
    tc_bend_r, is exactly the sheath's length); the molded plug sits in the tee, mated to the SMPW-K-F jack."""
    c = chain(p)
    km = L.module("omega", "KMQIN-062U-24")
    tx, ty = p.tc_tip
    xj0, xj1 = c["xT"] - 50.0, c["xT"] - 40.0
    pts = [(tx, ty, 0.0), (tx + p.tc_leg_dx, p.tc_y, 0.0), (xj0, p.tc_y, 0.0), (xj1, p.tc_y2, 0.0),
           (xj1 + 100.0, p.tc_y2, 0.0)]
    _, length = km.bent_route(pts, tc_bend_r(p))
    pts[-1] = (round(pts[-1][0] + km.SHEATH_L - length, 6), p.tc_y2, 0.0)
    return tuple(pts)


def tc_leads(p: Params, c: dict):
    """The jack's two leads as one bundle: out of its back face (+x), a U-turn up over the jack, back along -x
    above the moving hub and cell, down the branch (-y) past the cell and its cable stub, and in to the free end
    of the PEEK cable's ribbon, where they are spliced to two of its conductors (M26b, M23b)."""
    km = L.module("omega", "KMQIN-062U-24")
    segs, _ = km.bent_route(tc_route(p), tc_bend_r(p))
    end = segs[-1][2]                                          # the sheath's end (the plug's boss); the run is +x
    back = end[0] + km.face_z() + km.JACK_L                    # the mated jack's back face, its cable hole
    rib = Pose(rot=TO["-y"], at=(c["xT"], c["y9d"] - RECESS_9D, 0)).point(L.datum(AG, "100330", "ribbon_exit")["origin"])
    y_rib = rib[1] + RIBBON                                    # the drawn ribbon's free end (it runs +y)
    xb, zr, yr = c["xT"], p.tc_lead_z, p.tc_lead_run_y
    pts = [(back - 4.0, end[1], 0.0), (back + 8.0, end[1], 0.0), (back + 8.0, yr, zr), (xb, yr, zr),
           (xb, p.tc_lead_y, zr), (xb, y_rib + 4.0, 0.0), (xb, y_rib + 0.05, 0.0)]
    lsegs, _ = km.bent_route(pts, p.tc_lead_bend_r)
    wire = km._path_wire(lsegs)
    d0, _ = km._unit(tuple(lsegs[0][2][k] - lsegs[0][1][k] for k in range(3)))
    circ = cq.Wire.makeCircle(p.tc_lead_d / 2, cq.Vector(*pts[0]), cq.Vector(*d0))
    return cq.Workplane("XY").add(cq.Solid.sweep(circ, [], wire, transitionMode="round"))


# ---------------------------------------------------------------------------------------- at-line
def tap(i, j):
    """MB3060/M tap (i along x, j along y), on its top face (z = 0)."""
    return (-287.5 + 25.0 * i, -137.5 + 25.0 * j)


def nearest_tap(x, y):
    return tap(round((x + 287.5) / 25.0), round((y + 137.5) / 25.0))


def bolted(name, shape, taps, h, A, bom, pn, color="#cfd3d6"):
    """A 6061 part standing on the breadboard, held by M6 cap screws in counterbores (heads flush with
    the foot's top at height h) into the listed MB3060/M taps."""
    seat = h - 6.0
    for i, (x, y) in enumerate(taps):
        shape = shape.cut(cyl_z(3.3, -1, h + 1, x, y)).cut(cyl_z(5.6, seat, h + 1, x, y))
        A[f"screw_{name}_{i + 1}"] = screw(pn, (x, y, seat), "-z", "atline_base", pn, "atline")
    A[name] = part(shape, "aluminum 6061", color, bom, "atline")


def split_ring_x(r_in, wall, x0, x1, y, z, ear_h=12.0):
    """A ring clamp around an x-axis barrel, split at the top and closed by one M4 across ears (along y).
    Returns (shape, screw seat point): the screw goes -y from the seat into the tapped far ear."""
    ring = cyl_x(r_in + wall, x0, x1, y, z).union(box(x0, x1, y - 12, y + 12, z + r_in, z + r_in + ear_h))
    ring = ring.cut(cyl_x(r_in + 0.05, x0 - 1, x1 + 1, y, z))
    ring = ring.cut(box(x0 - 1, x1 + 1, y - 1.0, y + 1.0, z, z + r_in + ear_h + 1))
    xm, ze = (x0 + x1) / 2, z + r_in + ear_h / 2
    ring = ring.cut(cyl_y(2.25, y + 0.5, y + 13, xm, ze)).cut(cyl_y(3.7, y + 6.0, y + 13, xm, ze))
    ring = ring.cut(cyl_y(2.0, y - 13, y - 0.5, xm, ze))
    return ring, (xm, y + 6.0, ze)


def build_atline(p: Params, config: str) -> dict:
    A: dict[str, dict] = {}
    xs, ys, zc = p.x_spec, p.y_spec, p.opt_z
    # breadboard and feet (the AV4/M's M6 studs thread into the corner taps from below)
    A["atline_base"] = part(L.part(TH, "MB3060/M"), "aluminum 6061", "#cfd3d6", f"{TH}/MB3060/M", "atline",
                            source=f"{TH}/MB3060_M")
    feet = None
    for i, j in ((1, 1), (1, 10), (22, 1), (22, 10)):
        f = lib(TH, "AV4/M", Pose(at=(*tap(i, j), -p.base_t - L.datum(TH, "AV4/M", "top_face")["origin"][2])))
        feet = f if feet is None else feet.union(f)
    A["iso_feet"] = part(feet, None, "#333333", f"{TH}/AV4/M", "atline", source=f"{TH}/AV4_M")
    # specimen stack: riser, KB25/M bottom plate, carrier (KB25/M top plate + disc + SH4MS06), chip, pillar
    kb_h = L.datum(TH, "KB25/M", "top_face")["origin"][2]
    pillar_top = zc + p.pillar_h / 2
    sb = pillar_top - p.pillar_h - p.substrate_t          # carrier disc top
    z_kb = sb - p.carrier_t - kb_h                          # riser height
    riser = box(xs - 20, xs + 35, ys - 35, ys + 35, 0, z_kb).cut(cyl_z(2.0, z_kb - 10, z_kb + 1, xs, ys))  # M4 tapped
    bolted("specimen_riser", riser, [(xs + 25, ys - 25), (xs + 25, ys + 25)], 14.0, A,
           "XM1 (custom: specimen riser)", "SH6MS20")
    kb = L.part(TH, "KB25/M").translate((xs, ys, z_kb))
    z_split = z_kb + L.datum(TH, "KB25/M", "top_plate_bottom")["origin"][2]
    sols = kb.val().Solids()
    low = [s_ for s_ in sols if s_.BoundingBox().zmax <= z_split + 0.5]        # bottom plate, pins, magnets
    high = [s_ for s_ in sols if s_.BoundingBox().zmax > z_split + 0.5]        # top plate and its balls
    A["kinematic_base"] = part(cq.Workplane("XY").newObject([cq.Compound.makeCompound(low)]), "stainless 304",
                               "#8c99a6", f"{TH}/KB25/M", "atline", source=f"{TH}/KB25_M")
    z_cbb = L.datum(TH, "KB25/M", "bottom_plate_m4_cbore")["origin"][2]
    A["screw_kb_base"] = screw("SH4MS10", (xs, ys, z_kb + z_cbb), "-z", "specimen_riser", "SH4MS10", "atline")
    disc = cyl_z(p.carrier_d / 2, sb - p.carrier_t, sb, xs, ys).cut(cyl_z(2.0, sb - p.carrier_t - 1, sb - 0.5, xs, ys))
    top = cq.Workplane("XY").newObject([cq.Compound.makeCompound(high)])
    z_cb = L.datum(TH, "KB25/M", "top_plate_m4_cbore")["origin"][2]
    scr = L.part(TH, "SH4MS06").translate((xs, ys, z_kb + z_cb))          # head in the top plate's counterbore, tip up
    A["specimen_carrier"] = part(top.union(disc).union(scr), "stainless 304", "#c9d1d8",
                                 "M16 (KB25/M) + XM1 (carrier disc) + SH4MS06", "atline", moves="robot")
    A["substrate_atline"] = part(box(xs - 4, xs + 4, ys - 4, ys + 4, sb, sb + p.substrate_t), "silicon", "#3a4a8a",
                                 "specimen", "atline", moves="robot")
    hp = p.pillar / 2
    A["forest_atline"] = part(box(xs - hp, xs + hp, ys - hp, ys + hp, sb + p.substrate_t, pillar_top), "CNT forest",
                              "#1d1d1d", "specimen", "atline", moves="robot")
    # punch stack, top down: arm, PAS005, bracket, GSO-100, holder, punch (all move with the stage)
    dz = {"loaded": -(p.atline_gap + p.atline_squash), "transfer": p.atline_park}.get(config, 0.0)
    z_punch = pillar_top + p.atline_gap + dz
    z_hold0 = z_punch + p.punch_out
    cell_h = L.datum(TT, "GSO-100", "load_point")["origin"][2]
    z_sh = z_hold0 + 10.0                                  # the holder's shoulder (8 mm body below it)
    z_seat = z_sh + p.load_nose_len                        # its nose bears on the inner block's face (load_seat_top)
    z_mount = z_seat + L.datum(TT, "GSO-100", "load_seat_top")["origin"][2]   # the cell's mount face, facing up
    z_cell_top = z_mount - cell_h                          # the housing's load-end face, facing down
    z_brk0, z_brk1 = z_mount + 1.0, z_mount + 9.0          # bracket, 1 mm over the cell (a pad under the fixed end)
    pz_len = L.datum(TH, "PAS005", "tip_face")["origin"][2]
    z_arm0 = z_brk1 + pz_len
    z_arm1 = z_arm0 + 10.0
    A["atline_punch"] = part(cyl_z(p.punch_d / 2, z_punch, z_hold0 + 6.0, xs, ys), "alumina", "#f4f1e8",
                             "M25", "atline", moves="atline")
    hold = cyl_z(4.0, z_hold0, z_sh, xs, ys).union(cyl_z(p.load_nose_d / 2, z_sh, z_seat, xs, ys))
    hold = hold.union(cyl_z(1.70, z_seat, z_seat + 6.0, xs, ys))         # 6-32 stud into the load-point tap
    hold = hold.cut(cyl_z(1.0, z_hold0 - 1, z_hold0 + 6.0, xs, ys))
    A["atline_tip_holder"] = part(hold, "stainless 304", "#a7b3bf", "XM1 (custom: punch holder)", "atline",
                                  moves="atline")
    flag = box(xs + p.flag_dx - 9, xs - 4.5, ys - 5, ys + 5, z_hold0 + 2, z_hold0 + 4)
    flag = flag.union(cyl_z(6.0, z_hold0 + 2, z_hold0 + 4, xs, ys)).cut(cyl_z(4.0, z_hold0 + 1, z_hold0 + 5, xs, ys))
    A["atline_flag"] = part(flag, "aluminum 6061", "#e0a040", "XM1 (custom: flag, bonded to the holder)", "atline",
                            moves="atline")
    x_lp = L.datum(TT, "GSO-100", "load_point")["origin"][0]
    cellp = Pose(rot=[((1, 0, 0), 180), ((0, 0, 1), -90)], at=(xs, ys + x_lp, z_mount))
    A["atline_load_cell_1n"] = part(lib(TT, "GSO-100", cellp), None, "#3c78d8", f"{TT}/GSO-100", "atline",
                                    moves="atline", source=f"{TT}/GSO-100")
    seat = cellp.point(L.datum(TT, "GSO-100", "bolt_down_seat")["origin"])
    A["screw_cell_atline"] = screw(p.cell_screw, seat, "+z", "atline_cell_bracket", p.cell_screw, "atline",
                                   moves="atline")
    # the screw runs +z from the counterbore floor through the mount face into the 1 mm pad and the 8 mm bracket,
    # tapped through to z_brk1 (local frame: build() moves the station by atline_at)
    SEATS["atline"] = dict(pose=cellp, offset=tuple(p.atline_at), holder="atline_tip_holder", screw=p.cell_screw,
                           seat_ax=seat[2], mount_ax=z_mount, tapped_end_ax=z_brk1,
                           tapped_in="atline_cell_bracket (aluminum 6061)")
    y_bolt = seat[1]
    brk = box(xs - 7, xs + 7, ys - 8, ys + 34, z_brk0, z_brk1)
    brk = brk.union(box(xs - 5, xs + 5, y_bolt - 4.4, ys + x_lp, z_mount, z_brk0))            # pad under the fixed end
    brk = brk.cut(cyl_z(1.76, z_mount - 1, z_brk1 + 1, xs, y_bolt))                         # 6-32 tapped
    brk = brk.cut(cyl_z(1.85, z_brk0 - 1, z_brk1 + 1, xs, ys)).cut(cyl_z(3.0, z_brk0 - 1, z_brk0 + 3.6, xs, ys))
    A["atline_cell_bracket"] = part(brk, "aluminum 6061", "#e0a040", "XM1 (custom: cell bracket)", "atline",
                                    moves="atline")
    A["screw_piezo_tip"] = screw("92196A146", (xs, ys, z_brk0 + 3.6), "+z", "atline_piezo", "92196A146", "atline",
                                 moves="atline")
    A["atline_piezo"] = part(lib(TH, "PAS005", Pose(rot=[((0, 0, 1), 180)] + TO["-z"], at=(xs, ys, z_arm0))), None,
                             "#8e44ad", f"{TH}/PAS005", "atline", moves="atline", source=f"{TH}/PAS005")
    # vertical stage on the column: travel axis +z (motor up), carriage facing -y
    travel = p.stage_mid + dz
    y_col = ys + 85.0                                     # column front face (the stage's base bottom)
    car = L.datum(TH, "MTS25/M-Z8", "carriage_top", travel=travel)["origin"]
    car_h = car[2]
    z_car = (z_arm0 + z_arm1) / 2                         # carriage center at the arm's mid-plane
    stg_z0 = z_car - car[0]                               # the stage's base stays put; the carriage moves
    stage = Pose(rot=[((0, 1, 0), -90), ((0, 0, 1), 90)], at=(xs, y_col, stg_z0))
    A["atline_z_stage"] = part(lib(TH, "MTS25/M-Z8", stage, travel=travel), None, "#2f3640", f"{TH}/MTS25/M-Z8",
                               "atline", source=f"{TH}/MTS25_M-Z8")
    y_car = y_col - car_h                                 # carriage face
    arm = box(xs - 20, xs + 20, y_car - 8, y_car, z_car - 20, z_car + 20)                     # flange on the carriage
    # 4 of the carriage's 18 M3 holes: the 25 mm square, clear of the arm's bar
    car_q = [q for q in L.datum(TH, "MTS25/M-Z8", "carriage_m3_holes", travel=travel)["points"]
             if abs(abs(q[0] - car[0]) - 12.5) < 1e-6 and abs(abs(q[1]) - 12.5) < 1e-6]
    arm = arm.union(box(xs - 12, xs + 12, ys - 12, y_car - 8, z_arm0, z_arm1))
    arm = arm.cut(cyl_z(1.85, z_arm0 - 1, z_arm1 + 1, xs, ys)).cut(cyl_z(3.0, z_arm1 - 4.5, z_arm1 + 1, xs, ys))
    car_pts = [stage.point(q) for q in car_q]
    for q in car_pts:
        arm = arm.cut(cyl_y(1.7, y_car - 9, y_car + 1, q[0], q[2]))
    A["atline_arm"] = part(arm, "aluminum 6061", "#e0a040", "XM1 (custom: arm)", "atline", moves="atline")
    A["screw_piezo_base"] = screw("92196A148", (xs, ys, z_arm1 - 4.5), "-z", "atline_piezo", "92196A148", "atline",
                                  moves="atline")
    for i, q in enumerate(car_pts):
        A[f"screw_arm_{i + 1}"] = screw("91292A113", (q[0], y_car - 8, q[2]), "+y", "atline_z_stage", "91292A113",
                                        "atline", moves="atline")
    # column (L-shaped: upright plate behind the stage and a foot); 8 x M3 from behind into the stage's base
    cx0, cx1 = xs - 80.0, xs + 35.0
    col = box(cx0, cx1, y_col, y_col + 25, 0, stg_z0 + 125).union(box(cx0, cx1, y_col + 25, y_col + 75, 0, 12.0))
    base_pts = [stage.point(q) for q in L.datum(TH, "MTS25/M-Z8", "base_m3_holes", travel=travel)["points"]]
    for q in base_pts:
        col = col.cut(cyl_y(1.7, y_col - 1, y_col + 26, q[0], q[2])).cut(cyl_y(3.25, y_col + 4, y_col + 26, q[0], q[2]))
    for i, q in enumerate(base_pts):
        A[f"screw_stage_{i + 1}"] = screw("91292A113", (q[0], y_col + 4, q[2]), "-y", "atline_z_stage", "91292A113",
                                          "atline")
    # laser sensor over the flag, on a bracket screwed to the column's front face
    beam = (xs + p.flag_dx, ys, z_hold0 + 4 - dz + sum(p.laser_range) / 2)     # fixed: set at the retracted flag
    las = Pose(rot=[((0, 0, 1), -90)], at=beam)
    A["atline_laser_sensor"] = part(lib("panasonic", "HL-G103-S-J", las), None, "#d9822b", "panasonic/HL-G103-S-J",
                                    "atline", source="panasonic/HL-G103-S-J")
    yb = ys + 10.2
    bx0, bx1 = beam[0] - 47.5, beam[0] + 12.5
    za0, za1 = beam[2] + 40.0, beam[2] + 57.0
    ax0, ax1 = xs - 62.0, xs - 44.0
    lb = box(bx0, bx1, yb, yb + 10, beam[2], beam[2] + 57)
    lb = lb.union(box(ax0, ax1, yb + 10, y_col, za0, za1))
    lb = lb.union(box(ax0 - 12, ax1 + 12, y_col - 8, y_col, za0 - 6, za1 + 6))                # flange on the column
    lpts = [las.point(q) for q in L.datum("panasonic", "HL-G103-S-J", "mount_holes")["points"]]
    for q in lpts:
        lb = lb.cut(cyl_y(2.0, yb - 1, yb + 11, q[0], q[2]))     # M4 tapped (major dia)
    zf_ = (za0 + za1) / 2
    for x in (ax0 - 6, ax1 + 6):
        lb = lb.cut(cyl_y(2.25, y_col - 9, y_col + 1, x, zf_))
        col = col.cut(cyl_y(2.0, y_col - 1, y_col + 12, x, zf_))                              # M4 tapped in the column
    A["laser_bracket"] = part(lb, "aluminum 6061", "#cfd3d6", "XM1 (custom: laser bracket)", "atline")
    for i, q in enumerate(lpts):
        A[f"screw_laser_{i + 1}"] = screw("SH4MS30", (q[0], ys - 10.2, q[2]), "+y", "laser_bracket", "SH4MS30", "atline")
    for i, x in enumerate((ax0 - 6, ax1 + 6)):
        A[f"screw_laser_bracket_{i + 1}"] = screw("SH4MS16", (x, y_col - 8, zf_), "+y", "atline_column", "SH4MS16",
                                                  "atline")
    ty0 = ys + 85 + 25 + 15                                # foot taps: two rows behind the upright
    feet_taps = [nearest_tap(x, y) for x in (cx0 + 15, cx1 - 15) for y in (ty0, ty0 + 25)]
    bolted("atline_column", col, feet_taps, 12.0, A, "XM1 (custom: column)", "SH6MS16", color="#b9c2ca")
    # optics on the axis through the forest: lens and camera on +x, LED and collimator on -x
    obj_local = L.datum("edmund-optics", "63-729", "object_plane")["origin"][2]
    lens_pose = Pose(rot=TO["-x"], at=(xs + obj_local, ys, zc))
    cam_pose = Pose(rot=[((0, 0, 1), -90), ((0, 1, 0), -90)], at=(xs + obj_local, ys, zc))
    A["atline_lens"] = part(lib("edmund-optics", "63-729", lens_pose), None, "#222222", "edmund-optics/63-729",
                            "atline", source="edmund-optics/63-729")
    A["atline_camera"] = part(lib(TH, "CS165MU/M", cam_pose, adapter=True), None, "#555555",
                              f"{TH}/CS165MU/M + SM1A10Z", "atline", source=f"{TH}/CS165MU_M")
    obj = lens_pose.point(L.datum("edmund-optics", "63-729", "object_plane")["origin"])
    xh = cam_pose.point(L.datum(TH, "CS165MU/M", "mount_hole_side")["origin"])
    y_up = xh[1]                                          # the camera's side face (its M6 hole faces +y)
    ct = sorted({nearest_tap(xh[0] - 12.5, y_up + 20)[0], nearest_tap(xh[0] + 12.5, y_up + 20)[0]})
    cty = nearest_tap(xh[0], y_up + 20)[1]
    cb = box(xh[0] - 15, xh[0] + 15, y_up, y_up + 6, 0, xh[2] + 12)
    cb = cb.union(box(min(ct) - 10, max(ct) + 10, y_up, cty + 10, 0, 10.0))
    cb = cb.cut(cyl_y(3.3, y_up - 1, y_up + 7, xh[0], xh[2]))
    bolted("camera_mount", cb, [(x, cty) for x in ct], 10.0, A, "XM1 (custom: camera bracket)", "SH6MS16")
    A["screw_camera"] = screw("SH6MS10", (xh[0], y_up + 6, xh[2]), "-y", "atline_camera", "SH6MS10", "atline")
    lc = L.datum("edmund-optics", "63-729", "clamp_barrel")
    lcx = lens_pose.point(lc["origin"])[0]
    ring, rseat = split_ring_x(lc["d"] / 2, 6.0, lcx - 12, lcx + 12, ys, zc)
    lx = nearest_tap(lcx, ys)[0]
    ped = box(lcx - 12, lcx + 12, ys - 12, ys + 12, 0, zc - lc["d"] / 2 - 1).union(ring)
    ped = ped.union(box(min(lcx - 12, lx - 10), max(lcx + 12, lx + 10), ys - 35, ys + 35, 0, 10.0))
    bolted("lens_mount", ped, [(lx, ys - 25), (lx, ys + 25)], 10.0, A, "XM1 (custom: lens clamp)", "SH6MS16")
    A["screw_lens_clamp"] = screw("SH4MS16", rseat, "-y", "lens_mount", "SH4MS16", "atline")
    col_out = xs - p.backlight_gap
    coll_len = L.datum(TH, "SM2F32-A", "output_face")["origin"][2]
    x_led = col_out - coll_len
    A["atline_collimator"] = part(lib(TH, "SM2F32-A", Pose(rot=TO["+x"], at=(x_led, ys, zc))), None, "#3d3d3d",
                                  f"{TH}/SM2F32-A", "atline", source=f"{TH}/SM2F32-A")
    A["atline_backlight"] = part(lib(TH, "M530L4", Pose(rot=TO["+x"], at=(x_led, ys, zc))), None, "#f1c40f",
                                 f"{TH}/M530L4", "atline", source=f"{TH}/M530L4")
    cr = L.part(TH, "SM2F32-A").val().BoundingBox().xmax
    kx0, kx1 = x_led + 20, x_led + 50
    cradle = box(kx0, kx1, ys - 48, ys + 48, 10.0, zc).cut(cyl_x(cr + 0.2, kx0 - 1, kx1 + 1, ys, zc))
    kxt = nearest_tap((kx0 + kx1) / 2, ys)[0]
    cradle = cradle.union(box(min(kx0, kxt - 10), max(kx1, kxt + 10), ys - 85, ys + 85, 0, 10.0))
    cap = box(kx0, kx1, ys - 48, ys + 48, zc, zc + cr + 8).cut(cyl_x(cr + 0.2, kx0 - 1, kx1 + 1, ys, zc))
    xm = (kx0 + kx1) / 2
    for y in (ys - 42.5, ys + 42.5):
        cradle = cradle.cut(cyl_z(2.0, zc - 12, zc + 1, xm, y))                               # M4 tapped
        cap = cap.cut(cyl_z(2.25, zc - 1, zc + 20, xm, y)).cut(cyl_z(3.7, zc + 10, zc + cr + 9, xm, y))
    bolted("backlight_mount", cradle, [(kxt, ys - 75), (kxt, ys + 75)], 10.0, A,
           "XM1 (custom: backlight cradle)", "SH6MS16")
    A["backlight_cap"] = part(cap, "aluminum 6061", "#cfd3d6", "XM1 (custom: backlight cradle cap)", "atline")
    for i, y in enumerate((ys - 42.5, ys + 42.5)):
        A[f"screw_backlight_cap_{i + 1}"] = screw("SH4MS16", (xm, y, zc + 10), "-z", "backlight_mount", "SH4MS16",
                                                  "atline")
    # four-point bend carrier parked on the breadboard (swapped in by the robot)
    bx, by = 90.0, -110.0
    A["bend_fixture"] = part(box(bx - 15, bx + 15, by - 8, by + 8, 0, 8), "aluminum 6061", "#cfd3d6",
                             "XM1 (custom: bend fixture)", "atline")
    rollers = None
    for xr in (-7.5, 7.5):
        rr = cyl_y(1.0, by - 6, by + 6, bx + xr, 9.0)
        rollers = rr if rollers is None else rollers.union(rr)
    A["bend_rollers"] = part(rollers, "stainless 304", "#8c99a6", "M15", "atline")
    A["bend_foil"] = part(box(bx - 11, bx + 11, by - 2.5, by + 2.5, 10.0, 10.05), "stainless 304", "#e3e7ea",
                          "M40", "atline")
    A["forest_bend"] = part(box(bx - 2.5, bx + 2.5, by - 2.5, by + 2.5, 10.05, 10.55), "CNT forest", "#1d1d1d",
                            "specimen", "atline")
    A["_obj"] = obj
    return A


def build(p: Params, config: str = "retracted", fault: str | None = None) -> dict[str, dict]:
    """Named parts in a configuration: 'retracted', 'loaded', 'transfer' (at-line punch parked) or
    'park' (in-situ probe withdrawn to stroke 0)."""
    c = chain(p)
    parts = build_reactor(p, c)
    parts.update(build_insitu(p, c, config, fault))
    A = build_atline(p, config)
    A.pop("_obj")
    ox, oy, oz = p.atline_at
    for n, d in A.items():
        d["shape"] = d["shape"].translate((ox, oy, oz))
        parts[n] = d
    return parts


def commercial_options(p: Params) -> dict:
    """Placeholders for the commercial options (BOM M90, M91): the KLA G200X and the TA DMA 850 library
    parts when their folders exist (other fidelity runs), placed on their own bench, never in the checks or the
    STEP; render.py draws them beside the custom station in atline_options.png."""
    out = {}
    sys.path.insert(0, str(L.LIB))
    import libcad  # noqa: E402
    for name, ref, at, bom in (("option_nanoindenter", "kla/G200X", (1600.0, -900.0, -900.0), "M90"),
                               ("option_dma", "ta-instruments/DMA850", (2600.0, -900.0, -900.0), "M91")):
        if (L.LIB / ref / "build.py").exists():
            wp, _datums, used = libcad.part(ref, "drawing")
            out[name] = part(wp.translate(at), None, "#7f8c8d", bom, "commercial", source=f"{ref} ({used})")
    return out


# ---------------------------------------------------------------------------------------- checks
def vol(wp) -> float:
    return sum(s.Volume() for s in wp.vals())


def bbox_overlap(a, b, pad=0.0) -> bool:
    A, B = a.val().BoundingBox(), b.val().BoundingBox()
    return not (A.xmax + pad < B.xmin or B.xmax + pad < A.xmin or A.ymax + pad < B.ymin
                or B.ymax + pad < A.ymin or A.zmax + pad < B.zmin or B.zmax + pad < A.zmin)


def dist(a, b) -> float:
    return a.val().distance(b.val())


def blocked_by(parts, ray, skip) -> list[str]:
    return [n for n, d in parts.items() if n not in skip and n not in TRANSPARENT
            and bbox_overlap(ray, d["shape"]) and vol(ray.intersect(d["shape"])) > 1e-3]


def allowed(a, b, config, parts) -> bool:
    ok = ALLOWED.get(frozenset((a, b)), set())
    if "*" in ok or config in ok:
        return True
    return parts[a].get("threads_into") == b or parts[b].get("threads_into") == a


def interference(parts, config):
    hits, threads = [], 0.0
    names = list(parts)
    for a, b in itertools.combinations(names, 2):
        sa, sb = parts[a]["shape"], parts[b]["shape"]
        if not bbox_overlap(sa, sb):
            continue
        v = vol(sa.intersect(sb))
        if v <= 1e-3:
            continue
        if allowed(a, b, config, parts):
            threads += v
            continue
        hits.append(f"{a} / {b} ({v:.3f} mm3)")
    return hits, threads


def line(p0, p1, r):
    """A cylinder of radius r from p0 to p1 (a tool or a ray)."""
    v = cq.Vector(*p1) - cq.Vector(*p0)
    return cq.Workplane("XY").add(cq.Solid.makeCylinder(r, v.Length, cq.Vector(*p0), v.normalized()))


def check(p: Params, fault: str | None = None) -> list[tuple[str, bool, str]]:
    out = []
    c = chain(p)
    for config in ("retracted", "loaded", "transfer"):
        parts = build(p, config, fault)
        hits, thr = interference(parts, config)
        n = len(parts)
        out.append((f"interference, {config} ({n} parts, {n * (n - 1) // 2} pairs)", not hits,
                    (f"no overlap (thread engagement and listed contacts: {thr:.1f} mm3)" if not hits
                     else "; ".join(hits[:8]))))
        if config == "loaded":
            v = vol(parts["probe_tip"]["shape"].intersect(parts["forest_insitu"]["shape"]))
            out.append(("loaded: in-situ punch is in the forest", v > 1e-4, f"{v:.4f} mm3 (intended)"))
            v = vol(parts["atline_punch"]["shape"].intersect(parts["forest_atline"]["shape"]))
            out.append(("loaded: at-line punch compresses the forest", v > 1e-3, f"{v:.3f} mm3 (intended)"))
    # the moving probe over the actuator's whole reach: clear of the tee, reducers and rings
    static = ["probe_kf_tee", "probe_reducer_reactor", "probe_reducer_bellows", "probe_reducer_branch",
              "kf_ring_j2", "kf_ring_j3", "kf_ring_j5", "probe_vac_cable", "probe_thermocouple", "probe_tc_jack",
              "probe_tc_leads"]
    moving = ["probe_load_cell", "probe_cell_plate", "probe_cell_hub", "probe_overload_cartridge",
              "screw_cell_insitu", "screw_hub_1", "screw_hub_2", "screw_lug_1", "screw_lug_2"]
    worst = (1e9, "")
    for s in (0.0, c["s_max"]):
        q = Params(**{**asdict(p), "stroke_ret": s})
        parts = build_insitu(q, c, "retracted", fault)
        for a in moving:
            for b in static:
                d = dist(parts[a]["shape"], parts[b]["shape"])
                if d < worst[0]:
                    worst = (d, f"{a} to {b} at stroke {s:.1f} mm")
    out.append(("moving probe clears the tee, reducers, thermocouple, its jack and leads over the DRV225's reach",
                worst[0] >= p.min_bore_margin,
                f"closest {worst[0]:.2f} mm ({worst[1]}); stroke 0 to {c['s_max']:.1f} mm "
                f"(limit {p.min_bore_margin} mm, agent-proposed)"))
    parts = build(p, "retracted", fault)
    S = lambda n: parts[n]["shape"]  # noqa: E731
    # KF joints: each clamp bears on both flanges, ring seated, faces 4 mm apart
    pairs = {"j1": ("reactor_end_cap", "probe_reducer_reactor"), "j2": ("probe_reducer_reactor", "probe_kf_tee"),
             "j3": ("probe_kf_tee", "probe_reducer_bellows"), "j4": ("probe_reducer_bellows", "probe_bellows"),
             "j5": ("probe_kf_tee", "probe_reducer_branch"), "j6": ("probe_reducer_branch", "probe_feedthrough")}
    bad = []
    for j, (a, b) in pairs.items():
        da, db = dist(S(f"kf_clamp_{j}"), S(a)), dist(S(f"kf_clamp_{j}"), S(b))
        ra, rb = dist(S(f"kf_ring_{j}"), S(a)), dist(S(f"kf_ring_{j}"), S(b))
        if max(da, db) > 0.3 or max(ra, rb) > 0.3:
            bad.append(f"{j}: clamp {da:.2f}/{db:.2f}, ring {ra:.2f}/{rb:.2f} mm")
    out.append(("KF joints: each clamp bears on both flange tapers, each ring sits in both flanges", not bad,
                "6 joints, all within 0.3 mm" if not bad else "; ".join(bad)))
    d = dist(S("probe_pushrod"), S("probe_sheath"))
    out.append(("pushrod clears the reference sheath", d >= p.min_rod_clearance - 1e-6,
                f"{d:.2f} mm (limit {p.min_rod_clearance} mm, agent-proposed)"))
    d = dist(S("probe_sheath"), S("reactor_tube"))
    out.append(("sample cup clears the reactor tube wall", d >= p.min_cup_wall_clearance - 1e-6,
                f"{d:.2f} mm (limit {p.min_cup_wall_clearance} mm, agent-proposed)"))
    d = dist(S("probe_tip"), S("forest_insitu"))
    out.append(("in-situ punch retracted above the forest", d >= p.tip_gap - 1e-6, f"{d:.2f} mm"))
    d = dist(S("atline_punch"), S("forest_atline"))
    out.append(("at-line punch retracted above the forest", d >= 1.0, f"{d:.2f} mm (limit 1.0 mm)"))
    cell_x = S("probe_load_cell").val().BoundingBox().xmin
    gap = cell_x - p.furnace_len / 2
    out.append(("load cell outside the heated length", gap >= p.min_cell_from_hot,
                f"{gap:.0f} mm beyond the furnace end (limit {p.min_cell_from_hot:.0f} mm, agent-proposed)"))
    d_eff = L.module(AG, "112056").BELLOWS_EFF_D
    f_p = (p.ambient_kPa - p.min_reactor_kPa) * 1e3 * math.pi * (d_eff / 2) ** 2 * 1e-6
    out.append(("bellows axial load at the lowest rated reactor pressure", f_p <= p.bellows_axial_max_N,
                f"{f_p:.1f} N at {p.min_reactor_kPa:g} kPa (limit {p.bellows_axial_max_N} N, PHTL-K40-1; "
                f"bellows dia {d_eff:g} mm, an upper bound)"))
    # return spring: keeps the pad on the DRV225's ball against the pressure load, never goes solid
    m112 = L.module(AG, "112056")
    def spring_len(s):
        x_body = c["xB"] + m112.BODY_END
        x_stem = c["xB"] + m112.BODY_END + m112.KNOB_OUT - s - m112.KNOB_D / 2
        return (x_stem - 6.0) - p.spring_seat - x_body
    l0, l1 = spring_len(0.0), spring_len(c["s_max"])
    f0 = (p.spring_free - l0) * p.spring_rate
    f1 = (p.spring_free - l1) * p.spring_rate
    ok = f0 >= f_p + p.min_preload_margin_N and l1 >= p.spring_solid + 2.0
    out.append(("return spring (1986K22) preloads the push pad and never goes solid", ok,
                f"{f0:.1f} N at stroke 0 (need {f_p + p.min_preload_margin_N:.1f}: pressure + "
                f"{p.min_preload_margin_N:g} N), {f1:.1f} N at {c['s_max']:.1f} mm, length {l1:.1f} mm "
                f"(solid {p.spring_solid:.1f}); the bellows' own rate is not published"))
    need = p.forest_h + p.tip_gap + 3.0
    reach = c["s_max"] - p.stroke_ret
    out.append(("probe stroke covers the forest plus margin (REQ-502)", reach >= max(5.0, need),
                f"DRV225 reach {c['s_max']:.1f} mm, working start {p.stroke_ret} mm: {reach:.1f} mm past the start, "
                f"need {max(5.0, need):.1f} mm"))
    # thermocouple: the route as the library part bends it (bent_route, check_route), junction position
    km = L.module("omega", "KMQIN-062U-24")
    route, r_tc = tc_route(p), tc_bend_r(p)
    segs, rl = km.bent_route(route, r_tc)
    ok_r, notes = km.check_route(route, r_tc)
    first = math.dist(segs[0][1], segs[0][2]) if segs[0][0] == "line" else 0.0
    dj = dist(cq.Workplane("XY").add(cq.Solid.makeSphere(0.01, cq.Vector(*route[0]))), S("forest_insitu"))
    out.append(("thermocouple: bends at 5 x D fit, first bend clear of the junction, 24 in. sheath, junction by the forest",
                ok_r and first >= p.tc_tip_clear and abs(rl - km.SHEATH_L) < 0.1 and dj <= 3.0,
                f"bend radius {r_tc:.2f} mm ({p.tc_bend_d:g} x D, WIKA minimum); "
                + "; ".join(n for n in notes if not n.startswith("first bend")) + ("; " if len(notes) > 1 else "")
                + f"first bend starts {first:.1f} mm from the tip (limit {p.tc_tip_clear:g}); bent route {rl:.1f} mm "
                f"of {km.SHEATH_L:.1f}; junction {dj:.2f} mm from the forest (limit 3)"))
    # the mated SMPW-K-F jack and its leads (M26b): clear of the tee's and reducer's walls
    d_j = min(dist(S("probe_tc_jack"), S(n)) for n in ("probe_kf_tee", "probe_reducer_bellows"))
    d_l = min(dist(S("probe_tc_leads"), S(n)) for n in ("probe_kf_tee", "probe_reducer_branch", "probe_reducer_bellows"))
    d_r = dist(S("probe_tc_leads"), S("probe_vac_cable"))
    d_m = dist(S("probe_tc_jack"), S("probe_thermocouple"))
    out.append(("thermocouple jack mated in the tee, its leads reach the PEEK ribbon, both clear of the walls",
                min(d_j, d_l) >= p.min_wall_clear and d_r <= 0.1 and d_m <= 0.01,
                f"jack {d_j:.2f} mm and leads {d_l:.2f} mm from the tee and reducers (limit {p.min_wall_clear:g}, "
                f"agent-proposed); jack on the plug's mating face ({d_m:.2f} mm); leads end {d_r:.2f} mm from the ribbon"))
    # load noses on the GSO cells' inner block (M1) and the bolt-down screws' thread engagement (M2)
    gso = L.module(TT, "GSO-100")
    gp = gso.parts("GSO-100")
    msgs, ok_n = [], True
    for tag in ("insitu", "atline"):
        sd = SEATS[tag]
        housing = sd["pose"].apply(gp["housing"]).translate(sd["offset"])
        element = sd["pose"].apply(gp["element"]).translate(sd["offset"])
        hold = S(sd["holder"])
        dh, de = dist(hold, housing), dist(hold, element)
        ok = (p.load_nose_d <= gso.LOAD_NOSE_MAX_D_MM and p.load_nose_len >= gso.LOAD_NOSE_MIN_LEN_MM + p.min_nose_clear
              and dh >= p.min_nose_clear - 1e-6 and de <= 0.01)
        ok_n &= ok
        msgs.append(f"{tag} ({sd['holder']}): {dh:.2f} mm from the housing, {de:.3f} mm from the inner block")
    out.append(("load noses bear on the GSO's inner block through the U-notch, clear of the housing", ok_n,
                f"nose {p.load_nose_d:g} mm dia (limit {gso.LOAD_NOSE_MAX_D_MM:.2f}) x {p.load_nose_len:g} mm "
                f"(limit {gso.LOAD_NOSE_MIN_LEN_MM:.2f} + {p.min_nose_clear:g}); " + "; ".join(msgs)
                + f" (limit {p.min_nose_clear:g} and 0.01)"))
    msgs, ok_b = [], True
    for tag in ("insitu", "atline"):
        sd = SEATS[tag]
        sm = L.module(SCREW_LIB[sd["screw"]], sd["screw"])
        tip = sd["seat_ax"] + sm.LEN
        eng = min(tip, sd["tapped_end_ax"]) - sd["mount_ax"]
        ok = eng >= p.min_engage_d * sm.D and tip <= sd["tapped_end_ax"] + 1e-6
        ok_b &= ok
        msgs.append(f"{tag}: {sd['screw']} ({sm.LEN:.2f} long) engages {eng:.2f} mm of the "
                    f"{sd['tapped_end_ax'] - sd['mount_ax']:.1f} mm tapped through {sd['tapped_in']}")
    out.append(("GSO bolt-down screws: thread engagement in the tapped plate (seat at the counterbore floor)", ok_b,
                "; ".join(msgs) + f" (>= {p.min_engage_d:g} x D = {p.min_engage_d * 3.505:.2f} mm, tip inside the plate)"))
    # line of sight: reed sensor down to the active reed tip, through the sight hole and the quartz
    tipx = S("reed_active").val().BoundingBox().xmin + 1.0
    z1 = S("reed_sensor").val().BoundingBox().zmin
    ray = cq.Workplane("XY").circle(1.0).extrude(z1 - (-2.9)).translate((tipx, 2.5, -2.9))
    bl = blocked_by(parts, ray, {"reed_sensor", "reed_active"})
    out.append(("reed readout sees the reed tip", not bl, "clear" if not bl else "blocked by " + ", ".join(bl)))
    ox, oy, oz = p.atline_at
    xs, ys, zc = p.x_spec + ox, p.y_spec + oy, p.opt_z + oz
    A = build_atline(p, "retracted")
    obj = A["_obj"]
    dx = abs(obj[0] - p.x_spec)
    out.append(("lens object plane on the forest (63-729, depth of field 1.9 mm)", dx <= p.lens_obj_tol
                and abs(obj[2] - p.opt_z) < 1e-6, f"{dx:.2f} mm from the forest's center (limit {p.lens_obj_tol} mm)"))
    front = S("atline_lens").val().BoundingBox().xmin
    ray = cyl_x(0.4, xs + p.pillar / 2, front - 0.5, ys, zc)
    bl = blocked_by(parts, ray, {"atline_lens", "forest_atline"})
    out.append(("side camera sees the forest sidewall", not bl, "clear" if not bl else "blocked by " + ", ".join(bl)))
    outf = S("atline_collimator").val().BoundingBox().xmax
    ray = cyl_x(0.4, outf + 0.5, xs - p.pillar / 2, ys, zc)
    bl = blocked_by(parts, ray, {"atline_collimator", "forest_atline"})
    out.append(("backlight reaches the forest", not bl, "clear" if not bl else "blocked by " + ", ".join(bl)))
    # displacement sensor: beam clear to the flag, flag within range in every configuration
    rng = []
    for config in ("retracted", "loaded"):
        P = build(p, config, fault)
        fl = P["atline_flag"]["shape"].val().BoundingBox().zmax
        rng.append(P["atline_laser_sensor"]["shape"].val().BoundingBox().zmin - fl)
    lo, hi = p.laser_range
    beam_x = xs + p.flag_dx
    ray = cyl_z(0.5, parts["atline_flag"]["shape"].val().BoundingBox().zmax + 0.01,
                parts["atline_laser_sensor"]["shape"].val().BoundingBox().zmin - 0.01, beam_x, ys)
    bl = blocked_by(parts, ray, {"atline_laser_sensor", "atline_flag"})
    ok = not bl and all(lo <= r <= hi for r in rng)
    out.append(("displacement sensor sees the flag within its 26 to 34 mm range", ok,
                ("clear; " if not bl else "blocked by " + ", ".join(bl) + "; ") +
                "distance " + ", ".join(f"{r:.1f}" for r in rng) + " mm (retracted, loaded; parked for transfer)"))
    # tool access: hex keys must reach the screws that are fastened in place
    acc = []
    P = build_insitu(Params(**{**asdict(p), "stroke_ret": 25.4}), c, "retracted", fault)
    keep = {"probe_kf_tee", "probe_reducer_reactor", "probe_reducer_bellows", "probe_bellows", "probe_cell_hub",
            "kf_ring_j2", "kf_ring_j3", "kf_clamp_j2", "kf_clamp_j3", "probe_frame"}
    for n in ("screw_hub_1", "screw_hub_2"):
        bb = P[n]["shape"].val().BoundingBox()
        x = (bb.xmin + bb.xmax) / 2
        key = line((x, bb.ymin - 0.5, 0), (x, -c["tee_a"] - 20, 0), 1.6)
        hit = [m for m in keep if bbox_overlap(key, P[m]["shape"]) and vol(key.intersect(P[m]["shape"])) > 1e-3]
        if hit:
            acc.append(f"{n} (stroke 25.4, before the cell plate): {', '.join(hit)}")
    P = build_insitu(p, c, "retracted", fault)
    keep2 = keep | {"probe_load_cell", "probe_cell_plate", "probe_overload_cartridge", "screw_cell_insitu"}
    for n in ("screw_lug_1", "screw_lug_2"):
        bb = P[n]["shape"].val().BoundingBox()
        x, z = (bb.xmin + bb.xmax) / 2, (bb.zmin + bb.zmax) / 2
        key = line((x, bb.ymin - 0.5, z), (x, -c["tee_a"] - 20, z), 1.6)
        hit = [m for m in keep2 if bbox_overlap(key, P[m]["shape"]) and vol(key.intersect(P[m]["shape"])) > 1e-3]
        if hit:
            acc.append(f"{n} (working stroke, branch open): {', '.join(hit)}")
    bb = parts["screw_cell_atline"]["shape"].val().BoundingBox()
    x, y = (bb.xmin + bb.xmax) / 2, (bb.ymin + bb.ymax) / 2
    key = line((x, y, bb.zmin - 0.5), (x, y, bb.zmin - 30.0), 1.6)
    hit = blocked_by(parts, key, {"screw_cell_atline"})
    if hit:
        acc.append(f"screw_cell_atline from below: {', '.join(hit)}")
    for j in ("j1", "j2", "j3", "j4", "j5", "j6"):
        wb = parts[f"kf_clamp_{j}"]["shape"].val().BoundingBox()
        top = cq.Workplane("XY").box(30, 30, 40).translate(((wb.xmin + wb.xmax) / 2, (wb.ymin + wb.ymax) / 2, wb.zmax + 20))
        hit = blocked_by(parts, top, {f"kf_clamp_{j}"})
        if hit:
            acc.append(f"wing nut {j}: {', '.join(hit)}")
    out.append(("tool access: hub, lug and at-line cell screws reach a 7/64 in. key; wing nuts have hand room above",
                not acc, "all clear" if not acc else "; ".join(acc)))
    # robot corridor: the carrier lifts, then slides out toward -y; the swept volume must be empty
    parts = build(p, "transfer", fault)
    S = lambda n: parts[n]["shape"]  # noqa: E731
    moving = [n for n, d in parts.items() if d.get("moves") == "robot"]
    sweep = None
    for n in moving:
        s_ = S(n).translate((0, 0, p.robot_lift))
        bb = s_.val().BoundingBox()
        sw = box(bb.xmin, bb.xmax, bb.ymin - p.robot_reach, bb.ymax, bb.zmin, bb.zmax)
        sweep = sw if sweep is None else sweep.union(sw)
    bl = blocked_by(parts, sweep, set(moving))
    out.append(("robot corridor: carrier lifts 3 mm and slides out 160 mm", not bl,
                "clear" if not bl else "blocked by " + ", ".join(bl)))
    return out


# ---------------------------------------------------------------------------------------- outputs
def export(parts, out: Path) -> None:
    """One STEP of the module (context parts left out), gzipped: about 10 MB raw, mostly the
    breadboard's 288 tapped holes and the bought parts' detail (gunzip before opening)."""
    import gzip
    import shutil
    import tempfile
    assy = cq.Assembly(name="mechanical_module_revB")
    for n, d in parts.items():
        if d["group"] != "context":
            assy.add(d["shape"], name=n, color=cq.Color(d["color"]))
    with tempfile.TemporaryDirectory() as td:
        raw = Path(td) / "mechanical_module_revB.step"
        assy.export(str(raw))
        with open(raw, "rb") as fi, open(out / "mechanical_module_revB.step.gz", "wb") as fo:
            with gzip.GzipFile(filename="mechanical_module_revB.step", mode="wb", fileobj=fo, mtime=0) as gz:
                shutil.copyfileobj(fi, gz)


def report(parts, results, p, out: Path, files, cad: str) -> None:
    try:
        commit = subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True,
                                check=True).stdout.strip()
    except Exception:
        commit = "unknown"
    vers = []
    for pkg in ("cadquery", "cadquery-ocp", "pyvista", "vtk", "numpy", "imageio", "imageio-ffmpeg"):
        try:
            vers.append(f"{pkg} {metadata.version(pkg)}")
        except metadata.PackageNotFoundError:
            pass
    used = ", ".join(f"{v}/{pn}: {u}" for (v, pn), u in sorted(L.USED.items()))
    Lr = ["# CAD report: mechanical testing module, revision B (vendor part library)", "",
          f"Built by `design/mechanical/cad/model.py --cad {cad}` at commit `{commit}` (the commit before these outputs).",
          "Bought parts come from `cad/library/` (see `../LIBRARY.md`); the reactor is a placeholder for the growth child's.",
          "Units: millimeters.", "", "| Part | Group | Material | Volume (cm3) | Mass (g) | BOM | Library source |",
          "|---|---|---|---|---|---|---|"]
    for n, d in parts.items():
        v = vol(d["shape"]) / 1000
        rho = DENSITY.get(d["material"])
        Lr.append(f"| {n} | {d['group']} | {d['material'] or 'bought'} | {v:.2f} | "
                  f"{f'{v * rho:.1f}' if rho else 'not modeled'} | {d['bom']} | {d.get('source') or 'drawn here'} |")
    Lr += ["", "| Check | Result | Detail |", "|---|---|---|"]
    Lr += [f"| {c} | {'pass' if ok else 'FAIL'} | {m} |" for c, ok, m in results]
    Lr += ["", "Library geometry used: " + used, "",
           "Parameters: " + ", ".join(f"{k}={v}" for k, v in asdict(p).items()), "",
           "Files: " + ", ".join(files), "", "Versions: " + ", ".join(vers), ""]
    (out / "report.md").write_text("\n".join(Lr))
    keep = [n for n in parts if parts[n]["group"] != "context" and parts[n]["bom"] != "specimen"]
    (out / "parts.txt").write_text("\n".join(keep) + "\n")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=Path(__file__).resolve().parent / "out")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--cad", choices=["own", "vendor"], default="own",
                    help="own: our reconstructions (default, the same everywhere); vendor: cached vendor STEP files")
    ap.add_argument("--qf50x", choices=["drawing", "cad"], default="drawing",
                    help="QF50XQF40 length: Lesker's drawing (43.18, default) or its 3D model (39.878); checks only")
    ap.add_argument("--fault", choices=["narrow-sheath", "long-cell", "low-pressure", "short-reach", "fat-nose",
                                        "short-bolt", "tc-bend"], default=None,
                    help="plant a fault to show the checks fail")
    a = ap.parse_args()
    L.PREFER = a.cad
    a.out.mkdir(parents=True, exist_ok=True)
    p = Params()
    p.qf50x_cad_true = a.qf50x == "cad"
    if a.fault == "low-pressure":
        p.min_reactor_kPa = 1.3     # low-pressure growth: the bellows feedthrough is overloaded
    if a.fault == "long-cell":
        p.spider_x = 250.0      # sheath pulled toward the furnace (kept for the old fault's name)
        p.furnace_len = 900.0   # a longer heated length: the load cell is too close
    if a.fault == "short-reach":
        p.drv_contact_ext = 26.0    # the DRV225 meets the pad late: not enough stroke left
    if a.fault == "fat-nose":
        p.load_nose_d = 8.0         # the old 8 mm holder face: bears on the GSO's housing, not its inner block
    if a.fault == "short-bolt":
        p.cell_screw = "92196A148"  # 6-32 x 1/2 in.: ends in the counterbore, no thread in the plate
    if a.fault == "tc-bend":
        p.tc_leg_dx = 0.0           # the old square first leg: at 5 x D the bend starts 0.9 mm from the junction
    results = check(p, a.fault)
    parts = build(p, "retracted", a.fault)
    files = []
    if not a.fault and a.cad == "own" and a.qf50x == "drawing":
        export(parts, a.out)
        files = ["mechanical_module_revB.step.gz", "parts.txt", "report.md"]
        if a.render:
            from render import render_all
            files += render_all(build, p, a.out, options=commercial_options(p))
        report(parts, results, p, a.out, files, a.cad)
    for c, ok, m in results:
        print(f"{'pass' if ok else 'FAIL'}  {c}: {m}")
    return 0 if all(ok for _, ok, _ in results) else 1


if __name__ == "__main__":
    sys.exit(main())
