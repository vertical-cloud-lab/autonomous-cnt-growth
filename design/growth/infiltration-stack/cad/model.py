"""Infiltration furnace stacked above option C's growth furnace, loaded by the robot (issue 119, Rob's proposal).

Rob Davis, 2027-01-01 (issue 119): "The robot takes the forest out of the load lock, weighs it and sets it in the
upper tube, about 5.5 ft above the floor and 12 in. to the side of the growth tube. The furnace then slides over the
sample, so this tube needs no load lock, transfer arm or pump." The stack is proposed (Rob); every number and part
below that Rob did not state is agent-proposed. Calculation from CAD, nothing built.

What is drawn (option C's frame, mm: x along the growth gas flow, x = 0 at the growth zone's center; y from the
front, robot side (-y), to the rear; z up, z = 0 on the growth tube's axis, 1,066.6 mm above the floor):
- option C's growth side, imported from design/growth/options/cad/model_c.py and not edited: both furnaces, tube,
  couplings, exhaust tee, inner gate, lock cross, tube arm, side camera, lens and backlight, deck. Option B (shared
  lock, DEC-214) drops option C's robot door, its adapter and shelf, and the y arm; the lock's top gets a powered
  hinged lid (design/substrate/shared-lock/CONCEPT.md), drawn here as an envelope until the main run's CAD lands;
- the upper (infiltration) furnace: a second MTI OTF-1200X-S, 2 in. module (cad/library/mti/OTF-1200X-S, the
  reconstruction option C uses), on a carriage that slides 400 mm along x on two guide rails, its tube axis 5.5 ft
  (1,676.4 mm) above the floor and 12 in. (304.8 mm) in FRONT of the growth tube (toward the robot: see SIDE_WHY);
- its fixed 50 mm quartz tube: the gas end (-x, Ar, C2H4 and H2 in) and the loading end (+x), whose KF50 cap rides a
  drawer: opening it pulls option C's quartz sled (GC17) out of the tube on a 10 mm alumina rod, 284 mm long, and holds
  it 90 mm past the tube's sealed end (the shut cap's face), outside the hood (Rob's "about 3 in."; 90 mm gives the gripper 18.5 mm to the
  hood wall, 3 in. only 4.7 mm). No fixed shelf: the cap sweeps where one would stand, so the rod carries the sled
  (sag check). The drawer's slide and actuator sit behind the tube, out of the robot's way. The exhaust leaves from a
  stub on the fixed loading-end coupling, so no gas line moves; argon flows out of the tube's open end while the cap
  is open;
- a frame of 40 mm T-slot posts and beams, and a ventilated hood around the upper furnace (ethylene at 900 C), with
  a 4 in. exhaust duct from its top to the ceiling, a port with a shutter in its +x wall for the drawer, and a front
  service door.

States: "run" (furnace over the sample, drawer shut), "park" (furnace slid 400 mm toward -x, drawer shut: the robot
visits the lock's lid), "load" (furnace parked, drawer open: the robot places or picks at the upper tube).

    /tmp/cadvenv/bin/python design/growth/infiltration-stack/cad/model.py            # checks -> out/report.md, STEP
    /tmp/cadvenv/bin/python design/growth/infiltration-stack/cad/model.py --plant-fault   # must FAIL (exits 0 if caught)
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import itertools
import json
import math
import sys
import time
from dataclasses import asdict, dataclass, replace
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = HERE / "out"
MODEL_C = ROOT / "design" / "growth" / "options" / "cad" / "model_c.py"
sys.path.insert(0, str(MODEL_C.parent))
import model_c as M  # noqa: E402  (option C, imported and not edited)

FLOOR_Z = -1066.6          # option C's tube axis is 1,066.6 mm above the floor (model_c.info())
SIDE_WHY = ("front (-y), toward the robot: from a dock in front of the lock the arm reaches a carrier 5.5 ft up only "
            "within about 650 mm of its shoulder in plan, so a rear tube (about 1,000 mm away) is out of reach; the "
            "rear also holds the side camera and the growth furnace's lid swing (hinges at the rear, up to z = +291)")


@dataclass(frozen=True)
class Params:
    # ---- Rob's numbers (issue 119, 2027-01-01): proposed (Rob)
    axis_above_floor: float = 1676.4      # "about 5.5 ft above the floor"
    side_offset: float = -304.8           # "12 in. to the side of the growth tube"; sign: front (SIDE_WHY)
    d_out: float = 90.0                   # carrier center outside the cap's sealing face when open ("about 3 in.")
    # ---- upper furnace and its slide (agent-proposed)
    x_run: float = 150.0                  # sample (and furnace center) during infiltration
    slide_stroke: float = 400.0           # furnace parks 400 mm toward -x: sample 235 mm outside its end cap
    seal_rule: float = M.P0.seal_rule     # O-ring at least 100 mm from a furnace end cap (option C's rule)
    tube_len: float = 1000.0              # 50 x 44 mm fused quartz (MTI sells 1,000 mm lengths; PS51)
    plate_t: float = 12.7                 # carriage plate and support plate (1/2 in. 6061)
    rail_h: float = 24.0                  # guide rail plus carriage, 15 mm rail size (McMaster class, estimate)
    rail_y: float = 150.0                 # rails at y_u +- 150
    beam: float = 40.0                    # 40 mm T-slot (frame)
    # ---- drawer at the loading end (agent-proposed)
    cap_t: float = 12.0                   # KF50 blank (the exhaust leaves from the fixed coupling, not the cap)
    rod_d: float = 10.0                   # alumina rod, cap to the sled's post (no shelf: the cap passes there)
    slide_y: float = 195.0                # telescopic drawer slide's inner face, BEHIND the tube (+y) from its axis
    slide_z: float = -60.0                # its underside from the tube's axis (above the furnace's base, below its lid)
    # ---- hood (agent-proposed)
    hood_x0: float = -720.0
    hood_gap_x: float = 20.0              # hood +x wall this far past the shut cap's outer face
    hood_y0: float = -560.0
    hood_y1: float = -50.0
    hood_top: float = 930.0               # 1,997 mm above the floor; the upper lid opens about 70 deg inside it
    wall_t: float = 2.0
    port_y: tuple = (-45.0, 235.0)        # port in the +x wall for the drawer, from the tube's axis (cap, L-bracket,
    port_z: tuple = (-65.0, 45.0)         # slide and actuator rod pass through it while the drawer is open)
    duct_d: float = 101.6                 # 4 in. exhaust duct
    ceiling: float = 3000.0               # REQ-930 (design/lab-layout/lab_cell.py WALL_H)
    # ---- frame posts (agent-proposed): floor standing, clear of the growth deck, camera and backlight
    post_x: tuple = (-760.0, 330.0)
    post_y: tuple = (-530.0, -290.0)
    # ---- shared lock lid (design/substrate/shared-lock/CONCEPT.md; envelope until the main run's CAD lands)
    lid_open_deg: float = 100.0
    carrier_at_lid_z: float = 170.0       # carrier bottom on the lift's fork, 21 mm above the top flange (estimate)
    # ---- beams lowered by this much (0 as drawn; the planted fault moves hood_y1 instead, see main())
    beam_drop: float = 0.0


P0 = Params()
KJL = "kurt-j-lesker"
QUARTZ_C, SS_C, AL_C, HOOD_C = "#cfe8f3", "#a9b6c2", "#b0b8c0", "#d9dde2"


def W(s):
    return M.W(s)


def box(x0, x1, y0, y1, z0, z1):
    return M.box(x0, x1, y0, y1, z0, z1)


def part(shape, bom, material, color, fidelity="drawn", opacity=1.0, hot=False, group="new"):
    return dict(shape=shape if isinstance(shape, cq.Workplane) else W(shape), bom=bom, material=material, color=color,
                fidelity=fidelity, opacity=opacity, hot=hot, group=group)


def solid(P, k) -> cq.Shape:
    return P[k]["shape"].val()


def zu(p: Params) -> float:
    return p.axis_above_floor + FLOOR_Z          # upper tube axis in option C's frame (+609.8)


def layout(p: Params) -> dict:
    """Positions along the upper tube (x) and heights (z); see the module docstring."""
    c = M.P0
    z_u, y_u = zu(p), p.side_offset
    x_park = p.x_run - p.slide_stroke
    o_out = p.x_run + 165.0 + p.seal_rule              # loading-end O-ring (furnace at run)
    t1 = o_out + (c.cpl_seat - 15.0)                   # tube's +x end
    t0 = t1 - p.tube_len
    cpl0 = t1 - c.cpl_seat                             # coupling's open end (faces the furnace)
    kf = cpl0 + c.cpl_len                              # coupling's KF50 face
    x_door = kf + c.kf_gap                             # the cap's sealing face
    o_in = t0 + (c.cpl_seat - 15.0)                    # gas-end O-ring
    x_load = x_door + p.d_out                          # carrier center at the hand-off
    stroke = x_load - p.x_run                          # drawer stroke
    x_post = c.carrier_wx / 2 + c.seat_gap + c.post_l  # post's +x face from the carrier's center
    rod_len = x_door - (p.x_run + x_post)              # rod from the post to the cap
    z_feet = z_u - 282.5                               # MTI: tube axis 282.5 above its feet (DATUMS)
    z_carr = z_feet - p.plate_t
    z_rail0 = z_carr - p.rail_h
    z_sup0 = z_rail0 - p.plate_t                       # support plate = hood floor
    z_beam0 = z_sup0 - p.beam - p.beam_drop
    x_wall = x_door + p.cap_t + p.hood_gap_x
    return dict(z_u=z_u, y_u=y_u, x_run=p.x_run, x_park=x_park, t0=t0, t1=t1, cpl0=cpl0, kf=kf, x_door=x_door,
                o_in=o_in, o_out=o_out, x_load=x_load, stroke=stroke, rod_len=rod_len, x_post=x_post, z_feet=z_feet,
                z_carr=z_carr, z_rail0=z_rail0, z_sup0=z_sup0, z_beam0=z_beam0, x_wall=x_wall)


# ----------------------------------------------------------------------------------------------- growth side
DROP_B = {"gate_door", "adapter_door", "shelf", "shelf_bracket", "ll_top_blank", "y_arm", "y_arm_carriage",
          "y_arm_rod", "y_arm_key"}


def growth_side(p: Params) -> dict:
    """Option C at 'run' (model_c.build, not edited) minus what option B removes, plus the shared lock's lid."""
    Pc = M.build(M.P0, "run", 1.0, envelopes=False)
    out = {}
    for k, v in Pc.items():
        if k in DROP_B or v["bom"] is None:
            continue
        out["c_" + k] = dict(shape=v["shape"], bom=v["bom"], material=v["material"], color=v["color"],
                             fidelity="option C: " + v["fidelity"], opacity=v.get("opacity", 1.0), hot=v.get("hot", False),
                             group="growth")
    out.update(shared_lock_lid(p))
    out.update(camera_bracket())
    return out


