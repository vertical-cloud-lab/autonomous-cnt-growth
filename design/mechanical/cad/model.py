#!/usr/bin/env python3
"""Mechanical-testing module, concept round 2 (KF40): an in-situ probe on the reactor's end cap and an
at-line test station beside it (CadQuery). Every dimension is in millimeters.

    python model.py --out /tmp/mech-cad              build, export STEP and STL, run the checks
    xvfb-run -a -s "-screen 0 1920x1080x24" python model.py --out out --render
                                                     also write stills, an animation (MP4, GIF)
    python model.py --out /tmp/x --fault narrow-sheath    plant a fault: the checks must fail

What is mine and what is context: the reactor tube, furnace and end cap are PLACEHOLDERS for the
growth child's reactor (design/growth/, not decided); they are drawn only so the probe has
something to mount on. Bought parts are envelopes from datasheet dimensions, not the makers' STEP
files (none fetched yet): each is flagged in PARAM_SOURCES and in ../README.md ("measured vs
assumed"). Replace them with vendor STEP files before any fit is trusted.

Checks (exit 1 on any failure): exact pairwise interference in the retracted and loaded
configurations (allowed contacts listed), clearances with their limits, line of sight for the
reed readout, the side camera, the backlight and the displacement sensor, a robot corridor sweep
for the specimen carrier, the probe stroke, and the load cell's distance from the heated zone.
"""
from __future__ import annotations

import argparse
import itertools
import json
import subprocess
import sys
from dataclasses import asdict, dataclass
from importlib import metadata
from pathlib import Path

