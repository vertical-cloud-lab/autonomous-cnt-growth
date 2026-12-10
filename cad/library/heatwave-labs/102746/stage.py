#!/usr/bin/env python3
"""The 102746 heater mounted in the growth cell: stem clamp, shields, posts, feedthrough flange, wiring.

How HeatWave means the heater to be held: "Convenient mounting stem; stem provides thermal isolation
and clamping point" (https://www.cathode.com/h_uhv.htm). The -01's 1.00 in. alumina stem carries a
0.03 x 0.02 in. groove 0.51 in. below the button; a split clamp with a rib in that groove holds the
heater, so the stem is the only path for heat into the mount. The rest of the stage is laid out here
so the growth model can take it whole:

- stem clamp, mount plate and two radiation shields: custom parts (BYU shop), agent-proposed;
- three 1/4 in. round standoffs, 2.5 in. long, from the stage flange to the plate;
- stage flange: Accu-Glass 15D-4TC2P-450 (Accu-Glass part 100800), a 4.50 in. CF flange with two
  Type K pairs and two 20 A power pins in one D-type insert (catalog page), with three blind tapped
  holes added on its vacuum face (to quote from Accu-Glass as a custom version, or drill at BYU);
- wiring: heater leads into HeatWave 101470-03 inline connectors, 16 AWG OFE copper in HeatWave 101471-01
  fish-spine beads down to Accu-Glass's in-vacuum D-type connector 100970; the 101689 thermocouple's
  own Type K wires, beaded, to the same connector.

Frame: the growth cell's (design/growth/cad/model.py): origin at the cross center, +Z up, -Y toward the
robot; the -Z flange face at z = -104.6 mm (Lesker C6-0450, 4.12 in. center to face) and the heating
surface at z = -12.0 mm (model.py z_platen). Dimensions with sources in `StageParams`.

    python cad/library/heatwave-labs/102746/stage.py                 # checks; exit 1 on a failure
    python cad/library/heatwave-labs/102746/stage.py --export DIR    # STEP of the stage, STL per part
"""
from __future__ import annotations

import argparse
import importlib.util
import itertools
import math
import sys
from dataclasses import dataclass
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("hw102746", HERE / "build.py")
H = importlib.util.module_from_spec(_spec)
sys.modules["hw102746"] = H
_spec.loader.exec_module(H)

IN = 25.4
cyl, W, mm = H.cyl, H.W, H.mm