def camera_bracket() -> dict:
    """Side camera's stand (option C draws the camera and lens but no bracket): a 6 mm plate under the lens and
    camera on a 30 mm T-slot post down to the deck (agent-proposed; it is part of the robot's environment)."""
    c = M.P0
    y_flange = c.coupon / 2 + 347.86 + c.focus_shift
    z0 = c.slot_zc - 30.0
    plate = box(-30, 30, y_flange - 175.0, y_flange + 45.0, z0 - 6.0, z0)
    post = box(-15, 15, y_flange - 60.0, y_flange - 30.0, c.deck_top, z0 - 6.0)
    return {"camera_bracket": part(plate.fuse(post), "new (growth task)", "aluminum 6061", "#707a84",
                                   "drawn (placeholder)", group="growth")}


def shared_lock_lid(p: Params) -> dict:
    """Envelope of option B's lid at the lock's +z port (CONCEPT.md): O-ring top flange, a 170 mm square lid hinged
    at y = +85 that opens 100 deg toward +y, its pneumatic actuator, and the lift's fork holding the carrier at the
    lid (four 3 x 3 mm prongs at x = +-5.5, y = +-13.7 from the carrier's center, CONCEPT.md)."""
    c = M.P0
    xl = M.x_positions(c)["x_ll"]
    z_face = c.c6_c2f                                   # +z port face, 127.0
    fl = M.cyl(c.c6_flange_od / 2, (xl, 0, z_face), (0, 0, 1), 22.0).cut(M.cyl(50.0, (xl, 0, z_face - 1), (0, 0, 1), 24.0))
    zt = z_face + 22.0
    lid = box(xl - 85, xl + 85, -85, 85, zt, zt + 15.0)
    lid = lid.rotate(cq.Vector(xl, 85, zt), cq.Vector(xl + 1, 85, zt), -p.lid_open_deg)   # -y edge lifts toward +y
    act = M.cyl(16.0, (xl + 60, 110, zt - 40), (0, 0, 1), 150.0)
    zc = p.carrier_at_lid_z
    prongs = [box(xl + sx * 5.5 - 1.5, xl + sx * 5.5 + 1.5, sy * 13.7 - 1.5, sy * 13.7 + 1.5, zc - 50.0, zc)
              for sx in (1, -1) for sy in (1, -1)]
    fork = cq.Compound.makeCompound(prongs + [M.cyl(5.0, (xl, 0, -60.0), (0, 0, 1), zc - 50.0 + 60.0)])
    S = M.sled_solids(c)
    carrier = S["carrier"].translate(cq.Vector(xl, 0, zc + c.carrier_t))
    return {"lock_top_flange": part(fl, "new (shared lock)", "stainless 304", SS_C, "envelope (CONCEPT.md)", group="growth"),
            "lock_lid_open": part(lid, "new (shared lock)", "stainless 304", "#8fa0ae", "envelope (CONCEPT.md)", group="growth"),
            "lock_lid_actuator": part(act, "new (shared lock)", "aluminum", "#6b7a88", "envelope (CONCEPT.md)", group="growth"),
            "lock_fork": part(fork, "new (shared lock)", "stainless 304", "#c7ced6", "envelope (CONCEPT.md)", group="growth"),
            "lock_carrier": part(carrier, "G30", "fused quartz", "#dfeff6", "drawn", opacity=0.6, group="payload")}


