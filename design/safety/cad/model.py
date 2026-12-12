"""Safety and exhaust layout of the CNT growth lab: a concept model that checks itself.

Run with the CAD venv (cad-and-visualization skill), from the repository root:

    /tmp/cadvenv/bin/python design/safety/cad/model.py                  # checks and exports (what check_all runs)
    xvfb-run -a -s "-screen 0 1920x1080x24" /tmp/cadvenv/bin/python design/safety/cad/model.py --render
    /tmp/cadvenv/bin/python design/safety/cad/model.py --plant-fault    # must exit 1

It builds named parts (room, gas cabinet, cylinders and their valves, instrument enclosure, furnace and
tube, nanomaterial enclosure, ducts, detectors, O2 monitor, flow switches, E-stops, reset button, tower
light, signs, inert cylinders and brackets, the safety and control panel, mobile robot envelope and its
path), runs
the checks below, writes out/checks.md, out/parts.txt and out/safety_layout_revB.step.gz, and renders a
labeled still and a turntable (MP4 and GIF). Units: millimeters. Every size is an agent-proposed
placeholder unless PARAMS says otherwise. Rev B places the bought safety parts from the shared library
(cad/library/<vendor>/<part>/, their committed reconstructions, never a vendor file) by their mounting
datums, and the panel from panel.py. The room, the instrument enclosure, furnace, tube and the robot
envelope are still placeholders owned by other tasks. This is a layout concept for EHS and Facilities to
react to, not a design. The checks exit 1 on any failure.
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import subprocess
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out" / "cad"

# ---- parameters (mm). (value, source) ---------------------------------------------------------
PARAMS = {
    "room": ((7000, 6000, 3000), "safety_calcs.py room_m (7 x 6 x 3 m, 126 m3); REQ-930 asks for at least 40 m2 and 3 m"),
    "cabinet": ((1016.0, 516.2, 1963.4), "Matheson 1179F, cad/library/matheson/1179F (within 0.06 % of Matheson's STEP), SF22"),
    "cabinet_duct_d": (203.2, "1179F exhaust stack: 8 in. duct connection (library datum exhaust_stack)"),
    "cabinet_x0": (400, "agent-proposed: against the back (outside or shaft) wall, REQ-930"),
    "cylinder": ((180, 900), "agent-proposed: small cylinders, inventory option B (diameter, height); placeholder"),
    "inert_cylinder": ((235, 1400), "agent-proposed: size 300 cylinder, 9.25 x 55 in. (typical; confirm with the gas supplier)"),
    "enclosure": ((3000, 1200, 2000), "agent-proposed: furnace and enclosure about 3 x 1.2 m (facility/requirements.md); growth task sets it"),
    "enclosure_xy0": ((1500, 4200), "agent-proposed: 600 mm service gap to the back wall"),
    "furnace": ((350, 600), "agent-proposed clamshell envelope (diameter, length); growth task sets it"),
    "tube": ((50, 1200), "47 mm ID quartz tube (safety_calcs.py tube_id_mm, tube_len_m); OD about 50 mm"),
    "hepa": ((1200, 800, 900), "agent-proposed HEPA hood on a 900 mm bench (SF28)"),
    "hepa_xy0": ((5400, 5000), "agent-proposed; moved 100 mm right to clear the panel's working space"),
    "duct_d": (152, "6 in. branch ducts (agent-proposed; Facilities sizes them)"),
    "main_d": (300, "agent-proposed exhaust main along the back wall"),
    "detector": ((103.1, 54.0, 114.3), "Macurco GD-6 / OX-6 library parts on a surface 4S box (4 x 4 x 2-1/8 in.)"),
    "ceiling_detector_max_gap": (300, "detector maker's guidance for hydrogen: about one foot below the ceiling"),
    "robot_base": ((800, 580, 300), "MiR250 published envelope 800 x 580 x 300 mm (robotics task, PR 27, owns it)"),
    "path": ((1200, 2400), "REQ-930: mobile base path at least 1.2 m wide (width, y of its near edge)"),
    "cyl_change_zone": (900, "agent-proposed: clear depth in front of the cabinet for cylinder changes"),
    "service_gap": (600, "agent-proposed: clear gap behind the enclosure for service"),
    "exhaust_cfm": ({"cabinet": 450, "enclosure": 150, "hepa": 150}, "1179F needs 450 scfm (Matheson, library part notes); enclosure and hepa from REQ-931 and safety_calcs.py"),
    "panel_xz": ((4835.0, 1381.0), "agent-proposed: SCE-30H2408LP centered at x 4835, body bottom 1000 mm above the floor"),
    "working_space": ((914.0, 762.0, 1981.0), "NEC 110.26(A): 3 ft deep (0-150 V to ground), 30 in. wide, 6.5 ft high"),
}


def P(k):
    return PARAMS[k][0]


def box(x0, y0, z0, dx, dy, dz):
    return cq.Workplane("XY").box(dx, dy, dz, centered=False).translate((x0, y0, z0)).val()


def cyl_z(x, y, z0, d, h):
    return cq.Workplane("XY").circle(d / 2).extrude(h).translate((x, y, z0)).val()


def cyl_x(x0, y, z, d, length):  # +z rotated to +x
    return cq.Workplane("XY").circle(d / 2).extrude(length).rotate((0, 0, 0), (0, 1, 0), 90).translate((x0, y, z)).val()


def cyl_y(x, y0, z, d, length):  # +z rotated to +y
    return cq.Workplane("XY").circle(d / 2).extrude(length).rotate((0, 0, 0), (1, 0, 0), -90).translate((x, y0, z)).val()


ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "cad" / "library"))
sys.path.insert(0, str(HERE))
import libcad as LIB  # noqa: E402

V0, VX, VY, VZ = cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), cq.Vector(0, 1, 0), cq.Vector(0, 0, 1)


def lib(ref):
    """Library part reconstruction (committed geometry, never the vendor file)."""
    return LIB.load_module(ref).build("drawing")[0].val()


def at(shape, x, y, z):
    return shape.moved(cq.Location(cq.Vector(x, y, z)))


def datum_vertex(ref, name="panel_hole"):
    """A vertex at a library part's datum origin, in the part frame: placed like the part, it gives the datum's
    position in the room (C10 measures an operator's height at its panel hole, not at its bounding-box center)."""
    d = LIB.load_module(ref).DATUMS[name]
    o = d["origin"] if isinstance(d, dict) else d[0]
    return cq.Vertex.makeVertex(*o)


def on_back_wall(shape, x, z, y_face=None):
    """Wall-device frame (X right facing it, Y up, Z out of the wall) onto the back wall (or a face parallel to it)."""
    W = P("room")[1]
    return at(shape.rotate(V0, VX, 90), x, W if y_face is None else y_face, z)


def on_left_wall(shape, y, z, x_face=0.0):
    """Wall-device frame onto the inside face of the left wall (out of the wall is +X)."""
    return at(shape.rotate(V0, cq.Vector(1, 1, 1), 120), x_face, y, z)


def on_left_wall_outside(shape, y, z):
    """Wall-device frame onto the outside face of the left wall (x = -150, facing -X)."""
    return at(shape.rotate(V0, cq.Vector(1, 1, 1), 120).rotate(V0, VZ, 180), -150.0, y, z)


def against_back(shape, x, y_back, z=0.0):
    """Cabinet frame (+Y toward its front, +X the operator's left, origin at the back) with its back on y_back."""
    return at(shape.rotate(V0, VZ, 180), x, y_back, z)


def build(plant_fault: bool = False) -> dict:
    """Named parts: {name: dict(shape, color, opacity, role, label)}. role 'equipment' parts must keep
    clear of the robot path and of each other."""
    L, W, H = P("room")
    parts = {}

    def add(name, shape, color, opacity=1.0, role="equipment", label=None, anchor=None):
        parts[name] = dict(shape=shape, color=color, opacity=opacity, role=role, label=label)
        if anchor is not None:   # a datum vertex placed with the part (see datum_vertex)
            parts[name]["anchor"] = anchor

    # room: floor, back wall and left wall (with a door opening); the others are left open for the view
    add("floor", box(0, 0, -100, L, W, 100), "#e9ebee", role="room")
    add("wall_back", box(0, W, -100, L, 150, H + 100), "#d5d8dc", role="room")
    door = box(-150, 600, 0, 150, 900, 2100)
    add("wall_left", box(-150, 0, -100, 150, W + 150, H + 100).cut(door), "#d5d8dc", 0.55, role="room")

    # gas cabinet (Matheson 1179F, library part) against the back wall, two flammable cylinders with RFO valves
    cw, cd, ch = P("cabinet")
    cx0 = P("cabinet_x0")
    cxc = cx0 + cw / 2
    cab = LIB.load_module("matheson/1179F")
    add("gas_cabinet", against_back(lib("matheson/1179F"), cxc, W), "#8a8f98", 0.35,
        label="Matheson 1179F gas cabinet, 450 cfm (SF22)")
    d, h = P("cylinder")
    pos = cab.DATUMS["cylinder_positions"]["points"] if "points" in cab.DATUMS["cylinder_positions"] else cab.DATUMS["cylinder_positions"]["origin"]
    valve = lib("sherwood/807435065").rotate(V0, VZ, -90)          # CGA 350 outlet toward the cabinet door
    seat = LIB.load_module("sherwood/807435065").DATUMS["neck_seat"]["origin"][2]
    for name, (px, py, _), color, lab in (("h2", pos[0], "#c0392b", "H2, 0.004 in. RFO (SF23)"),
                                          ("c2h4", pos[1], "#7d3c98", "C2H4, 0.006 in. RFO (SF23)")):
        x, y = cxc - px, W - py
        add(f"cylinder_{name}", cyl_z(x, y, 3, d, h), color, label=lab)
        add(f"valve_{name}", at(valve, x, y, 3 + h - seat), "#b7950b")
    sx, sy, sz = cab.DATUMS["exhaust_stack"]["origin"]
    cab_stack = (cxc - sx, W - sy, sz)

    # instrument enclosure with furnace and quartz tube (placeholders; the growth task owns them)
    ew, ed, eh = P("enclosure")
    ex0, ey0 = P("enclosure_xy0")
    t = 3.0
    enc = box(ex0, ey0, 0, ew, ed, eh).cut(box(ex0 + t, ey0 + t, t, ew - 2 * t, ed - 2 * t, eh - 2 * t))
    estop_xz = (ex0 + 300, 1200)
    reset_xz = (ex0 + 420, 1200)
    light_xy = (ex0 + 150, ey0 + 150)
    enc = enc.cut(cyl_y(estop_xz[0], ey0 - 1, estop_xz[1], 22.3, t + 2))       # 22.3 mm operator hole
    enc = enc.cut(cyl_z(light_xy[0], light_xy[1], eh - t - 1, 30.5, t + 2))     # M30 hole for the tower light
    add("enclosure", enc, "#5d6d7e", 0.18, label="Instrument enclosure, 150 cfm")
    fd, fl = P("furnace")
    fz = 1100
    add("furnace", cyl_x(ex0 + ew / 2 - fl / 2, ey0 + ed / 2, fz, fd, fl), "#d35400", label="Furnace, 775 C")
    td, tl = P("tube")
    add("quartz_tube", cyl_x(ex0 + ew / 2 - tl / 2, ey0 + ed / 2, fz, td, tl).cut(
        cyl_x(ex0 + ew / 2 - fl / 2, ey0 + ed / 2, fz, fd, fl)), "#aed6f1", 0.6, role="inside")

    # nanomaterial enclosure (Labconco 3887320) and canopy (3924401) on a bench
    hw, hd, hh = P("hepa")
    hx0, hy0 = P("hepa_xy0")
    if plant_fault:
        hy0 = 2600  # planted fault: station pushed into the robot path
    add("hepa_bench", box(hx0, hy0, 0, hw, hd, 900), "#a6acaf", label="Bench (base stand to source)")
    lab_x, lab_back = hx0 + hw / 2, hy0 + hd - 20
    add("hepa_enclosure", against_back(lib("labconco/3887320"), lab_x, lab_back, 900), "#7fb3d5", 0.45,
        label="Labconco 3887320 nano enclosure (SF28)")
    add("hepa_canopy", against_back(lib("labconco/3924401"), lab_x, lab_back, 900), "#5d6d7e")
    lx, ly, lz = LIB.load_module("labconco/3924401").DATUMS["duct_end"]["origin"]
    hepa_collar = (lab_x - lx, lab_back - ly, 900 + lz)

    # exhaust: a main along the back wall and three branches
    dd, md = P("duct_d"), P("main_d")
    mz, my = 2800, W - 200
    add("exhaust_main", cyl_x(200, my, mz, md, L - 300), "#bfc5cc", role="duct", label="Exhaust main, 750 cfm")
    add("duct_cabinet", cyl_z(cab_stack[0], cab_stack[1], cab_stack[2], P("cabinet_duct_d"), mz - cab_stack[2]), "#bfc5cc", role="duct")
    ecx, ecy = ex0 + ew / 2, ey0 + ed / 2
    add("duct_enclosure_up", cyl_z(ecx, ecy, eh, dd, mz - eh + dd / 2), "#bfc5cc", role="duct")
    add("duct_enclosure_run", cyl_y(ecx, ecy, mz, dd, my - ecy), "#bfc5cc", role="duct")
    hcx, hcy, hcz = hepa_collar
    add("duct_hepa_up", cyl_z(hcx, hcy, hcz, dd, mz - hcz + dd / 2), "#bfc5cc", role="duct")
    add("duct_hepa_run", cyl_y(hcx, hcy, mz, dd, my - hcy), "#bfc5cc", role="duct")

    # detectors (Macurco GD-6, OX-6) on surface 4S boxes; the box is 4 x 4 x 2-1/8 in. (Macurco manual)
    box4s = box(-50.8, -50.8, 0, 101.6, 101.6, 53.975)
    gd6, ox6 = lib("macurco/GD-6"), lib("macurco/OX-6")

    def detector(name, dev, place, label, role="equipment", color="#f39c12"):
        add(name, place(at(dev, 0, 0, 53.975)), color, role=role, label=label)
        add(name + "_4s_box", place(box4s), "#7f8c8d", role=role)

    detector("detector_cabinet_exhaust", gd6, lambda s: on_back_wall(s, cab_stack[0] + 260, 2250),
             "GD-6: cabinet exhaust (SF13)")
    detector("detector_enclosure_high", gd6, lambda s: on_back_wall(s, ex0 + 400, eh - t - 140, y_face=ey0 + ed - t),
             "GD-6: enclosure high point", role="inside")
    detector("detector_ceiling", gd6, lambda s: on_left_wall(s, 5000, H - 100 - 57.1), "GD-6: 0.1 m below ceiling")
    detector("o2_monitor", ox6, lambda s: on_left_wall(s, 1950, 1450), "OX-6 O2 monitor, 19.5 % (SF16)", color="#2e86c1")

    # exhaust flow switches (Dwyer ADPS-08-2-N) on the back wall beside each riser, ports down
    adps = lib("dwyer/ADPS-08-2-N")
    add("flow_switch_cabinet", on_back_wall(adps, cab_stack[0] - 300, 2420), "#95a5a6", label="ADPS flow switch (SF19)")
    add("flow_switch_enclosure", on_back_wall(adps, ecx + 300, 2400), "#95a5a6")
    add("flow_switch_hepa", on_back_wall(adps, hcx - 360, 2400), "#95a5a6")

    # tower light (Banner TL50GYRAQ) on the enclosure roof; E-stops (IDEC XW1E) and the reset button (HW1B)
    add("stack_light", at(lib("banner/TL50GYRAQ"), light_xy[0], light_xy[1], eh), "#27ae60", label="TL50 tower light (SF6)")
    xw = lib("idec/XW1E-BV402M-R")
    xw_hole, hw_hole = datum_vertex("idec/XW1E-BV402M-R"), datum_vertex("idec/HW1B-M1F10-S")
    add("estop_enclosure", on_back_wall(xw, estop_xz[0], estop_xz[1], y_face=ey0), "#e74c3c", label="E-stop XW1E (SF4)",
        anchor=on_back_wall(xw_hole, estop_xz[0], estop_xz[1], y_face=ey0))
    fb_y, fb_z = lib("idec/FB1W-111Y"), lib("idec/FB1W-111Z")
    add("reset_box", on_back_wall(fb_z, reset_xz[0], reset_xz[1], y_face=ey0), "#d8cfb8", label="Reset HW1B in FB1W-111Z")
    add("reset_button", on_back_wall(at(lib("idec/HW1B-M1F10-S"), 0, 0, 59.5), reset_xz[0], reset_xz[1], y_face=ey0), "#2471a3",
        anchor=on_back_wall(at(hw_hole, 0, 0, 59.5), reset_xz[0], reset_xz[1], y_face=ey0))
    add("estop_cabinet_box", on_back_wall(fb_y, 230, 1200), "#f1c40f", label="E-stop in FB1W-111Y (SF5)")
    add("estop_cabinet", on_back_wall(at(xw, 0, 0, 59.5), 230, 1200), "#e74c3c",
        anchor=on_back_wall(at(xw_hole, 0, 0, 59.5), 230, 1200))
    add("estop_door_box", on_left_wall(fb_y, 1700, 1200), "#f1c40f")
    add("estop_door", on_left_wall(at(xw, 0, 0, 59.5), 1700, 1200), "#e74c3c", label="E-stop at the door",
        anchor=on_left_wall(at(xw_hole, 0, 0, 59.5), 1700, 1200))

    # signs: NFPA 704 and both danger signs outside the door; danger signs above the cabinet (SF30)
    add("sign_nfpa704", on_left_wall_outside(lib("mcmaster-carr/14035T22"), 1850, 1750), "#e74c3c", role="sign")
    add("sign_flammable_door", on_left_wall_outside(lib("accuform/MCHL273VA"), 2250, 1750), "#ecf0f1", role="sign")
    add("sign_h2_door", on_left_wall_outside(lib("mcmaster-carr/7592T663"), 2250, 1450), "#ecf0f1", role="sign")
    add("sign_flammable_cabinet", on_back_wall(lib("accuform/MCHL273VA"), cxc - 300, 2120), "#ecf0f1", role="sign",
        label="Danger signs (SF30)")
    add("sign_h2_cabinet", on_back_wall(lib("mcmaster-carr/7592T663"), cxc + 330, 2085), "#ecf0f1", role="sign")

    # inert cylinders on the left wall, each held by two McMaster 2283T1 brackets (SF26)
    idd, ih = P("inert_cylinder")
    br = lib("mcmaster-carr/2283T1")
    axis = LIB.load_module("mcmaster-carr/2283T1").DATUMS["cylinder_axis"]["origin"][2]
    for i, y in enumerate((4050, 4400)):
        add(f"cylinder_inert_{i + 1}", cyl_z(axis - (241.3 - idd) / 2, y, 3, idd, ih), "#7f8c8d",
            label="Inert cylinders, 2 brackets each (SF26)" if i == 0 else None)
        for k, zf in enumerate((0.33, 0.67)):
            add(f"cylinder_bracket_{i + 1}{'ab'[k]}", on_left_wall(br, y, ih * zf), "#1e8449")

    # safety and control panel (design/safety/cad/panel.py) on the back wall, as one compound
    import panel as PNL
    pparts = PNL.build()
    shapes = [p["shape"] for n, p in pparts.items() if n != "_meta"]
    px, pz = P("panel_xz")
    # on its wall-mount feet: their wall face is 5.461 behind the enclosure's back (Saginaw's STEP, issue 48)
    wall_z = LIB.load_module("automationdirect/SCE-30H2408LP").DATUMS["wall_face"]["origin"][2]
    comp = cq.Compound.makeCompound([s.rotate(V0, VX, 90).moved(cq.Location(cq.Vector(px, W + wall_z, pz)))
                                     for s in shapes])
    add("control_panel", comp, "#9aa0a6", label="Safety and control panel (panel.py)")

    # mobile robot envelope and its path (the path is a check volume, drawn flat)
    rl, rw, rh = P("robot_base")
    pw, py0 = P("path")
    add("robot_base", box(ex0 + 900, py0 + (pw - rw) / 2, 0, rl, rw, rh), "#34495e", role="robot",
        label="Mobile base envelope (MiR250 size)")
    add("robot_arm_column", cyl_z(ex0 + 900 + rl / 2, py0 + pw / 2, rh, 150, 700), "#5d6d7e", role="robot")
    add("robot_path", box(0, py0, 0, L, pw, 2), "#58d68d", 0.35, role="path", label="Robot path, 1.2 m")
    return parts


# Joints: parts that touch or engage by design (checked pairwise otherwise).
ALLOWED_TOUCH = {frozenset(p) for p in [
    ("duct_cabinet", "exhaust_main"), ("duct_enclosure_up", "duct_enclosure_run"),
    ("duct_enclosure_run", "exhaust_main"), ("duct_hepa_up", "duct_hepa_run"), ("duct_hepa_run", "exhaust_main"),
    ("duct_cabinet", "gas_cabinet"), ("duct_enclosure_up", "enclosure"), ("duct_hepa_up", "hepa_canopy"),
    ("hepa_bench", "hepa_enclosure"), ("hepa_enclosure", "hepa_canopy"), ("robot_base", "robot_arm_column"),
    ("quartz_tube", "furnace"), ("stack_light", "enclosure"), ("estop_enclosure", "enclosure"),
    ("reset_box", "enclosure"), ("reset_box", "reset_button"), ("estop_cabinet_box", "estop_cabinet"),
    ("estop_door_box", "estop_door"), ("gas_cabinet", "wall_back"), ("exhaust_main", "wall_left"),
    ("cylinder_h2", "gas_cabinet"), ("cylinder_c2h4", "gas_cabinet"), ("valve_h2", "cylinder_h2"),
    ("valve_c2h4", "cylinder_c2h4"), ("detector_enclosure_high_4s_box", "enclosure"),
    ("control_panel", "wall_back"),
] + [(f"cylinder_inert_{i}", f"cylinder_bracket_{i}{k}") for i in (1, 2) for k in "ab"]
  + [(f"cylinder_bracket_{i}{k}", "wall_left") for i in (1, 2) for k in "ab"]
  + [(n, n + "_4s_box") for n in ("detector_cabinet_exhaust", "detector_enclosure_high", "detector_ceiling", "o2_monitor")]}


def vol(a, b):
    try:
        return a.intersect(b).Volume()
    except Exception:  # noqa: BLE001
        return float("nan")


def checks(parts) -> list[dict]:
    L, W, H = P("room")
    res = []
    # C1 interference: every pair except listed joins; room parts only against equipment
    bad = []
    names = [n for n in parts if parts[n]["role"] not in ("path",)]
    for a, b in itertools.combinations(names, 2):
        if frozenset((a, b)) in ALLOWED_TOUCH:
            continue
        if parts[a]["role"] == "room" and parts[b]["role"] == "room":
            continue
        A, B = parts[a]["shape"].BoundingBox(), parts[b]["shape"].BoundingBox()
        if A.xmin > B.xmax or B.xmin > A.xmax or A.ymin > B.ymax or B.ymin > A.ymax or A.zmin > B.zmax or B.zmin > A.zmax:
            continue
        v = vol(parts[a]["shape"], parts[b]["shape"])
        if not (v <= 1.0):
            bad.append(f"{a} x {b}: {v:.0f} mm3")
    res.append(dict(check="C1 no interference between parts (exact OCC booleans, listed joins excepted)",
                    limit="0 mm3", result="; ".join(bad) or "0 overlaps", ok=not bad))
    # C2 robot path clear of equipment
    path = parts["robot_path"]["shape"]
    pw, py0 = P("path")
    corridor = box(0, py0, 0, L, pw, 2000)
    hits = [n for n, p in parts.items() if p["role"] in ("equipment", "duct") and vol(corridor, p["shape"]) > 1.0]
    res.append(dict(check="C2 robot path (1.2 m wide, 2 m high) clear of equipment", limit="REQ-930",
                    result=", ".join(hits) or "clear", ok=not hits))
    # C3 cylinder-change zone in front of the cabinet
    cw, cd, ch = P("cabinet")
    cx0 = P("cabinet_x0")
    zone = box(cx0, W - cd - P("cyl_change_zone"), 0, cw, P("cyl_change_zone") - 1, 2000)
    hits = [n for n, p in parts.items() if p["role"] in ("equipment", "duct", "robot") and n != "gas_cabinet"
            and not n.startswith(("cylinder", "valve_", "estop_cabinet")) and vol(zone, p["shape"]) > 1.0]
    res.append(dict(check="C3 cylinder-change zone in front of the cabinet clear", limit=f"{P('cyl_change_zone')} mm deep",
                    result=", ".join(hits) or "clear", ok=not hits))
    # C4 ceiling detector height
    bb = parts["detector_ceiling"]["shape"].BoundingBox()
    gap = H - bb.zmax
    res.append(dict(check="C4 hydrogen ceiling detector within the maker's distance of the ceiling",
                    limit=f"<= {P('ceiling_detector_max_gap')} mm", result=f"{gap:.0f} mm", ok=gap <= P("ceiling_detector_max_gap")))
    # C5 exhaust total
    tot = sum(P("exhaust_cfm").values())
    res.append(dict(check="C5 exhaust branches add up to REQ-931", limit=">= 600 cfm", result=f"{tot} cfm", ok=tot >= 600))
    # C6 floor area
    area = L * W / 1e6
    res.append(dict(check="C6 floor area", limit=">= 40 m2 (REQ-930)", result=f"{area:.0f} m2", ok=area >= 40))
    # C7 cabinet against the back wall
    gapw = W - parts["gas_cabinet"]["shape"].BoundingBox().ymax
    res.append(dict(check="C7 gas cabinet against the back wall (short exhaust run)", limit="<= 50 mm",
                    result=f"{gapw:.0f} mm", ok=gapw <= 50))
    # C8 service gap behind the enclosure
    sg = W - parts["enclosure"]["shape"].BoundingBox().ymax
    res.append(dict(check="C8 service gap behind the instrument enclosure", limit=f">= {P('service_gap')} mm",
                    result=f"{sg:.0f} mm", ok=sg >= P("service_gap")))
    # C9 electrical working space in front of the panel (NEC 110.26(A)), from the panel's left edge
    wd, ww, wh = P("working_space")
    pb = parts["control_panel"]["shape"].BoundingBox()
    ws = box(pb.xmin, pb.ymin - wd, 0, max(ww, pb.xlen), wd - 1, wh)
    hits = [n for n, p in parts.items() if p["role"] in ("equipment", "duct", "robot", "inside") and n != "control_panel"
            and vol(ws, p["shape"]) > 1.0]
    res.append(dict(check="C9 working space in front of the safety and control panel clear", limit="NEC 110.26(A): 914 deep, 762 wide, 1981 high",
                    result=", ".join(hits) or f"clear (x {pb.xmin:.0f} to {pb.xmin + max(ww, pb.xlen):.0f}, y {pb.ymin - wd:.0f} to {pb.ymin:.0f})", ok=not hits))
    # C10 E-stops and the reset button within reach, measured at each operator's panel_hole datum (the operator's axis;
    # a bounding-box center moves with uneven parts such as the HW1B's lever lock and block)
    def op_z(n):
        a = parts[n].get("anchor")
        return a.Center().z if a is not None else parts[n]["shape"].BoundingBox().center.z
    heights = {n: op_z(n) for n in ("estop_enclosure", "estop_cabinet", "estop_door", "reset_button")}
    bad = {n: round(z) for n, z in heights.items() if not 380 <= z <= 1219}
    res.append(dict(check="C10 E-stops and reset within forward reach (operator axis, panel_hole datum)",
                    limit="380 to 1219 mm (ADA 308.2.1)",
                    result=", ".join(f"{n} {z:.0f}" for n, z in heights.items()), ok=not bad))
    # C11 O2 monitor at breathing height (Macurco OX-6 manual: 4 to 6 ft)
    oz = parts["o2_monitor"]["shape"].BoundingBox().center.z
    res.append(dict(check="C11 O2 monitor at breathing height", limit="1219 to 1829 mm", result=f"{oz:.0f} mm", ok=1219 <= oz <= 1829))
    return res


def git_commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True,
                              cwd=HERE).stdout.strip() or "uncommitted"
    except Exception:  # noqa: BLE001
        return "unknown"