import cadquery as cq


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
    cap_bore: float = 34.8       # KF40 on 1 1/2 in tube (0.065 in wall): 34.8 mm bore; flange OD 55 mm
    kf_od: float = 55.0          # ISO 2861 KF40 flange OD
    tee_len: float = 80.0        # envelope, unconfirmed: KF40 tee length (BOM M27, McMaster 4518K22)
    tee_od: float = 38.1         # McMaster 4518K22: 1 1/2 in tube OD (parts lookup 2026-12-09)
    tee_branch: float = 45.0     # envelope, unconfirmed: axis to side flange face
    # In-situ probe (this module).
    bellows_len: float = 60.0    # envelope, unconfirmed: Accu-Glass PHTL-K40-1 (BOM M20); replace with its drawing
    bellows_od: float = 44.0     # envelope, unconfirmed
    stroke: float = 25.4         # Accu-Glass PHTL-K40-1: 1 in travel; DRV225 has 25 mm; REQ-502 needs 5 mm
    bellows_axial_max_N: float = 22.2   # Accu-Glass PHTL-K40-1: 5 lb axial load (parts lookup 2026-12-09)
    min_reactor_kPa: float = 80.0       # agent-proposed: probe rated for near-atmospheric growth only
    ambient_kPa: float = 86.0           # Provo, about 1400 m (typical barometric pressure)
    shaft_d: float = 6.0         # envelope, unconfirmed
    sheath_od: float = 14.0      # agent-proposed fused quartz tube 14/10 mm (reference sheath)
    sheath_id: float = 10.0      # agent-proposed
    cup_od: float = 24.0         # agent-proposed sample cup at the sheath's hot end
    cup_id: float = 20.0         # agent-proposed
    cup_len: float = 34.0        # agent-proposed
    cup_bottom_x: float = -14.0  # agent-proposed: cup bottom just upstream of the hot-zone center
    pushrod_d: float = 6.0       # fused quartz rod (BOM M24)
    cell_d: float = 19.0         # envelope, unconfirmed: miniature 1 N load cell (BOM M02, DEC-512)
    cell_len: float = 25.0       # envelope, unconfirmed
    spider_x: float = 400.0      # agent-proposed: sheath mount inside the cold end
    shield_x: float = 300.0      # agent-proposed: radiation shield between hot zone and load cell
    substrate: float = 8.0       # agent-proposed: 8 mm square silicon chip
    substrate_t: float = 0.5     # silicon wafer thickness
    forest_side: float = 4.0     # agent-proposed patterned catalyst square
    forest_h: float = 1.0        # agent-proposed forest height drawn
    tip_d: float = 1.0           # REQ-504: 1 mm flat punch
    tip_len: float = 4.0         # agent-proposed
    tip_gap: float = 0.3         # agent-proposed retracted gap above the forest
    indent: float = 0.3          # agent-proposed indentation depth in the loaded configuration
    reed_len: float = 15.0       # sizing.py: 15 mm reed
    reed_w: float = 4.0          # agent-proposed
    reed_t_draw: float = 0.1     # drawn thicker than the real 0.025 mm foil so it shows
    reed_patch: float = 5.0      # agent-proposed forest patch near the active reed's root
    reed_sensor_gap: float = 40.0  # agent-proposed: sensor face above the furnace top
    min_rod_clearance: float = 1.0     # agent-proposed: quartz rod must not rub the sheath
    min_cup_wall_clearance: float = 5.0  # agent-proposed: gas flow and expansion around the cup
    min_cell_from_hot: float = 150.0   # agent-proposed: load cell this far outside the heated length
    # At-line station (this module). Local origin: breadboard top, center; placed by atline_at.
    base: float = 300.0          # Thorlabs MB3030/M is 300 x 300 x 12.7 mm (datasheet)
    base_t: float = 12.7         # Thorlabs MB3030/M (datasheet)
    column_w: float = 60.0       # agent-proposed machined 6061 column (BOM M12)
    column_d: float = 50.0       # agent-proposed
    column_h: float = 280.0      # agent-proposed
    column_y: float = 70.0       # agent-proposed: column front face this far behind the load axis
    stage_len: float = 140.0     # envelope, unconfirmed (BOM M01)
    stage_w: float = 40.0        # envelope, unconfirmed
    stage_t: float = 30.0        # envelope, unconfirmed
    carrier_d: float = 25.4      # agent-proposed specimen carrier on a 1 in. kinematic base (BOM M16)
    carrier_t: float = 5.0       # agent-proposed
    kin_t: float = 12.0          # envelope, unconfirmed: Thorlabs KB1X1 pair height
    riser_h: float = 30.0        # agent-proposed: lifts the specimen so the lens clears the breadboard
    pillar: float = 1.5          # agent-proposed at-line forest pillar side (patterned catalyst)
    pillar_h: float = 1.0        # agent-proposed
    punch_d: float = 2.0         # REQ-504: 2 mm flat punch (larger than the pillar: uniform compression)
    atline_gap: float = 2.0      # agent-proposed retracted gap
    atline_squash: float = 0.5   # agent-proposed compression in the loaded configuration
    atline_park: float = 10.0    # agent-proposed: punch raised this much before a robot transfer
    lens_wd: float = 65.0        # envelope, unconfirmed telecentric working distance (BOM M09)
    lens_len: float = 100.0      # envelope, unconfirmed
    lens_d: float = 40.0         # envelope, unconfirmed
    robot_lift: float = 3.0      # agent-proposed lift before the carrier slides out
    robot_reach: float = 160.0   # agent-proposed slide-out distance toward the robot
    atline_at: tuple = (250.0, -430.0, -150.0)  # agent-proposed placement beside the reactor end


DENSITY = {"fused quartz": 2.2, "stainless 304": 8.0, "silicon": 2.33, "aluminum 6061": 2.7,
           "alumina": 3.9, "tungsten carbide": 15.6, "CNT forest": 0.03}
TRANSPARENT = {"reactor_tube"}   # light passes through quartz for the line-of-sight checks
# Pairs that touch or overlap on purpose: (a, b, configurations where allowed).
ALLOWED = {
    frozenset(("probe_tip", "forest_insitu")): {"loaded"},
    frozenset(("atline_punch", "forest_atline")): {"loaded"},
}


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


def part(shape, material, color, bom, group, opacity=1.0, moves=None, explode=(0, 0, 0)):
    return dict(shape=shape, material=material, color=color, bom=bom, group=group, opacity=opacity,
                moves=moves, explode=explode)