# ----------------------------------------------------------------------------------------------- upper stack
def upper_furnace(p: Params, x_c: float, open_deg: float = 0.0) -> dict:
    """The MTI OTF-1200X-S (2 in. module) reconstruction, as option C loads it, at (x_c, y_u, z_u)."""
    L = layout(p)
    out = {}
    if open_deg == 0.0:
        grp, _ = M.furnace(M.P0, slots=False)
        items = grp.items()
    else:
        m = M._load("mti/OTF-1200X-S/build.py", "opts_lib_mti_furnace")
        parts = m.build_parts(open_deg, m.P(liner_channel_d=M.P0.liner_channel_d))
        g: dict = {}
        for v in parts.values():
            g.setdefault(v["group"], []).append(v["shape"].val())
        items = [(k, cq.Compound.makeCompound(v)) for k, v in g.items()]
    colors = {"base": "#ddd2b4", "chamber_body": "#5f8fc4", "lid": "#d6cba9"}
    for g_, comp in items:
        out[f"up_furnace_{g_}"] = part(comp.translate(cq.Vector(x_c, L["y_u"], L["z_u"])), "PS50 (as GC01)",
                                       None, colors[g_], "library (MTI OTF-1200X-S reconstruction)", hot=(g_ != "base"),
                                       group="upper")
    return out


def coupling(x_open: float, direction: int, y: float, z: float) -> cq.Shape:
    """Option C's KF50 to 50 mm tube O-ring coupling (model_c.build_static's envelope, same numbers)."""
    c = M.P0
    ro = c.tube_od / 2
    x0 = x_open if direction > 0 else x_open - c.cpl_len
    s = M.tube_x(c.cpl_od / 2, ro + 0.6, x0, x0 + c.cpl_len, y, z)
    kx = (x0 + c.cpl_len - 12, x0 + c.cpl_len) if direction > 0 else (x0, x0 + 12)
    return s.fuse(M.tube_x(37.5, ro + 0.6, kx[0], kx[1], y, z)).clean()


