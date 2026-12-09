#!/usr/bin/env python3
"""Growth module of the autonomous CNT forest instrument: parametric CadQuery model with checks.

Concept (README section 4): a hot-wall preheater (1 in. quartz tube through an MTI OTF-1200X-S-class tube
furnace) feeds a cold-wall reaction cell (a 4.5 in. CF 6-way cross) whose substrate sits on a
radiatively heated stage. The quartz tube runs on through an O-ring compression seal into the cell
and ends 10 mm upstream of the substrate, so preheated gas reaches it within about 2 s (sizing S2).
The robot loads a quartz carrier through a gate valve on the front arm; a side viewport (in-situ
camera, issue 20) and a top port (probe or laser, issues 20 and 21) see the growing forest.

    python design/growth/cad/model.py --out /tmp/growth-cad          # build, export, check; exit 1 on a failure
    python design/growth/cad/model.py --out design/growth/cad/out --parts-list design/growth/cad/out/parts.txt

Coordinates: mm; origin at the center of the 6-way cross; +X along the gas flow (preheater to
exhaust), -Y toward the front (robot side), +Z up. Every dimension carries its source; most are
`agent-proposed` envelopes until the vendor's drawing or STEP replaces them (README section 7).

`build(p)` returns the assembled hardware only (what the assembly instructions fit and the BOM
buys). `build(p, envelopes=True, config=...)` adds the forest and other tasks' interface envelopes
(in-situ camera, probe, robot fork) and sets the gate valve open or closed, for the checks and
renders.
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import subprocess
import sys
from dataclasses import asdict, dataclass
from importlib import metadata
from pathlib import Path

import cadquery as cq


@dataclass
class Params:
    """Every dimension in mm, with its source."""
    # --- reaction cell: 4.5 in. CF 6-way cross (Lesker C6-0450 class; replace with the vendor drawing)
    cross_tube_od: float = 63.5      # 2.5 in. tube OD: Lesker C6-0450 part page, read 2026-12-09
    cross_wall: float = 1.65         # 0.065 in. wall (agent-proposed)
    cross_c2f: float = 104.6         # center to flange face, Dim A 4.12 in.: Lesker C6-0450 part page, 2026-12-09
    cf45_od: float = 114.3           # 4.5 in. CF flange OD (CF standard)
    cf45_t: float = 17.3             # 0.68 in.: Lesker F0450X000N blank and RF450X275 reducer pages, 2026-12-09
    cf275_od: float = 69.85          # 2.75 in. CF flange OD (CF standard)
    cf275_t: float = 12.7            # 0.50 in. (CF standard)
    cf275_tube_od: float = 38.1      # 1.5 in. tube (CF standard)
    # --- stage: radiative substrate heater on the bottom flange (HeatWave/tectra class; vendor drawing needed)
    heater_d: float = 25.4           # 1 in. button heater (HeatWave/tectra class; agent-proposed until the drawing)
    heater_h: float = 12.7           # button height (agent-proposed)
    shield_d: float = 44.0           # radiation shield disc under the button (agent-proposed)
    shield_gap: float = 5.0          # button bottom to shield top
    shield_t: float = 3.0
    heater_post_d: float = 10.0      # support post (agent-proposed)
    z_platen: float = -12.0          # platen top, below the cell center so the forest sits on the viewport axis (agent-proposed)
    ft_d: float = 20.0               # power/thermocouple feedthrough body below the flange (agent-proposed)
    ft_len: float = 50.0
    # --- carrier and substrate
    carrier_wx: float = 44.0         # fused quartz carrier, 44 (X) x 32 (Y) x 1.6 mm: overhangs the 1 in. button
    carrier_wy: float = 32.0         #   in X so fork tines pass beside the button (agent-proposed; issue 23 to confirm)
    carrier_t: float = 1.6           # 1/16 in. plate
    tine_x0: float = 16.2            # fork tine inner edge from the axis (agent-proposed)
    tine_w: float = 4.5
    tine_t: float = 3.0
    lift: float = 4.0                # carrier carried this far above its seat while moving (agent-proposed)
    drop: float = 2.0                # fork drops this far below the carrier after setting it down
    sub_w: float = 20.0              # Si coupon 20 x 20 x 0.5 mm (agent-proposed; BYU cuts samples by scribe)
    sub_t: float = 0.5
    forest_w: float = 16.0           # patterned catalyst square (agent-proposed)
    forest_h: float = 1.0            # forest height drawn (BYU growth: 15 um in 10 s to mm scale)
    # --- preheater: Mini-Mite-class tube furnace and 1 in. quartz tube
    tube_od: float = 25.0            # MTI TQ25D1000 quartz tube, 25 OD x 20.5 ID x 1000 mm (MTI page, 2026-12-09)
    tube_id: float = 20.5            # MTI TQ25D1000
    tube_len: float = 750.0          # cut from the 1000 mm tube by a glass shop (agent-proposed)
    tube_gap_to_carrier: float = 10.0  # tube outlet to the carrier's upstream edge (agent-proposed, POC-301 variable)
    furnace_len: float = 406.0       # MTI OTF-1200X-S (1 in. option): 200 mm heated zone (MTI page); body
                                     #   envelope agent-proposed until MTI's drawing (Mini-Mite body was 406 mm)
    furnace_d: float = 279.0         # agent-proposed envelope
    furnace_h: float = 330.0         # agent-proposed envelope
    furnace_bore_h: float = 165.0    # tube axis above the furnace base (agent-proposed)
    furnace_bore_d: float = 32.0     # agent-proposed: clears a 1 in. tube
    seal_len: float = 45.0           # O-ring compression seal for the tube (Ultra-Torr class, agent-proposed)
    seal_od: float = 44.0
    seal_bore_clear: float = 0.25    # radial, tube to seal bore (agent-proposed)
    furnace_to_seal: float = 100.0   # cool length of tube between furnace and the O-ring (agent-proposed rule)
    # --- front: gate valve, 4.5 in. CF (vendor drawing needed)
    gv_adapter_len: float = 109.5    # 4.5 in. CF to ISO63-K full nipple, 4.31 in. OAL: Lesker F0450XQF63, 2026-12-09
    iso63_od: float = 95.0           # ISO63-K flange OD (ISO 1609)
    iso63f_od: float = 130.05        # ISO63-F flange OD: Lesker AGV0250PVIF page, 2026-12-09
    gv_f2f: float = 70.0             # Lesker AGV0250PVIF, 2.5 in. bore: face to face agent-proposed until drawing
    gv_body_w: float = 140.0         # agent-proposed until drawing
    gv_bonnet_top: float = 230.0
    gv_gate_t: float = 9.0
    gv_open_lift: float = 158.0      # gate travel (agent-proposed: clears the 63.5 mm bore)
    gv_act_d: float = 60.0
    gv_act_len: float = 150.0
    # --- exhaust and top port
    kf40_od: float = 41.3            # KF-40 tube OD (ISO-KF)
    exh_adapter_len: float = 49.5    # 4.5 in. CF to KF40, Dim A 1.95 in.: Lesker F0450XQF40, 2026-12-09
    tee_len: float = 130.0           # KF40 tee, Dim A 2.56 in. center to face: Lesker QF40-150-T, 2026-12-09
    pump_l: float = 358.0            # Agilent IDP-3, 181 H x 140 W x 358 L mm (data sheet via Ideal Vacuum page)
    pump_w: float = 140.0
    pump_h: float = 181.0
    nipple_len: float = 100.0        # 2.75 in. CF nipple on the top port (agent-proposed)
    probe_hole_d: float = 12.0       # placeholder hole in the top blank (mechanical task replaces it)
    # --- bench
    z_deck: float = -260.0           # deck top, 30 in. table height puts the cell center about 1.02 m up
    deck_t: float = 12.7             # 1/2 in. aluminum plate
    deck_x0: float = -1050.0
    deck_x1: float = 420.0           # round 2: room for the 130 mm KF40 tee and the exhaust drop
    deck_y: float = 300.0            # deck from -300 to +300
    leg_h: float = 750.0
    shelf_z: float = -900.0
    # --- checks (agent-proposed limits, each with its reason in README section 7)
    min_load_clearance: float = 3.0  # fork and carrier to anything fixed while loading (mobile-base placement error)
    min_tube_to_carrier: float = 5.0
    min_seal_from_furnace: float = 80.0   # Viton O-ring kept in the cool part of the tube
    min_glass_from_heater: float = 50.0
    min_gate_from_heater: float = 60.0
    min_insert_clearance: float = 3.0     # heater body to the cross bore while it goes in


# g/cm^3 for the mass table
DENSITY = {"fused quartz": 2.2, "stainless 304": 8.0, "silicon": 2.33, "aluminum 6061": 2.70,
           "copper": 8.96, "molybdenum": 10.2}
TRANSPARENT = {"preheat_tube", "viewport_glass", "carrier"}
ENVELOPES = {"forest", "camera_envelope", "probe_envelope", "fork_envelope"}


def W(shape) -> cq.Workplane:
    return cq.Workplane("XY").newObject([shape])


def cyl(r, p0, d, h):
    return cq.Solid.makeCylinder(r, h, cq.Vector(*p0), cq.Vector(*d))


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def fuse(*shapes):
    s = shapes[0]
    for t in shapes[1:]:
        s = s.fuse(t)
    return s.clean()


def part(shape, material, color, bom, step, explode=(0, 0, 0), opacity=1.0):
    return dict(shape=W(shape), material=material, color=color, opacity=opacity, bom=bom, step=step,
                explode=explode)


LOAD_TRAVEL = 520.0  # mm the fork travels along +Y from outside the gate valve to the stage


def load_pose(p: "Params", t: float) -> tuple[float, float, float]:
    """Robot load path used by build(), the checks and the animation alike.
    t in [0, 0.8]: carrier carried in along +Y, lifted p.lift above its seat;
    t in [0.8, 0.9]: lowered onto the button; t in [0.9, 1]: the fork drops p.drop clear of it.
    Returns (carrier y offset, carrier z offset, fork z offset)."""
    y_off = -LOAD_TRAVEL * (1 - min(t, 0.8) / 0.8)
    z_off = p.lift * (1 - min(max(0.0, t - 0.8) / 0.1, 1.0))
    z_fork = z_off - p.drop * min(max(0.0, t - 0.9) / 0.1, 1.0)
    return y_off, z_off, z_fork


def build(p: Params = Params(), envelopes: bool = False, config: str = "run", load_t: float = 1.0) -> dict:
    """config: 'run' (gate shut, carrier on the stage), 'load' (gate open, fork carrying the carrier at
    fraction load_t of its path: 0 = outside, 1 = set down). Hardware only unless envelopes=True."""
    P = {}
    ro, ri = p.cross_tube_od / 2, p.cross_tube_od / 2 - p.cross_wall
    c, ft = p.cross_c2f, p.cf45_t
    R45 = p.cf45_od / 2

    # ---------------------------------------------------------------- reaction cell
    axes = [(1, 0, 0), (0, 1, 0), (0, 0, 1)]
    body = None
    for a in axes:
        s = cyl(ro, tuple(-c * x for x in a), a, 2 * c)
        body = s if body is None else body.fuse(s)
    for a in axes:
        for sg in (1, -1):
            d = tuple(sg * x for x in a)
            fl = cyl(R45, tuple((c - ft) * x for x in d), d, ft)
            body = body.fuse(fl)
    for a in axes:
        body = body.cut(cyl(ri, tuple(-c * x for x in a), a, 2 * c))
    P["cell_cross"] = part(body.clean(), "stainless 304", "#b8c4ce", "G10", 3)

    # stands under the +-X arm flanges
    stands = None
    for sg in (1, -1):
        x0, x1 = sorted((sg * (R45 + 0.5), sg * c))   # outside the bottom flanges, under the +-X flanges
        s = box(x0, x1, -45, 45, p.z_deck, -R45)
        stands = s if stands is None else stands.fuse(s)
    P["cell_stand"] = part(stands, "aluminum 6061", "#9aa6b2", "G60", 2)

    # ---------------------------------------------------------------- stage on the bottom flange
    zb = -c
    sf = cyl(R45, (0, 0, zb - ft), (0, 0, 1), ft)
    for dx in (-22, 22):
        sf = sf.fuse(cyl(p.ft_d / 2, (dx, 0, zb - ft - p.ft_len), (0, 0, 1), p.ft_len))
    P["stage_flange"] = part(sf.clean(), "stainless 304", "#a9b6c2", "G12", 6, explode=(0, 0, -260))
    zh0 = p.z_platen - p.heater_h
    heater = cyl(p.heater_d / 2, (0, 0, zh0), (0, 0, 1), p.heater_h)
    zsh1 = zh0 - p.shield_gap
    heater = heater.fuse(cyl(p.shield_d / 2, (0, 0, zsh1 - p.shield_t), (0, 0, 1), p.shield_t))
    heater = heater.fuse(cyl(p.heater_post_d / 2, (0, 0, zb), (0, 0, 1), zh0 - zb))
    P["heater"] = part(heater.clean(), "molybdenum", "#c27c4a", "G11", 6, explode=(0, 0, -260))

    # carrier (overhangs the button in X) and the substrate; in 'load' the fork carries both
    zc0 = p.z_platen
    y_off, z_off, z_fork = load_pose(p, load_t) if config == "load" else (0.0, 0.0, -p.drop)
    hx, hy = p.carrier_wx / 2, p.carrier_wy / 2
    car = box(-hx, hx, -hy, hy, zc0, zc0 + p.carrier_t)
    zs0 = zc0 + p.carrier_t
    sub = box(-p.sub_w / 2, p.sub_w / 2, -p.sub_w / 2 + 4, p.sub_w / 2 + 4, zs0, zs0 + p.sub_t)
    mv = cq.Vector(0, y_off, z_off)
    P["carrier"] = part(car.translate(mv), "fused quartz", "#dfeff6", "G30", 12, explode=(0, -380, 0), opacity=0.6)
    P["substrate"] = part(sub.translate(mv), "silicon", "#3a4a8a", "G31", 12, explode=(0, -380, 0))
    hw = hy  # carrier half-depth (Y)

    # ---------------------------------------------------------------- preheater: tube, seal, furnace
    x_tube_end = -hx - p.tube_gap_to_carrier
    x_tube_start = x_tube_end - p.tube_len
    tro, tri = p.tube_od / 2, p.tube_id / 2
    tube = cyl(tro, (x_tube_start, 0, 0), (1, 0, 0), p.tube_len).cut(
        cyl(tri, (x_tube_start, 0, 0), (1, 0, 0), p.tube_len))
    P["preheat_tube"] = part(tube, "fused quartz", "#cfe8f3", "G2", 8, explode=(-700, 0, 0), opacity=0.35)

    x_inlet_face = -c - ft                       # outer face of the inlet adapter flange
    adp = cyl(R45, (x_inlet_face, 0, 0), (1, 0, 0), ft).cut(
        cyl(tro + p.seal_bore_clear, (x_inlet_face, 0, 0), (1, 0, 0), ft))
    P["inlet_adapter"] = part(adp, "stainless 304", "#a9b6c2", "G13", 4, explode=(-160, 0, 0))
    x_seal0 = x_inlet_face - p.seal_len
    seal = cyl(p.seal_od / 2, (x_seal0, 0, 0), (1, 0, 0), p.seal_len).cut(
        cyl(tro + p.seal_bore_clear, (x_seal0, 0, 0), (1, 0, 0), p.seal_len))
    P["tube_seal"] = part(seal, "stainless 304", "#8fa0ae", "G14", 5, explode=(-240, 0, 0))

    xf1 = x_seal0 - p.furnace_to_seal
    xf0 = xf1 - p.furnace_len
    fz0 = -p.furnace_bore_h
    fur = box(xf0, xf1, -p.furnace_d / 2, p.furnace_d / 2, fz0, fz0 + p.furnace_h).cut(
        cyl(p.furnace_bore_d / 2, (xf0 - 1, 0, 0), (1, 0, 0), p.furnace_len + 2))
    P["furnace"] = part(fur, None, "#e0e3e6", "G1", 7, explode=(0, 0, 420), opacity=0.8)
    P["furnace_riser"] = part(box(xf0 + 20, xf1 - 20, -100, 100, p.z_deck, fz0), "aluminum 6061", "#9aa6b2",
                              "G61", 2)

    # upstream inlet cap (KF-25 compression adapter and tee): the tube end seats 15 mm deep
    cap = cyl(22.0, (x_tube_start - 60, 0, 0), (1, 0, 0), 75).cut(
        cyl(tro + p.seal_bore_clear, (x_tube_start, 0, 0), (1, 0, 0), 15.1))
    P["inlet_cap"] = part(cap, "stainless 304", "#8fa0ae", "G15", 9, explode=(-200, 0, 0))

    # ---------------------------------------------------------------- front: gate valve (load port)
    ya0, ya1 = -c - p.gv_adapter_len, -c       # 4.5 in. CF to ISO63-K full nipple between cross and valve
    gad = cyl(R45, (0, ya1, 0), (0, -1, 0), ft).fuse(cyl(ro, (0, ya1, 0), (0, -1, 0), p.gv_adapter_len))
    gad = gad.fuse(cyl(p.iso63_od / 2, (0, ya0, 0), (0, 1, 0), 12.0)).cut(
        cyl(ri, (0, ya0 - 1, 0), (0, 1, 0), p.gv_adapter_len + 2))
    P["gate_adapter"] = part(gad.clean(), "stainless 304", "#a9b6c2", "G35", 10, explode=(0, -200, 0))
    y_g0, y_g1 = ya0 - p.gv_f2f, ya0
    gvb = box(-p.gv_body_w / 2, p.gv_body_w / 2, y_g0, y_g1, -R45 + 10, p.gv_bonnet_top)
    for yf in (y_g0, y_g1 - 14.0):              # ISO63-F flanges on both faces
        gvb = gvb.fuse(cyl(p.iso63f_od / 2, (0, yf, 0), (0, 1, 0), 14.0))
    gvb = gvb.cut(cyl(ro, (0, y_g0 - 1, 0), (0, 1, 0), p.gv_f2f + 2))
    ym = (y_g0 + y_g1) / 2
    slot = box(-46, 46, ym - p.gv_gate_t / 2 - 0.5, ym + p.gv_gate_t / 2 + 0.5, -40, p.gv_bonnet_top - 25)
    gvb = gvb.cut(slot)
    gvb = gvb.fuse(cyl(p.gv_act_d / 2, (0, ym, p.gv_bonnet_top), (0, 0, 1), p.gv_act_len))
    P["gate_valve"] = part(gvb.clean(), "aluminum", "#7f8c99", "G16", 10, explode=(0, -330, 0))
    lift = p.gv_open_lift if config == "load" else 0.0
    gate = box(-45, 45, ym - p.gv_gate_t / 2, ym + p.gv_gate_t / 2, -38 + lift, 38 + lift)
    P["gate_valve_gate"] = part(gate, "aluminum", "#5e6b78", "G16", 10, explode=(0, -330, 0))

    # ---------------------------------------------------------------- back: viewport for the side camera
    vring = cyl(R45, (0, c, 0), (0, 1, 0), ft).cut(cyl(ro, (0, c - 1, 0), (0, 1, 0), ft + 2))
    P["viewport_flange"] = part(vring, "stainless 304", "#a9b6c2", "G17", 4, explode=(0, 220, 0))
    P["viewport_glass"] = part(cyl(ro - 0.2, (0, c + 9, 0), (0, 1, 0), 3.5), "Kodial glass", "#bfe3f0", "G17", 4,
                               explode=(0, 220, 0), opacity=0.3)

    # ---------------------------------------------------------------- top: reducer, nipple, blank
    zt = c
    red = cyl(R45, (0, 0, zt), (0, 0, 1), ft).cut(cyl(p.cf275_tube_od / 2 - 1.65, (0, 0, zt - 1), (0, 0, 1), ft + 2))
    P["top_reducer"] = part(red, "stainless 304", "#a9b6c2", "G18", 4, explode=(0, 0, 160))
    zn0 = zt + ft
    nip = cyl(p.cf275_tube_od / 2, (0, 0, zn0), (0, 0, 1), p.nipple_len)
    nip = nip.fuse(cyl(p.cf275_od / 2, (0, 0, zn0), (0, 0, 1), p.cf275_t))
    nip = nip.fuse(cyl(p.cf275_od / 2, (0, 0, zn0 + p.nipple_len - p.cf275_t), (0, 0, 1), p.cf275_t))
    nip = nip.cut(cyl(p.cf275_tube_od / 2 - 1.65, (0, 0, zn0 - 1), (0, 0, 1), p.nipple_len + 2))
    P["top_nipple"] = part(nip.clean(), "stainless 304", "#b8c4ce", "G19", 4, explode=(0, 0, 230))
    zb0 = zn0 + p.nipple_len
    blank = cyl(p.cf275_od / 2, (0, 0, zb0), (0, 0, 1), p.cf275_t).cut(
        cyl(p.probe_hole_d / 2, (0, 0, zb0 - 1), (0, 0, 1), p.cf275_t + 2))
    P["top_blank"] = part(blank, "stainless 304", "#8fa0ae", "G20", 4, explode=(0, 0, 300))

    # ---------------------------------------------------------------- exhaust: adapter, tee, line, gauge, hygrometer
    xe = c + p.exh_adapter_len
    ead = cyl(R45, (c, 0, 0), (1, 0, 0), ft).fuse(cyl(p.kf40_od / 2, (c, 0, 0), (1, 0, 0), p.exh_adapter_len))
    ead = ead.cut(cyl(p.kf40_od / 2 - 1.6, (c - 1, 0, 0), (1, 0, 0), p.exh_adapter_len + 2))
    P["exhaust_adapter"] = part(ead, "stainless 304", "#a9b6c2", "G21", 4, explode=(160, 0, 0))
    rk = p.kf40_od / 2
    tee = cyl(rk, (xe, 0, 0), (1, 0, 0), p.tee_len)
    tee = tee.fuse(cyl(rk, (xe + p.tee_len / 2, 0, rk), (0, 0, 1), 40))
    tee = tee.cut(cyl(rk - 1.6, (xe - 1, 0, 0), (1, 0, 0), p.tee_len + 2))
    P["exhaust_tee"] = part(tee.clean(), "stainless 304", "#b8c4ce", "G22", 11, explode=(240, 0, 0))
    P["pressure_gauge"] = part(cyl(25, (xe + p.tee_len / 2, 0, rk + 40), (0, 0, 1), 70), None, "#2f4f6f", "G43", 11,
                               explode=(240, 0, 180))
    xv = xe + p.tee_len + rk
    z_pump_top = p.shelf_z + 6.35 + p.pump_h
    line = cyl(rk, (xv, 0, rk), (0, 0, -1), rk - (z_pump_top + 1.0))   # bellows and valve drawn as one line
    P["exhaust_line"] = part(line, "stainless 304", "#b8c4ce", "G23", 11, explode=(360, 0, 0))
    P["hygrometer"] = part(cyl(15, (xv, rk, -150), (0, 1, 0), 120), None, "#3f6f4f", "G44", 11,
                           explode=(360, 200, 0))

    # ---------------------------------------------------------------- water-cooling coil (two turns per arm)
    coil = None
    rt = 3.175
    for a in [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1)]:
        for dist in (40.0, 48.0):
            tor = cq.Solid.makeTorus(ro + rt, rt, cq.Vector(*(dist * x for x in a)), cq.Vector(*a))
            coil = tor if coil is None else coil.fuse(tor)
    P["cooling_coil"] = part(coil.clean(), "copper", "#c8794a", "G50", 5, explode=(0, 0, 0))

    # ---------------------------------------------------------------- bench: deck, frame, shelf
    zd0 = p.z_deck - p.deck_t
    deck = box(p.deck_x0, p.deck_x1, -p.deck_y, p.deck_y, zd0, p.z_deck)
    deck = deck.cut(cyl(75, (0, 0, zd0 - 1), (0, 0, 1), p.deck_t + 2))       # stage feedthroughs and heater
    deck = deck.cut(cyl(30, (xv, 0, zd0 - 1), (0, 0, 1), p.deck_t + 2))      # exhaust line
    P["deck"] = part(deck, "aluminum 6061", "#c9ced3", "G71", 1)
    s30 = 30.0
    legs = []
    zf = zd0 - p.leg_h
    for x in (p.deck_x0, p.deck_x1 - s30):
        for y in (-p.deck_y, p.deck_y - s30):
            legs.append(box(x, x + s30, y, y + s30, zf, zd0))
    for z0 in (zd0 - s30, p.shelf_z - s30):
        for y in (-p.deck_y, p.deck_y - s30):
            legs.append(box(p.deck_x0 + s30, p.deck_x1 - s30, y, y + s30, z0, z0 + s30))
        for x in (p.deck_x0, p.deck_x1 - s30):
            legs.append(box(x, x + s30, -p.deck_y + s30, p.deck_y - s30, z0, z0 + s30))
    P["frame"] = part(fuse(*legs), "aluminum 6061", "#d9dde1", "G70", 0)
    P["shelf"] = part(box(p.deck_x0 + s30, p.deck_x1 - s30, -p.deck_y + s30, p.deck_y - s30, p.shelf_z, p.shelf_z + 6.35),
                      "aluminum 6061", "#c9ced3", "G72", 1)
    zs = p.shelf_z + 6.35
    P["pump"] = part(box(xv - p.pump_w / 2, xv + p.pump_w / 2, -p.pump_l / 2, p.pump_l / 2, zs, zs + p.pump_h),
                     None, "#3d5a80", "G40", 11,
                     explode=(0, 0, -200))
    P["controls_box"] = part(box(-760, -360, -160, 160, zs, zs + 300), None, "#4a4a4a", "G80", 1)

    # ---------------------------------------------------------------- gas panel (back of the bench)
    P["gas_panel"] = part(box(-1010, -300, p.deck_y, p.deck_y + 6, p.z_deck, 220), "aluminum 6061", "#c9ced3",
                          "G73", 1)
    mfc_names = ["mfc_c2h4", "mfc_h2", "mfc_ar", "mfc_he", "mfc_o2mix"]
    mfc_bom = ["G24", "G25", "G26", "G27", "G28"]
    xs = [-950 + 70 * i for i in range(5)]
    for nm, b, x in zip(mfc_names, mfc_bom, xs):
        P[nm] = part(box(x - 13.35, x + 13.35, p.deck_y - 91.1, p.deck_y, -50, 53.3), None, "#20639b", b, 13,
                     explode=(0, 160, 0))
    vb = [box(x - 15, x + 15, p.deck_y - 50, p.deck_y, 70, 115) for x in xs]
    P["gas_valves"] = part(fuse(*vb), "stainless 304", "#8a8f94", "G32", 13, explode=(0, 160, 0))
    # tubing: MFC drops, manifold along X, run line along -Y to the run/vent valve, then up to the cap
    yl, zm, xm = p.deck_y - 60, -180.0, x_tube_start - 45
    r6 = 3.175
    segs = [cyl(r6, (x, yl, -50), (0, 0, -1), -50 - zm) for x in xs]
    segs.append(cyl(r6, (xs[-1] + r6, yl, zm), (-1, 0, 0), xs[-1] + r6 - xm + r6))
    segs.append(cyl(r6, (xm, yl + r6, zm), (0, -1, 0), yl + r6 - 160))
    segs.append(cyl(r6, (xm, 120, zm), (0, -1, 0), 120 + r6))
    segs.append(cyl(r6, (xm, 0, zm - r6), (0, 0, 1), -22.0 - zm + r6))
    P["gas_lines"] = part(fuse(*segs), "stainless 304", "#9da4aa", "G33", 14, explode=(0, 0, -120))
    P["run_vent_valve"] = part(box(xm - 20, xm + 20, 120, 160, zm - 20, zm + 20), "stainless 304", "#6c757d",
                               "G34", 14, explode=(0, 0, -120))

    if envelopes:
        zf0 = zs0 + p.sub_t
        fy = 4.0
        P["forest"] = part(box(-p.forest_w / 2, p.forest_w / 2, fy - p.forest_w / 2, fy + p.forest_w / 2, zf0,
                               zf0 + p.forest_h).translate(mv), None, "#1b1b1b", None, 99)
        P["camera_envelope"] = part(cyl(35, (0, c + ft + 40, 0), (0, 1, 0), 180), None, "#f4a259", None, 99)
        z_top = zf0 + p.forest_h
        P["probe_envelope"] = part(cyl(5, (0, 0, z_top + 0.5), (0, 0, 1), zb0 + p.cf275_t + 120 - z_top - 0.5),
                                   None, "#e15759", None, 99)
        if config == "load":
            fork = None
            for sg in (1, -1):
                x0, x1 = sorted((sg * p.tine_x0, sg * (p.tine_x0 + p.tine_w)))
                t_ = box(x0, x1, -hy - 2, hy - 2, zc0 - p.tine_t, zc0)
                fork = t_ if fork is None else fork.fuse(t_)
            fork = fork.fuse(box(-(p.tine_x0 + p.tine_w), p.tine_x0 + p.tine_w, -hy - 2 - 250, -hy - 2,
                                 zc0 - p.tine_t, zc0))
            P["fork_envelope"] = part(fork.translate(cq.Vector(0, y_off, z_fork)), None, "#59a14f", None, 99)
    return P


def vol(wp: cq.Workplane) -> float:
    return sum(s.Volume() for s in wp.vals())


def dist(a: cq.Workplane, b: cq.Workplane) -> float:
    return a.val().distance(b.val())


def check(p: Params) -> list[tuple[str, bool, str]]:
    R = []
    parts = build(p, envelopes=True, config="run")
    allowed = {frozenset(x) for x in [("carrier", "heater"), ("forest", "substrate"), ("probe_envelope", "top_blank")]}
    names = list(parts)
    overl = []
    for a, b in itertools.combinations(names, 2):
        if frozenset((a, b)) in allowed:
            continue
        bb_a, bb_b = parts[a]["shape"].val().BoundingBox(), parts[b]["shape"].val().BoundingBox()
        if (bb_a.xmax < bb_b.xmin or bb_b.xmax < bb_a.xmin or bb_a.ymax < bb_b.ymin or bb_b.ymax < bb_a.ymin
                or bb_a.zmax < bb_b.zmin or bb_b.zmax < bb_a.zmin):
            continue
        v = vol(parts[a]["shape"].intersect(parts[b]["shape"]))
        if v > 1e-3:
            overl.append(f"{a}/{b} {v:.2f} mm3")
    R.append(("interference, run configuration (all pairs)", not overl,
              f"{len(names) * (len(names) - 1) // 2} pairs; " + ("no overlap" if not overl else "; ".join(overl))))

    # robot load path: fork, carrier and substrate through the open gate valve
    worst, worst_at = 1e9, None
    fixed = ["cell_cross", "gate_adapter", "gate_valve", "gate_valve_gate", "heater", "viewport_flange", "viewport_glass",
             "preheat_tube", "inlet_adapter", "top_reducer", "stage_flange", "cooling_coil"]
    hits = []
    for i in range(0, 41):
        t = i / 40
        q = build(p, envelopes=True, config="load", load_t=t)
        movers = ["fork_envelope", "carrier", "substrate"]
        for m in movers:
            for f in fixed:
                if t >= 0.85 and frozenset((m, f)) == frozenset(("carrier", "heater")):
                    continue
                v = vol(q[m]["shape"].intersect(q[f]["shape"]))
                if v > 1e-3:
                    hits.append(f"{m}/{f} at t={t:.2f}")
                if t <= 0.8:  # transit; the set-down (t > 0.8) is covered by the collision test
                    d = dist(q[m]["shape"], q[f]["shape"])
                    if d < worst:
                        worst, worst_at = d, f"{m} to {f} at t={t:.2f}"
    R.append(("robot load path: no collision (41 positions, gate open)", not hits,
              "clear" if not hits else "; ".join(hits[:6])))
    R.append(("robot load path: minimum clearance in transit", worst >= p.min_load_clearance,
              f"{worst:.1f} mm ({worst_at}); limit {p.min_load_clearance} mm"))
    q = build(p, envelopes=True, config="load", load_t=1.0)
    v = vol(q["gate_valve_gate"]["shape"].intersect(q["carrier"]["shape"]))
    R.append(("gate valve: open gate clears the bore", v < 1e-3, f"gate/carrier overlap {v:.3f} mm3"))

    # fork retracts alone at its dropped height, beside the button and above the shield
    worst_r, at_r = 1e9, None
    for i in range(0, 21):
        q = build(p, envelopes=True, config="load", load_t=1.0)
        fk = q["fork_envelope"]["shape"].translate((0, -LOAD_TRAVEL * i / 20, 0))
        for f in fixed:
            d = dist(fk, q[f]["shape"]) if vol(fk.intersect(q[f]["shape"])) < 1e-3 else 0.0
            if d < worst_r:
                worst_r, at_r = d, f"to {f} at {LOAD_TRAVEL * i / 20:.0f} mm out"
    R.append(("robot fork retracts with clearance", worst_r >= p.min_load_clearance,
              f"{worst_r:.1f} mm ({at_r}); limit {p.min_load_clearance} mm"))

    # clearances and thermal distances in the run configuration
    d = dist(parts["preheat_tube"]["shape"], parts["carrier"]["shape"])
    R.append(("preheat tube outlet to carrier", d >= p.min_tube_to_carrier, f"{d:.1f} mm; limit {p.min_tube_to_carrier} mm"))
    d = dist(parts["furnace"]["shape"], parts["tube_seal"]["shape"])
    R.append(("tube O-ring seal kept out of the hot zone", d >= p.min_seal_from_furnace,
              f"{d:.1f} mm from the furnace body; limit {p.min_seal_from_furnace} mm"))
    d = dist(parts["heater"]["shape"], parts["viewport_glass"]["shape"])
    R.append(("viewport glass distance from the heater", d >= p.min_glass_from_heater,
              f"{d:.1f} mm; limit {p.min_glass_from_heater} mm"))
    d = dist(parts["heater"]["shape"], parts["gate_valve_gate"]["shape"])
    R.append(("gate seal distance from the heater", d >= p.min_gate_from_heater,
              f"{d:.1f} mm; limit {p.min_gate_from_heater} mm"))
    rad = (p.cross_tube_od / 2 - p.cross_wall) - max(p.heater_d, p.shield_d) / 2
    R.append(("heater body passes the cross bore", rad >= p.min_insert_clearance,
              f"{rad:.1f} mm radial; limit {p.min_insert_clearance} mm"))

    # line of sight: side camera to the forest's side face, and the top port to the forest top
    zf0 = p.z_platen + p.carrier_t + p.sub_t
    zmid = zf0 + p.forest_h / 2
    y_face = 4.0 + p.forest_w / 2
    y_cam = p.cross_c2f + p.cf45_t + 40
    ray = W(cyl(min(1.0, p.forest_h / 2 * 0.9), (0, y_cam, zmid), (0, -1, 0), y_cam - y_face - 0.05))
    blocked = [n for n in names if n not in TRANSPARENT | {"camera_envelope", "forest"}
               and vol(ray.intersect(parts[n]["shape"])) > 1e-4]
    R.append(("side camera sees the forest's side face", not blocked, "clear" if not blocked else "blocked by " + ", ".join(blocked)))
    z_top = zf0 + p.forest_h
    zb = p.cross_c2f + p.cf45_t + p.nipple_len + p.cf275_t + 20
    ray = W(cyl(4.0, (0, 0, z_top + 0.2), (0, 0, 1), zb - z_top))
    blocked = [n for n in names if n not in TRANSPARENT | {"probe_envelope", "forest"}
               and vol(ray.intersect(parts[n]["shape"])) > 1e-4]
    R.append(("top port reaches the forest top (probe or laser, 8 mm)", not blocked,
              "clear" if not blocked else "blocked by " + ", ".join(blocked)))
    return R


def export(parts: dict, out: Path, tag: str = "") -> None:
    assy = cq.Assembly(name="growth_module")
    for n, d in parts.items():
        cq.exporters.export(d["shape"], str(out / f"{n}.stl"), tolerance=0.1, angularTolerance=0.25)
        assy.add(d["shape"], name=n, color=cq.Color(d["color"]))
    assy.export(str(out / f"growth_module{tag}.step"))


def report(parts, results, p: Params, out: Path) -> None:
    try:
        commit = subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True,
                                check=True).stdout.strip()
    except Exception:
        commit = "unknown"
    versions = []
    for pkg in ("cadquery", "cadquery-ocp", "pyvista", "vtk", "numpy"):
        try:
            versions.append(f"{pkg} {metadata.version(pkg)}")
        except metadata.PackageNotFoundError:
            pass
    L = ["# Growth module CAD report", "",
         f"Built by `design/growth/cad/model.py` at commit `{commit}` (the commit before these outputs). Concept "
         "model: bought parts are envelopes from listed dimensions or agent-proposed until vendor drawings "
         "replace them (README section 7). Units: mm.", "",
         "| Part | Material | Volume (cm3) | Mass (g) | BOM line | Assembly step |", "|---|---|---|---|---|---|"]
    for n, d in parts.items():
        v = vol(d["shape"]) / 1000
        rho = DENSITY.get(d["material"])
        L.append(f"| {n} | {d['material'] or 'envelope'} | {v:.1f} | {f'{v * rho:.0f}' if rho else 'not modeled'} | "
                 f"{d['bom'] or 'interface envelope'} | {d['step']} |")
    L += ["", "| Check | Result | Detail |", "|---|---|---|"]
    L += [f"| {c} | {'pass' if ok else 'FAIL'} | {m} |" for c, ok, m in results]
    L += ["", "Parameters: " + ", ".join(f"{k}={v}" for k, v in asdict(p).items()), "",
          "Versions: " + ", ".join(versions), ""]
    (out / "report.md").write_text("\n".join(L))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=Path("growth-cad-out"))
    ap.add_argument("--parts-list", type=Path, help="write the hardware part names, one per line (bom_check --model-parts)")
    ap.add_argument("--no-export", action="store_true")
    ap.add_argument("--set", action="append", default=[], help="override a parameter, e.g. --set tube_gap_to_carrier=2")
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    p = Params()
    for kv in a.set:
        k, v = kv.split("=")
        setattr(p, k, type(getattr(p, k))(v))
    hw = build(p)
    results = check(p)
    if not a.no_export:
        export(hw, a.out)
    report(hw, results, p, a.out)
    (a.parts_list or a.out / "parts.txt").write_text("\n".join(hw) + "\n")   # always, so it never goes stale
    for c, ok, m in results:
        print(f"{'pass' if ok else 'FAIL'}  {c}: {m}")
    print(f"wrote {a.out / 'report.md'}")
    return 0 if all(ok for _, ok, _ in results) else 1


if __name__ == "__main__":
    sys.exit(main())