def render(parts, out: Path, commit: str, frames: int = 48):
    import numpy as np
    import pyvista as pv
    from PIL import Image, ImageDraw, ImageFont

    font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

    def font(sz):
        try:
            return ImageFont.truetype(font_path, sz)
        except OSError:
            return ImageFont.load_default()

    def mesh(shape):
        v, f = shape.tessellate(2.0, 0.3)
        pts = np.array([[p.x, p.y, p.z] for p in v])
        faces = np.hstack([[3, *t] for t in f])
        return pv.PolyData(pts, faces)

    def frame(pl, w, h, title, labels=True):
        pl.render()
        img = Image.fromarray(pl.screenshot(return_img=True))
        dr = ImageDraw.Draw(img)
        s = w / 1600
        if labels:
            ren = pl.renderer
            f = font(int(17 * s))
            placed, anchors = [], []
            for n, p in parts.items():
                if not p["label"]:
                    continue
                bb = p["shape"].BoundingBox()
                ren.SetWorldPoint(bb.center.x, bb.center.y, bb.zmax, 1.0)
                ren.WorldToDisplay()
                x, y, _ = ren.GetDisplayPoint()
                anchors.append((h - y, x, p["label"]))
            for ay, ax, text in sorted(anchors):  # top of the image first
                tw = dr.textlength(text, font=f)
                th = 22 * s
                lx, ly = ax + 6 * s, ay - th - 10 * s
                rect = [lx - 3, ly, lx + tw + 6, ly + th]
                for _ in range(12):  # move down until it clears every placed label
                    if not any(rect[0] < q[2] and q[0] < rect[2] and rect[1] < q[3] and q[1] < rect[3] for q in placed):
                        break
                    ly += th + 4
                    rect = [lx - 3, ly, lx + tw + 6, ly + th]
                placed.append(rect)
                dr.line([ax, ay, lx, ly + th / 2], fill=(40, 40, 40), width=max(1, int(1.5 * s)))
                dr.ellipse([ax - 3 * s, ay - 3 * s, ax + 3 * s, ay + 3 * s], fill=(40, 40, 40))
                dr.rectangle(rect, fill=(255, 255, 255), outline=(150, 150, 150))
                dr.text((lx + 1, ly + 1), text, fill=(20, 20, 20), font=f)
        dr.text((16 * s, 12 * s), title, fill=(10, 10, 10), font=font(int(24 * s)))
        dr.text((16 * s, h - 34 * s), f"Render, not a photo. Concept layout, agent-proposed sizes; checks passed at {commit}.",
                fill=(60, 60, 60), font=font(int(17 * s)))
        return img

    def scene(w, h):
        pl = pv.Plotter(off_screen=True, window_size=(w, h))
        pl.set_background("white")
        pl.enable_anti_aliasing("ssaa")
        for n, p in parts.items():
            pl.add_mesh(mesh(p["shape"]), color=p["color"], opacity=p["opacity"], smooth_shading=False,
                        show_edges=False)
        pl.enable_parallel_projection()
        return pl

    title = "CNT growth lab: gas cabinet, exhaust, detection, panel and robot path (safety layout, rev B)"
    w, h = 1600, 1000
    pl = scene(w, h)
    L, W, H = P("room")
    focal = (L / 2, W / 2 + 600, 900)
    pl.camera.focal_point = focal
    pl.camera.position = (focal[0] + 9000, focal[1] - 12000, focal[2] + 8000)
    pl.camera.up = (0, 0, 1)
    pl.camera.parallel_scale = 3900
    frame(pl, w, h, title).save(out / "safety_layout_still.png")
    pl.close()

    # turntable: 48 frames; the camera swings over the two open (undrawn) walls only, from facing the back wall
    # (az -85) to facing the left wall (az -5), so no wall ever stands between the camera and the room
    import imageio.v2 as imageio
    w2, h2 = 960, 600
    pl = scene(w2, h2)
    pl.camera.focal_point = focal
    pl.camera.up = (0, 0, 1)
    pl.camera.parallel_scale = 3900
    imgs = []
    r = math.hypot(9000, 12000)
    for i in range(frames):
        az = math.radians(-85) + math.radians(80) * (0.5 - 0.5 * math.cos(2 * math.pi * i / frames))
        pl.camera.position = (focal[0] + r * math.cos(az), focal[1] + r * math.sin(az), focal[2] + 8000)
        imgs.append(np.asarray(frame(pl, w2, h2, "Safety layout, rev B (turntable)", labels=False)))
    pl.close()
    imageio.mimsave(out / "safety_layout_turntable.mp4", imgs, fps=12, macro_block_size=1)
    small = [np.asarray(Image.fromarray(im).resize((640, 400))) for im in imgs]
    imageio.mimsave(out / "safety_layout_turntable.gif", small, duration=1000 / 12, loop=0)
    subprocess.run(["gifsicle", "-O3", "--lossy=80", "-b", str(out / "safety_layout_turntable.gif")], check=False)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--plant-fault", action="store_true", help="push the HEPA station into the robot path; must fail")
    ap.add_argument("--render", action="store_true", help="also render the still and the turntable (needs a display: xvfb-run)")
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args()
    parts = build(a.plant_fault)
    res = checks(parts)
    ok = all(r["ok"] for r in res)
    for r in res:
        print(("PASS " if r["ok"] else "FAIL ") + r["check"] + f": {r['result']} (limit {r['limit']})")
    if a.plant_fault:
        return 0 if ok else 1
    a.out.mkdir(parents=True, exist_ok=True)
    commit = git_commit()
    lines = ["# Safety layout checks (generated by `design/safety/cad/model.py`; do not edit)", "",
             f"Model at commit `{commit}` (the outputs were made from it). Units mm. Sizes are agent-proposed unless the "
             "parameter table says otherwise.", "", "| Check | Limit | Result | Pass |", "|---|---|---|---|"]
    lines += [f"| {r['check']} | {r['limit']} | {r['result']} | {'pass' if r['ok'] else '**FAIL**'} |" for r in res]
    lines += ["", "## Parameters", "", "| Parameter | Value | Source |", "|---|---|---|"]
    lines += [f"| {k} | `{json.dumps(v[0])}` | {v[1]} |" for k, v in PARAMS.items()]
    import OCP  # noqa: F401
    lines += ["", f"Versions: cadquery {cq.__version__}, Python {sys.version.split()[0]}."]
    (a.out / "checks.md").write_text("\n".join(lines) + "\n")
    (a.out / "parts.txt").write_text("\n".join(parts) + "\n")
    asm = cq.Assembly()
    for n, p in parts.items():
        if p["role"] == "path":
            continue
        shape = p["shape"]
        if n == "control_panel":  # the room STEP carries the panel's enclosure only; panel.py writes the full panel
            shape = cq.Compound.makeCompound([s for s in shape.Solids() if s.BoundingBox().zlen > 800 and s.BoundingBox().xlen > 600])
        asm.add(shape, name=n, color=cq.Color(p["color"]))
    step = a.out / "safety_layout_revB.step"
    asm.export(str(step))
    # gzip it (30 MB plain since the IDEC and Macurco reconstructions; the growth export does the same); mtime 0 keeps
    # the archive byte-identical for identical geometry
    import gzip
    import shutil
    with open(step, "rb") as fi, gzip.GzipFile(str(step) + ".gz", "wb", compresslevel=9, mtime=0) as fo:
        shutil.copyfileobj(fi, fo)
    step.unlink()
    if not ok:
        return 1
    if a.render:
        render(parts, a.out, commit)
    return 0


if __name__ == "__main__":
    sys.exit(main())