def build(p: Params = P0, state: str = "run", drawer: float | None = None) -> dict:
    """Every part for one state ('run', 'park', 'load'): option C's growth side plus the upper stack. `drawer` (0 to 1)
    overrides the drawer's position along its stroke (state 'load' is 1 with the furnace parked and the port open)."""
    L = layout(p)
    c = M.P0
    y_u, z_u = L["y_u"], L["z_u"]
    P = growth_side(p)
    x_f = L["x_run"] if state == "run" else L["x_park"]
    P.update(upper_furnace(p, x_f))
    # ---- slide: carriage plate under the furnace's base, two rails, the drive and its cable chain
    bx = (-175.0 - 5, 175.0 + 5)
    by = (-185.0 - 5, 205.0 + 5)                        # MTI base footprint (DATUMS base_footprint) + 5
    P["up_carriage"] = part(box(x_f + bx[0], x_f + bx[1], y_u + by[0], y_u + by[1], L["z_carr"], L["z_feet"]),
                            "PS71", "aluminum 6061", AL_C, group="upper")
    rx0, rx1 = L["x_park"] - 230.0, L["x_run"] + 230.0
    rails = [box(rx0, rx1, y_u + s * p.rail_y - 7.5, y_u + s * p.rail_y + 7.5, L["z_rail0"], L["z_rail0"] + 15.0)
             for s in (1, -1)]
    cars = [box(x_f + dx - 30, x_f + dx + 30, y_u + s * p.rail_y - 17, y_u + s * p.rail_y + 17, L["z_rail0"] + 6.0,
                L["z_carr"]) for s in (1, -1) for dx in (-120.0, 120.0)]
    P["up_rails"] = part(cq.Compound.makeCompound(rails + cars), "PS71", "steel", "#7d8790", "drawn (catalog class)",
                         group="upper")
    drive = box(rx0, rx1, y_u - 40, y_u + 40, L["z_rail0"], L["z_rail0"] + 22.0)
    P["up_slide_drive"] = part(drive, "PS72", "aluminum", "#5b6770", "drawn (catalog class)", group="upper")
    # flat cable chain (furnace power and thermocouple) lying under the carriage plate, between the drive and a rail
    chain = box(rx0 + 20, rx1 - 20, y_u + 55.0, y_u + 105.0, L["z_rail0"], L["z_rail0"] + 18.0)
    P["up_cable_chain"] = part(chain, "PS72", "nylon", "#333333", "drawn (catalog class)", group="upper")
    # ---- support plate (the hood's floor), beams and posts
    x_wall = L["x_wall"]
    P["up_support_plate"] = part(box(p.hood_x0, x_wall, p.hood_y0, p.hood_y1, L["z_sup0"], L["z_rail0"]), "PS76",
                                 "aluminum 6061", "#c9cfd6", group="upper")
    zb0, zb1 = L["z_beam0"], L["z_beam0"] + p.beam
    beams = [box(p.hood_x0, x_wall, y0 - p.beam / 2, y0 + p.beam / 2, zb0, zb1) for y0 in p.post_y]
    beams += [box(x0 - p.beam / 2, x0 + p.beam / 2, p.post_y[0] - p.beam / 2, p.post_y[1] + p.beam / 2, zb0 - p.beam, zb0)
              for x0 in p.post_x]
    P["up_beams"] = part(cq.Compound.makeCompound(beams), "PS76", "aluminum 6063 T-slot", "#9aa4ad", group="upper")
    posts = [box(x0 - p.beam / 2, x0 + p.beam / 2, y0 - p.beam / 2, y0 + p.beam / 2, FLOOR_Z, zb0 - p.beam)
             for x0 in p.post_x for y0 in p.post_y]
    P["up_posts"] = part(cq.Compound.makeCompound(posts), "PS76", "aluminum 6063 T-slot", "#9aa4ad", group="upper")
    # ---- upper tube, couplings, gas end
    ro, ri = c.tube_od / 2, c.tube_id / 2
    P["up_tube"] = part(M.tube_x(ro, ri, L["t0"], L["t1"], y_u, z_u), "PS51", "fused quartz", QUARTZ_C,
                        "drawn", opacity=0.35, hot=True, group="upper")
    P["up_coupling_load"] = part(coupling(L["cpl0"], +1, y_u, z_u), "PS51", "stainless 304", "#8fa0ae",
                                 "envelope (catalog, as GC04)", group="upper")
    xin_open = L["t0"] + c.cpl_seat
    P["up_coupling_gas"] = part(coupling(xin_open, -1, y_u, z_u), "PS51", "stainless 304", "#8fa0ae",
                                "envelope (catalog, as GC04)", group="upper")
    xc0 = xin_open - c.cpl_len - c.kf_gap
    gas_cap = M.tube_x(37.5, 0, xc0 - 12, xc0, y_u, z_u).fuse(M.cyl(3.2, (xc0 - 52, y_u, z_u), (1, 0, 0), 40))
    P["up_gas_cap"] = part(gas_cap, "PS54 (as GC05)", "stainless 304", "#8fa0ae", "envelope (catalog)", group="upper")
    # gas line: 1/4 in. stainless from the inlet stub down to the hood floor, along it to the rear wall and out
    gx = xc0 - 52
    zg = L["z_rail0"] + 30.0
    gl = [M.cyl(3.2, (gx, y_u, zg), (0, 0, 1), z_u - zg), M.cyl(3.2, (gx, y_u, zg), (0, 1, 0), p.hood_y1 - y_u + 40.0)]
    P["up_gas_line"] = part(cq.Compound.makeCompound(gl), "PS54", "stainless 316", "#c0c6cc", "drawn (route)",
                            group="upper")
    # ---- drawer: cap, rod, sled (option C's GC17), carrier, coupon, telescopic slide and its drive, shelf
    frac = (1.0 if state == "load" else 0.0) if drawer is None else drawer
    x_c = L["x_run"] + frac * L["stroke"]
    dx = x_c - L["x_run"]
    xd = L["x_door"] + dx
    cap = M.tube_x(37.5, 0, xd, xd + p.cap_t, y_u, z_u)
    P["up_drawer_cap"] = part(cap, "PS74", "stainless 304", "#8fa0ae", "drawn", group="upper")
    # exhaust line (1/4 in. stainless) from a stub on top of the FIXED loading-end coupling, up inside the hood and
    # out through its rear wall to the process exhaust; nothing that carries gas moves with the drawer
    xe = L["cpl0"] + 30.0
    pts = [(xe, y_u, z_u + 37.5), (xe, y_u, p.hood_top - 40.0), (xe, p.hood_y1 + 10.0, p.hood_top - 40.0)]
    segs = []
    for a_, b_ in zip(pts[:-1], pts[1:]):
        dv = [b_[i] - a_[i] for i in range(3)]
        ln = math.sqrt(sum(v * v for v in dv))
        if ln > 1e-6:
            segs.append(M.cyl(3.2, a_, tuple(v / ln for v in dv), ln))
    P["up_exhaust_hose"] = part(cq.Compound.makeCompound(segs), "PS54", "stainless 316", "#c0c6cc", "drawn (route)",
                                group="upper")
    x_post = L["x_run"] + L["x_post"] + dx
    rod = M.cyl(p.rod_d / 2, (x_post, y_u, z_u), (1, 0, 0), L["rod_len"])
    P["up_drawer_rod"] = part(rod, "PS74", "alumina", "#f2efe6", "drawn", group="upper")
    S = M.sled_solids(c)
    mv = cq.Vector(x_c, y_u, z_u + c.carrier_top_z)
    for k, bom, mat, col, op in (("sled", "PS75 (as GC17)", "fused quartz", "#e8f4f8", 0.7), ("sled_post", "PS75 (as GC17)", "alumina", "#f2efe6", 1.0),
                                 ("carrier", "G30", "fused quartz", "#dfeff6", 0.6), ("coupon", "G31", "silicon", "#3a4a8a", 1.0)):
        P["up_" + k] = part(S[k].translate(mv), bom, mat, col, "option C's sled_solids()", opacity=op,
                            group="payload" if k in ("carrier", "coupon") else "upper")
    # telescopic slide (two full-extension members) BEHIND the tube (y_u + 195 to y_u + 225), above the furnace's base
    # (its top at the axis - 105.5) and below its lid's service swing: robot_path.py found every front position in the
    # arm's path (the robot reaches in from the front), so the drawer's slide, its rod actuator on top of it and the
    # L-bracket that joins both to the cap all sit on the far side of the tube
    ys0, ys1 = y_u + p.slide_y, y_u + p.slide_y + 30.0
    zs0 = z_u + p.slide_z
    sl_fixed = box(x_wall - 470.0, x_wall - 12.0, ys0, ys1, zs0, zs0 + 30.0)
    sl_move = box(x_wall - 470.0 + dx, xd + p.cap_t + 10, ys0 + 4, ys1 - 4, zs0 + 4, zs0 + 26.0)
    za0, za1 = zs0 + 34.0, zs0 + 62.0
    bracket = box(xd + p.cap_t, xd + p.cap_t + 10, y_u - 30.0, ys1, zs0, za1)
    xs = min(x_wall - 60.0, L["x_door"] + p.cap_t - 5.0)     # actuator body's +x end (the rod is never shorter than 5)
    act = box(xs - 580.0, xs, ys0, ys1, za0, za1)
    act_rod = M.cyl(5.0, (xs, (ys0 + ys1) / 2, (za0 + za1) / 2), (1, 0, 0), (xd + p.cap_t) - xs)
    P["up_drawer_slide"] = part(sl_fixed.fuse(sl_move).fuse(bracket), "PS73", "steel", "#7d8790", "drawn (catalog class)",
                                group="upper")
    P["up_drawer_actuator"] = part(act.fuse(act_rod), "PS73", "aluminum", "#5b6770", "drawn (catalog class)",
                                   group="upper")
    # ---- hood: walls (2 mm), top, front door, +x port with its shutter, exhaust duct to the ceiling
    t = p.wall_t
    x0, x1, y0, y1, z0, z1 = p.hood_x0, x_wall, p.hood_y0, p.hood_y1, L["z_rail0"], p.hood_top
    walls = [box(x0, x1 + t, y0 - t, y0, z0, z1),                  # front
             box(x0, x1 + t, y1, y1 + t, z0, z1),                  # rear
             box(x0 - t, x0, y0 - t, y1 + t, z0, z1)]              # -x end
    endw = box(x1, x1 + t, y0, y1, z0, z1)
    endw = endw.cut(box(x1 - 1, x1 + t + 1, y_u + p.port_y[0], y_u + p.port_y[1], z_u + p.port_z[0], z_u + p.port_z[1]))
    walls.append(endw)
    top = box(x0 - t, x1 + t, y0 - t, y1 + t, z1, z1 + t)
    ductx, ducty = -150.0, (y0 + y1) / 2
    top = top.cut(M.cyl(p.duct_d / 2, (ductx, ducty, z1 - 1), (0, 0, 1), t + 2))
    P["hood_walls"] = part(cq.Compound.makeCompound(walls), "PS77", "aluminum 5052, 2 mm", HOOD_C, "drawn",
                           opacity=0.25, group="hood")
    P["hood_top"] = part(top, "PS77", "aluminum 5052, 2 mm", HOOD_C, "drawn", opacity=0.25, group="hood")
    # front service door (closed in every state; a person opens it for service with the gas off), drawn as a panel
    P["hood_door"] = part(box(x0 + 150, x0 + 750, y0 - t - 4, y0 - t, z0 + 60, z1 - 60), "PS77", "polycarbonate",
                          "#bcd7e6", "drawn", opacity=0.3, group="hood")
    # port shutter, inside the +x wall: covers the port with the drawer shut; slides down below it (state 'load')
    pz0, pz1 = z_u + p.port_z[0] - 5, z_u + p.port_z[1] + 5
    h_sh = pz1 - pz0
    shut_z = (pz0 - h_sh - 5, pz0 - 5) if (state == "load" or frac > 0) else (pz0, pz1)
    P["hood_shutter"] = part(box(x1 - 4, x1, y_u + p.port_y[0] - 5, y_u + p.port_y[1] + 5, shut_z[0], shut_z[1]), "PS77",
                             "aluminum", "#8c99a6", "drawn", group="hood")
    shutter_act = box(x1 - 24, x1 - 4, y_u + p.port_y[0] - 45, y_u + p.port_y[0] - 15, L["z_rail0"] + 5, pz1)
    P["hood_shutter_actuator"] = part(shutter_act, "PS77", "aluminum", "#5b6770", "drawn (catalog class)", group="hood")
    duct = M.cyl(p.duct_d / 2, (ductx, ducty, z1), (0, 0, 1), p.ceiling + FLOOR_Z - z1)
    P["hood_duct"] = part(duct, "PS77", "galvanized steel", "#bfc5cc", "drawn (route)", group="hood")
    return P