def build(p: Params, config: str = "retracted", fault: str | None = None) -> dict[str, dict]:
    """Named parts in a configuration: 'retracted', 'loaded' or 'transfer' (punch parked)."""
    parts: dict[str, dict] = {}
    r_o, r_i = p.tube_od / 2, p.tube_od / 2 - p.tube_wall
    half = p.tube_len / 2

    # ---- reactor context (placeholders) ----
    parts["reactor_tube"] = part(tube_x(r_o, r_i, -half, half), "fused quartz", "#cfe8f3",
                                 "growth child (placeholder)", "context", opacity=0.25)
    fur = box(-p.furnace_len / 2, p.furnace_len / 2, -p.furnace_w / 2, p.furnace_w / 2,
              -p.furnace_w / 2, p.furnace_w / 2)
    fur = fur.cut(cyl_x(p.furnace_bore / 2, -p.furnace_len, p.furnace_len))
    fur = fur.cut(cyl_z(p.sight_hole_d / 2, 0, p.furnace_w, x=p.sight_hole_x))
    parts["reactor_furnace"] = part(fur, None, "#9a9a9a", "growth child (placeholder)", "context", opacity=0.18)
    x_in = half - p.cap_recess + 2.0               # tube end stops 2 mm short of the recess bottom
    cap = cyl_x(p.cap_od / 2, x_in, x_in + p.cap_len)
    cap = cap.cut(cyl_x(r_o + 0.3, x_in - 1, x_in + p.cap_recess))
    cap = cap.cut(cyl_x(p.cap_bore / 2, x_in, x_in + p.cap_len + 1))
    parts["reactor_end_cap"] = part(cap, "stainless 304", "#b8c4ce", "growth child (placeholder)", "context")
    x_cap_out = x_in + p.cap_len

    # ---- in-situ probe: outside the gas envelope ----
    # KF25 tee on the cap's axial port: straight through for the probe, side branch for the
    # electrical feedthrough that carries the load cell and thermocouple wires out of the gas
    tee_len = p.tee_len
    tee = tube_x(p.kf_od / 2, p.cap_bore / 2, x_cap_out, x_cap_out + 6)
    tee = tee.union(tube_x(p.tee_od / 2, p.cap_bore / 2, x_cap_out + 6, x_cap_out + tee_len - 6))
    tee = tee.union(tube_x(p.kf_od / 2, p.cap_bore / 2, x_cap_out + tee_len - 6, x_cap_out + tee_len))
    xb = x_cap_out + tee_len / 2
    branch = cyl_y(p.tee_od / 2, -p.tee_branch, 0, xb, 0).union(
        cyl_y(p.kf_od / 2, -p.tee_branch, -p.tee_branch + 6, xb, 0))
    branch = branch.cut(cyl_y(p.cap_bore / 2, -p.tee_branch - 1, 0, xb, 0))
    tee = tee.union(branch).cut(cyl_x(p.cap_bore / 2, x_cap_out - 1, x_cap_out + tee_len + 1))
    parts["probe_kf_tee"] = part(tee, "stainless 304", "#b8c4ce", "M27", "insitu")
    ft = cyl_y(p.kf_od / 2, -p.tee_branch - 10, -p.tee_branch, xb, 0).union(
        box(xb - 16, xb + 16, -p.tee_branch - 30, -p.tee_branch - 10, -8, 8))
    parts["probe_feedthrough"] = part(ft, "stainless 304", "#7f8c8d", "M23", "insitu")
    x0b = x_cap_out + tee_len
    kf = tube_x(p.kf_od / 2, p.cap_bore / 2, x0b, x0b + 10)
    bel = tube_x(p.bellows_od / 2, p.shaft_d / 2 + 2, x0b + 10, x0b + 10 + p.bellows_len)
    endp = tube_x(p.kf_od / 2, p.shaft_d / 2 + 0.5, x0b + 10 + p.bellows_len, x0b + 20 + p.bellows_len)
    parts["probe_bellows"] = part(kf.union(bel).union(endp), "stainless 304", "#c9d1d8", "M20", "insitu")  # KF40
    x_bel_end = x0b + 20 + p.bellows_len
    plate_z0 = -p.cap_od / 2 - 6
    plate = box(x_in + 5, x_bel_end + p.stroke + 150, -30, 30, plate_z0, plate_z0 + 6)
    parts["probe_frame"] = part(plate, "aluminum 6061", "#d0d4d8", "M12", "insitu")
    st_x0 = x_bel_end + p.stroke + 10
    parts["probe_stage"] = part(box(st_x0, st_x0 + 140, -20, 20, plate_z0 + 6, plate_z0 + 36),
                                None, "#2f3640", "M21", "insitu")
    # Moving parts: the stage carriage pushes the shaft; in 'loaded' they move by gap + indent.
    dx = -(p.tip_gap + p.indent) if config == "loaded" else 0.0
    carriage_x0 = st_x0 - 12
    mov = []
    parts["probe_pusher"] = part(box(carriage_x0 + dx, carriage_x0 + 12 + dx, -12, 12, plate_z0 + 6, 8),
                                 "aluminum 6061", "#e0a040", "M12", "insitu", moves="probe")
    # ---- in-situ probe: inside the gas envelope ----
    sheath_id = p.sheath_id if fault != "narrow-sheath" else p.pushrod_d + 0.4
    x_spider = p.spider_x
    x_cell1 = x_spider + 15 + p.cell_len
    parts["probe_shaft"] = part(cyl_x(p.shaft_d / 2, x_cell1 + dx, carriage_x0 + dx), "stainless 304",
                                "#8c99a6", "M20", "insitu", moves="probe")
    parts["probe_load_cell"] = part(cyl_x(p.cell_d / 2, x_spider + 15 + dx, x_cell1 + dx), None,
                                    "#3c78d8", "M02", "insitu", moves="probe")
    floor = p.cup_bottom_x + 4.0                   # inner face of the cup bottom
    forest_top = floor + 4.0 + p.substrate_t + p.forest_h
    tip_x0 = forest_top + p.tip_gap + dx
    parts["probe_tip"] = part(cyl_x(p.tip_d / 2, tip_x0, tip_x0 + p.tip_len), "alumina", "#f4f1e8",
                              "M25", "insitu", moves="probe")
    parts["probe_pushrod"] = part(cyl_x(p.pushrod_d / 2, tip_x0 + p.tip_len, x_spider + 15 + dx),
                                  "fused quartz", "#e8f4fa", "M24", "insitu", moves="probe")
    # reference sheath (fixed): tube from the cup to the spider, cup with gas windows at the hot end
    sheath = tube_x(p.sheath_od / 2, sheath_id / 2, p.cup_bottom_x + p.cup_len, x_spider + 10)
    cup = cyl_x(p.cup_od / 2, p.cup_bottom_x, p.cup_bottom_x + p.cup_len)
    cup = cup.cut(cyl_x(p.cup_id / 2, p.cup_bottom_x + 4.0, p.cup_bottom_x + p.cup_len - 3))
    cup = cup.cut(cyl_x(sheath_id / 2, p.cup_bottom_x + p.cup_len - 4, p.cup_bottom_x + p.cup_len + 1))
    cup = cup.cut(box(p.cup_bottom_x + 8, p.cup_bottom_x + p.cup_len - 6, -p.cup_od, p.cup_od, -5, 5))
    parts["probe_sheath"] = part(sheath.union(cup), "fused quartz", "#d6eef7", "M30", "insitu", opacity=0.55)
    spool_ro = p.cap_bore / 2 - 0.05                # sleeve held in the cap's KF40 bore
    sp = tube_x(spool_ro - 2.5, p.sheath_od / 2, x_spider, x_spider + 10)
    import math
    for ang in (0, 120, 240):
        y, z = 11.0 * math.cos(math.radians(ang)), 11.0 * math.sin(math.radians(ang))
        sp = sp.cut(cyl_x(2.0, x_spider - 1, x_spider + 11, y, z))       # gas holes
    sp = sp.union(tube_x(spool_ro, spool_ro - 2.5, x_spider, x_cap_out - 5))
    parts["probe_spider"] = part(sp, "stainless 304", "#a7b3bf", "M29", "insitu")
    sh = tube_x(r_i - 1.5, p.sheath_od / 2 + 0.25, p.shield_x, p.shield_x + 3)
    import math
    for ang in range(0, 360, 60):
        sh = sh.cut(cyl_x(3.0, p.shield_x - 1, p.shield_x + 4, 15 * math.cos(math.radians(ang)),
                          15 * math.sin(math.radians(ang))))
    parts["probe_heat_shield"] = part(sh, "alumina", "#efe9dc", "M31", "insitu")
    # specimen in the cup: substrate on a 4 mm alumina post, forest toward the tip
    post = box(floor, floor + 4.0, -2.5, 2.5, -2.5, 2.5)
    parts["probe_substrate_post"] = part(post, "alumina", "#efe9dc", "M31", "insitu")
    s0 = floor + 4.0
    parts["substrate_insitu"] = part(box(s0, s0 + p.substrate_t, -p.substrate / 2, p.substrate / 2,
                                         -p.substrate / 2, p.substrate / 2), "silicon", "#3a4a8a",
                                     "specimen", "insitu")
    f = p.forest_side / 2
    parts["forest_insitu"] = part(box(s0 + p.substrate_t, forest_top, -f, f, -f, f), "CNT forest",
                                  "#1d1d1d", "specimen", "insitu")
    # reed pair on a clamp under the cup bottom: active (forest near the root) and reference (bare)
    cl_x0 = p.cup_bottom_x - 8
    parts["reed_clamp"] = part(box(cl_x0, p.cup_bottom_x, -6, 6, -9, -3), "alumina", "#efe9dc",
                               "M31", "insitu")
    rx0 = cl_x0 - p.reed_len
    parts["reed_active"] = part(box(rx0, cl_x0, 0.5, 0.5 + p.reed_w, -3, -3 + p.reed_t_draw),
                                "stainless 304", "#c0c8d0", "M40", "insitu")
    parts["reed_reference"] = part(box(rx0, cl_x0, -0.5 - p.reed_w, -0.5, -3, -3 + p.reed_t_draw),
                                   "stainless 304", "#c0c8d0", "M40", "insitu")
    parts["forest_reed"] = part(box(cl_x0 - p.reed_patch, cl_x0, 0.5, 0.5 + p.reed_w,
                                    -3 + p.reed_t_draw, -3 + p.reed_t_draw + 0.5), "CNT forest",
                                "#1d1d1d", "specimen", "insitu")
    zs = p.furnace_w / 2 + p.reed_sensor_gap
    parts["reed_sensor"] = part(box(p.sight_hole_x - 25, p.sight_hole_x + 25, -10, 30, zs, zs + 65),
                                None, "#d9822b", "M36", "insitu")

    # ---- at-line station (local frame, then moved by atline_at) ----
    A: dict[str, dict] = {}
    b2 = p.base / 2
    A["atline_base"] = part(box(-b2, b2, -b2, b2, -p.base_t, 0), "aluminum 6061", "#cfd3d6", "M11", "atline")
    feet = None
    for sx, sy in itertools.product((-1, 1), (-1, 1)):
        c = cyl_z(12.5, -p.base_t - 12, -p.base_t, sx * (b2 - 30), sy * (b2 - 30))
        feet = c if feet is None else feet.union(c)
    A["iso_feet"] = part(feet, None, "#333333", "M17", "atline")
    cy0 = p.column_y
    A["atline_column"] = part(box(-p.column_w / 2, p.column_w / 2, cy0, cy0 + p.column_d, 0, p.column_h),
                              "aluminum 6061", "#b9c2ca", "M12", "atline")
    z_kin = p.riser_h
    pillar_top = z_kin + p.kin_t + p.carrier_t + p.substrate_t + p.pillar_h
    dz = {"loaded": -(p.atline_gap + p.atline_squash), "transfer": p.atline_park}.get(config, 0.0)
    arm_z0_ret = pillar_top + p.atline_gap + 3.0 + 12.0 + 22.0 + 20.0
    punch_z0 = pillar_top + p.atline_gap + dz
    # stack on the load axis (x = 0, y = 0), top down: arm, piezo, load cell, tip holder, punch
    hold_z0 = punch_z0 + 3.0
    cell_z0 = hold_z0 + 12.0
    piezo_z0 = cell_z0 + 22.0
    arm_z0 = piezo_z0 + 20.0
    A["atline_punch"] = part(cyl_z(p.punch_d / 2, punch_z0, hold_z0), "tungsten carbide", "#7d7d7d",
                             "M13", "atline", moves="atline")
    A["atline_tip_holder"] = part(cyl_z(5.0, hold_z0, cell_z0), "stainless 304", "#a7b3bf", "M29", "atline",
                                  moves="atline")
    A["atline_load_cell_1n"] = part(box(-10, 10, -4, 4, cell_z0, piezo_z0), None, "#3c78d8", "M02",
                                    "atline", moves="atline")
    A["atline_piezo"] = part(cyl_z(5.0, piezo_z0, arm_z0), None, "#8e44ad", "M06", "atline", moves="atline")
    A["atline_arm"] = part(box(-15, 15, -15, cy0 - p.stage_t - 6, arm_z0, arm_z0 + 12), "aluminum 6061",
                           "#e0a040", "M12", "atline", moves="atline")
    A["atline_flag"] = part(box(-50, -15, 26, 34, arm_z0, arm_z0 + 3), "aluminum 6061", "#e0a040", "M12",
                            "atline", moves="atline")
    sz0 = arm_z0_ret - 40.0
    A["atline_z_stage"] = part(box(-p.stage_w / 2, p.stage_w / 2, cy0 - p.stage_t, cy0, sz0, sz0 + p.stage_len),
                               None, "#2f3640", "M01", "atline")
    A["atline_carriage"] = part(box(-p.stage_w / 2 + 2, p.stage_w / 2 - 2, cy0 - p.stage_t - 6,
                                    cy0 - p.stage_t, arm_z0 - 20, arm_z0 + 30), None, "#4a5460", "M01",
                                "atline", moves="atline")
    A["atline_laser_sensor"] = part(box(-60, -24, 22, 46, 20, 85), None, "#d9822b", "M05", "atline")
    A["specimen_riser"] = part(box(-20, 20, -20, 20, 0, z_kin), "aluminum 6061", "#cfd3d6", "M12", "atline")
    A["kinematic_base"] = part(box(-12.7, 12.7, -12.7, 12.7, z_kin, z_kin + p.kin_t), "stainless 304",
                               "#8c99a6", "M16", "atline")
    A["specimen_carrier"] = part(cyl_z(p.carrier_d / 2, z_kin + p.kin_t, z_kin + p.kin_t + p.carrier_t),
                                 "stainless 304", "#c9d1d8", "M29", "atline", moves="robot")
    sb = z_kin + p.kin_t + p.carrier_t
    A["substrate_atline"] = part(box(-4, 4, -4, 4, sb, sb + p.substrate_t), "silicon", "#3a4a8a", "specimen",
                                 "atline", moves="robot")
    hp = p.pillar / 2
    A["forest_atline"] = part(box(-hp, hp, -hp, hp, sb + p.substrate_t, pillar_top), "CNT forest", "#1d1d1d",
                              "specimen", "atline", moves="robot")
    zc = sb + p.substrate_t + p.pillar_h / 2
    lx0 = p.lens_wd
    A["atline_lens"] = part(cyl_x(p.lens_d / 2, lx0, lx0 + p.lens_len, 0, zc + 0.0).translate((0, 0, 0)),
                            None, "#222222", "M09", "atline")
    A["atline_camera"] = part(box(lx0 + p.lens_len, lx0 + p.lens_len + 30, -15, 15, zc - 15, zc + 15), None,
                              "#555555", "M08", "atline")
    A["camera_mount"] = part(box(lx0 + 20, lx0 + 80, -15, 15, 0, zc - p.lens_d / 2), "aluminum 6061",
                             "#cfd3d6", "M12", "atline")
    A["atline_backlight"] = part(cyl_x(15, -lx0 - 40, -lx0, 0, zc), None, "#f1c40f", "M10", "atline")
    A["backlight_mount"] = part(box(-lx0 - 35, -lx0 - 5, -10, 10, 0, zc - 15), "aluminum 6061", "#cfd3d6",
                                "M12", "atline")
    # four-point bend carrier parked on the breadboard (swapped in by the robot)
    bx, by = 90.0, -95.0
    bend = box(bx - 15, bx + 15, by - 8, by + 8, 0, 8)
    A["bend_fixture"] = part(bend, "aluminum 6061", "#cfd3d6", "M12", "atline")
    rollers = None
    for xr in (-7.5, 7.5):
        rr = cyl_y(1.0, by - 6, by + 6, bx + xr, 9.0)
        rollers = rr if rollers is None else rollers.union(rr)
    A["bend_rollers"] = part(rollers, "stainless 304", "#8c99a6", "M15", "atline")
    A["bend_foil"] = part(box(bx - 11, bx + 11, by - 2.5, by + 2.5, 10.0, 10.05), "stainless 304", "#e3e7ea",
                          "M40", "atline")
    A["forest_bend"] = part(box(bx - 2.5, bx + 2.5, by - 2.5, by + 2.5, 10.05, 10.55), "CNT forest", "#1d1d1d",
                            "specimen", "atline")
    ox, oy, oz = p.atline_at
    for n, d in A.items():
        d["shape"] = d["shape"].translate((ox, oy, oz))
        parts[n] = d
    return parts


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


