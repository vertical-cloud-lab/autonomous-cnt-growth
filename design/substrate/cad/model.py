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
    # CF geometry: Lesker part pages read 2026-12-12 (research/evaporator_parts_raw.csv and _notes.md)
    "cf10_od": (254.0, "10 in. CF flange OD"),
    "cf10_t": (24.64, "10 in. CF flange thickness, 0.97 in. (Lesker F1000X000N page)"),
    "cf10_tube_od": (203.2, "8 in. OD tube (Lesker C6-1000 page)"),
    "cf10_wall": (3.05, "tube wall 0.120 in., bore about 197 mm (inferred: Lesker gives the OD only)"),
    "cross_ff": (381.0, "Lesker C6-1000: 381.0 mm face to face, 190.5 center to face, all three axes (page Dim A)"),
    "cf6_od": (152.4, "6 in. CF flange OD"),
    "cf6_t": (19.8, "6 in. CF flange thickness (0.78 in.)"),
    "cf6_tube_od": (101.6, "4 in. OD tube of a 6 in. CF nipple"),
    "cf6_wall": (2.1, "nipple tube wall, 0.083 in. (typical; inferred)"),
    "cf275_od": (69.85, "2.75 in. CF flange OD"),
    "cf275_t": (12.7, "2.75 in. CF flange thickness"),
    "ext_len": (203.2, "Lesker FN-CA13D080, 10 in. CF full nipple, 8.00 in. overall (tray over-travel on -x)"),
    # source chamber: a second C6-1000 under the process cross; the gun on a pedestal with its long axis along x,
    # so its connector and water-fitting end lies in a side arm (the parts agent's fit fix, moved one cross down
    # so the tray keeps the process cross's center)
    "gun_body_l": (163.45, "Telemark 244 body length (drawing R244-0001, research/ebeam_source_raw.md)"),
    "gun_body_w": (100.48, "Telemark 244 body width (same drawing)"),
    "gun_body_h": (92.96, "Telemark 244 body height (same drawing)"),
    "gun_pocket_z": (81.53, "pocket top above the gun's base (same drawing)"),
    "gun_ends_l": (70.25, "coil connector and water fittings beyond the body: 233.7 overall less 163.45, all at one "
                          "end (worst case for the fit; inferred from the drawing's two lengths)"),
    "gun_ends_w": (50.0, "width of the connector and fittings (UNCONFIRMED; agent's envelope)"),
    "pocket_in_body": (0.0, "UNCONFIRMED: the working pocket's offset from the body's center along its length (not "
                            "read from the drawing); the fit check sweeps -60, 0 and +60 mm"),
    "pocket_d": (25.4, "7 cc pocket, 1 in. (Lesker EVCFABEB-23 liner for Telemark 7 cc pockets)"),
    "pocket_r": (30.0, "pocket circle radius on the 4-pocket hearth (agent's envelope inside the 100.48 mm body)"),
    "src_base_z": (-60.0, "gun base below the source cross's center, on a pedestal (agent-proposed: the body "
                          "section stays about 20 mm inside the 197 mm arm bore)"),
    "src_clear": (5.0, "agent-proposed: gun envelope to the source cross, above the envelope's uncertainty"),
    # tray, carriers and the coupon
    "dc_l": (44.0, "deposition carrier = growth carrier outline (design/growth/cad/model.py carrier_wx)"),
    "dc_w": (32.0, "growth carrier carrier_wy"),
    "dc_t": (3.0, "6061 plate (agent-proposed: stiff enough to machine the ledge)"),
    "notch": (3.0, "90 deg V-notch depth, as the robotics carrier (design/robotics/cad/parts/carrier)"),
    "coupon": (15.0, "coupon side, design/substrate/coupon/trade.py (agent-proposed format, DEC-201)"),
    "coupon_t": (0.5, "100 mm Si wafer, 500 um (growth BOM G31)"),
    "recess": (15.6, "coupon + 0.3 mm a side"),
    "recess_depth": (1.0, "deeper than a 0.7 mm coupon (REQ-307's thickest)"),
    "window": (13.0, "catalyst square: coupon minus a 1.0 mm ledge a side"),
    "n_pockets": (8, "carriers per batch (agent-proposed; throughput.py)"),
    "pitch": (48.0, "pocket pitch along x: 44 mm carrier + 4 mm web"),
    "tray_w": (64.0, "32 mm carrier + 16 mm finger relief a side (Hand-E V-insert blades, robotics fingers part)"),
    "tray_t": (8.0, "6061 tray plate"),
    "tray_z": (10.0, "tray top above the cross axis (carrier bottoms here)"),
    "aperture_gap": (6.0, "aperture plate top below the tray bottom (edge blur about gap x pool / throw)"),
    "aperture_x": (24.0, "aperture opening along x (exposes one 13 mm window with 5.5 mm margin a side)"),
    "aperture_y": (24.0, "aperture opening along y"),
    # gate-valve stack, load lock (custom 6061 box, O-ring lid) and transfer
    "reducer_t": (24.64, "Lesker RF1000X600 zero-length reducer, 10 in. to 6 in. CF (page; small side tapped)"),
    "reducer_bore": (101.6, "RF1000X600 small-side bore (page)"),
    "spool_len": (50.8, "short 6 in. CF spool, clearance-hole flanges, 2.0 in. overall (agent-proposed: the "
                        "reducer's small side and the gate valve are both tapped, research/evaporator_parts_notes.md)"),
    "gv_ff": (75.4, "Lesker SG0400PVCF 4 in. gate valve, face to face (valve catalog Fig. 2)"),
    "gv_w": (143.5, "SG0400PVCF body width (same figure)"),
    "gv_h": (459.0, "SG0400PVCF height with the actuator (same figure)"),
    "gv_below": (76.2, "valve body below the bore axis (UNCONFIRMED; taken as the 6 in. CF flange radius)"),
    "gv_bore": (100.0, "4 in. gate valve bore (101.6 nominal, taken smaller)"),
    "ll_in": (430.0, "load-lock inner length (8 pockets + 46 mm)"),
    "ll_iw": (110.0, "load-lock inner width"),
    "ll_ih": (40.0, "load-lock inner height: floor 22 mm under the tray, lid face 8 mm over the carriers"),
    "ll_wall": (16.0, "6061 wall"),
    "ll_lid_t": (19.05, "3/4 in. 6061 lid with a Viton cord O-ring"),
    "arm_stroke": (914.4, "transfer arm stroke, 36 in. (Nor-Cal MLR-275-050-36 page)"),
    "arm_body_od": (88.1, "transfer arm magnet carriage OD (Nor-Cal MLR page)"),
    "arm_body_len": (1118.6, "transfer arm length on the air side (Nor-Cal MLR page)"),
    # QCM, pumps
    "qcm_y": (72.0, "QCM head center off the tray axis (beside the tray, facing down)"),
    "qcm_head": (40.0, "QCM sensor head envelope, 40 x 40 x 25 mm (INFICON SL-A0E48 head 27 x 61.47 x 17.53 fits)"),
    "turbo_d": (144.0, "HiPace 300 housing diameter (Pfeiffer manual)"),
    "turbo_l": (207.0, "HiPace 300 DN100CF-F, base to inlet (Pfeiffer manual)"),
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