# ----------------------------------------------------------------------------------------------- checks
def bb_overlap(A, B, pad=0.0) -> bool:
    return M.bb_overlap(A, B, pad)


def min_dist(a, b) -> float:
    return M.min_dist(a, b)


TOUCH = {("up_sled", "up_carrier"), ("up_sled", "up_sled_post"), ("up_carrier", "up_coupon"), ("up_sled", "up_tube"),
         ("up_drawer_rod", "up_sled_post"), ("up_drawer_rod", "up_drawer_cap"), ("up_drawer_cap", "up_drawer_slide"),
         ("up_drawer_cap", "up_exhaust_hose"), ("up_drawer_cap", "up_coupling_load"), ("up_tube", "up_coupling_load"),
         ("up_tube", "up_coupling_gas"), ("up_coupling_gas", "up_gas_cap"), ("up_gas_cap", "up_gas_line"),
         ("up_carriage", "up_rails"), ("up_rails", "up_support_plate"), ("up_slide_drive", "up_support_plate"),
         ("up_cable_chain", "up_support_plate"), ("up_support_plate", "up_beams"), ("up_beams", "up_posts"),
         ("up_support_plate", "hood_walls"), ("hood_walls", "hood_top"), ("hood_top", "hood_duct"),
         ("hood_walls", "hood_door"), ("hood_walls", "hood_shutter"), ("hood_walls", "hood_shutter_actuator"),
         ("hood_shutter", "hood_shutter_actuator"), ("up_shelf", "up_shelf_bracket"), ("hood_walls", "up_shelf_bracket"),
         ("hood_walls", "up_shelf"), ("up_sled", "up_shelf"), ("up_drawer_slide", "up_drawer_actuator"),
         ("up_carriage", "up_slide_drive"), ("up_furnace_base", "up_carriage"), ("up_gas_line", "up_support_plate"),
         ("up_exhaust_hose", "hood_walls"), ("up_gas_line", "hood_walls"), ("up_drawer_slide", "hood_walls"),
         ("up_drawer_actuator", "up_drawer_cap"), ("up_tube", "up_furnace_chamber_body"), ("up_tube", "up_furnace_lid"),
         ("up_rails", "up_slide_drive"), ("up_rails", "up_cable_chain"), ("up_coupling_load", "up_exhaust_hose"),
         ("hood_top", "up_exhaust_hose")}