@dataclass(frozen=True)
class StageParams:
    """mm unless noted; source and confidence on each line."""
    dash: str = "-01"              # long stem: 0.51 in. of alumina between button and clamp (thermal isolation)
    z_face: float = -12.0          # heating surface, growth model.py z_platen (agent-proposed there)
    z_flange: float = -104.6       # -Z flange face of the 6-way cross: Lesker C6-0450 dim A 4.12 in. (model.py)
    bore_r: float = 30.1           # cross tube ID / 2: 63.5 / 2 - 1.65 (model.py cross_tube_od, cross_wall)
    rot_z: float = 0.0             # heater turned about Z; 0 puts the leads on the -Y (robot) side
    # posts: 1/4 in. OD round standoffs, 2.5 in. long, 4-40 female both ends (McMaster 316 SST type)
    post_len: float = 2.5 * IN     # standard length (catalog type; part number to confirm through the lab Pi)
    post_d: float = 0.25 * IN
    post_r: float = 23.0           # agent-proposed: clears the D-type insert and keeps 3 mm to the bore
    post_angles: tuple = (90.0, 225.0, 315.0)   # agent-proposed: away from the insert, which runs along X
    # mount plate and shields (custom; agent-proposed)
    plate_t: float = 0.125 * IN    # 316 SST plate stock
    plate_d: float = 54.0          # passes the 60.2 mm bore with 3.1 mm a side
    shield_t: float = 0.010 * IN   # Mo sheet
    shield_lo_d: float = 40.0       # inside the plate-to-post screw heads (r 20.7 mm)
    shield_up_d: float = 40.0
    # stem clamp (custom; agent-proposed): two 316 SST halves split on the YZ plane
    clamp_x: float = 14.0          # across the split; the leads pass 1.4 mm outside it
    clamp_y: float = 18.0
    clamp_h: float = 8.0
    clamp_bore: float = 6.40       # stem 6.35 (0.25 in.) + 0.05
    rib_id: float = 5.60           # groove bottom 5.334: 0.13 mm radial clearance
    rib_w: float = 0.60            # groove 0.762 wide
    screw_d: float = 0.112 * IN    # #4-40 major diameter
    screw_head_d: float = 0.183 * IN   # #4 socket head (ASME B18.3)
    screw_head_h: float = 0.112 * IN
    # stage flange (Accu-Glass 15D-4TC2P-450; CF dimensions from the CF standard)
    cf_od: float = 4.50 * IN       # CF 4.5 in. (DN63CF)
    cf_t: float = 0.68 * IN        # 4.5 in. CF flange thickness (Lesker F0450X000N page, as model.py cf45_t)
    cf_bc: float = 3.628 * IN      # bolt circle, 8 holes
    cf_hole: float = 0.332 * IN    # for 5/16-24 bolts
    gasket_od: float = 3.25 * IN   # OFHC gasket for 4.5 in. CF; ID 2.51 in. (Accu-Glass 200810 page)
    gasket_id: float = 2.51 * IN
    insert_l: float = 39.0         # photo of 100800: oval weld collar about 39 x 12 mm (low)
    insert_w: float = 12.0
    insert_h: float = 3.0          # collar proud of the vacuum face (low)
    pin_len: float = 7.0           # male pins above the collar (low)
    conn_l: float = 41.0           # in-vacuum PEEK connector 100970 envelope (low: D-type shell size B class)
    conn_w: float = 14.0
    conn_h: float = 12.0
    power_pin_x: float = 4.5       # power pins on the insert center line (photo: two gold pins mid-insert) (low)
    tc_pin_x: tuple = (-15.0, -10.0, 10.0, 15.0)   # four TC pins toward the ends (low)
    # wiring
    inline_dash: str = "-03"       # 101470-03: bore 0.072 in., 20 A; takes the 0.042 in. lead and 16 AWG copper
    lead_insert: float = 6.0       # heater lead pushed this far into the connector
    cu_wire_d: float = 1.291       # 16 AWG OFE copper (0.0508 in.), bare, in 101471-01 beads (ID 0.053 in.)
    tc_dash: str = "-01"           # 101689-01: 1.50 in. insulator
    min_bore_clear: float = 3.0    # growth model.py min_insert_clearance (stage goes in through the port)
    min_tine_clear: float = 3.0    # growth model.py min_load_clearance


S = StageParams()


def part(shape, material, color, bom, note="", opacity=1.0):
    if isinstance(shape, cq.Workplane):
        wp = shape
    else:
        wp = W(shape)
    return dict(shape=wp, material=material, color=color, bom=bom, note=note, opacity=opacity)


def frame(s: StageParams = S):
    """Key heights in the cell frame."""
    d = H.datums(s.dash)
    zg = s.z_face + sum(d["clip_groove"]["z"]) / 2            # groove center
    z_post_top = s.z_flange + s.post_len
    z_plate1 = z_post_top + s.plate_t
    z_clamp0 = z_plate1 + s.shield_t
    z_clamp1 = z_clamp0 + s.clamp_h
    return dict(zg=zg, z_post_top=z_post_top, z_plate1=z_plate1, z_clamp0=z_clamp0, z_clamp1=z_clamp1,
                z_back=s.z_face + d["back_face"]["point"][2], z_stem_end=s.z_face + d["stem_end"]["point"][2],
                z_lead_end=s.z_face + d["lead_end_+x"]["point"][2])


def lead_xy(s: StageParams = S):
    d = H.datums(s.dash)
    out = []
    for k in ("lead_exit_+x", "lead_exit_-x"):
        x, y, _ = d[k]["point"]
        a = math.radians(s.rot_z)
        out.append((x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)))
    return out


def post_xy(s: StageParams = S):
    return [(s.post_r * math.cos(math.radians(a)), s.post_r * math.sin(math.radians(a))) for a in s.post_angles]


def clamp_screws(s: StageParams = S):
    """(clamping screws along X at y = +-6, z near the top), (mounting screws up from the plate)."""
    f = frame(s)
    return ([(+6.0, f["z_clamp1"] - 2.5), (-6.0, f["z_clamp1"] - 2.5)], [(4.0, -6.5), (-4.0, -6.5)])