def source_frame():
    """z of the source cross's center, the gun's base and the working pocket's top (the pocket at x = y = 0)."""
    zc = -V["cross_ff"]
    zb = zc + V["src_base_z"]
    return zc, zb, zb + V["gun_pocket_z"]


def gun_shape(p_in_body=None, envelope=False):
    """The e-beam gun with its working pocket at x = y = 0. The connector and water-fitting end goes on the side
    where the body is shorter. envelope=True gives the drawing's full box with the ends (for the fit check)."""
    p = V["pocket_in_body"] if p_in_body is None else p_in_body
    _, zb, zp = source_frame()
    bl, bw, bh = V["gun_body_l"], V["gun_body_w"], V["gun_body_h"]
    xc, sg = -p, (1 if p >= 0 else -1)
    x_end = xc + sg * bl / 2
    ends = _box(*sorted((x_end, x_end + sg * V["gun_ends_l"])), -V["gun_ends_w"] / 2, V["gun_ends_w"] / 2,
                zb + 10, zb + 50)
    if envelope:
        return _box(xc - bl / 2, xc + bl / 2, -bw / 2, bw / 2, zb, zb + bh).union(ends)
    zd = zp - 6.0                                       # hearth deck
    body = _box(xc - bl / 2, xc + bl / 2, -bw / 2, bw / 2, zb, zd).union(ends)
    x_raise = sg * (V["pocket_d"] / 2 + 14.0)           # emitter and pole end at full height, clear of the pocket
    if abs(x_end - x_raise) > 5.0:
        body = body.union(_box(*sorted((x_raise, x_end)), -bw / 2, bw / 2, zd, zb + bh))
    hc = -sg * V["pocket_r"]                            # hearth center, toward the body's long side
    hr = V["pocket_r"] + V["pocket_d"] / 2 + 4.0
    body = body.union(_cyl(hr, 6.0, "z", (hc, 0, zd)))
    for k in range(4):
        a = math.radians(90 * k)
        cx, cy = hc + V["pocket_r"] * math.cos(a) * sg, V["pocket_r"] * math.sin(a)
        body = body.cut(_cyl(V["pocket_d"] / 2, 4.0, "z", (cx, cy, zp - 4.0)))
    return body