def check(p: Params, fault: str | None = None) -> list[tuple[str, bool, str]]:
    out = []
    for config in ("retracted", "loaded"):
        parts = build(p, config, fault)
        hits = []
        for a, b in itertools.combinations(parts, 2):
            sa, sb = parts[a]["shape"], parts[b]["shape"]
            if not bbox_overlap(sa, sb):
                continue
            v = vol(sa.intersect(sb))
            if v > 1e-3 and config not in ALLOWED.get(frozenset((a, b)), set()):
                hits.append(f"{a} / {b} ({v:.3f} mm3)")
        n = len(parts)
        out.append((f"interference, {config} ({n} parts, {n * (n - 1) // 2} pairs)", not hits,
                    "no overlap" if not hits else "; ".join(hits[:8])))
        if config == "loaded":
            v = vol(parts["probe_tip"]["shape"].intersect(parts["forest_insitu"]["shape"]))
            out.append(("loaded: in-situ punch is in the forest", v > 1e-3, f"{v:.3f} mm3 (intended)"))
            v = vol(parts["atline_punch"]["shape"].intersect(parts["forest_atline"]["shape"]))
            out.append(("loaded: at-line punch compresses the forest", v > 1e-3, f"{v:.3f} mm3 (intended)"))
    parts = build(p, "retracted", fault)
    S = lambda n: parts[n]["shape"]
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
    import math as _m
    area = _m.pi * (p.bellows_od / 2) ** 2 * 1e-6
    f_p = (p.ambient_kPa - p.min_reactor_kPa) * 1e3 * area
    out.append(("bellows axial load at the lowest rated reactor pressure", f_p <= p.bellows_axial_max_N,
                f"{f_p:.1f} N at {p.min_reactor_kPa:g} kPa (limit {p.bellows_axial_max_N} N, PHTL-K40-1)"))
    need = p.forest_h + p.tip_gap + 3.0
    out.append(("probe stroke covers the forest plus margin (REQ-502)", p.stroke >= max(5.0, need),
                f"stroke {p.stroke} mm, need {max(5.0, need):.1f} mm"))
    # line of sight: reed sensor down to the active reed tip, through the sight hole and the quartz
    tipx = S("reed_active").val().BoundingBox().xmin + 1.0
    z1 = S("reed_sensor").val().BoundingBox().zmin
    ray = cq.Workplane("XY").circle(1.0).extrude(z1 - (-2.9)).translate((tipx, 2.5, -2.9))
    bl = blocked_by(parts, ray, {"reed_sensor", "reed_active"})
    out.append(("reed readout sees the reed tip", not bl, "clear" if not bl else "blocked by " + ", ".join(bl)))
    ox, oy, oz = p.atline_at
    zc = oz + p.riser_h + p.kin_t + p.carrier_t + p.substrate_t + p.pillar_h / 2
    ray = cyl_x(0.4, ox + p.pillar / 2, ox + p.lens_wd, oy, zc)
    bl = blocked_by(parts, ray, {"atline_lens", "forest_atline"})
    out.append(("side camera sees the forest sidewall", not bl, "clear" if not bl else "blocked by " + ", ".join(bl)))
    ray = cyl_x(0.4, ox - p.lens_wd, ox - p.pillar / 2, oy, zc)
    bl = blocked_by(parts, ray, {"atline_backlight", "forest_atline"})
    out.append(("backlight reaches the forest", not bl, "clear" if not bl else "blocked by " + ", ".join(bl)))
    fz = S("atline_flag").val().BoundingBox().zmin
    sz = S("atline_laser_sensor").val().BoundingBox().zmax
    ray = cyl_z(1.0, sz, fz, ox - 40, oy + 30)
    bl = blocked_by(parts, ray, {"atline_laser_sensor", "atline_flag"})
    out.append(("displacement sensor sees the flag", not bl, "clear" if not bl else "blocked by " + ", ".join(bl)))
    # robot corridor: the carrier lifts, then slides out toward -y; the swept volume must be empty
    parts = build(p, "transfer", fault)          # punch parked before the robot moves the carrier
    S = lambda n: parts[n]["shape"]
    moving = [n for n, d in parts.items() if d.get("moves") == "robot"]
    sweep = None
    for n in moving:
        s = S(n).translate((0, 0, p.robot_lift))
        bb = s.val().BoundingBox()
        sw = box(bb.xmin, bb.xmax, bb.ymin - p.robot_reach, bb.ymax, bb.zmin, bb.zmax)
        sweep = sw if sweep is None else sweep.union(sw)
    bl = blocked_by(parts, sweep, set(moving))
    out.append(("robot corridor: carrier lifts 3 mm and slides out 160 mm", not bl,
                "clear" if not bl else "blocked by " + ", ".join(bl)))
    return out