def touching(a, b) -> bool:
    return (a, b) in TOUCH or (b, a) in TOUCH


def interference(P: dict, tol: float = 1.0) -> list:
    """Exact booleans between every new part and every other part (option C's own pairs are model_c.py's check)."""
    keys = [k for k in P if P[k]["bom"] is not None]
    sol = {k: solid(P, k) for k in keys}
    bb = {k: sol[k].BoundingBox() for k in keys}
    hits = []
    for a, b in itertools.combinations(keys, 2):
        if P[a]["group"] == P[b]["group"] == "growth" or touching(a, b) or not bb_overlap(bb[a], bb[b]):
            continue
        v = sol[a].intersect(sol[b]).Volume()
        if v > tol:
            hits.append((a, b, round(v, 1)))
    return hits


def growth_lid_sweep(angles=(30, 60, 90, 104)) -> list:
    """The growth furnace's lid (MTI reconstruction, unslotted: the slots only remove material) through its swing."""
    m = M._load("mti/OTF-1200X-S/build.py", "opts_lib_mti_furnace")
    fp = m.P(liner_channel_d=M.P0.liner_channel_d)
    out = []
    for a in angles:
        parts = m.build_parts(float(a), fp)
        lid = [v["shape"].val() for v in parts.values() if v["group"] == "lid"]
        out.append((a, cq.Compound.makeCompound(lid).translate(cq.Vector(M.P0.x_growth, 0, 0))))
    return out


def upper_lid_max_angle(p: Params, clear: float = 10.0) -> tuple[float, float]:
    """Largest lid angle (5 deg steps) at which the upper furnace's lid stays `clear` mm inside the hood."""
    L = layout(p)
    best, dist = 0.0, 0.0
    hood = build(p, "run")
    walls = cq.Compound.makeCompound([solid(hood, "hood_walls"), solid(hood, "hood_top")])
    for a in range(5, 105, 5):
        lid = upper_furnace(p, L["x_run"], float(a))["up_furnace_lid"]["shape"].val()
        d = min_dist(lid, walls)
        if d >= clear:
            best, dist = float(a), d
        else:
            break
    return best, dist


def rod_sag(p: Params, L_mm: float, tip_n: float = 0.0) -> float:
    """Cantilever sag (mm) of the alumina drawer rod with the sled (35 g, option C's rod_sag) and a tip force."""
    E = 370000.0                                          # alumina, MPa (99.5 %, typical)
    I = math.pi * p.rod_d ** 4 / 64
    w = math.pi / 4 * p.rod_d ** 2 * 3.9e-6 * 9.81        # N/mm, 3.9 g/cm3
    F = 0.035 * 9.81 + 0.005 * 9.81 + tip_n               # sled 35 g + carrier and coupon 5 g
    return w * L_mm ** 4 / (8 * E * I) + F * L_mm ** 3 / (3 * E * I)