def build(tray_x: float = 0.0, lid_open: bool = True, gate_open: bool = True) -> dict[str, dict]:
    """Named parts. tray_x: the tray's center along x (0 = pocket 4.5 over the source; see tray_positions())."""
    L = V["cross_ff"] / 2
    parts: dict[str, dict] = {}

    def add(name, shape, material, color, bom, label, opacity=1.0, moving=False, made=False):
        parts[name] = dict(shape=shape, material=material, color=color, bom=bom, label=label, opacity=opacity,
                           moving=moving, made=made)

    add("cross", cross_shell(), "stainless", COLORS["stainless"], "SB01", "10 in. CF six-way cross", opacity=0.35)
    # -x extension (tray over-travel) and its blank
    x0 = -L
    ri = V["cf10_tube_od"] / 2 - V["cf10_wall"]
    ext = _tube(V["cf10_tube_od"] / 2, ri, V["ext_len"], "x", (x0 - V["ext_len"], 0, 0))
    ext = ext.union(flange("x", x0, 1, V["cf10_od"], V["cf10_t"], 2 * ri))
    ext = ext.union(flange("x", x0 - V["ext_len"], -1, V["cf10_od"], V["cf10_t"], 2 * ri))
    add("ext_nipple", ext, "stainless", COLORS["stainless"], "SB02", "10 in. CF nipple (tray over-travel)", opacity=0.35)
    xb = x0 - V["ext_len"]
    add("ext_blank", _cyl(V["cf10_od"] / 2, V["cf10_t"], "x", (xb - V["cf10_t"], 0, 0)), "stainless", COLORS["stainless"], "SB04",
        "10 in. CF blank", opacity=0.6)
    # source chamber: a second 10 in. CF six-way cross bolted under the process cross. The gun (about 234 mm long
    # with its fittings, too long for a 197 mm bore) sits on a pedestal with its long axis along the arms' x axis
    zc, zb, zp = source_frame()
    add("source_cross", cross_shell().translate((0, 0, zc)), "stainless", COLORS["stainless"], "SB01",
        "10 in. CF six-way cross (source chamber)", opacity=0.35)
    zbf = zc - L                                                       # bottom flange's sealing face
    sf = _cyl(V["cf10_od"] / 2, V["cf10_t"], "z", (0, 0, zbf - V["cf10_t"]))
    for cx, cy in ((0, 0), (-55, 45), (-55, -45), (30, 65)):   # indexer, HV, water, shutter
        sf = sf.union(_cyl(V["cf275_od"] / 2, 30.0, "z", (cx, cy, zbf - V["cf10_t"] - 30.0)))
    add("source_flange", sf, "stainless", COLORS["stainless"], "SB03", "10 in. CF multiport (indexer, HV, water, shutter)")
    ft = _cyl(19.0, 110.0, "z", (-55, 45, zbf - V["cf10_t"] - 140.0)).union(
        _cyl(19.0, 110.0, "z", (-55, -45, zbf - V["cf10_t"] - 140.0)))
    add("src_feedthroughs", ft, "stainless", "#6c7a86", "SB19", "HV and water feedthroughs (source kit)")
    add("indexer_drive", _cyl(28.0, 150.0, "z", (0, 0, zbf - V["cf10_t"] - 180.0)), "stainless", "#2f3640", "SB22",
        "Pocket indexer: rotary feedthrough and stepper")
    ped = _box(-60, 60, -50, 50, zb - 6.0, zb)
    for cx in (-45, 45):
        for cy in (-40, 40):
            ped = ped.union(_cyl(8.0, zb - 6.0 - zbf, "z", (cx, cy, zbf)))
    add("gun_pedestal", ped, "stainless", "#9aa7b2", "SB52", "Gun pedestal (304 plate on four posts)", made=True)
    add("ebeam_gun", gun_shape(), "stainless", "#7a8590", "SB16", "E-beam source, 4 x 7 cc (Fe, Al2O3, 2 spare)")
    melt = _cyl(V["pocket_d"] / 2 - 2, 2.0, "z", (0, 0, zp - 4.0))
    add("fe_charge", melt, None, "#9aa3ad", "SB27", "Fe charge in its liner")
    for sy, nm in ((1, "src_port_py"), (-1, "src_port_ny")):
        rf = _cyl(V["cf10_od"] / 2, V["reducer_t"], "y", (0, sy * L + (0 if sy > 0 else -V["reducer_t"]), zc)).cut(
            _cyl(19.0, V["reducer_t"], "y", (0, sy * L + (0 if sy > 0 else -V["reducer_t"]), zc)))
        add(nm, rf, "stainless", COLORS["stainless"], "SB06", "10 in. to 2.75 in. CF reducer", opacity=0.6)
    for sx, nm in ((1, "src_blank_px"), (-1, "src_blank_nx")):
        add(nm, _cyl(V["cf10_od"] / 2, V["cf10_t"], "x", (sx * L + (0 if sx > 0 else -V["cf10_t"]), 0, zc)),
            "stainless", COLORS["stainless"], "SB04", "10 in. CF blank", opacity=0.6)
    # viewport on +y (the melt, through a leaded-glass cover); -y spare
    add("src_viewport", _cyl(V["cf275_od"] / 2, 20.0, "y", (0, L + V["reducer_t"], zc)), "glass", COLORS["glass"],
        "SB14", "2.75 in. CF viewport with leaded-glass cover")
    # source shutter: a paddle on a vertical shaft from the bottom flange at (30, 65), beside the gun. Closed, it
    # covers the working pocket; open (shown) it has turned 90 deg clockwise, into the cross's -x/+y arms. A
    # pivot at (0, 72) was tried first: there the open paddle cut into the walls where the arms meet (29 mm3)
    zsh, (px, py) = zp + 25.0, (30.0, 65.0)
    rr = math.hypot(px, py)
    closed = math.degrees(math.atan2(-py, -px))
    paddle = _cyl(25.0, 1.5, "z", (rr, 0, zsh)).union(_box(0, rr, -4, 4, zsh, zsh + 1.5))
    paddle = paddle.rotate((0, 0, 0), (0, 0, 1), closed - 90.0).translate((px, py, 0)).union(
        _cyl(3.2, zsh + 1.5 - zbf, "z", (px, py, zbf)))
    add("source_shutter", paddle, "stainless", COLORS["stainless"], "SB52", "Source shutter (open)")
    add("shutter_drive", _cyl(25.0, 140.0, "z", (px, py, zbf - V["cf10_t"] - 170.0)), "stainless", "#2f3640", "SB23",
        "Shutter drive: rotary feedthrough, 90 deg pneumatic")
    # aperture plate across the cross, 304 sheet with the 24 x 24 mm opening on the axis
    za = V["tray_z"] - V["tray_t"] - V["aperture_gap"]
    ap = _cyl(ri - 2.0, 1.5, "z", (0, 0, za - 1.5))
    ap = ap.cut(_box(-V["aperture_x"] / 2, V["aperture_x"] / 2, -V["aperture_y"] / 2, V["aperture_y"] / 2, za - 3, za + 1))
    ap = ap.cut(_cyl(7.0, 4, "z", (0, V["qcm_y"], za - 3)))          # the QCM's support tube passes here
    add("aperture_plate", ap, "stainless", "#9aa7b2", "SB50", "Aperture plate (one carrier at a time)", made=True)
    # tray rails: two L-rails from the -x nipple's end to the load lock, beside the tray
    z_rail = V["tray_z"] - V["tray_t"]
    for sy in (1, -1):
        yr = sy * (V["tray_w"] / 2 + 1.5)
        y0, y1 = sorted((yr, yr + sy * 10.0))
        rail = _box(-L - V["ext_len"] + 20, L - 5, y0, y1, z_rail - 6, z_rail - 1)
        add(f"rail_{'n' if sy > 0 else 's'}", rail, "stainless", "#9aa7b2", "SB50", "Tray rail (PEEK pads on the tray)",
            made=True)
    # QCM head beside the tray, facing down, on a tube from the top flange
    q = V["qcm_head"]
    zq1 = za - 1.5 - 6.0                                               # head top 6 mm under the aperture plate
    qcm = _box(-q / 2, q / 2, V["qcm_y"] - q / 2, V["qcm_y"] + q / 2, zq1 - 25, zq1)
    qcm = qcm.union(_cyl(4.8, L - zq1, "z", (0, V["qcm_y"], zq1)))
    add("qcm_head", qcm, "stainless", "#e5b80b", "SB31", "QCM sensor head (water cooled)")
    # top flange: 10 in. multiport blank (QCM, viewport)
    add("top_flange", _cyl(V["cf10_od"] / 2, V["cf10_t"], "z", (0, 0, L)), "stainless", COLORS["stainless"], "SB03",
        "10 in. CF multiport flange (QCM, viewport)", opacity=0.6)
    # +y: viewport flange; -y: reducer and turbo
    add("view_flange", _cyl(V["cf10_od"] / 2, V["cf10_t"], "y", (0, L, 0)), "stainless", COLORS["stainless"], "SB03",
        "10 in. CF multiport (viewport, gauges)", opacity=0.6)
    red = _cyl(V["cf10_od"] / 2, V["reducer_t"], "y", (0, -L - V["reducer_t"], 0)).cut(
        _cyl(V["reducer_bore"] / 2, V["reducer_t"], "y", (0, -L - V["reducer_t"], 0)))
    add("turbo_reducer", red, "stainless", COLORS["stainless"], "SB05", "10 in. to 6 in. CF reducer")
    yt = -L - V["reducer_t"]
    turbo = _cyl(V["turbo_d"] / 2, V["turbo_l"], "y", (0, yt - V["turbo_l"], 0))
    add("turbo", turbo, "pump", COLORS["pump"], "SB34", "Turbo pump, Pfeiffer HiPace 300")
    # +x: reducer to 6 in. CF, a short spool (both neighbors are tapped), the gate valve, the load lock
    xr = L
    red2 = _cyl(V["cf10_od"] / 2, V["reducer_t"], "x", (xr, 0, 0)).cut(
        _cyl(V["reducer_bore"] / 2, V["reducer_t"], "x", (xr, 0, 0)))
    add("gv_reducer", red2, "stainless", COLORS["stainless"], "SB05", "10 in. to 6 in. CF reducer")
    xs = xr + V["reducer_t"]
    rs = V["cf6_tube_od"] / 2 - V["cf6_wall"]
    sp = _tube(V["cf6_tube_od"] / 2, rs, V["spool_len"], "x", (xs, 0, 0))
    sp = sp.union(flange("x", xs, -1, V["cf6_od"], V["cf6_t"], 2 * rs)).union(
        flange("x", xs + V["spool_len"], 1, V["cf6_od"], V["cf6_t"], 2 * rs))
    add("gv_spool", sp, "stainless", COLORS["stainless"], "SB07", "6 in. CF spool, clearance flanges")
    xg = xs + V["spool_len"]
    gv = _box(xg, xg + V["gv_ff"], -V["gv_w"] / 2, V["gv_w"] / 2, -V["gv_below"], -V["gv_below"] + V["gv_h"])
    gv = gv.cut(_cyl(V["gv_bore"] / 2, V["gv_ff"], "x", (xg, 0, 0)))
    if not gate_open:
        gv = gv.union(_box(xg + V["gv_ff"] / 2 - 6, xg + V["gv_ff"] / 2 + 6, -V["gv_bore"] / 2, V["gv_bore"] / 2,
                           -V["gv_bore"] / 2, V["gv_bore"] / 2))
    add("gate_valve", gv, "stainless", "#8e9aa5", "SB45", "4 in. gate valve, pneumatic (Lesker SG0400PVCF)")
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
                                                       V["tray_z"] - V["tray_t"] - 1), "aluminum", "#9aa7b2", "SB48",
            "Load-lock rail", made=True)
    add("load_lock", ll, "aluminum", COLORS["aluminum"], "SB48", "Load lock (6061 box, O-ring lid)", opacity=0.45, made=True)
    lid = _box(xl0, xl0 + V["ll_in"] + 2 * t, -w / 2 - t, w / 2 + t, z_in1, z_in1 + V["ll_lid_t"])
    if lid_open:   # hinged on the +y edge, swung up 100 deg
        lid = lid.rotate((0, w / 2 + t, z_in1), (1, w / 2 + t, z_in1), -100)
    add("ll_lid", lid, "aluminum", COLORS["aluminum"], "SB49", "Load-lock lid (pneumatic hinge)", opacity=0.55, made=True)
    xa = xl0 + V["ll_in"] + 2 * t
    armb = _cyl(V["cf275_od"] / 2, V["cf275_t"], "x", (xa, 0, z_rod)).union(
        _cyl(V["arm_body_od"] / 2, V["arm_body_len"], "x", (xa + V["cf275_t"], 0, z_rod)))
    add("transfer_arm", armb, "stainless", "#6c7a86", "SB33", "Magnetically coupled transfer arm, 36 in., stepper")
    # the tray, its push rod and the carriers with coupons
    tray, tlen = tray_shape()
    tray = tray.translate((tray_x, 0, V["tray_z"]))
    add("tray", tray, "aluminum", "#c9d3dc", "SB50", "Tray, 8 deposition carriers", moving=True, made=True)
    x_rod0 = tray_x + tlen / 2
    rod = _cyl(6.0, max(xa - x_rod0, 1.0), "x", (x_rod0, 0, z_rod))
    add("push_rod", rod, "stainless", "#6c7a86", "SB33", "Transfer arm rod", moving=True)
    dc = deposition_carrier()
    cp = _box(-V["coupon"] / 2, V["coupon"] / 2, -V["coupon"] / 2, V["coupon"] / 2, 0, V["coupon_t"])
    for k in range(V["n_pockets"]):
        x = tray_x + (k - (V["n_pockets"] - 1) / 2) * V["pitch"]
        zc = V["tray_z"] - 0.8
        add(f"dc{k + 1}", dc.translate((x, 0, zc)), "aluminum", "#e8edf1", "SB51", f"Deposition carrier {k + 1}",
            moving=True, made=True)
        add(f"coupon{k + 1}", cp.translate((x, 0, zc + V["dc_t"] - V["recess_depth"])), "silicon", COLORS["silicon"],
            "SB57", f"Si coupon {k + 1} (face down)", moving=True)
    return parts