def export(parts, out: Path) -> None:
    """One STEP of the module (context parts left out); renders write their own STL in /tmp."""
    assy = cq.Assembly(name="mechanical_module_revA")
    for n, d in parts.items():
        if d["group"] != "context":
            assy.add(d["shape"], name=n, color=cq.Color(d["color"]))
    assy.export(str(out / "mechanical_module_revA.step"))


def report(parts, results, p, out: Path, files) -> None:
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
    L = ["# CAD report: mechanical testing module, concept round 2 (KF40)", "",
         f"Built by `design/mechanical/cad/model.py` at commit `{commit}` (the commit before these outputs).",
         "Concept: every bought part is an envelope, and the reactor is a placeholder for the growth child's.",
         "Units: millimeters.", "", "| Part | Group | Material | Volume (cm3) | Mass (g) | BOM |",
         "|---|---|---|---|---|---|"]
    for n, d in parts.items():
        v = vol(d["shape"]) / 1000
        rho = DENSITY.get(d["material"])
        L.append(f"| {n} | {d['group']} | {d['material'] or 'envelope'} | {v:.2f} | "
                 f"{f'{v * rho:.1f}' if rho else 'not modeled'} | {d['bom']} |")
    L += ["", "| Check | Result | Detail |", "|---|---|---|"]
    L += [f"| {c} | {'pass' if ok else 'FAIL'} | {m} |" for c, ok, m in results]
    L += ["", "Parameters: " + ", ".join(f"{k}={v}" for k, v in asdict(p).items()), "",
          "Files: " + ", ".join(files), "", "Versions: " + ", ".join(vers), ""]
    (out / "report.md").write_text("\n".join(L))
    keep = [n for n in parts if parts[n]["group"] != "context" and parts[n]["bom"] != "specimen"]
    (out / "parts.txt").write_text("\n".join(keep) + "\n")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=Path(__file__).resolve().parent / "out")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--fault", choices=["narrow-sheath", "long-cell", "low-pressure"], default=None,
                    help="plant a fault to show the checks fail")
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    p = Params()
    if a.fault == "low-pressure":
        p.min_reactor_kPa = 1.3     # low-pressure growth: the bellows feedthrough is overloaded
    if a.fault == "long-cell":
        p.spider_x = 250.0      # load cell pulled toward the furnace: the thermal check must fail
    results = check(p, a.fault)
    parts = build(p, "retracted", a.fault)
    files = []
    if not a.fault:
        export(parts, a.out)
        files = ["mechanical_module_revA.step", "parts.txt", "report.md"]
        if a.render:
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            from render import render_all
            files += render_all(build, p, a.out)
        report(parts, results, p, a.out, files)
    for c, ok, m in results:
        print(f"{'pass' if ok else 'FAIL'}  {c}: {m}")
    return 0 if all(ok for _, ok, _ in results) else 1


if __name__ == "__main__":
    sys.exit(main())
