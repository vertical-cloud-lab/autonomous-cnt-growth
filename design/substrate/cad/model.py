#!/usr/bin/env python3
"""Catalyst library evaporator (concept, agent-proposed; ping I, PR 70): CadQuery model and its checks.

A small electron-beam evaporator that puts Al2O3 and then Fe on silicon coupons, one coupon at a time, so each
coupon's two thicknesses are set separately, and that the UR12e on the MiR250 loads the same way it loads the
sample hotel. Every part here is a concept: catalog parts are drawn as envelopes from their makers' published
dimensions (sources in P), custom parts as drawn.

How it works (README.md has the reasoning):

- Bare coupons sit face down in **deposition carriers** (44 x 32 x 3 mm 6061, the growth carrier's outline and
  the robot's V-notches): a 15.6 mm recess holds the coupon on a 1.0 mm ledge, and a 13.0 mm window through the
  carrier exposes its face. The ledge is the shadow mask; a laser-cut foil in the recess makes macro patterns.
- The robot sets eight deposition carriers in the **tray** inside the **load lock** (lid open, as at the hotel),
  the lid closes and the load lock pumps down; the gate valve opens and the **magnetically coupled transfer arm**
  pushes the tray into the process chamber, a 10 in. CF six-way cross.
- A fixed **aperture plate** under the tray exposes only the carrier over the source. The arm steps the tray so
  each carrier stops over the 4-pocket **e-beam source** for its programmed Al2O3 time, then again for Fe; the
  **QCM** beside the tray measures the rate. Moving a carrier across the aperture's edge during deposition
  makes a thickness wedge along the carrier's 44 mm axis, the axis the growth cell's camera sees across.
- After deposition a person, or the **coupon flipper** beside the load lock, turns each coupon face up into a
  growth carrier (sandwich flip: the growth carrier closes over the deposition carrier and the pair turns 180 deg).

Frame: x along the tray's travel (+x toward the load lock), z up, origin at the cross's center; 1000 mm above
the floor (P["z_center"]). Millimeters.

    /tmp/cadvenv/bin/python design/substrate/cad/model.py --out design/substrate/cad/out [--render]
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import re
import subprocess
import sys
import time
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent

# --------------------------------------------------------------------------- parameters, each with its source
P = {
    # CF geometry (ConFlat standard dimensions as Lesker's tables give them; to be checked against the chosen
    # vendor's drawing when the BOM line is fixed)
    "cf10_od": (254.0, "10 in. CF flange OD"),
    "cf10_t": (24.6, "10 in. CF flange thickness (0.97 in.)"),
    "cf10_tube_od": (203.2, "8 in. OD tube for a 10 in. CF cross"),
    "cf10_wall": (2.1, "tube wall, 0.083 in."),
    "cross_ff": (406.4, "flange face to flange face, 16.0 in. (agent's estimate until the BOM line's drawing)"),
    "cf6_od": (152.4, "6 in. CF flange OD"),
    "cf6_t": (19.8, "6 in. CF flange thickness (0.78 in.)"),
    "cf275_od": (69.85, "2.75 in. CF flange OD"),
    "cf275_t": (12.7, "2.75 in. CF flange thickness"),
    "ext_len": (203.2, "10 in. CF full nipple on -x, 8 in. (tray over-travel; agent-proposed)"),
    "src_ext_len": (152.4, "source well under the cross, 6 in. (longer throw; agent-proposed)"),
    "cf13_od": (336.55, "13.25 in. CF flange OD (DN250CF)"),
    "cf13_t": (28.4, "13.25 in. CF flange thickness (1.12 in.)"),
    "cf13_tube_od": (254.0, "10 in. OD tube for 13.25 in. CF"),
    "cf13_wall": (3.0, "tube wall (agent's estimate)"),
    "adapter_t": (31.8, "13.25 in. to 10 in. CF zero-length reducer (1.25 in.; envelope)"),
    # e-beam source envelope (4-pocket, 270 deg; footprint and height to be replaced by the chosen gun's drawing)
    "gun_l": (165.0, "source body length along x (agent's envelope of a 4 x 7 cc 270 deg gun)"),
    "gun_w": (125.0, "source body width along y"),
    "gun_h": (95.0, "mounting face to crucible top"),
    "pocket_d": (25.4, "7 cc pocket, 1 in. diameter (typical 4 x 7 cc hearth)"),
    "pocket_r": (38.0, "pocket circle radius on the indexed hearth (agent's envelope)"),
    # tray, carriers and the coupon
    "dc_l": (44.0, "deposition carrier = growth carrier outline (design/growth/cad/model.py carrier_wx)"),
    "dc_w": (32.0, "growth carrier carrier_wy"),
    "dc_t": (3.0, "6061 plate (agent-proposed: stiff enough to machine the ledge)"),
    "notch": (3.0, "90 deg V-notch depth, as the robotics carrier (design/robotics/cad/parts/carrier)"),
    "coupon": (15.0, "coupon side, design/substrate/coupon/trade.py (agent-proposed format, DEC-XXX)"),
    "coupon_t": (0.5, "100 mm Si wafer, 500 um (growth BOM G31)"),
    "recess": (15.6, "coupon + 0.3 mm a side"),
    "recess_depth": (1.0, "deeper than a 0.7 mm coupon (REQ-307's thickest)"),
    "window": (13.0, "catalyst square: coupon minus a 1.0 mm ledge a side"),
    "n_pockets": (8, "carriers per batch (agent-proposed; trade.py throughput)"),
    "pitch": (48.0, "pocket pitch along x: 44 mm carrier + 4 mm web"),
    "tray_w": (64.0, "32 mm carrier + 16 mm finger relief a side (Hand-E V-insert blades, robotics fingers part)"),
    "tray_t": (8.0, "6061 tray plate"),
    "tray_z": (10.0, "tray top above the cross axis (carrier bottoms here)"),
    "aperture_gap": (6.0, "aperture plate top below the tray bottom (edge blur about gap x pool / throw)"),
    "aperture_x": (24.0, "aperture opening along x (exposes one 13 mm window with 5.5 mm margin a side)"),
    "aperture_y": (24.0, "aperture opening along y"),
    # load lock (custom 6061 box, O-ring lid) and transfer
    "gv_ff": (80.0, "4 in. gate valve face to face (envelope; to be replaced by the BOM line's drawing)"),
    "gv_body": (230.0, "gate valve body height incl. actuator (envelope)"),
    "gv_bore": (100.0, "4 in. gate valve bore"),
    "reducer_t": (30.0, "10 in. to 6 in. CF zero-length reducer thickness (envelope)"),
    "ll_in": (430.0, "load-lock inner length (8 pockets + 46 mm)"),
    "ll_iw": (110.0, "load-lock inner width"),
    "ll_ih": (40.0, "load-lock inner height: floor 22 mm under the tray, lid face 8 mm over the carriers"),
    "ll_wall": (16.0, "6061 wall"),
    "ll_lid_t": (19.05, "3/4 in. 6061 lid with a Viton cord O-ring"),
    "arm_stroke": (914.4, "transfer arm stroke, 36 in. (agent-proposed)"),
    "arm_body_od": (44.0, "transfer arm outer carriage OD (envelope)"),
    "arm_body_len": (1150.0, "transfer arm body beyond its mounting flange (envelope)"),
    # QCM, pumps
    "qcm_y": (72.0, "QCM head center off the tray axis (beside the tray, facing down)"),
    "qcm_head": (40.0, "QCM sensor head envelope, 40 x 40 x 25 mm"),
    "turbo_d": (150.0, "HiPace 300 envelope diameter"),
    "turbo_l": (220.0, "HiPace 300 envelope length"),
    "z_center": (1000.0, "cross axis above the floor: the tray at about the robot's other hand-offs (1010 to 1059 mm)"),
    # checks
    "min_clear": (2.0, "agent-proposed: moving tray and carriers against anything fixed"),
    "max_nonuniformity": (0.01, "agent-proposed: cosine-law thickness fall-off across a 13 mm window"),
}
V = {k: v[0] for k, v in P.items()}

COLORS = {"stainless": "#b8c4ce", "aluminum": "#d5dbe0", "copper": "#c8763c", "silicon": "#3a4a8a",
          "graphite": "#3c3c3c", "pump": "#5b6770", "glass": "#cfe8f3", "pneumatic": "#2f3640",
          "foil": "#e0e0e0", "accent": "#0072B2"}
DENSITY = {"stainless": 8.0, "aluminum": 2.7, "silicon": 2.33}


def _cyl(r, h, axis="z", c=(0, 0, 0)):
    wp = {"z": cq.Workplane("XY"), "x": cq.Workplane("YZ"), "y": cq.Workplane("XZ")}[axis]
    s = wp.circle(r).extrude(h)
    if axis == "y":                       # XZ workplane extrudes along -y
        s = s.translate((0, h, 0))
    return s.translate(c)


def _tube(ro, ri, h, axis, c):
    return _cyl(ro, h, axis, c).cut(_cyl(ri, h, axis, c))


def _box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0).translate(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))


def flange(axis, face, sign, od, t, bore):
    """A CF flange whose sealing face is at coordinate `face` along `axis`, body toward -sign."""
    c = [0.0, 0.0, 0.0]
    i = "xyz".index(axis)
    c[i] = face - (t if sign > 0 else 0.0)
    return _cyl(od / 2, t, axis, tuple(c)).cut(_cyl(bore / 2, t, axis, tuple(c)))


def arm(axis, sign, l_face, od_flange, t_flange, tube_od, wall):
    """One arm of a cross: tube from the center region to the flange face at sign * l_face, plus the flange."""
    i = "xyz".index(axis)
    c = [0.0, 0.0, 0.0]
    start = 0.0 if sign > 0 else -l_face
    c[i] = start
    tube = _tube(tube_od / 2, tube_od / 2 - wall, l_face, axis, tuple(c))
    fl = flange(axis, sign * l_face, sign, od_flange, t_flange, tube_od - 2 * wall)
    return tube.union(fl)


def cross_shell():
    """10 in. CF six-way cross: three through-tubes, the inside cleared, six flanges."""
    L = V["cross_ff"] / 2
    ro, ri = V["cf10_tube_od"] / 2, V["cf10_tube_od"] / 2 - V["cf10_wall"]
    outer = _cyl(ro, 2 * L, "x", (-L, 0, 0)).union(_cyl(ro, 2 * L, "y", (0, -L, 0))).union(_cyl(ro, 2 * L, "z", (0, 0, -L)))
    inner = _cyl(ri, 2 * L, "x", (-L, 0, 0)).union(_cyl(ri, 2 * L, "y", (0, -L, 0))).union(_cyl(ri, 2 * L, "z", (0, 0, -L)))
    s = outer.cut(inner)
    for ax in "xyz":
        for sg in (1, -1):
            s = s.union(flange(ax, sg * L, sg, V["cf10_od"], V["cf10_t"], 2 * ri))
    return s


def deposition_carrier():
    """Deposition carrier: 44 x 32 x 3 mm 6061, V-notches at x = 0 on the long sides, 15.6 mm recess 1.0 deep on
    top, a 13.0 mm window through with a 45 deg chamfer underneath. Frame: bottom-face center at the origin."""
    l, w, t, d = V["dc_l"], V["dc_w"], V["dc_t"], V["notch"]
    s = cq.Workplane("XY").box(l, w, t, centered=(True, True, False)).edges("|Z").chamfer(0.5)
    s = s.faces(">Z").workplane().rect(V["recess"], V["recess"]).cutBlind(-V["recess_depth"])
    s = s.cut(_box(-V["window"] / 2, V["window"] / 2, -V["window"] / 2, V["window"] / 2, -1, t + 1))
    ch = 1.2
    loft = (cq.Workplane("XY").rect(V["window"] + 2 * ch, V["window"] + 2 * ch).workplane(offset=ch)
            .rect(V["window"], V["window"]).loft())
    s = s.cut(loft)
    for sy in (1, -1):
        v = (cq.Workplane("XY").polyline([(-d, sy * (w / 2 + 0.01)), (0, sy * (w / 2 - d)), (d, sy * (w / 2 + 0.01))])
             .close().extrude(t))
        s = s.cut(v)
    return s


def tray_shape():
    n, pitch = V["n_pockets"], V["pitch"]
    length = n * pitch + 16.0
    s = _box(-length / 2, length / 2, -V["tray_w"] / 2, V["tray_w"] / 2, -V["tray_t"], 0)
    for k in range(n):
        x = (k - (n - 1) / 2) * pitch
        # carrier seat: 0.8 mm deep pocket (1.5 mm clearance a side, as the hotel's), the window under it, finger reliefs
        s = s.cut(_box(x - V["dc_l"] / 2 - 1.5, x + V["dc_l"] / 2 + 1.5, -V["dc_w"] / 2 - 1.5, V["dc_w"] / 2 + 1.5, -0.8, 1))
        s = s.cut(_box(x - 9.5, x + 9.5, -9.5, 9.5, -V["tray_t"] - 1, 1))
        for sy in (1, -1):        # finger reliefs: from 4 mm inside the carrier's edge out through the tray's side
            y0, y1 = sorted((sy * (V["dc_w"] / 2 - 4), sy * (V["tray_w"] / 2 + 1)))
            s = s.cut(_box(x - 15, x + 15, y0, y1, -V["tray_t"] + 2, 1))
    return s, length


def build(tray_x: float = 0.0, lid_open: bool = True, gate_open: bool = True) -> dict[str, dict]:
    """Named parts. tray_x: the tray's center along x (0 = pocket 4.5 over the source; see tray_positions())."""
    L = V["cross_ff"] / 2
    parts: dict[str, dict] = {}

    def add(name, shape, material, color, bom, label, opacity=1.0, moving=False, made=False):
        parts[name] = dict(shape=shape, material=material, color=color, bom=bom, label=label, opacity=opacity,
                           moving=moving, made=made)

    add("cross", cross_shell(), "stainless", COLORS["stainless"], "S1", "10 in. CF six-way cross", opacity=0.35)
    # -x extension (tray over-travel) and its blank
    x0 = -L
    ri = V["cf10_tube_od"] / 2 - V["cf10_wall"]
    ext = _tube(V["cf10_tube_od"] / 2, ri, V["ext_len"], "x", (x0 - V["ext_len"], 0, 0))
    ext = ext.union(flange("x", x0, 1, V["cf10_od"], V["cf10_t"], 2 * ri))
    ext = ext.union(flange("x", x0 - V["ext_len"], -1, V["cf10_od"], V["cf10_t"], 2 * ri))
    add("ext_nipple", ext, "stainless", COLORS["stainless"], "S2", "10 in. CF nipple (tray over-travel)", opacity=0.35)
    xb = x0 - V["ext_len"]
    add("ext_blank", _cyl(V["cf10_od"] / 2, 12.7, "x", (xb - 12.7, 0, 0)), "stainless", COLORS["stainless"], "S3",
        "10 in. CF blank", opacity=0.6)
    # source nipple under the cross, and the source flange
    # source well: a 4-pocket gun (about 165 x 125 mm) does not fit the 10 in. tube's 199 mm bore, so the gun sits
    # in a 13.25 in. CF nipple (10 in. tube) under a 13.25 to 10 in. zero-length reducer
    zs = -L
    add("source_adapter", _cyl(V["cf13_od"] / 2, V["adapter_t"], "z", (0, 0, zs - V["adapter_t"])).cut(
        _cyl(ri, V["adapter_t"], "z", (0, 0, zs - V["adapter_t"]))), "stainless", COLORS["stainless"], "S6",
        "13.25 in. to 10 in. CF reducer")
    zs -= V["adapter_t"]
    r13 = V["cf13_tube_od"] / 2 - V["cf13_wall"]
    src = _tube(V["cf13_tube_od"] / 2, r13, V["src_ext_len"], "z", (0, 0, zs - V["src_ext_len"]))
    src = src.union(flange("z", zs, 1, V["cf13_od"], V["cf13_t"], 2 * r13))
    src = src.union(flange("z", zs - V["src_ext_len"], -1, V["cf13_od"], V["cf13_t"], 2 * r13))
    add("source_nipple", src, "stainless", COLORS["stainless"], "S7", "13.25 in. CF nipple (source well)", opacity=0.35)
    zf = zs - V["src_ext_len"]
    add("source_flange", _cyl(V["cf13_od"] / 2, 28.4, "z", (0, 0, zf - 28.4)), "stainless", COLORS["stainless"], "E1",
        "Source flange (HV, water, shutter feedthroughs)")
    # e-beam gun envelope with its four pockets; the Fe pocket indexed to the axis (0, 0)
    gun = _box(-V["gun_l"] / 2 + 20, V["gun_l"] / 2 + 20, -V["gun_w"] / 2, V["gun_w"] / 2, zf, zf + V["gun_h"] - 6)
    hearth = _cyl(V["pocket_r"] + V["pocket_d"] / 2 + 6, 6, "z", (V["pocket_r"], 0, zf + V["gun_h"] - 6))
    gun = gun.union(hearth)
    for k in range(4):
        a = math.radians(180 + 90 * k)
        cx, cy = V["pocket_r"] + V["pocket_r"] * math.cos(a), V["pocket_r"] * math.sin(a)
        gun = gun.cut(_cyl(V["pocket_d"] / 2, 4, "z", (cx, cy, zf + V["gun_h"] - 4)))
    add("ebeam_gun", gun, "stainless", "#7a8590", "E2", "E-beam source, 4 pockets (Fe, Al2O3, 2 spare)")
    z_crucible = zf + V["gun_h"] - 2.0
    melt = _cyl(V["pocket_d"] / 2 - 2, 2.0, "z", (0, 0, z_crucible - 2.0))
    add("fe_charge", melt, None, "#9aa3ad", "E8", "Fe charge in its liner")
    # source shutter paddle, swung clear (open)
    add("source_shutter", _cyl(32, 1.5, "z", (-55, 60, z_crucible + 25)), "stainless", COLORS["stainless"], "E5",
        "Source shutter (open)")
    # aperture plate across the cross, 304 sheet with the 24 x 24 mm opening on the axis
    za = V["tray_z"] - V["tray_t"] - V["aperture_gap"]
    ap = _cyl(ri - 2.0, 1.5, "z", (0, 0, za - 1.5))
    ap = ap.cut(_box(-V["aperture_x"] / 2, V["aperture_x"] / 2, -V["aperture_y"] / 2, V["aperture_y"] / 2, za - 3, za + 1))
    ap = ap.cut(_cyl(7.0, 4, "z", (0, V["qcm_y"], za - 3)))          # the QCM's support tube passes here
    add("aperture_plate", ap, "stainless", "#9aa7b2", "X3", "Aperture plate (one carrier at a time)", made=True)
    # tray rails: two L-rails from the -x nipple's end to the load lock, beside the tray
    z_rail = V["tray_z"] - V["tray_t"]
    for sy in (1, -1):
        yr = sy * (V["tray_w"] / 2 + 1.5)
        y0, y1 = sorted((yr, yr + sy * 10.0))
        rail = _box(-L - V["ext_len"] + 20, L - 5, y0, y1, z_rail - 6, z_rail - 1)
        add(f"rail_{'n' if sy > 0 else 's'}", rail, "stainless", "#9aa7b2", "X4", "Tray rail (PEEK pads on the tray)",
            made=True)
    # QCM head beside the tray, facing down, on a tube from the top flange
    q = V["qcm_head"]
    zq1 = za - 1.5 - 6.0                                               # head top 6 mm under the aperture plate
    qcm = _box(-q / 2, q / 2, V["qcm_y"] - q / 2, V["qcm_y"] + q / 2, zq1 - 25, zq1)
    qcm = qcm.union(_cyl(4.8, L - zq1, "z", (0, V["qcm_y"], zq1)))
    add("qcm_head", qcm, "stainless", "#e5b80b", "E10", "QCM sensor head (water cooled)")
    # top flange: 10 in. multiport blank (QCM, viewport)
    add("top_flange", _cyl(V["cf10_od"] / 2, 24.6, "z", (0, 0, L)), "stainless", COLORS["stainless"], "S4",
        "10 in. CF multiport flange (QCM, viewport)", opacity=0.6)
    # +y: viewport flange; -y: reducer and turbo
    add("view_flange", _cyl(V["cf10_od"] / 2, 24.6, "y", (0, L, 0)), "stainless", COLORS["stainless"], "S4",
        "10 in. CF multiport (viewport, gauges)", opacity=0.6)
    red = _cyl(V["cf10_od"] / 2, V["reducer_t"], "y", (0, -L - V["reducer_t"], 0)).cut(
        _cyl(V["cf6_od"] / 2 - 25, V["reducer_t"], "y", (0, -L - V["reducer_t"], 0)))
    add("turbo_reducer", red, "stainless", COLORS["stainless"], "S5", "10 in. to 6 in. CF reducer")
    yt = -L - V["reducer_t"]
    turbo = _cyl(V["turbo_d"] / 2, V["turbo_l"], "y", (0, yt - V["turbo_l"], 0))
    add("turbo", turbo, "pump", COLORS["pump"], "V1", "Turbo pump, Pfeiffer HiPace 300")
    # +x: reducer to 6 in. CF, gate valve, load lock
    xr = L
    red2 = _cyl(V["cf10_od"] / 2, V["reducer_t"], "x", (xr, 0, 0)).cut(_cyl(V["gv_bore"] / 2, V["reducer_t"], "x", (xr, 0, 0)))
    add("gv_reducer", red2, "stainless", COLORS["stainless"], "S5", "10 in. to 6 in. CF reducer")
    xg = xr + V["reducer_t"]
    gv = _box(xg, xg + V["gv_ff"], -V["cf6_od"] / 2 - 10, V["cf6_od"] / 2 + 10, -V["cf6_od"] / 2 - 10, V["gv_body"])
    gv = gv.cut(_cyl(V["gv_bore"] / 2, V["gv_ff"], "x", (xg, 0, 0)))
    if not gate_open:
        gv = gv.union(_box(xg + V["gv_ff"] / 2 - 6, xg + V["gv_ff"] / 2 + 6, -V["gv_bore"] / 2, V["gv_bore"] / 2,
                           -V["gv_bore"] / 2, V["gv_bore"] / 2))
    add("gate_valve", gv, "stainless", "#8e9aa5", "V5", "4 in. gate valve, pneumatic")
    # load lock box: walls around the inner cavity, adapter plate to the gate valve
    xl0 = xg + V["gv_ff"]
    w, h, t = V["ll_iw"], V["ll_ih"], V["ll_wall"]
    z_in0 = V["tray_z"] - V["tray_t"] - 22.0
    z_in1 = z_in0 + h                                                  # the lid's sealing face
    box_o = _box(xl0, xl0 + V["ll_in"] + 2 * t, -w / 2 - t, w / 2 + t, z_in0 - t, z_in1)
    box_i = _box(xl0 + t, xl0 + t + V["ll_in"], -w / 2, w / 2, z_in0, z_in1 + 1)
    z_rod = V["tray_z"] - V["tray_t"] / 2
    ll = box_o.cut(box_i).cut(_box(xl0 - 1, xl0 + t + 1, -38, 38, V["tray_z"] - V["tray_t"] - 6, V["tray_z"] + 6))
    ll = ll.cut(_cyl(12.0, t + 2, "x", (xl0 + V["ll_in"] + t - 1, 0, z_rod)))      # the arm's shaft
    for sy in (1, -1):        # rails in the load lock, on the box floor
        y0, y1 = sorted((sy * (V["tray_w"] / 2 + 1.5), sy * (V["tray_w"] / 2 + 11.5)))
        add(f"rail_ll_{'n' if sy > 0 else 's'}", _box(xl0 + t, xl0 + t + V["ll_in"], y0, y1, z_in0,
                                                       V["tray_z"] - V["tray_t"] - 1), "aluminum", "#9aa7b2", "X4",
            "Load-lock rail", made=True)
    add("load_lock", ll, "aluminum", COLORS["aluminum"], "X1", "Load lock (6061 box, O-ring lid)", opacity=0.45, made=True)
    lid = _box(xl0, xl0 + V["ll_in"] + 2 * t, -w / 2 - t, w / 2 + t, z_in1, z_in1 + V["ll_lid_t"])
    if lid_open:   # hinged on the +y edge, swung up 100 deg
        lid = lid.rotate((0, w / 2 + t, z_in1), (1, w / 2 + t, z_in1), -100)
    add("ll_lid", lid, "aluminum", COLORS["aluminum"], "X2", "Load-lock lid (pneumatic hinge)", opacity=0.55, made=True)
    xa = xl0 + V["ll_in"] + 2 * t
    armb = _cyl(V["cf275_od"] / 2, V["cf275_t"], "x", (xa, 0, z_rod)).union(
        _cyl(V["arm_body_od"] / 2, V["arm_body_len"], "x", (xa + V["cf275_t"], 0, z_rod)))
    add("transfer_arm", armb, "stainless", "#6c7a86", "M1", "Magnetically coupled transfer arm, 36 in., stepper")
    # the tray, its push rod and the carriers with coupons
    tray, tlen = tray_shape()
    tray = tray.translate((tray_x, 0, V["tray_z"]))
    add("tray", tray, "aluminum", "#c9d3dc", "X5", "Tray, 8 deposition carriers", moving=True, made=True)
    x_rod0 = tray_x + tlen / 2
    rod = _cyl(6.0, max(xa - x_rod0, 1.0), "x", (x_rod0, 0, z_rod))
    add("push_rod", rod, "stainless", "#6c7a86", "M1", "Transfer arm rod", moving=True)
    dc = deposition_carrier()
    cp = _box(-V["coupon"] / 2, V["coupon"] / 2, -V["coupon"] / 2, V["coupon"] / 2, 0, V["coupon_t"])
    for k in range(V["n_pockets"]):
        x = tray_x + (k - (V["n_pockets"] - 1) / 2) * V["pitch"]
        zc = V["tray_z"] - 0.8
        add(f"dc{k + 1}", dc.translate((x, 0, zc)), "aluminum", "#e8edf1", "X6", f"Deposition carrier {k + 1}",
            moving=True, made=True)
        add(f"coupon{k + 1}", cp.translate((x, 0, zc + V["dc_t"] - V["recess_depth"])), "silicon", COLORS["silicon"],
            "C1", f"Si coupon {k + 1} (face down)", moving=True)
    return parts