def x_loadlock():
    """x of the load lock's face on the gate valve."""
    return V["cross_ff"] / 2 + V["reducer_t"] + V["spool_len"] + V["gv_ff"]


def tray_positions():
    """Tray center x for: loading (all pockets in the load lock) and each pocket k over the source."""
    xl0 = x_loadlock()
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


TOUCH = {frozenset(p) for p in [
    ("cross", "ext_nipple"), ("ext_nipple", "ext_blank"), ("cross", "source_cross"), ("source_cross", "source_flange"),
    ("source_flange", "src_feedthroughs"), ("source_flange", "indexer_drive"), ("source_flange", "shutter_drive"),
    ("source_flange", "gun_pedestal"), ("source_flange", "source_shutter"), ("gun_pedestal", "ebeam_gun"),
    ("ebeam_gun", "fe_charge"), ("source_cross", "src_port_py"), ("source_cross", "src_port_ny"),
    ("source_cross", "src_blank_px"), ("source_cross", "src_blank_nx"), ("src_port_py", "src_viewport"),
    ("cross", "top_flange"), ("cross", "view_flange"), ("cross", "turbo_reducer"), ("turbo_reducer", "turbo"),
    ("cross", "gv_reducer"), ("gv_reducer", "gv_spool"), ("gv_spool", "gate_valve"), ("gate_valve", "load_lock"),
    ("load_lock", "ll_lid"), ("load_lock", "transfer_arm"), ("load_lock", "rail_ll_n"), ("load_lock", "rail_ll_s"),
    ("qcm_head", "top_flange"), ("tray", "push_rod")]}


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
    z_src = source_frame()[2] - 2.0                  # top of the Fe charge in its pocket
    z_face = V["tray_z"] - 0.8 + V["dc_t"] - V["recess_depth"]
    throw = z_face - z_src
    blockers = [k for k in parts if k not in ("fe_charge", "coupon1")]   # the gun and both crosses included
    def _ray_hits(prts, p0, p1, names):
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
        return [n for n in names if bb_gap(w, prts[n]["shape"]) <= 0.01 and vol(w.intersect(prts[n]["shape"])) > 1e-4]

    def ray_hits(p0, p1, names):
        return _ray_hits(parts, p0, p1, names)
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
    # neighbors must be masked: pocket 4 over the source, rays to the near edges of pockets 3 and 5's windows
    mid = build(over[3], lid_open=False, gate_open=True)
    nb = []
    for sx in (1, -1):
        x = sx * (V["pitch"] - half)
        nb.append(bool(_ray_hits(mid, (0, 0, z_src + 0.3), (x, 0.0, z_face - 0.05), ["aperture_plate", "tray"])))
    R.append(("the aperture plate shadows the neighboring carriers", all(nb),
              f"rays to the near edges of both neighbors' windows (x = +/-{V['pitch'] - half:.1f} mm) blocked"
              if all(nb) else "a neighbor's window is exposed"))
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
    # 5. the smallest bore on the tray's path (gate valve or spool) against the tray's cross-section
    diag = math.hypot(V["tray_w"] / 2, V["tray_z"] - 0.8 + V["dc_t"] + 1.0)
    bore = min(V["gv_bore"] / 2, V["cf6_tube_od"] / 2 - V["cf6_wall"])
    R.append(("tray and carriers pass the spool and the 4 in. gate valve", diag <= bore - 3,
              f"tray corner at {diag:.1f} mm from the axis; smallest bore radius {bore:.1f} mm (spool), limit "
              f"{bore - 3:.1f} mm"))
    # 5b. the transfer arm's stroke covers the travel from the load position to pocket 8 over the source
    travel = load - over[-1]
    R.append(("transfer arm stroke covers the tray's travel", travel <= V["arm_stroke"] - 20.0,
              f"travel {travel:.0f} mm, stroke {V['arm_stroke']:.0f} mm (20 mm kept in reserve)"))
    # 5c. the gun fits the source cross wherever its working pocket turns out to be on the body
    zc = source_frame()[0]
    shell = cross_shell().translate((0, 0, zc))
    fits = []
    for pib in (-60.0, 0.0, 60.0):
        env = gun_shape(pib, envelope=True)
        d = env.val().distance(shell.val())
        if vol(env.intersect(shell)) > 1e-3:
            d = -1.0
        fits.append((pib, d))
    worst_fit = min(d for _, d in fits)
    R.append(("gun envelope fits the source cross (pocket anywhere from -60 to +60 mm on the body)",
              worst_fit >= V["src_clear"],
              "; ".join(f"pocket at {pib:+.0f} mm: {d:.1f} mm" for pib, d in fits) +
              f" to the cross's wall (limit {V['src_clear']} mm; Telemark 244 drawing envelope, ends at one end)"))
    # 6. robot access at the load lock: every pocket inside the lid opening, fingers' envelope inside the box
    load_parts = build(load, lid_open=True, gate_open=False)
    xl0 = x_loadlock() + V["ll_wall"]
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