def check(p: Params = P0) -> list:
    R = []
    L = layout(p)
    c = M.P0
    states = {s: build(p, s) for s in ("run", "park", "load")}
    # 1. interference in each state (new parts against everything)
    for s, P in states.items():
        h = interference(P)
        R.append((f"interference, state '{s}' (new parts against all parts)", not h,
                  "none" if not h else "; ".join(f"{a}/{b} {v} mm3" for a, b, v in h[:6])))
    # 1b. the drawer's sweep (furnace parked, port open): its moving parts against the fixed ones at 9 points
    moving = ("up_drawer_cap", "up_drawer_rod", "up_sled", "up_sled_post", "up_carrier", "up_coupon", "up_drawer_slide",
              "up_drawer_actuator")
    sweep_hits = []
    for fr_ in [i / 8 for i in range(9)]:
        Pd = build(p, "park", drawer=fr_)
        for a_ in moving:
            sa = solid(Pd, a_)
            for b_ in Pd:
                if b_ in moving or Pd[b_]["bom"] is None or touching(a_, b_):
                    continue
                if a_ in ("up_sled", "up_sled_post", "up_carrier", "up_coupon", "up_drawer_rod") and \
                        b_ in ("up_tube", "up_coupling_load"):
                    continue          # inside the bore by design: option C's transfer check covers the sled
                sb = solid(Pd, b_)
                if bb_overlap(sa.BoundingBox(), sb.BoundingBox()) and sa.intersect(sb).Volume() > 1.0:
                    sweep_hits.append(f"{a_}/{b_} at {fr_:.2f}")
    R.append(("drawer sweeps its stroke clear (9 points, furnace parked, port open)", not sweep_hits,
              "clear" if not sweep_hits else "; ".join(sweep_hits[:6])))
    # 2. Rob's numbers
    ok = abs(p.axis_above_floor - 1676.4) < 30 and abs(abs(p.side_offset) - 304.8) < 1
    R.append(("upper tube axis 5.5 ft above the floor, 12 in. to the side (proposed (Rob))", ok,
              f"axis {p.axis_above_floor:.1f} mm above the floor (z = {L['z_u']:.1f}), y = {p.side_offset:+.1f} mm "
              f"({'front' if p.side_offset < 0 else 'rear'}); carrier center {p.d_out:.0f} mm past the tube's sealed end (the shut cap's face) when open"))
    # 3. the growth furnace's lid swings clear of the upper stack (0 to 104 deg, MTI's stop)
    upper_keys = [k for k in states["run"] if states["run"][k]["group"] in ("upper", "hood")]
    up_run = cq.Compound.makeCompound([solid(states["run"], k) for k in upper_keys])
    up_park = cq.Compound.makeCompound([solid(states["park"], k) for k in upper_keys])
    worst = (1e9, 0)
    for a, lid in growth_lid_sweep():
        d = min(min_dist(lid, up_run), min_dist(lid, up_park))
        worst = min(worst, (d, a))
    R.append(("growth furnace lid opens 0 to 104 deg clear of the upper stack (limit 25 mm)", worst[0] >= 25.0,
              f"closest {worst[0]:.1f} mm at {worst[1]} deg"))
    # 4. option C's camera and backlight fields stay clear of every new part
    Pe = M.build(M.P0, "run", envelopes=True)
    for fname, label in (("camera_field", "side camera"), ("backlight_field", "backlight")):
        f = Pe[fname]["shape"].val()
        blocked = [k for k in upper_keys + ["camera_bracket", "lock_lid_open", "lock_fork"]
                   if bb_overlap(f.BoundingBox(), solid(states["run"], k).BoundingBox())
                   and f.intersect(solid(states["run"], k)).Volume() > 0.5]
        dmin = min(min_dist(f, solid(states["run"], k)) for k in ("up_posts", "up_beams", "up_support_plate", "hood_walls"))
        R.append((f"{label} field clear of the stack", not blocked,
                  ("clear; nearest stack part " + f"{dmin:.0f} mm") if not blocked else "; ".join(blocked)))
    # 5. the shared lock's lid and the robot's corridor above it: nothing of the stack within 150 mm of the lock's
    #    axis in x and y up to the hood's top (the arm reaches the lid from the front, elbow up)
    xl = M.x_positions(c)["x_ll"]
    corridor = box(xl - 150, xl + 150, -700, 150, c.c6_c2f, p.hood_top + 200)
    hits = [k for k in upper_keys for s in ("run", "park")
            if bb_overlap(corridor.BoundingBox(), solid(states[s], k).BoundingBox())
            and corridor.intersect(solid(states[s], k)).Volume() > 1]
    dmin = min(min_dist(corridor, solid(states["park"], k)) for k in upper_keys)
    R.append(("lock lid corridor (x = 856 +- 150, y = -700 to +150, above the lid) free of the stack with the drawer shut",
              not hits, (f"clear; nearest {dmin:.0f} mm") if not hits else "; ".join(sorted(set(hits)))))
    # 6. O-rings at least 100 mm from the upper furnace's end caps, at run and park
    d_out = L["o_out"] - (L["x_run"] + 165.0)
    d_in = (L["x_park"] - 165.0) - L["o_in"]
    R.append(("upper tube O-rings 100 mm or more from the furnace's end caps (run: load end; park: gas end)",
              d_out >= p.seal_rule - 0.5 and d_in >= p.seal_rule - 0.5, f"load end {d_out:.0f} mm, gas end {d_in:.0f} mm"))
    # 7. the parked furnace leaves the sample cool: its end cap 150 mm or more from the sample's far edge
    gap = (L["x_run"] - c.carrier_wx / 2) - (L["x_park"] + 165.0)
    R.append(("sample 150 mm or more outside the parked furnace's end cap", gap >= 150.0, f"{gap:.0f} mm"))
    # 8. drawer rod sag at the tube's end (the sled climbs option C's 1 mm bevel) and under the gripper's push
    sag = rod_sag(p, L["rod_len"])
    sag_push = rod_sag(p, L["rod_len"], tip_n=5.0)
    R.append(("drawer rod sag with the sled (limit 1.0 mm, the tube's bevel) and under a 5 N place (limit 0.5 mm, "
              "REQ-702's placement error)", sag <= 1.0 and sag_push <= 0.5,
              f"{sag:.2f} mm over {L['rod_len']:.0f} mm; {sag_push:.2f} mm with the gripper's 5 N (no shelf: the cap "
              "sweeps where it would stand)"))
    # 9. the sled passes the tube and couplings as in option C (same sled, same 44 mm bore): option C's check 2
    R.append(("sled in the 44 mm bore (option C's transfer check, same sled and tube)", True,
              "1.56 mm at the worst point (design/growth/options/cad/out/report_c.md); the drawer moves it along x only"))
    # 10. the carrier at the hand-off sits outside the hood wall far enough for the Hand-E body (75 mm across)
    margin = (L["x_load"] - 37.5) - (L["x_wall"] + p.wall_t)
    R.append(("Hand-E body (radius 37.5 mm) over the carrier clears the hood's +x wall by 10 mm or more", margin >= 10.0,
              f"{margin:.1f} mm (carrier center {p.d_out:.0f} mm past the shut cap's face; at 76.2 mm (3 in.) it would be "
              f"{margin - (p.d_out - 76.2):.1f} mm)"))
    # 11. the upper furnace's own lid opens far enough inside the hood to lift the tube out (estimate: 60 deg)
    a_max, d_a = upper_lid_max_angle(p)
    R.append(("upper furnace lid opens 60 deg or more inside the hood (tube service; 10 mm clear)", a_max >= 60.0,
              f"{a_max:.0f} deg ({d_a:.0f} mm clear); MTI's stop is 104 deg"))
    # 12. the hood and duct fit under the 3.0 m ceiling with 300 mm for the detector (REQ-930)
    top_floor = p.hood_top - FLOOR_Z
    R.append(("hood top 300 mm or more below the 3.0 m ceiling", p.ceiling - top_floor >= 300.0,
              f"hood top {top_floor:.0f} mm above the floor, {p.ceiling - top_floor:.0f} mm under the ceiling"))
    # 13. head-strike: the hood's bottom edge over the aisle in front of the growth enclosure (info, not a pass/fail)
    hb = L["z_sup0"] - FLOOR_Z
    R.append(("hood bottom over the aisle (info: a head-strike height, marked in the risks)", True,
              f"{hb:.0f} mm above the floor, overhanging option C's enclosure face (y = -345) by {-345 - p.hood_y0:.0f} mm"))
    return R