def build(s: StageParams = S, wiring: bool = True) -> dict:
    """Named parts of the stage in the cell frame, hardware only."""
    f = frame(s)
    P = {}
    # ---- heater, thermocouple
    for n, d in H.heater(s.dash).items():
        P[n] = part(H.placed(d["shape"], (0, 0, s.z_face), s.rot_z), d["material"], d["color"], "G11",
                    "HeatWave 102746" + s.dash)
    tc_top = s.z_face + H.datums(s.dash)["tc_bore"]["top_z"]
    for n, d in H.thermocouple(s.tc_dash, wire_tail=0.5).items():
        P[n] = part(d["shape"].translate((0, 0, tc_top)), d["material"], d["color"], "G11-TC",
                    "HeatWave 101689" + s.tc_dash + ", pushed to the top of the stem bore")

    # ---- stem clamp: two halves with a rib in the clip groove
    hx, hy = s.clamp_x / 2, s.clamp_y / 2
    blk = cq.Solid.makeBox(s.clamp_x, s.clamp_y, s.clamp_h, cq.Vector(-hx, -hy, f["z_clamp0"]))
    blk = blk.cut(cyl(s.clamp_bore / 2, (0, 0, f["z_clamp0"] - 1), (0, 0, 1), s.clamp_h + 2))
    rib = cyl(s.clamp_bore / 2 + 0.01, (0, 0, f["zg"] - s.rib_w / 2), (0, 0, 1), s.rib_w).cut(
        cyl(s.rib_id / 2, (0, 0, f["zg"] - 1), (0, 0, 1), s.rib_w + 2))
    blk = blk.fuse(rib)
    (cs, ms) = clamp_screws(s)
    for y, z in cs:   # clamping screws along X: clearance in one half, tapped (drawn at major diameter) in the other
        blk = blk.cut(cyl(s.screw_d / 2 + 0.05, (-hx - 1, y, z), (1, 0, 0), s.clamp_x + 2))
        side = 1 if y > 0 else -1           # heads on alternate sides, counterbored
        blk = blk.cut(cyl(s.screw_head_d / 2 + 0.2, (side * (hx + 1), y, z), (-side, 0, 0), s.screw_head_h + 1.2))
    for x, y in ms:   # mounting screws up from below the plate
        blk = blk.cut(cyl(s.screw_d / 2, (x, y, f["z_clamp0"] - 1), (0, 0, 1), 4.5))
    halves = []
    for sx in (1, -1):
        cut = cq.Solid.makeBox(hx + 1, s.clamp_y + 2, s.clamp_h + 2, cq.Vector(0 if sx > 0 else -hx - 1, -hy - 1, f["z_clamp0"] - 1))
        halves.append(blk.intersect(cut).clean())
    P["stem_clamp_px"] = part(halves[0], "stainless 316", "#9aa4ad", "G12-CLAMP", "custom: BYU shop")
    P["stem_clamp_mx"] = part(halves[1], "stainless 316", "#9aa4ad", "G12-CLAMP", "custom: BYU shop")
    # screws: clamping (4-40 x 3/8 in.), mounting (4-40 x 1/4 in.), plate to posts (4-40 x 1/4 in.)
    scr = []
    for y, z in cs:
        side = 1 if y > 0 else -1
        x_head = side * (hx - s.screw_head_h - 0.2)    # head seated in its counterbore
        scr.append(cyl(s.screw_head_d / 2, (x_head, y, z), (side, 0, 0), s.screw_head_h))
        scr.append(cyl(s.screw_d / 2, (x_head, y, z), (-side, 0, 0), 0.375 * IN))
    for x, y in ms:
        z_plate0 = f["z_post_top"]
        scr.append(cyl(s.screw_head_d / 2, (x, y, z_plate0 - s.screw_head_h), (0, 0, 1), s.screw_head_h))
        scr.append(cyl(s.screw_d / 2, (x, y, z_plate0), (0, 0, 1), 0.25 * IN))
    for x, y in post_xy(s):
        scr.append(cyl(s.screw_head_d / 2, (x, y, f["z_plate1"]), (0, 0, 1), s.screw_head_h))
        scr.append(cyl(s.screw_d / 2, (x, y, f["z_plate1"] - 0.25 * IN), (0, 0, 1), 0.25 * IN))
    P["screws_4_40"] = part(cq.Compound.makeCompound(scr), "stainless 316", "#55606b", "G12-SCREW",
                            "4-40 socket head: 2 x 3/8 in. (clamp), 5 x 1/4 in. (clamp to plate, plate to posts)")

    # ---- plate and shields: center hole for the stem, holes for the beaded leads and the screws
    def disc(d, z0, t, holes_screws=True, stem_hole=7.0):
        s_ = cyl(d / 2, (0, 0, z0), (0, 0, 1), t).cut(cyl(stem_hole / 2, (0, 0, z0 - 1), (0, 0, 1), t + 2))
        for x, y in lead_xy(s):
            s_ = s_.cut(cyl(3.2 / 2, (x, y, z0 - 1), (0, 0, 1), t + 2))
        if holes_screws:
            for x, y in ms:
                s_ = s_.cut(cyl(s.screw_d / 2 + 0.15, (x, y, z0 - 1), (0, 0, 1), t + 2))
        return s_

    plate = disc(s.plate_d, f["z_post_top"], s.plate_t)
    for x, y in post_xy(s):
        plate = plate.cut(cyl(s.screw_d / 2 + 0.15, (x, y, f["z_post_top"] - 1), (0, 0, 1), s.plate_t + 2))
    P["mount_plate"] = part(plate, "stainless 316", "#b4bcc4", "G12-PLATE", "custom: BYU shop")
    P["shield_lower"] = part(disc(s.shield_lo_d, f["z_plate1"], s.shield_t), "molybdenum", "#8d8f94", "G12-SHIELD",
                             "custom: Mo sheet, cut")
    P["shield_upper"] = part(disc(s.shield_up_d, f["z_clamp1"], s.shield_t, holes_screws=False), "molybdenum",
                             "#8d8f94", "G12-SHIELD", "custom: Mo sheet, cut")
    posts = [cyl(s.post_d / 2, (x, y, s.z_flange), (0, 0, 1), s.post_len).cut(
        cyl(s.screw_d / 2, (x, y, s.z_flange + s.post_len - 0.3 * IN), (0, 0, 1), 0.3 * IN + 1)).cut(
        cyl(s.screw_d / 2, (x, y, s.z_flange - 1), (0, 0, 1), 0.3 * IN + 1)) for x, y in post_xy(s)]
    P["posts"] = part(cq.Compound.makeCompound(posts), "stainless 316", "#a7b0b9", "G12-POST",
                      "1/4 in. OD x 2.5 in. round standoff, 4-40 female both ends")
    # set screws (4-40 x 1/2 in. studs) join posts to the flange's blind holes; drawn inside the post bottoms
    studs = [cyl(s.screw_d / 2, (x, y, s.z_flange - 0.2 * IN), (0, 0, 1), 0.5 * IN) for x, y in post_xy(s)]
    P["post_studs"] = part(cq.Compound.makeCompound(studs), "stainless 316", "#55606b", "G12-SCREW",
                           "4-40 x 1/2 in. set screw used as a stud")

    # ---- stage flange: Accu-Glass 15D-4TC2P-450, vacuum face up at z_flange
    z0 = s.z_flange - s.cf_t
    fl = cyl(s.cf_od / 2, (0, 0, z0), (0, 0, 1), s.cf_t)
    for i in range(8):
        a = math.radians(22.5 + 45 * i)
        fl = fl.cut(cyl(s.cf_hole / 2, (s.cf_bc / 2 * math.cos(a), s.cf_bc / 2 * math.sin(a), z0 - 1), (0, 0, 1), s.cf_t + 2))
    # gasket recess (the knife edge sits at its inner edge; the edge itself is not drawn)
    fl = fl.cut(cyl(s.gasket_od / 2 + 0.1, (0, 0, s.z_flange - 1.0), (0, 0, 1), 1.1).cut(
        cyl(s.gasket_id / 2 - 0.3, (0, 0, s.z_flange - 2), (0, 0, 1), 3)))
    for x, y in post_xy(s):   # the added blind tapped holes
        fl = fl.cut(cyl(s.screw_d / 2, (x, y, s.z_flange - 0.2 * IN), (0, 0, 1), 0.2 * IN + 0.01))

    def oval(l, w, z, h):
        r = w / 2
        o = cq.Solid.makeBox(l - w, w, h, cq.Vector(-(l - w) / 2, -r, z))
        o = o.fuse(cyl(r, (-(l - w) / 2, 0, z), (0, 0, 1), h)).fuse(cyl(r, ((l - w) / 2, 0, z), (0, 0, 1), h))
        return o.clean()

    fl = fl.fuse(oval(s.insert_l, s.insert_w, s.z_flange - 0.01, s.insert_h + 0.01))
    fl = fl.fuse(oval(s.insert_l, s.insert_w, z0 - s.insert_h, s.insert_h + 0.01))
    P["stage_flange"] = part(fl.clean(), "stainless 304", "#a9b6c2", "G12",
                             "Accu-Glass 15D-4TC2P-450 (100800) + 3 blind 4-40 holes on the vacuum face")
    pins = []
    for x in (s.power_pin_x, -s.power_pin_x):
        pins.append(cyl(0.8, (x, 0, s.z_flange + s.insert_h), (0, 0, 1), s.pin_len))
    for x in s.tc_pin_x:
        pins.append(cyl(0.5, (x, 0, s.z_flange + s.insert_h), (0, 0, 1), s.pin_len))
    P["feedthrough_pins"] = part(cq.Compound.makeCompound(pins), "chromel/alumel and Ni-Fe Au", "#d4af37", "G12",
                                 "part of the 100800 feedthrough")
    zc0 = s.z_flange + s.insert_h + 1.0
    conn = oval(s.conn_l, s.conn_w, zc0, s.conn_h)
    P["uhv_connector"] = part(conn, "PEEK", "#c8a165", "G12-CONN", "Accu-Glass 100970 in-vacuum D-type connector")
    if wiring:
        P.update(wires(s))
    return P