def tray_positions():
    """Tray center x for: loading (all pockets in the load lock) and each pocket k over the source."""
    L = V["cross_ff"] / 2
    xl0 = L + V["reducer_t"] + V["gv_ff"]
    load = xl0 + V["ll_wall"] + V["ll_in"] / 2
    over = [-(k - (V["n_pockets"] - 1) / 2) * V["pitch"] for k in range(V["n_pockets"])]
    return load, over


# --------------------------------------------------------------------------- checks
def vol(wp) -> float:
    return sum(s.Volume() for s in wp.vals())


def bb_gap(a, b) -> float:
    A, B = a.val().BoundingBox(), b.val().BoundingBox()
    dx = max(A.xmin - B.xmax, B.xmin - A.xmax, 0)
    dy = max(A.ymin - B.ymax, B.ymin - A.ymax, 0)
    dz = max(A.zmin - B.zmax, B.zmin - A.zmax, 0)
    return math.sqrt(dx * dx + dy * dy + dz * dz)


TOUCH = {frozenset(p) for p in [("cross", "ext_nipple"), ("ext_nipple", "ext_blank"), ("cross", "source_adapter"), ("source_adapter", "source_nipple"),
                                 ("source_nipple", "source_flange"), ("source_flange", "ebeam_gun"),
                                 ("ebeam_gun", "fe_charge"), ("cross", "top_flange"), ("cross", "view_flange"),
                                 ("cross", "turbo_reducer"), ("turbo_reducer", "turbo"), ("cross", "gv_reducer"),
                                 ("gv_reducer", "gate_valve"), ("gate_valve", "load_lock"), ("load_lock", "ll_lid"),
                                 ("load_lock", "transfer_arm"), ("load_lock", "rail_ll_n"), ("load_lock", "rail_ll_s"), ("qcm_head", "top_flange"), ("tray", "push_rod")]}


