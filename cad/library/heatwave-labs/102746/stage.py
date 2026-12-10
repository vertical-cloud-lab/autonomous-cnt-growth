#!/usr/bin/env python3
"""The 102746 heater mounted in the growth cell: stem clamp, shields, posts, feedthrough flange, wiring.

How HeatWave means the heater to be held: "Convenient mounting stem; stem provides thermal isolation
and clamping point" (https://www.cathode.com/h_uhv.htm). The -01's 1.00 in. alumina stem carries a
0.03 x 0.02 in. groove 0.51 in. below the button; a split clamp with a rib in that groove holds the
heater, so the stem is the only path for heat into the mount. The rest of the stage is laid out here
so the growth model can take it whole:

- stem clamp, mount plate and two radiation shields: custom parts (BYU shop), agent-proposed, cut from
  catalog stock: Accu-Glass 111301 (304 bar, 0.375 x 1 x 12 in.) for the clamp, 111307 (304 sheet,
  0.120 in., 6 x 6 in.) for the plate, Thermo Scientific 010044.GH (Mo foil, 0.25 mm, 100 x 100 mm)
  for the shields;
- three posts from the stage flange to the plate, cut from Accu-Glass 111309 (304 rod, 0.250 in. OD),
  tapped 4-40 at both ends, with a cross-drilled vent into each tapped cavity;
- Accu-Glass vented 18-8 hardware, so no blind hole traps gas (a virtual leak of air and water would
  be an uncontrolled growth variable): 210003 (4-40 x 1/4 in. socket head), 210005 (4-40 x 3/8 in.),
  210426 (4-40 x 1/2 in. set screw, used as the post stud);
- stage flange: Accu-Glass 15D-4TC2P-450 (Accu-Glass part 100800), a 4.50 in. CF flange with two
  Type K pairs and two 20 A power pins in one D-type insert (catalog page), with three blind tapped
  holes added on its vacuum face (to quote from Accu-Glass as a custom version, or drill at BYU);
- wiring: heater leads into HeatWave 101470-03 inline connectors, 16 AWG OFE copper (Accu-Glass 111321,
  0.050 in.) in HeatWave 101471-01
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
    # posts: cut from Accu-Glass 111309 (304 SST rod, 0.250 in. OD x 12 in.; three per rod), BYU shop
    post_len: float = 2.5 * IN     # agent-proposed
    post_d: float = 0.25 * IN      # Accu-Glass 111309 page: 0.250 in. OD
    post_tap: float = 0.30 * IN    # 4-40 thread depth at each end (agent-proposed)
    post_drill: float = 0.40 * IN  # tap-drill depth: leaves a cavity beyond the screw or stud end
    tap_drill_d: float = 0.089 * IN    # #43 drill, the standard tap drill for 4-40 UNC
    vent_d: float = 0.8            # cross-drilled vent into each post cavity (agent-proposed)
    vent_z: float = 0.35 * IN      # vent center from each post end: between the thread end and the drill bottom
    flange_tap: float = 0.20 * IN  # blind 4-40 thread added on the flange's vacuum face; the stud goes this deep
    flange_drill: float = 0.25 * IN    # its tap-drill depth (the flange is 0.68 in. thick)
    screw_vent_d: float = 0.5      # Accu-Glass vented screws are drilled along the axis; hole size not stated (drawn 0.5)
    post_r: float = 23.0           # agent-proposed: clears the D-type insert and keeps 3 mm to the bore
    post_angles: tuple = (90.0, 225.0, 315.0)   # agent-proposed: away from the insert, which runs along X
    # mount plate and shields (custom; agent-proposed)
    plate_t: float = 0.120 * IN    # Accu-Glass 111307: 304 SST sheet, 0.120 in. x 6 x 6 in.
    plate_d: float = 54.0          # passes the 60.2 mm bore with 3.1 mm a side
    shield_t: float = 0.25         # Thermo Scientific 010044.GH: Mo foil 0.25 mm (0.01 in.), annealed, 100 x 100 mm
    shield_lo_d: float = 40.0       # inside the plate-to-post screw heads (r 20.7 mm)
    shield_up_d: float = 40.0
    # stem clamp (custom; agent-proposed): two 304 SST halves split on the YZ plane, from Accu-Glass 111301 bar
    clamp_x: float = 14.0          # across the split; the leads pass 1.4 mm outside it
    clamp_y: float = 21.0          # leaves a 0.98 mm wall outside the clamping screws' counterbores
    clamp_screw_y: float = 7.0     # clamping screws at y = +-7: the -Y screw's hex key clears the -X lead by 1.2 mm
    clamp_h: float = 8.0
    clamp_bore: float = 6.40       # stem 6.35 (0.25 in.) + 0.05
    rib_id: float = 5.60           # groove bottom 5.334: 0.13 mm radial clearance
    rib_w: float = 0.60            # groove 0.762 wide
    screw_d: float = 0.112 * IN    # #4-40 major diameter
    screw_head_d: float = 0.183 * IN   # #4 socket head (ASME B18.3)
    screw_head_h: float = 0.112 * IN
    clamp_hole: float = 3.5        # blind 4-40 thread in the clamp for the mounting screws (agent-proposed)
    min_engage: float = 0.112 * IN     # thread engagement at least one major diameter (steel in steel, rule of thumb)
    min_key_clear: float = 1.0     # hex key to its nearest neighbor, above the lead position's uncertainty (agent-proposed)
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
    cu_wire_d: float = 0.050 * IN  # Accu-Glass 111321: OFE copper conductor 0.050 in. OD (16 AWG), bare; 101471-01 bead ID 0.053 in.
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
    """(clamping screws along X at y = +-clamp_screw_y, z near the top), (mounting screws up from the plate)."""
    f = frame(s)
    return ([(+s.clamp_screw_y, f["z_clamp1"] - 2.5), (-s.clamp_screw_y, f["z_clamp1"] - 2.5)], [(4.0, -6.5), (-4.0, -6.5)])


def screw_placements(s: StageParams = S) -> list[tuple[str, tuple, tuple, float]]:
    """(Accu-Glass PN, underside of the head, direction down the shank, length) for every socket head screw."""
    f = frame(s)
    cs, ms = clamp_screws(s)
    out = []
    for y, z in cs:   # across the split, heads on alternate sides in counterbores
        side = 1 if y > 0 else -1
        out.append(("210005", (side * (s.clamp_x / 2 - s.screw_head_h - 0.2), y, z), (-side, 0, 0), 0.375 * IN))
    for x, y in ms:   # up through the plate and the lower shield into the clamp
        out.append(("210003", (x, y, f["z_post_top"]), (0, 0, 1), 0.25 * IN))
    for x, y in post_xy(s):   # down through the plate into the posts
        out.append(("210003", (x, y, f["z_plate1"]), (0, 0, -1), 0.25 * IN))
    return out


def vented_screw(p, d, length, s: StageParams = S) -> cq.Solid:
    """4-40 socket head cap screw, vented along its axis: p is the underside of the head, d points down the shank."""
    d = cq.Vector(*d)
    hd = cq.Vector(*p) - d * s.screw_head_h
    sol = cq.Solid.makeCylinder(s.screw_head_d / 2, s.screw_head_h, hd, d).fuse(
        cq.Solid.makeCylinder(s.screw_d / 2, length, cq.Vector(*p), d))
    return sol.cut(cq.Solid.makeCylinder(s.screw_vent_d / 2, s.screw_head_h + length + 2, hd - d, d)).clean()


def post(x, y, s: StageParams = S) -> cq.Solid:
    """A post cut from 0.250 in. rod: 4-40 thread at each end (drawn at the major diameter), the tap drill's
    cavity beyond it, and a cross-drilled radial vent into that cavity."""
    p = cyl(s.post_d / 2, (x, y, s.z_flange), (0, 0, 1), s.post_len)
    r = math.hypot(x, y)
    u = (x / r, y / r, 0.0)
    for z_end, sg in ((s.z_flange, 1), (s.z_flange + s.post_len, -1)):
        p = p.cut(cyl(s.screw_d / 2, (x, y, z_end - sg), (0, 0, sg), s.post_tap + 1))
        p = p.cut(cyl(s.tap_drill_d / 2, (x, y, z_end - sg), (0, 0, sg), s.post_drill + 1))
        zv = z_end + sg * s.vent_z
        p = p.cut(cyl(s.vent_d / 2, (x - u[0] * (s.post_d / 2 + 1), y - u[1] * (s.post_d / 2 + 1), zv), u, s.post_d + 2))
    return p


def vents(s: StageParams = S) -> list[tuple[str, bool, str]]:
    """Every blind tapped hole must vent to the chamber: list each cavity and its path."""
    out = []
    # flange hole: cavity below the stud -> stud's axial vent -> post's lower cavity -> cross vent
    cav = (s.flange_drill - s.flange_tap) / IN
    out.append(("flange blind holes vent through the stud", cav > 0 and s.screw_vent_d > 0,
                f"{cav:.2f} in. of drill cavity below each 210426 stud, which is drilled along its axis"))
    lo, hi = s.post_tap, s.post_drill   # post cavity from each end (the stud fills the thread at the bottom)
    ok = lo < s.vent_z - s.vent_d / 2 and s.vent_z + s.vent_d / 2 < hi
    out.append(("post cavities vent through their cross holes", ok,
                f"cavity {lo / IN:.2f}..{hi / IN:.2f} in. from each end; vent {s.vent_d} mm at {s.vent_z / IN:.2f} in."))
    # top of the post: 210003 through the plate leaves the screw end short of the thread end, axial vent
    engage = 0.25 * IN - s.plate_t
    out.append(("plate-to-post screws engage and vent", s.min_engage <= engage < s.post_tap,
                f"210003 reaches {engage:.2f} mm into the post's {s.post_tap:.2f} mm thread (at least {s.min_engage:.2f}); "
                "vented along its axis"))
    # clamp mounting holes: blind in the clamp, vented by 210003
    into = 0.25 * IN - s.plate_t - s.shield_t
    out.append(("clamp mounting screws engage and vent", s.min_engage <= into < s.clamp_hole,
                f"210003 reaches {into:.2f} mm into the clamp's {s.clamp_hole} mm blind thread (at least "
                f"{s.min_engage:.2f}); vented along its axis"))
    return out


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
        blk = blk.cut(cyl(s.screw_d / 2, (x, y, f["z_clamp0"] - 1), (0, 0, 1), s.clamp_hole + 1))
    halves = []
    for sx in (1, -1):
        cut = cq.Solid.makeBox(hx + 1, s.clamp_y + 2, s.clamp_h + 2, cq.Vector(0 if sx > 0 else -hx - 1, -hy - 1, f["z_clamp0"] - 1))
        halves.append(blk.intersect(cut).clean())
    for n, h in zip(("stem_clamp_px", "stem_clamp_mx"), halves):
        P[n] = part(h, "stainless 304", "#9aa4ad", "G12-CLAMP", "custom: BYU shop, from Accu-Glass 111301 bar")
    # vented socket head screws: clamping (210005, 4-40 x 3/8 in.), mounting and plate to posts (210003, 1/4 in.)
    scr = [vented_screw(p, d, length, s) for _, p, d, length in screw_placements(s)]
    P["screws_4_40"] = part(cq.Compound.makeCompound(scr), "stainless 18-8", "#55606b", "G12-SCREW",
                            "Accu-Glass vented 4-40 socket head: 2 x 210005 (3/8 in., clamp), "
                            "5 x 210003 (1/4 in., clamp to plate, plate to posts)")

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
    P["mount_plate"] = part(plate, "stainless 304", "#b4bcc4", "G12-PLATE", "custom: BYU shop, from Accu-Glass 111307 sheet")
    P["shield_lower"] = part(disc(s.shield_lo_d, f["z_plate1"], s.shield_t), "molybdenum", "#8d8f94", "G12-SHIELD",
                             "custom: cut from Thermo Scientific 010044.GH Mo foil")
    P["shield_upper"] = part(disc(s.shield_up_d, f["z_clamp1"], s.shield_t, holes_screws=False), "molybdenum",
                             "#8d8f94", "G12-SHIELD", "custom: cut from Thermo Scientific 010044.GH Mo foil")
    P["posts"] = part(cq.Compound.makeCompound([post(x, y, s) for x, y in post_xy(s)]), "stainless 304", "#a7b0b9",
                      "G12-POST", "custom: BYU shop, from Accu-Glass 111309 rod; 4-40 both ends, cross-drilled vents")
    # vented set screws (4-40 x 1/2 in.) as studs: flange_tap into the flange's blind hole, the rest in the post
    studs = []
    for x, y in post_xy(s):
        st = cyl(s.screw_d / 2, (x, y, s.z_flange - s.flange_tap), (0, 0, 1), 0.5 * IN)
        studs.append(st.cut(cyl(s.screw_vent_d / 2, (x, y, s.z_flange - s.flange_tap - 1), (0, 0, 1), 0.5 * IN + 2)))
    P["post_studs"] = part(cq.Compound.makeCompound(studs), "stainless 18-8", "#55606b", "G12-SCREW",
                           "Accu-Glass 210426 vented 4-40 x 1/2 in. set screw, used as a stud")

    # ---- stage flange: Accu-Glass 15D-4TC2P-450, vacuum face up at z_flange
    z0 = s.z_flange - s.cf_t
    fl = cyl(s.cf_od / 2, (0, 0, z0), (0, 0, 1), s.cf_t)
    for i in range(8):
        a = math.radians(22.5 + 45 * i)
        fl = fl.cut(cyl(s.cf_hole / 2, (s.cf_bc / 2 * math.cos(a), s.cf_bc / 2 * math.sin(a), z0 - 1), (0, 0, 1), s.cf_t + 2))
    # gasket recess (the knife edge sits at its inner edge; the edge itself is not drawn)
    fl = fl.cut(cyl(s.gasket_od / 2 + 0.1, (0, 0, s.z_flange - 1.0), (0, 0, 1), 1.1).cut(
        cyl(s.gasket_id / 2 - 0.3, (0, 0, s.z_flange - 2), (0, 0, 1), 3)))
    for x, y in post_xy(s):   # the added blind tapped holes: thread (drawn at major diameter), then the drill's cavity
        fl = fl.cut(cyl(s.screw_d / 2, (x, y, s.z_flange - s.flange_tap), (0, 0, 1), s.flange_tap + 0.01))
        fl = fl.cut(cyl(s.tap_drill_d / 2, (x, y, s.z_flange - s.flange_drill), (0, 0, 1), s.flange_drill + 0.01))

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
    out["power_wires"] = part(cq.Compound.makeCompound(cu), "OFE copper", "#c46a35", "G12-WIRE",
                              "Accu-Glass 111321 OFE copper conductor, 0.050 in. (16 AWG), bare")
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
    L, OD, ID = H.BEADS["-01"]
    R.append(("101471-01 beads take the 16 AWG copper and the Type K wire", ID > s.cu_wire_d / IN and ID > H.TC_WIRE,
              f"bead ID {ID} in.; copper {s.cu_wire_d / IN:.3f} in.; Type K {H.TC_WIRE} in."))
    R += vents(s)
    R += tool_access(s, P)
    return R


def tool_access(s: StageParams = S, P: dict | None = None) -> list[tuple[str, bool, str]]:
    """A 3/32 in. hex key (the #4 socket head's key, ASME B18.3) straight out of each socket for 40 mm must
    touch nothing. The clamp-to-plate screws go in before the plate sits on its posts (plate, shield,
    clamp and heater are one subassembly), so their keys are checked against that subassembly only."""
    P = P or build(s)
    key_r = 0.5 * (3 / 32) * IN / math.cos(math.radians(30))   # across the corners
    sub = ("mount_plate", "shield_lower", "stem_clamp_px", "stem_clamp_mx", "heater_body", "heater_element",
           "heater_leads", "tc_insulator", "tc_wires", "shield_upper")
    out = []
    for i, (pn, p, d, length) in enumerate(screw_placements(s)):
        d_ = cq.Vector(*d)
        top = cq.Vector(*p) - d_ * s.screw_head_h          # the socket's face
        key = W(cq.Solid.makeCylinder(key_r, 40.0, top - d_ * 0.01, -d_))
        names = sub if d == (0, 0, 1) else [n for n in P if n != "screws_4_40"]
        gaps = sorted((P[n]["shape"].val().distance(key.val()), n) for n in names)
        g, n = gaps[0]
        out.append((f"hex key reaches screw {i + 1} ({pn}) straight on", g >= s.min_key_clear,
                    f"nearest {n} at {g:.2f} mm over 40 mm (limit {s.min_key_clear} mm)"))
    return out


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