def _sweep(points, d):
    """A round conductor of diameter d along a smooth path through points."""
    pts = [cq.Vector(*p) for p in points]
    path = cq.Workplane("XY").spline(pts, includeCurrent=False) if len(pts) > 2 else cq.Workplane("XY").polyline(pts)
    t0 = (pts[1] - pts[0]).normalized()
    plane = cq.Plane(origin=pts[0], xDir=t0.cross(cq.Vector(0, 0, 1)) if abs(t0.z) < 0.99 else cq.Vector(1, 0, 0), normal=t0)
    return cq.Workplane(plane).circle(d / 2).sweep(path, isFrenet=False).val()


def wires(s: StageParams = S) -> dict:
    """Power: heater lead -> 101470 connector -> 16 AWG OFE Cu in 101471-01 beads -> 100970 power socket.
    Thermocouple: 101689 wires in beads from the insulator end to the TC sockets."""
    f = frame(s)
    A, B, C, _ = H.INLINE[s.inline_dash]
    out, cu, beads, conns = {}, [], [], []
    z_conn_top = f["z_lead_end"] + s.lead_insert
    z_conn_bot = z_conn_top - mm(A)
    z_socket = s.z_flange + s.insert_h + 1.0 + s.conn_h   # top of the in-vacuum connector
    for (x, y), px in zip(lead_xy(s), (s.power_pin_x, -s.power_pin_x)):
        conns.append(H.inline_connector(s.inline_dash).rotate((0, 0, 0), (0, 0, 1), 0 if x > 0 else 180)
                     .translate((x, y, (z_conn_top + z_conn_bot) / 2)).val())
        pts = [(x, y, z_conn_bot + 4.0), (x, y, z_conn_bot - 6.0), ((x + px) / 2, y / 2, (z_conn_bot + z_socket) / 2),
               (px, 0, z_socket + 6.0), (px, 0, z_socket - 1.0)]
        cu.append(_sweep(pts, s.cu_wire_d))
        # beads on the straight run between the connector and the socket
        beads.append(H.bead_string((x, y, z_conn_bot - 1.0), (x, y, z_conn_bot - 6.0)))
        beads.append(H.bead_string(((x + px) / 2 + 0.5 * (x - px) / 2, 0.75 * y, z_conn_bot - 10), (px, 0, z_socket + 7)))
    out["inline_connectors"] = part(cq.Compound.makeCompound(conns), "BeCu", "#c08a4a", "G12-INLINE",
                                    "HeatWave 101470" + s.inline_dash)
    out["power_wires"] = part(cq.Compound.makeCompound(cu), "OFE copper", "#c46a35", "G12-WIRE", "16 AWG OFE copper, bare")
    # thermocouple pair: from the insulator end down to the two outer TC pins on the +X side
    L1, D = H.TC_DASHES[s.tc_dash]
    z_ins_end = s.z_face + H.datums(s.dash)["tc_bore"]["top_z"] - mm(L1)
    tcw = []
    # the pair runs down the +Y side, clear of the power wires (which stay on the -Y side), and turns
    # onto the two +X thermocouple pins only in the last few mm
    for sx, px, yr in ((1, s.tc_pin_x[2], 5.5), (-1, s.tc_pin_x[3], 9.0)):
        x0 = sx * mm(D) / 4
        z_a, z_b = z_ins_end - 14.0, z_socket + 12.0
        pts = [(x0, 0, z_ins_end + 0.3), (x0, 0, z_ins_end - 4.0), (px * 0.5, yr, z_a), (px, yr, z_b),
               (px, 0, z_socket + 3.0), (px, 0, z_socket - 1.0)]
        tcw.append(_sweep(pts, mm(H.TC_WIRE)))
        beads.append(H.bead_string((px * 0.5 + 0.35 * px * 0.5, yr, z_a - 4.0), (px, yr, z_b + 4.0)))
    out["tc_extension"] = part(cq.Compound.makeCompound(tcw), "chromel/alumel", "#8a8f99", "G11-TC",
                               "101689 wires, cut to length, crimped into the 100970's Type K sockets")
    out["beads"] = part(cq.Compound.makeCompound(beads), "alumina", "#fbfbf7", "G12-BEAD", "HeatWave 101471-01")
    return out