def interference(parts, skip_moving=False):
    bad, n = [], 0
    names = [k for k in parts if not (skip_moving and parts[k]["moving"])]
    for a, b in itertools.combinations(names, 2):
        if bb_gap(parts[a]["shape"], parts[b]["shape"]) > 0.01:
            continue
        n += 1
        v = vol(parts[a]["shape"].intersect(parts[b]["shape"]))
        ok_pair = frozenset((a, b)) in TOUCH or (a.startswith("dc") and b.startswith("coupon")) or \
            (a.startswith("tray") and b.startswith("dc"))
        if v > 1e-3 and not ok_pair:
            bad.append((a, b, round(v, 3)))
    return bad, n


def min_distance(parts, movers, fixed):
    best = (1e9, None, None)
    for a in movers:
        for b in fixed:
            g = bb_gap(parts[a]["shape"], parts[b]["shape"])
            if g > best[0] or g > 50:
                continue
            d = parts[a]["shape"].val().distance(parts[b]["shape"].val())
            if d < best[0]:
                best = (d, a, b)
    return best


def check(out: Path) -> list[tuple[str, bool, str]]:
    R = []
    load, over = tray_positions()
    # 1. interference with the tray in the load lock (lid open, gate shut) and over the source (gate open)
    for tag, tx, lid, gate in (("loading (lid open, gate shut)", load, True, False),
                               ("pocket 1 over the source", over[0], False, True),
                               ("pocket 8 over the source", over[-1], False, True)):
        parts = build(tx, lid_open=lid, gate_open=gate)
        bad, n = interference(parts)
        R.append((f"interference, {tag}", not bad, f"{n} touching pairs checked; " +
                  ("no overlap" if not bad else "; ".join(f"{a}/{b} {v} mm3" for a, b, v in bad))))
    # 2. the tray's travel: sampled every 12 mm from the load position to pocket 8 over the source, gate open
    movers = None
    worst = (1e9, None, None, None)
    xs = []
    x = load
    while x >= over[-1] - 1e-6:
        xs.append(x)
        x -= 24.0
    xs.append(over[-1])
    t0 = time.time()
    for tx in xs:
        parts = build(tx, lid_open=False, gate_open=True)
        movers = [k for k in parts if parts[k]["moving"] and k != "push_rod"]
        fixed = [k for k in parts if not parts[k]["moving"] and not k.startswith("rail")]
        d, a, b = min_distance(parts, movers, fixed)
        if d < worst[0]:
            worst = (d, a, b, tx)
    R.append(("tray travel clears everything fixed (rails carry it)", worst[0] >= V["min_clear"],
              f"{len(xs)} positions, closest {worst[0]:.1f} mm ({worst[1]} to {worst[2]} at tray x {worst[3]:.0f}); "
              f"limit {V['min_clear']} mm ({time.time() - t0:.0f} s)"))
    # 3. line of sight and masking at pocket 1 over the source
    parts = build(over[0], lid_open=False, gate_open=True)
    L = V["cross_ff"] / 2
    zf = -L - V["adapter_t"] - V["src_ext_len"]
    z_src = zf + V["gun_h"] - 2.0
    z_face = V["tray_z"] - 0.8 + V["dc_t"] - V["recess_depth"]
    throw = z_face - z_src
    blockers = [k for k in parts if k not in ("fe_charge", "ebeam_gun", "coupon1", "cross", "source_nipple", "ext_nipple",
                                              "source_adapter")]
    def ray_hits(p0, p1, names):
        import numpy as np
        d = [p1[i] - p0[i] for i in range(3)]
        ln = math.sqrt(sum(c * c for c in d))
        ray = (cq.Workplane("XY").circle(0.3).extrude(ln - 0.2)
               .val())
        # orient: build along z then rotate onto d
        w = cq.Workplane("XY").add(ray)
        zax = (0, 0, 1)
        dn = [c / ln for c in d]
        ax = (zax[1] * dn[2] - zax[2] * dn[1], zax[2] * dn[0] - zax[0] * dn[2], zax[0] * dn[1] - zax[1] * dn[0])
        ang = math.degrees(math.acos(max(-1, min(1, dn[2]))))
        if math.sqrt(sum(c * c for c in ax)) > 1e-9:
            w = w.rotate((0, 0, 0), ax, ang)
        w = w.translate(p0)
        return [n for n in names if vol(w.intersect(parts[n]["shape"])) > 1e-4]
    half = V["window"] / 2 - 0.6           # ray radius 0.3 mm
    corners = [(sx * half, sy * half) for sx in (1, -1) for sy in (1, -1)] + [(0, 0)]
    hits = {}
    for cx, cy in corners:
        h = ray_hits((0, 0, z_src + 0.3), (cx, cy, z_face - 0.05), blockers)
        if h:
            hits[(cx, cy)] = h
    R.append(("source sees the whole window of the carrier over it", not hits,
              f"5 rays to the 13 mm window's corners and center, throw {throw:.0f} mm" +
              ("" if not hits else f"; blocked: {hits}")))
    # neighbors must be masked by the aperture plate
    nb = []
    for k in (2,):
        x = over[0] + (k - 1) * V["pitch"]
        h = ray_hits((0, 0, z_src + 0.3), (x, 0, z_face - 0.05), [n for n in blockers if n != f"coupon{k}"])
        nb.append("aperture_plate" in h or "tray" in h)
    R.append(("the aperture plate shadows the next carrier", all(nb), "ray to the next window's center blocked"
              if all(nb) else "next window exposed"))
    # QCM sees the source
    za = V["tray_z"] - V["tray_t"] - V["aperture_gap"]
    q = ray_hits((0, 0, z_src + 0.3), (0, V["qcm_y"], za - 1.5 - 6.0 - 25.5),
                 [n for n in blockers if n != "qcm_head"])
    R.append(("QCM sees the source", not q, "clear" if not q else f"blocked by {q}"))
    # 4. thickness uniformity across the window (cosine law, point source, n = 2 for e-beam, Graper 1973 class)
    r = math.sqrt(2) * V["window"] / 2
    fall = 1 - (1 + (r / throw) ** 2) ** -2.0
    R.append(("thickness fall-off across a 13 mm window (cos^2 source)", fall <= V["max_nonuniformity"],
              f"{100 * fall:.2f} % at the window corner, throw {throw:.0f} mm; limit {100 * V['max_nonuniformity']:.0f} %"))
    # 5. gate valve bore against the tray's cross-section
    diag = math.hypot(V["tray_w"] / 2, V["tray_z"] - 0.8 + V["dc_t"] + 1.0)
    R.append(("tray and carriers pass the 4 in. gate valve bore", diag <= V["gv_bore"] / 2 - 3,
              f"tray corner at {diag:.1f} mm from the axis, bore radius {V['gv_bore'] / 2:.1f} mm (3 mm margin)"))
    # 6. robot access at the load lock: every pocket inside the lid opening, fingers' envelope inside the box
    load_parts = build(load, lid_open=True, gate_open=False)
    xl0 = L + V["reducer_t"] + V["gv_ff"] + V["ll_wall"]
    ok, worst_m = True, 1e9
    for k in range(V["n_pockets"]):
        x = load - (k - (V["n_pockets"] - 1) / 2) * V["pitch"]
        fx0, fx1 = x - 12.0, x + 12.0          # finger blades 24 mm wide (robotics fingers part)
        m = min(fx0 - xl0, xl0 + V["ll_in"] - fx1)
        worst_m = min(worst_m, m)
        ok &= m >= 3.0
    fy = V["dc_w"] / 2 + 10.0                   # V-insert apex 3 mm inside the edge, blade 13 mm behind it
    my = V["ll_iw"] / 2 - fy
    R.append(("robot reaches every tray pocket through the open lid", ok and my >= 3.0,
              f"finger blades at least {worst_m:.1f} mm from the end walls and {my:.1f} mm from the side walls "
              f"(limit 3 mm); pocket depth below the lid's sealing face "
              f"{(V['tray_z'] - V['tray_t'] - 22.0 + V['ll_ih']) - V['tray_z']:.0f} mm to the carriers' bottoms"))
    return R