def info(p: Params = P0) -> dict:
    L = layout(p)
    P = build(p, "run")
    bbs = {}
    for g in ("upper", "hood"):
        b = None
        for k, v in P.items():
            if v["group"] == g:
                bb = solid(P, k).BoundingBox()
                b = bb if b is None else b.add(bb)
        bbs[g] = dict(x=(round(b.xmin), round(b.xmax)), y=(round(b.ymin), round(b.ymax)), z=(round(b.zmin), round(b.zmax)))
    return dict(layout={k: round(v, 1) for k, v in L.items()}, extents=bbs, side=SIDE_WHY, params=asdict(p))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--plant-fault", action="store_true", help="hood floor and rear wall 200 mm further back, over the "
                    "growth lid's swing")
    ap.add_argument("--no-step", action="store_true")
    ap.add_argument("--out", default=str(OUT), help="output folder (default cad/out)")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    p = replace(P0, hood_y1=P0.hood_y1 + 200.0) if a.plant_fault else P0
    t0 = time.time()
    R = check(p)
    ok = all(r[1] for r in R)
    I = info(p)
    if a.plant_fault:
        line = (f"- `model.py --plant-fault` (hood floor and rear wall 200 mm further back, over the growth lid's swing; must FAIL): "
                f"**{'pass (the check is blind to it)' if ok else 'FAIL (as it must)'}**; failing: "
                + "; ".join(n for n, r, d in R if not r) + f" ({time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())})")
        (out / "planted_fault_cad.md").write_text(line + "\n")
        print(line)
        return 0 if not ok else 1
    L = I["layout"]
    lines = ["# Infiltration stack: CAD checks", "",
             "**Calculation from CAD, nothing built. Stack proposed (Rob); geometry agent-proposed.**", "",
             f"Generated by `model.py` ({time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())}, {time.time() - t0:.0f} s). "
             "Option C's growth side is imported from `design/growth/options/cad/model_c.py` (not edited); envelopes "
             "where no vendor CAD exists (fidelity in each part).", "",
             "| Check | Result | Detail |", "|---|---|---|"]
    lines += [f"| {n} | {'pass' if r else 'FAIL'} | {d} |" for n, r, d in R]
    lines += ["", f"**Overall: {'pass' if ok else 'FAIL'}.**", "",
              "## Layout (option C's frame, mm; floor at z = -1,066.6)", "",
              f"- Side: {SIDE_WHY}.",
              f"- Upper tube axis z = {L['z_u']} (y = {L['y_u']}); tube x = {L['t0']} to {L['t1']}; the cap's face at x = "
              f"{L['x_door']}; the hood's +x wall at x = {L['x_wall']}.",
              f"- Furnace center at x = {L['x_run']} (run) and {L['x_park']} (park): a {P0.slide_stroke:.0f} mm slide.",
              f"- Drawer: stroke {L['stroke']:.0f} mm, rod {L['rod_len']:.0f} mm; carrier center at x = {L['x_load']} when open.",
              f"- Heights: furnace feet z = {L['z_feet']}, carriage plate {L['z_carr']}, rails {L['z_rail0']}, hood floor "
              f"(support plate) {L['z_sup0']}, beams from {L['z_beam0']}.",
              f"- Extents: {json.dumps(I['extents'])}.", ""]
    fault = out / "planted_fault_cad.md"
    if not fault.exists():
        fault = OUT / "planted_fault_cad.md"          # the committed result of the last --plant-fault run
    lines += ["## Planted fault", "", fault.read_text().strip() if fault.exists() else "(run `model.py --plant-fault`)", ""]
    (out / "report.md").write_text("\n".join(lines) + "\n")
    (out / "info.json").write_text(json.dumps(dict(checks=[dict(name=n, ok=r, detail=d) for n, r, d in R], **I,
                                                   inputs_sha256={"model.py": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                                                                  "model_c.py": hashlib.sha256(MODEL_C.read_bytes()).hexdigest()}),
                                              indent=1, default=str) + "\n")
    if not a.no_step:
        P = build(p, "run")
        comp = cq.Compound.makeCompound([solid(P, k) for k in P if P[k]["group"] in ("upper", "hood")])
        cq.exporters.export(W(comp), str(out / "infiltration_stack_revA.step"))
    print("\n".join(lines[:len(R) + 10]))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