# ------------------------------------------------------------------------------------------- checks
def vol(wp) -> float:
    return sum(x.Volume() for x in wp.vals())


def check(s: StageParams = S) -> list[tuple[str, bool, str]]:
    R = []
    P = build(s)
    names = list(P)
    # designed contacts (zero-volume touching is fine for everything else as well)
    allowed = {frozenset(x) for x in [
        ("heater_leads", "inline_connectors"),         # lead clamped in the connector bore
        ("power_wires", "inline_connectors"),           # copper clamped in the other end
        ("tc_insulator", "tc_wires"),                   # wires inside the insulator bores
        ("tc_wires", "tc_extension"),                   # same wires, continued
        ("power_wires", "beads"), ("tc_extension", "beads"),    # wires threaded through beads
        ("power_wires", "uhv_connector"), ("tc_extension", "uhv_connector"),  # crimped into sockets
        ("feedthrough_pins", "uhv_connector"),          # pins plugged into the connector
        ("posts", "post_studs"), ("stage_flange", "post_studs"),   # threaded joints drawn at major diameter
        ("screws_4_40", "stem_clamp_px"), ("screws_4_40", "stem_clamp_mx"), ("screws_4_40", "posts"),
        ("heater_element", "heater_body"),              # wire seated in its groove
    ]}
    over = []
    for a, b in itertools.combinations(names, 2):
        if frozenset((a, b)) in allowed:
            continue
        ba, bb = P[a]["shape"].val().BoundingBox(), P[b]["shape"].val().BoundingBox()
        if (ba.xmax < bb.xmin or bb.xmax < ba.xmin or ba.ymax < bb.ymin or bb.ymax < ba.ymin
                or ba.zmax < bb.zmin or bb.zmax < ba.zmin):
            continue
        v = vol(P[a]["shape"].intersect(P[b]["shape"]))
        if v > 1e-3:
            over.append(f"{a}/{b} {v:.3f} mm3")
    R.append(("interference, all pairs", not over, f"{len(names)} parts; " + ("no overlap" if not over else "; ".join(over))))

    # the stage goes in through the cross's -Z port (bore radius 30.1 mm)
    rmax, worst = 0.0, ""
    for n, d in P.items():
        if n in ("stage_flange",):
            continue
        for sol in d["shape"].vals():
            bb = sol.BoundingBox()
            if bb.zmax <= s.z_flange + 0.01:
                continue
            for v in sol.Vertices():
                r = math.hypot(v.X, v.Y)
                if r > rmax:
                    rmax, worst = r, n
            # circular edges: vertices miss their extent; use the bounding box corners in X and Y
            r2 = max(abs(bb.xmin), abs(bb.xmax), abs(bb.ymin), abs(bb.ymax))
            if n in ("mount_plate", "shield_lower", "shield_upper") and r2 > rmax:
                rmax, worst = r2, n
    R.append(("stage passes the cross bore on the way in", s.bore_r - rmax >= s.min_bore_clear,
              f"widest part {worst} at r = {rmax:.1f} mm; bore r = {s.bore_r} mm; clearance {s.bore_r - rmax:.1f} mm, "
              f"limit {s.min_bore_clear} mm"))

    # robot fork tines (growth model.py): |x| 16.2..20.7 mm, z from -17 (dropped) to -6 (lifted transit);
    # keep everything but the button and the carrier out of that band plus the 3 mm clearance
    keep = cq.Workplane("XY").newObject([
        cq.Solid.makeBox(20.7 - 16.2 + 2 * s.min_tine_clear, 200, (-6.0 + s.min_tine_clear) - (-17.0 - s.min_tine_clear),
                         cq.Vector(sx * 16.2 - s.min_tine_clear if sx > 0 else -20.7 - s.min_tine_clear, -100,
                                   -17.0 - s.min_tine_clear)) for sx in (1, -1)])
    hits = []
    for n, d in P.items():
        for k in keep.vals():
            v = vol(d["shape"].intersect(W(k)))
            if v > 1e-3:
                hits.append(f"{n} {v:.2f} mm3")
    R.append(("robot fork tines keep 3 mm from the stage", not hits, "clear" if not hits else "; ".join(hits)))

    # the heater's heating surface is where the growth model puts the carrier
    bb = P["heater_body"]["shape"].val().BoundingBox()
    R.append(("heating surface at the growth model's platen height", abs(bb.zmax - s.z_face) < 1e-6,
              f"z = {bb.zmax:.3f} mm (model.py z_platen {s.z_face})"))

    # the clamp's rib sits in the clip groove with clearance on every side
    f = frame(s)
    d = H.datums(s.dash)
    g0, g1 = (s.z_face + z for z in d["clip_groove"]["z"])
    ok = g0 < f["zg"] - s.rib_w / 2 and f["zg"] + s.rib_w / 2 < g1 and s.rib_id > d["clip_groove"]["bottom_diameter"]
    R.append(("clamp rib inside the clip groove", ok,
              f"groove {g0:.3f}..{g1:.3f} mm, rib {f['zg'] - s.rib_w / 2:.3f}..{f['zg'] + s.rib_w / 2:.3f} mm; "
              f"rib ID {s.rib_id} vs groove bottom {d['clip_groove']['bottom_diameter']} mm"))
    # stem: alumina between the button and the clamp (the heat path)
    R.append(("alumina stem length between the button and the clamp", f["z_back"] - f["z_clamp1"] > 5,
              f"{f['z_back'] - f['z_clamp1']:.1f} mm of free stem above the clamp; upper shield {f['z_back'] - f['z_clamp1'] - s.shield_t:.1f} mm "
              "below the button"))
    # leads: the beaded leads clear the clamp and the shield holes
    gap = min(abs(abs(x) - s.clamp_x / 2) for x, _ in lead_xy(s)) - mm(H.BEADS["-01"][1]) / 2
    R.append(("beaded leads pass beside the clamp", gap > 0.5, f"{gap:.2f} mm"))
    # the 101470 connector grips the lead's bare end and both conductors fit its bore
    A, B, C, Imax = H.INLINE[s.inline_dash]
    fits = mm(B) > mm(H.P.lead_coil_od) and mm(B) > s.cu_wire_d
    R.append((f"101470{s.inline_dash} bore takes the lead and the 16 AWG copper", fits,
              f"bore {mm(B):.2f} mm; lead {mm(H.P.lead_coil_od):.2f} mm; copper {s.cu_wire_d:.2f} mm"))
    R.append((f"101470{s.inline_dash} rated for the heater current", Imax >= 1.5 * 9.5,
              f"{Imax} A vs 9.5 A at 1200 C (102746 drawing note); in H2 POC-302 sets the real current"))
    R.append(("100800 power pins rated for the heater current", 20 >= 1.5 * 9.5, "20 A (Accu-Glass page) vs 9.5 A"))
    return R


def export(out: Path, s: StageParams = S) -> None:
    out.mkdir(parents=True, exist_ok=True)
    P = build(s)
    assy = cq.Assembly(name="heatwave_102746_stage")
    for n, d in P.items():
        assy.add(d["shape"], name=n, color=cq.Color(d["color"]))
    assy.export(str(out / "heatwave_102746_stage.step"))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--export", type=Path)
    a = ap.parse_args()
    res = check()
    for c, ok, m in res:
        print(f"{'pass' if ok else 'FAIL'}  {c}: {m}")
    if a.export:
        export(a.export)
        print(f"wrote {a.export / 'heatwave_102746_stage.step'}")
    return 0 if all(ok for _, ok, _ in res) else 1


if __name__ == "__main__":
    sys.exit(main())