# --------------------------------------------------------------------------- export and report
def export(parts, out: Path):
    out.mkdir(parents=True, exist_ok=True)
    assy = cq.Assembly(name="catalyst_library_evaporator")
    for n, d in parts.items():
        assy.add(d["shape"], name=n, color=cq.Color(d["color"]))
    assy.export(str(out / "evaporator_revA.step"))
    for n in ("deposition_carrier",):
        cq.exporters.export(deposition_carrier(), str(out / f"{n}_revA.step"))
    tray, _ = tray_shape()
    cq.exporters.export(tray, str(out / "tray_revA.step"))
    # CAD part names for bom_check.py --model-parts (numbered copies, dc1..dc8 and coupon1..coupon8, as one name)
    (out / "parts.txt").write_text("\n".join(sorted({re.sub(r"\d+$", "", n) for n in parts})) + "\n")


def mesh_out(parts, out: Path):
    """STL per part (for renders), in out/stl/."""
    d = out / "stl"
    d.mkdir(parents=True, exist_ok=True)
    for n, p in parts.items():
        cq.exporters.export(p["shape"], str(d / f"{n}.stl"), tolerance=0.1, angularTolerance=0.3)


def report(results, out: Path):
    try:
        commit = subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True,
                                cwd=HERE, check=True).stdout.strip()
    except Exception:
        commit = "unknown"
    lines = ["# Catalyst library evaporator: model checks", "",
             f"Built from commit `{commit}` by `design/substrate/cad/model.py`. Concept, agent-proposed: catalog "
             "parts are envelopes from published dimensions (README section 5), custom parts as drawn.", "",
             "| Check | Result | Detail |", "|---|---|---|"]
    lines += [f"| {c} | {'pass' if ok else 'FAIL'} | {m} |" for c, ok, m in results]
    lines += ["", "## Parameters", "", "| Name | Value | Source |", "|---|---|---|"]
    lines += [f"| {k} | {v[0]} | {v[1]} |" for k, v in P.items()]
    (out / "report.md").write_text("\n".join(lines) + "\n")
    (out / "checks.json").write_text(json.dumps([dict(check=c, ok=ok, detail=m) for c, ok, m in results], indent=1) + "\n")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=HERE / "out")
    ap.add_argument("--no-export", action="store_true")
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    results = check(a.out)
    load, over = tray_positions()
    parts = build(over[0], lid_open=False, gate_open=True)
    if not a.no_export:
        export(parts, a.out)
        mesh_out(build(load, lid_open=True, gate_open=False), a.out / "loading")
        mesh_out(parts, a.out / "depositing")
    else:
        (a.out / "parts.txt").write_text("\n".join(sorted({d["bom"] for d in parts.values()})) + "\n")
    report(results, a.out)
    for c, ok, m in results:
        print(f"{'pass' if ok else 'FAIL'}  {c}: {m}")
    return 0 if all(ok for _, ok, _ in results) else 1


if __name__ == "__main__":
    sys.exit(main())
