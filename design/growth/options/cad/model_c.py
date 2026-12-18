"""Option C: a hot-wall tube with in-situ imaging and automated transfer (issue 84, child 1).

The cold- versus hot-wall study (research/edison/2026-12-15-cold-vs-hot-wall/README.md, section 5) proposes this
layout as the first build's baseline; DEC-301 (Rob and Sterling) decides. Everything here is agent-proposed.

What it is, along the gas flow (+x):
- one fused-quartz tube, 50 mm OD x 44 mm ID, through two MTI OTF-1200X-S split furnaces (2 in. module): today's
  furnace (G1) becomes the preheat zone; a second one, with two viewing slots cut at its split plane, is the growth
  zone, held at the recipe's temperature all day;
- a polished 50 x 50 mm square quartz section fused into the tube under the slots (In 2011), so the side camera
  looks through flat glass; the camera (Edmund 62-932 telecentric lens, Alvium 1800 U-319m) sits behind the rear
  slot and the 470 nm backlight (Edmund 73-830) in front of the front slot;
- the coupon's carrier (DEC-201: 44 x 32 x 1.6 mm quartz, 15 mm coupon) rides a short quartz sled with an alumina
  dog post. The sled is always held by one of two magnetically coupled linear-rotary transfer arms while it moves,
  and is released (key turned 90 deg) only on the square section's flat floor for growth, so the inner gate valve
  closes during the run;
- downstream of the tube: a KF50 tee (exhaust), a 4 in. pneumatic gate valve (inner gate), and a 6 in. CF six-way
  cross as the load lock. The x arm on its +x port pushes the sled into the growth zone; the y arm on its +y port
  presents the sled through a second 4 in. gate valve (the robot door) 150 mm outside the enclosure face, where
  ping A's robot model hands carriers over (design/robotics/cad/model.py, "growth" station).

Frame (mm): x along the gas flow, x = 0 at the growth furnace's heated-zone center (the coupon's center during
growth); y from the front (robot side, -y) to the rear; z up, z = 0 on the tube axis. The deck top is z = -300, as
in today's model (design/growth/cad/model.py), and both furnaces stand on 12.7 mm platforms with 4.5 mm shims
(DEC-324's stack), so the tube axis sits 282.5 + 17.2 = 299.7 mm above the deck.

Parts with no vendor CAD in cad/library are drawn as envelopes from catalog dimensions and say so in FIDELITY
(they are placeholders for checks and renders, not reconstructions): the 6 in. CF cross, the 4 in. gate valves,
the transfer arms, the KF50 tube couplings, the KF50 to ISO100 reducer and the CF to ISO100 adapters.

Run:  python design/growth/options/cad/model_c.py --out design/growth/options/cad/out
"""
from __future__ import annotations

import argparse
import importlib.util
import itertools
import json
import math
import sys
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path

import cadquery as cq
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
LIB = ROOT / "cad" / "library"
sys.path.insert(0, str(LIB / "standards"))
sys.path.insert(0, str(LIB))
from libload import get, place  # noqa: E402

PARAMS = yaml.safe_load((HERE.parent / "params.yaml").read_text())
PC = PARAMS["option_c"]


@dataclass(frozen=True)
class Params:
    # ---- tube (params.yaml option_c.tube, square_section)
    tube_od: float = PC["tube"]["od"]
    tube_id: float = PC["tube"]["id"]
    x_in: float = -710.0           # tube's upstream end: O-ring 105 mm from the preheat furnace's end cap (rule below)
    x_out: float = 300.0           # tube's downstream end: O-ring 100 mm from the growth furnace's end cap
    sq_outer: float = PC["square_section"]["outer"]
    sq_wall: float = PC["square_section"]["wall"]
    sq_len: float = PC["square_section"]["length"]
    win_y_out: float = PC["window_flats"]["y_out"]     # polished window flats (tube-section study, issue 84)
    win_y_in: float = PC["window_flats"]["y_in"]
    win_len: float = PC["window_flats"]["length"]
    # ---- furnaces (cad/library/mti/OTF-1200X-S: chamber 330 mm long, end caps at x = +-165, axis 282.5 above feet)
    x_growth: float = PC["growth_furnace"]["x_center"]
    x_preheat: float = -420.0      # 70 mm between the two bodies (agent-proposed; was -480 in params.yaml); at -390 the
                                   # preheater's terminal box and conduit hit the growth furnace's base (check 1)
    liner_channel_d: float = 52.0  # 2 in. module's channel through the liner ends (MTI 2 in. module: I.D. 50 mm caps)
    slot_x: float = PC["growth_furnace"]["slot_width_x"]
    slot_h: float = PC["growth_furnace"]["slot_height_z"]
    slot_zc: float = PC["camera"]["axis_z"]
    platform_t: float = 12.7       # DEC-324's 1/2 in. 6061 platform
    shim_t: float = 4.5            # DEC-324's shims
    seal_rule: float = 100.0       # O-ring at least 100 mm from a furnace end cap (today's rule, growth README 7)
    # ---- couplings and downstream stack (envelopes, catalog numbers; FIDELITY)
    cpl_len: float = 60.0          # KF50 to 50 mm tube O-ring compression coupling, overall
    cpl_od: float = 75.0
    cpl_seat: float = 35.0         # tube end seats this far inside the coupling's open end; O-ring 15 mm in
    kf_gap: float = 4.0            # KF joint: centering ring web between faces
    red_len: float = 70.0          # KF50 to ISO100-K conical reducer
    gv4_f2f: float = 68.0          # 4 in. pneumatic gate valve, ISO100-F faces
    gv4_bore: float = 102.0
    gv4_body: tuple = (230.0, 90.0)        # body width (across the bore) and height below the bonnet
    gv4_actuator: float = 380.0    # bonnet and actuator above the bore axis
    ad100_len: float = 110.0       # DN100CF to ISO100-K adapter nipple
    c6_c2f: float = 127.0          # 6 in. CF six-way cross (DN100CF, 4 in. tube): center to face, catalog 5.00 in.
    c6_tube_od: float = 101.6
    c6_wall: float = 1.65
    c6_flange_od: float = 152.4
    c6_flange_t: float = 19.8
    # ---- transfer arms (envelopes): magnetically coupled linear-rotary, motorized
    xarm_stroke: float = 914.4     # 36 in.
    yarm_stroke: float = 457.2     # 18 in.
    arm_tube_od: float = 38.1      # 1.5 in. housing tube
    arm_carriage: tuple = (90.0, 110.0)    # outer magnet carriage OD, length
    arm_flange_od: float = 69.9    # DN40CF mounting flange on a 6 in. to 2.75 in. zero-length reducer
    rod_od: float = 16.0           # rod (thin-walled stainless tube) with an alumina key tip of 8 mm
    key_od: float = 8.0
    key_backoff: float = 8.0       # y key backs off this far at the hand-off (robot_check_c.py; agent-proposed)
    # ---- sled, carrier, coupon
    sled_l: float = 54.0           # along x: the end stop, the 44 mm carrier and its two 2 mm seat gaps; the post overhangs +x
    seat_gap: float = 2.0          # carrier to the end stop and to the post, each end: ping A's pocket_clear 1.5 + place_tol 0.5
    sled_w: float = 30.0
    runner_y: float = 3.0          # runner centers (params.yaml said 6; 3 keeps the floor step at 0.37 mm)
    runner_w: float = 2.0
    runner_h: float = 2.0
    post_l: float = 6.0            # alumina dog post at the +x end, two T-slots (facing +x and +y) at z = 0
    post_w: float = 12.0
    carrier_wx: float = PARAMS["carrier"]["wx"]
    carrier_wy: float = PARAMS["carrier"]["wy"]
    carrier_t: float = PARAMS["carrier"]["t"]
    coupon: float = PARAMS["coupon"]["side"]
    coupon_t: float = PARAMS["coupon"]["t"]
    pocket: float = 0.3
    carrier_top_z: float = PC["sled"]["carrier_top_z"]
    relief: float = 16.0           # finger relief: the sled body narrows to 20 mm over x = +-8 mm under the notches
    # ---- optics (cad/library/edmund-optics: 62-932 object plane 347.86 mm from its C-mount flange, front 174.86)
    focus_shift: float = 0.98      # through the 3 mm window flat at 744 C, ray-traced (tube-section/imaging/frames.py:
                                   # t(1 - 1/n) with n = 1.4735 at 470 nm); PR 87 used 2.5 mm from the in-situ README
    standoff: float = 15.0         # lens, camera and backlight at least 15 mm from hot parts (in-situ rule)
    # ---- bench and robot interface (design/robotics/cad/model.py: tray seat 1050 + 3 + pads above the floor)
    deck_top: float = -300.0
    deck_t: float = 12.7
    face_gap: float = 36.0         # robot gate valve's front face behind the enclosure face (today's placement)
    tray_protrusion: float = 150.0 # ping A: the tray is presented 150 mm beyond the enclosure face
    clearance: float = 3.0         # moving sled and carrier to anything fixed outside the tube (today's REQ-309 limit)
    clearance_tube: float = 1.5    # sled body to the quartz bore (agent-proposed: arm error 0.5, runner ride 0.83, tube ID)


P0 = Params()
KJL = "kurt-j-lesker"
QUARTZ, QUARTZ_C = "fused quartz", "#cfe8f3"
SS, SS_C = "stainless 304", "#a9b6c2"
ENV_C = "#9aa7b4"


def W(shape) -> cq.Workplane:
    return cq.Workplane("XY").newObject([shape])


def box(x0, x1, y0, y1, z0, z1) -> cq.Solid:
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


def cyl(r, p0, d, h) -> cq.Solid:
    return cq.Solid.makeCylinder(r, h, cq.Vector(*p0), cq.Vector(*d))


def tube_x(ro, ri, x0, x1, y=0.0, z=0.0) -> cq.Shape:
    s = cyl(ro, (x0, y, z), (1, 0, 0), x1 - x0)
    return s.cut(cyl(ri, (x0 - 1, y, z), (1, 0, 0), x1 - x0 + 2)) if ri > 0 else s


def tube_y(ro, ri, y0, y1, x=0.0, z=0.0) -> cq.Shape:
    s = cyl(ro, (x, y0, z), (0, 1, 0), y1 - y0)
    return s.cut(cyl(ri, (x, y0 - 1, z), (0, 1, 0), y1 - y0 + 2)) if ri > 0 else s


def part(shape, material, color, bom, step, fidelity="library", explode=(0, 0, 0), opacity=1.0, hot=False):
    sh = shape if isinstance(shape, cq.Workplane) else W(shape)
    return dict(shape=sh, material=material, color=color, opacity=opacity, bom=bom, step=step, fidelity=fidelity,
                explode=explode, hot=hot)


def _load(rel: str, key: str):
    if key not in sys.modules:
        spec = importlib.util.spec_from_file_location(key, LIB / rel)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[key] = mod
        spec.loader.exec_module(mod)
    return sys.modules[key]


_FURN: dict = {}


def furnace(p: Params, slots: bool) -> dict:
    """MTI OTF-1200X-S (2 in. module) parts in the furnace frame, grouped; with slots, a 24 x 16 mm channel is cut
    front to back through every part at the split plane (z from slot_zc - slot_h/2 to slot_zc + slot_h/2)."""
    key = (p.liner_channel_d, slots, p.slot_x, p.slot_h, p.slot_zc)
    if key not in _FURN:
        m = _load("mti/OTF-1200X-S/build.py", "opts_lib_mti_furnace")
        fp = m.P(liner_channel_d=p.liner_channel_d)
        parts = m.build_parts(0.0, fp)
        cut = box(-p.slot_x / 2, p.slot_x / 2, -400, 400, p.slot_zc - p.slot_h / 2, p.slot_zc + p.slot_h / 2)
        groups: dict = {}
        for k, v in parts.items():
            s = v["shape"].val()
            if slots:
                bb = s.BoundingBox()
                if bb.xmin < p.slot_x / 2 and bb.xmax > -p.slot_x / 2 and bb.zmin < p.slot_zc + p.slot_h / 2 \
                        and bb.zmax > p.slot_zc - p.slot_h / 2:
                    s = s.cut(cut)
            groups.setdefault(v["group"], []).append(s)
        _FURN[key] = ({g: cq.Compound.makeCompound(v) for g, v in groups.items()}, m.DATUMS)
    return _FURN[key]


def sled_solids(p: Params) -> dict:
    """Sled, carrier and coupon in the sled's own frame: origin at the carrier's center, carrier top at z = 0."""
    zt = 0.0
    zc0 = zt - p.carrier_t
    hx, hy = p.carrier_wx / 2, p.carrier_wy / 2
    carrier = box(-hx, hx, -hy, hy, zc0, zt)
    carrier = carrier.cut(box(-p.coupon / 2 - 0.3, p.coupon / 2 + 0.3, -p.coupon / 2 - 0.3, p.coupon / 2 + 0.3,
                              zt - p.pocket, zt + 1))
    for sg in (1, -1):   # DEC-201's two 90 deg V-notches, 3 mm deep, centered on the 44 mm sides
        v = cq.Workplane("XY").polyline([(-3, sg * (hy + 0.01)), (3, sg * (hy + 0.01)), (0, sg * (hy - 3))]).close() \
            .extrude(p.carrier_t + 2).translate((0, 0, zc0 - 1)).val()
        carrier = carrier.cut(v)
    coupon = box(-p.coupon / 2, p.coupon / 2, -p.coupon / 2, p.coupon / 2, zt - p.pocket, zt - p.pocket + p.coupon_t)
    # sled: two narrow runners on the floor, a body narrowed at its foot to fit the round bore, end stops, a finger
    # relief under the notches, and the alumina dog post at +x. The sled slides on its runners the whole way (pushed
    # and pulled by an arm, as Robofurnace's boats are), so the runners sit 2 mm wide at y = +-5 mm: where the round
    # bore meets the square section's flat floor they drop 0.83 mm (check 3).
    z_floor = -(p.tube_id / 2) - p.carrier_top_z      # floor in this frame (tube floor at z = -22 in the tube frame)
    z_body0 = z_floor + p.runner_h
    z_wide = z_floor + 8.0                            # stepped foot: +-4.2 mm, then +-11.2 mm, then +-14.6 mm above
    x0, x1 = -p.sled_l / 2, p.sled_l / 2               # (each step's corner 20.2 to 20.4 mm from the bore's axis)
    body = box(x0, x1, -4.2, 4.2, z_body0, z_floor + 5.0) \
        .fuse(box(x0, x1, -11.2, 11.2, z_floor + 5.0, z_wide)) \
        .fuse(box(x0, x1, -14.6, 14.6, z_wide, zc0))
    body = body.cut(box(-p.relief / 2, p.relief / 2, -p.sled_w, -10.0, z_wide, zc0 + 1))   # finger reliefs
    body = body.cut(box(-p.relief / 2, p.relief / 2, 10.0, p.sled_w, z_wide, zc0 + 1))
    for sy in (1, -1):
        body = body.fuse(box(x0, x1, sy * p.runner_y - p.runner_w / 2, sy * p.runner_y + p.runner_w / 2,
                             z_floor, z_body0))
    stop = box(-hx - p.seat_gap - 1.7, -hx - p.seat_gap, -8, 8, zc0, zc0 + 1.2)
    body = body.fuse(stop).clean()
    xp0 = hx + p.seat_gap
    post = box(xp0, xp0 + p.post_l, -14.6, 14.6, z_wide, -p.carrier_top_z + 4.0)
    # T-slots (facing +x and +y) at the tube axis height, drawn as 8 mm bores
    zax = -p.carrier_top_z
    post = post.cut(cyl(4.2, (xp0 + p.post_l + 1, 0, zax), (-1, 0, 0), 4.0))
    post = post.cut(cyl(3.0, (xp0 + p.post_l / 2, 14.6 + 1, zax), (0, -1, 0), 4.0))
    return dict(carrier=carrier, coupon=coupon, sled=body, sled_post=post, z_floor=z_floor)


def x_positions(p: Params) -> dict:
    """Stack-up along x from the tube's downstream end to the load lock's center."""
    xo = p.x_out
    cpl0 = xo - p.cpl_seat
    cpl1 = cpl0 + p.cpl_len
    tee_c = cpl1 + p.kf_gap + 70.104                       # Lesker QF50-200-T: 70.104 center to face
    tee1 = tee_c + 70.104
    red1 = tee1 + p.kf_gap + p.red_len
    gv0 = red1 + 4.0
    gv1 = gv0 + p.gv4_f2f
    ad1 = gv1 + 4.0 + p.ad100_len
    xll = ad1 + p.c6_c2f
    return dict(cpl0=cpl0, cpl1=cpl1, tee_c=tee_c, tee1=tee1, red1=red1, gv0=gv0, gv1=gv1, ad1=ad1, x_ll=xll)


def y_positions(p: Params) -> dict:
    """Stack-up along -y from the load lock's center to the robot's hand-off point."""
    ad = p.c6_c2f + 4.0 + p.ad100_len
    gv_front = ad + p.gv4_f2f
    face = gv_front + p.face_gap
    handoff = face + p.tray_protrusion / 2                 # tray center, as ping A's station (face - 75 mm)
    return dict(ad=-ad, gv_front=-gv_front, face=-face, handoff=-handoff)


def sled_pose(p: Params, config: str, t: float = 1.0) -> tuple[float, float]:
    """(x, y) of the carrier's center. config: 'run' (growth position), 'park' (load lock, on the y arm's line),
    'handoff' (presented outside the enclosure face), 'insert' (t from 0 at 'park' to 1 at 'run'),
    'present' (t from 0 at 'park' to 1 at 'handoff')."""
    xs, ys = x_positions(p), y_positions(p)
    x_park = xs["x_ll"]               # carrier centered on the robot door's bore axis; the post is 25.3 mm toward +x
    if config == "run":
        return 0.0, 0.0
    if config == "park":
        return x_park, 0.0
    if config == "handoff":
        return x_park, ys["handoff"]
    if config == "insert":
        return x_park * (1 - t), 0.0
    if config == "present":
        return x_park, ys["handoff"] * t
    raise ValueError(config)


_STATIC: dict = {}


def build(p: Params = P0, config: str = "run", t: float = 1.0, envelopes: bool = False) -> dict:
    """All parts for one configuration; the fixed hardware is built once per Params and reused."""
    if p not in _STATIC:
        _STATIC[p] = build_static(p)
    P = dict(_STATIC[p])
    P.update(build_moving(p, config, t, envelopes))
    return P


def build_static(p: Params = P0) -> dict:
    P: dict = {}
    xs, ys = x_positions(p), y_positions(p)
    # ------------------------------------------------------------- furnaces, platforms, shims
    colors = {"base": "#ddd2b4", "chamber_body": "#5f8fc4", "lid": "#d6cba9"}
    for tag, xc, slots, bom in (("preheat", p.x_preheat, False, "G1"), ("growth", p.x_growth, True, "GC01; GC02")):
        grp, D = furnace(p, slots)
        for g, comp in grp.items():
            P[f"furnace_{tag}_{g}"] = part(comp.translate(cq.Vector(xc, 0, 0)), None, colors[g], bom, 3,
                                           "library (MTI OTF-1200X-S reconstruction)" + (", slots cut" if slots else ""),
                                           explode=(0, 0, 420), hot=(g != "base"))
        fl = D["floor_plane_z"]
        fx = D["base_footprint"]["x"]
        fy = D["base_footprint"]["y"]
        z_plat0 = fl - p.shim_t - p.platform_t
        P[f"platform_{tag}"] = part(box(xc + fx[0] - 5, xc + fx[1] + 5, fy[0] - 5, fy[1] + 5, z_plat0, z_plat0 + p.platform_t),
                                    "aluminum 6061", "#b0b8c0", "GC16", 2, "drawn")
        shims = [cyl(15.0, (xc + f[0], f[1], fl - p.shim_t), (0, 0, 1), p.shim_t) for f in D["feet"]]
        P[f"shims_{tag}"] = part(cq.Compound.makeCompound(shims), "aluminum 6061", "#c4ccd4", "GC16", 2, "drawn")
    assert abs((D["floor_plane_z"] - p.shim_t - p.platform_t) - p.deck_top) < 0.5, "furnace stack must land on the deck"

    # ------------------------------------------------------------- quartz tube with two polished window flats
    # (issue 84, tube-section/README.md: replaces PR 87's 50 x 50 mm square section, whose 44 mm flats exceed fused
    # quartz's design tension under vacuum and whose corners stand outside the tube). Over |x| <= win_len / 2 each
    # side's round wall gives way to a flat plate between |y| = win_y_in and win_y_out; the plate meets the round wall
    # along chords at |z| = 10.2 to 10.9 mm, so the tube stays inside its 50 mm OD and its floor stays round.
    ro, ri = p.tube_od / 2, p.tube_id / 2
    tube = tube_x(ro, ri, p.x_in, p.x_out)
    h = p.win_len / 2
    for s in (1, -1):
        y_cut = (p.win_y_out, ro + 1) if s > 0 else (-ro - 1, -p.win_y_out)
        tube = tube.cut(box(-h, h, y_cut[0], y_cut[1], -ro - 1, ro + 1))
        y_add = (p.win_y_in, ri + 1) if s > 0 else (-ri - 1, -p.win_y_in)
        tube = tube.fuse(box(-h, h, y_add[0], y_add[1], -ri - 1, ri + 1).intersect(cyl(ri + 0.5, (-h, 0, 0), (1, 0, 0), 2 * h)))
    tube = tube.clean()
    P["tube"] = part(tube, QUARTZ, QUARTZ_C, "GC03", 4, "drawn (custom glass)", explode=(0, 0, 160), opacity=0.35,
                     hot=True)

    # ------------------------------------------------------------- couplings, inlet cap, exhaust tee
    def coupling(x_open, direction):
        x0 = x_open if direction > 0 else x_open - p.cpl_len
        s = tube_x(p.cpl_od / 2, ro + 0.6, x0, x0 + p.cpl_len)
        kf = tube_x(37.5, ro + 0.6, (x0 + p.cpl_len - 12) if direction > 0 else x0, (x0 + p.cpl_len) if direction > 0 else x0 + 12)
        return s.fuse(kf).clean()
    P["coupling_out"] = part(coupling(xs["cpl0"], +1), SS, "#8fa0ae", "GC04", 5, "envelope (catalog)")
    xin_open = p.x_in + p.cpl_seat
    P["coupling_in"] = part(coupling(xin_open, -1), SS, "#8fa0ae", "GC04", 5, "envelope (catalog)")
    cap = tube_x(37.5, 0, xin_open - p.cpl_len - p.kf_gap - 12, xin_open - p.cpl_len - p.kf_gap)
    cap = cap.fuse(cyl(3.2, (xin_open - p.cpl_len - p.kf_gap - 12 - 40, 0, 0), (1, 0, 0), 40))
    P["inlet_cap"] = part(cap, SS, "#8fa0ae", "GC05", 5, "envelope (catalog)")
    tee = get(KJL, "QF50-200-T")
    # library frame: run along z, branch along -y; turn so the run is along x and the branch points down (-z)
    tee_s = tee.build()[0].rotate((0, 0, 0), (0, 1, 0), 90).rotate((0, 0, 0), (1, 0, 0), 90).translate((xs["tee_c"], 0, 0))
    P["exhaust_tee"] = part(tee_s, SS, SS_C, "GC06", 5)
    red = tube_x(37.5, 0, xs["tee1"] + p.kf_gap, xs["tee1"] + p.kf_gap + 12) \
        .fuse(cyl(27.0, (xs["tee1"] + p.kf_gap + 12, 0, 0), (1, 0, 0), p.red_len - 24)) \
        .fuse(tube_x(65.0, 0, xs["red1"] - 12, xs["red1"]))
    red = red.cut(cyl(23.75, (xs["tee1"], 0, 0), (1, 0, 0), p.red_len + 10))   # KF50's 47.5 mm bore at its narrow end
    P["reducer"] = part(red, SS, SS_C, "GC07", 6, "envelope (catalog)")

    # ------------------------------------------------------------- 4 in. gate valves (envelopes)
    def gate4(axis: str, c0: float, open_: bool):
        """Body between two ISO100-F faces on `axis` from c0 to c0 + f2f (or c0 - f2f on -y); bonnet and actuator up."""
        w, hb = p.gv4_body
        if axis == "x":
            body = box(c0, c0 + p.gv4_f2f, -w / 2, w / 2, -hb, p.gv4_actuator * 0.35)
            body = body.cut(cyl(p.gv4_bore / 2, (c0 - 1, 0, 0), (1, 0, 0), p.gv4_f2f + 2))
            act = box(c0 + 10, c0 + p.gv4_f2f - 10, -45, 45, p.gv4_actuator * 0.35, p.gv4_actuator)
        else:
            body = box(-w / 2, w / 2, c0 - p.gv4_f2f, c0, -hb, p.gv4_actuator * 0.35)
            body = body.cut(cyl(p.gv4_bore / 2, (0, c0 - p.gv4_f2f - 1, 0), (0, 1, 0), p.gv4_f2f + 2))
            act = box(-45, 45, c0 - p.gv4_f2f + 10, c0 - 10, p.gv4_actuator * 0.35, p.gv4_actuator)
        return body.fuse(act).clean()
    P["gate_inner"] = part(gate4("x", xs["gv0"], False), "aluminum", "#7f8c99", "GC08", 7, "envelope (catalog)")
    xll = xs["x_ll"]
    P["gate_door"] = part(gate4("y", ys["ad"] - 4.0, False).translate(cq.Vector(xll, 0, 0)),
                          "aluminum", "#7f8c99", "GC08", 7, "envelope (catalog)")

    # fixed presentation shelf outside the robot door, where ping A's robot model has its load-lock tray (120 mm wide,
    # out to 150 mm past the enclosure face): the y arm slides the sled onto it, and the shelf carries the gripper's push
    y_shelf0 = ys["gv_front"] - 1.0
    y_shelf1 = ys["face"] - p.tray_protrusion
    zs = -(p.tube_id / 2)
    P["shelf"] = part(box(xll - 60, xll + 60, y_shelf1, y_shelf0, zs - 8.0, zs), "PEEK on 6061", "#8b8f94", "GC18", 7, "drawn")
    P["shelf_bracket"] = part(box(xll - 70, xll + 70, ys["face"] - 30.0, y_shelf0, zs - 160.0, zs - 8.0), "aluminum 6061",
                              "#a0a0a0", "GC18", 7, "drawn")

    # ------------------------------------------------------------- CF to ISO100 adapters, 6 in. cross
    def adapter(axis):
        if axis == "x":
            s = tube_x(p.c6_flange_od / 2, 0, xs["ad1"] - p.c6_flange_t, xs["ad1"]) \
                .fuse(tube_x(54.0, 0, xs["gv1"] + 4 + 12, xs["ad1"] - p.c6_flange_t)) \
                .fuse(tube_x(65.0, 0, xs["gv1"] + 4, xs["gv1"] + 16))
            return s.cut(cyl(50.8, (xs["gv1"], 0, 0), (1, 0, 0), p.ad100_len + 10))
        y1 = -p.c6_c2f
        y0 = ys["ad"]
        s = tube_y(p.c6_flange_od / 2, 0, y1 - p.c6_flange_t, y1, x=xll) \
            .fuse(tube_y(54.0, 0, y0 + 12, y1 - p.c6_flange_t, x=xll)) \
            .fuse(tube_y(65.0, 0, y0, y0 + 12, x=xll))
        return s.cut(cyl(50.8, (xll, y0 - 1, 0), (0, 1, 0), p.ad100_len + 10))
    P["adapter_inner"] = part(adapter("x"), SS, SS_C, "GC09", 7, "envelope (catalog)")
    P["adapter_door"] = part(adapter("y"), SS, SS_C, "GC09", 7, "envelope (catalog)")
    cro, cri = p.c6_tube_od / 2, p.c6_tube_od / 2 - p.c6_wall
    ctr = (xll, 0.0, 0.0)
    axes = ((1, 0, 0), (0, 1, 0), (0, 0, 1))

    def at(d, s):  # point at signed distance s from the cross center along direction d
        return tuple(ctr[i] + s * d[i] for i in range(3))
    cross = None
    for d in axes:
        arm_ = cyl(cro, at(d, -p.c6_c2f), d, 2 * p.c6_c2f)
        cross = arm_ if cross is None else cross.fuse(arm_)
        for sgn in (1, -1):   # flange discs, flush with each port face
            dd = tuple(sgn * c for c in d)
            cross = cross.fuse(cyl(p.c6_flange_od / 2, at(dd, p.c6_c2f - p.c6_flange_t), dd, p.c6_flange_t))
    for d in axes:
        cross = cross.cut(cyl(cri, at(d, -p.c6_c2f - 1), d, 2 * p.c6_c2f + 2))
    P["load_lock"] = part(cross.clean(), SS, "#b8c4ce", "GC10", 7, "envelope (catalog)")
    # +z: blank with a KF40 purge/pump port; -z: zero-length reducer to KF40 for the pump line
    P["ll_top_blank"] = part(cyl(p.c6_flange_od / 2, (xll, 0, p.c6_c2f), (0, 0, 1), 22.0), SS, SS_C, "GC11", 7,
                             "envelope (catalog)")
    P["ll_pump_port"] = part(cyl(p.c6_flange_od / 2, (xll, 0, -p.c6_c2f - 22.0), (0, 0, 1), 22.0)
                             .fuse(cyl(20.0, (xll, 0, -p.c6_c2f - 22.0 - 50.0), (0, 0, 1), 50.0)), SS, SS_C, "GC11", 7,
                             "envelope (catalog)")

    # ------------------------------------------------------------- camera and backlight through the slots
    lens = get("edmund-optics", "62-932")
    cam = get("edmund-optics", "14-871")
    bl = get("edmund-optics", "73-830")
    y_edge = p.coupon / 2                                   # forest's camera-side edge (rear, +y)
    y_flange = y_edge + 347.86 + p.focus_shift              # object plane 347.86 mm in front of the C-mount flange
    lens_s = place(lens.build()[0], lens.DATUMS["cmount_flange"], at=(0, y_flange, p.slot_zc), normal=(0, 1, 0),
                   xref=(1, 0, 0))
    P["lens"] = part(lens_s, "aluminum", "#2b2b2b", "C1", 10)
    cam_s = place(cam.build()[0], cam.DATUMS["front_face"], at=(0, y_flange, p.slot_zc), normal=(0, -1, 0),
                  xref=(1, 0, 0))
    P["camera"] = part(cam_s, "aluminum", "#3d6fb6", "C2", 10)
    bl_s = bl.build()[0]
    bb = bl_s.val().BoundingBox()
    # backlight: its emitting face toward +y, 60 mm in front of the furnace chamber's front face
    blf = bl_s.rotate((0, 0, 0), (1, 0, 0), -90) if (bb.zlen < bb.ylen) else bl_s
    bb2 = blf.val().BoundingBox()
    y_front = -135.0 - 60.0
    blf = blf.translate(cq.Vector(-(bb2.xmin + bb2.xmax) / 2, y_front - bb2.ymax, p.slot_zc - (bb2.zmin + bb2.zmax) / 2))
    P["backlight"] = part(blf, "aluminum", "#1f1f1f", "C3", 10)

    # ------------------------------------------------------------- deck (one plate, 12.7 mm, on the frame)
    x_deck0 = p.x_in - 160.0
    x_deck1 = xll + p.c6_c2f + 22 + p.xarm_stroke + 300 + 40
    P["deck"] = part(box(x_deck0, x_deck1, -260, 330, p.deck_top - p.deck_t, p.deck_top), "aluminum 6061", "#c9cfd6",
                     "GC16", 1, "drawn")
    # exhaust drop from the tee's branch (KF50 to KF40 reducer and the existing exhaust line, G22 onward)
    P["exhaust_drop"] = part(cyl(20.0, (xs["tee_c"], 0, -70.104 - p.kf_gap - 60), (0, 0, 1), 60.0),
                             SS, SS_C, "G22", 6, "envelope")
    return P


def build_moving(p: Params, config: str, t: float, envelopes: bool) -> dict:
    """Sled, carrier, coupon, the arms' carriages, rods and keys, and the check envelopes."""
    P: dict = {}
    xs, ys = x_positions(p), y_positions(p)
    xll = xs["x_ll"]
    x_post_off = p.carrier_wx / 2 + p.seat_gap + p.post_l / 2        # post center relative to the carrier's center

    # ------------------------------------------------------------- transfer arms (envelopes)
    def arm(axis: str, stroke: float, rod_tip: float):
        """Mount on a 6 in. to 2.75 in. reducer; housing tube along +axis; carriage at the stroke position;
        motor at the far end. rod_tip: coordinate of the key's tip along the axis (x for 'x', y for 'y')."""
        if axis == "x":
            f0 = xll + p.c6_c2f
            red = tube_x(p.c6_flange_od / 2, 12.0, f0, f0 + 22.0)
            hous = tube_x(p.arm_tube_od / 2, p.arm_tube_od / 2 - 1.6, f0 + 22, f0 + 22 + stroke + 160)
            # the outer magnet carriage rides the housing; it sits one stroke behind the key's tip (drawn so)
            car_x = min(max(rod_tip + stroke - 60, f0 + 30), f0 + 22 + stroke + 40)
            car = tube_x(p.arm_carriage[0] / 2, p.arm_tube_od / 2 + 1, car_x, car_x + p.arm_carriage[1])
            mot = box(f0 + 22 + stroke + 160, f0 + 22 + stroke + 300, -45, 45, -45, 45)
            rod = cyl(p.rod_od / 2, (rod_tip + 30, 0, 0), (1, 0, 0), car_x + p.arm_carriage[1] / 2 - rod_tip - 30)
            key = cyl(p.key_od / 2, (rod_tip, 0, 0), (1, 0, 0), 30.0)
            return red.fuse(hous).fuse(mot), car, rod, key
        f0 = p.c6_c2f
        xe = xll + x_post_off       # the y arm sits on an eccentric 6 in. to 2.75 in. flange, over the sled's post
        red = tube_y(p.c6_flange_od / 2, 0.0, f0, f0 + 22.0, x=xll).cut(cyl(12.0, (xe, f0 - 1, 0), (0, 1, 0), 24.0))
        hous = tube_y(p.arm_tube_od / 2, p.arm_tube_od / 2 - 1.6, f0 + 22, f0 + 22 + stroke + 160, x=xe)
        car_y = min(max(rod_tip + stroke - 60, f0 + 30), f0 + 22 + stroke + 40)
        car = tube_y(p.arm_carriage[0] / 2, p.arm_tube_od / 2 + 1, car_y, car_y + p.arm_carriage[1], x=xe)
        mot = box(xe - 45, xe + 45, f0 + 22 + stroke + 160, f0 + 22 + stroke + 300, -45, 45)
        rod = cyl(p.rod_od / 2, (xe, rod_tip + 30, 0), (0, 1, 0), car_y + p.arm_carriage[1] / 2 - rod_tip - 30)
        key = cyl(p.key_od / 2, (xe, rod_tip, 0), (0, 1, 0), 30.0)
        return red.fuse(hous).fuse(mot), car, rod, key

    sx, sy = sled_pose(p, config, t)
    x_post = sx + p.carrier_wx / 2 + p.seat_gap + p.post_l
    # the x arm holds the sled while inserting; otherwise its key waits 40 mm past the y arm's line (clear of it)
    x_tip = x_post if config in ("insert", "park") else (xll + 40.0 + x_post_off)
    # the y arm holds the sled at the post's +y face while it moves; at the hand-off its key unlocks and backs off
    # key_backoff, so the robot lowers or lifts the carrier with nothing but the sled and shelf under it (the key's
    # 8 mm diameter overhangs the carrier's corner in plan view by 0.7 x 1.4 mm; robot_check_c.py found the clash);
    # otherwise the key waits 5 mm behind the post's path
    y_tip = (sy + 14.6 + p.key_backoff if config == "handoff" else
             sy + 14.6 if config in ("present", "park") else (14.6 + 5.0))
    xa = arm("x", p.xarm_stroke, x_tip)
    ya = arm("y", p.yarm_stroke, y_tip)
    P["x_arm"] = part(xa[0], SS, ENV_C, "GC12; GC13; GC14", 8, "envelope (catalog)")
    P["x_arm_carriage"] = part(xa[1], "aluminum", "#6b7a88", "GC12", 8, "envelope (catalog)")
    P["x_arm_rod"] = part(xa[2], SS, "#c7ced6", "GC12", 8, "envelope (catalog)")
    P["x_arm_key"] = part(xa[3], "alumina", "#f2efe6", "GC15", 8, "drawn")
    P["y_arm"] = part(ya[0], SS, ENV_C, "GC12; GC13; GC14", 8, "envelope (catalog)")
    P["y_arm_carriage"] = part(ya[1], "aluminum", "#6b7a88", "GC12", 8, "envelope (catalog)")
    P["y_arm_rod"] = part(ya[2], SS, "#c7ced6", "GC12", 8, "envelope (catalog)")
    P["y_arm_key"] = part(ya[3], "alumina", "#f2efe6", "GC15", 8, "drawn")

    # ------------------------------------------------------------- sled, carrier, coupon
    S = sled_solids(p)
    mv = cq.Vector(sx, sy, p.carrier_top_z)
    for k, mat, colr, bom, op in (("sled", QUARTZ, "#e8f4f8", "GC17", 0.7), ("sled_post", "alumina", "#f2efe6", "GC17", 1.0),
                                  ("carrier", QUARTZ, "#dfeff6", "G30", 0.6), ("coupon", "silicon", "#3a4a8a", "G31", 1.0)):
        P[k] = part(S[k].translate(mv), mat, colr, bom, 9, "drawn", opacity=op)

    if envelopes:
        # camera field: telecentric bundle 14.2 mm (x) by 10.6 mm (z) from the forest edge to the lens front
        z0 = p.carrier_top_z + p.pocket * 0 + 0.2           # coupon top (z = -5.8)
        y_edge = p.coupon / 2
        y_flange = y_edge + 347.86 + p.focus_shift
        P["camera_field"] = part(box(-7.1, 7.1, y_edge, y_flange - 174.86 - 1.0, z0 - 1.0, z0 + 9.6), None,
                                 "#f4a259", None, 99, "check envelope", opacity=0.25)
        P["backlight_field"] = part(box(-7.1, 7.1, -195.0 + 1.0, -y_edge, z0 - 1.0, z0 + 9.6), None,
                                    "#59a14f", None, 99, "check envelope", opacity=0.25)
        P["forest"] = part(box(-6.5 + sx, 6.5 + sx, -6.5 + sy, 6.5 + sy, z0, z0 + 3.0), None, "#1b1b1b", None, 99,
                           "check envelope")
    return P


# ----------------------------------------------------------------------------------------------------------- checks
def vol(a: cq.Shape, b: cq.Shape) -> float:
    return a.intersect(b).Volume()


def solid(P, k) -> cq.Shape:
    return P[k]["shape"].val() if isinstance(P[k]["shape"], cq.Workplane) else P[k]["shape"]


def bb_overlap(A, B, pad=0.0) -> bool:
    return not (A.xmax + pad < B.xmin or B.xmax + pad < A.xmin or A.ymax + pad < B.ymin or B.ymax + pad < A.ymin
                or A.zmax + pad < B.zmin or B.zmax + pad < A.zmin)


# parts that touch by design (seated or joined faces), excluded from interference
TOUCH = {("sled", "shelf"), ("shelf", "shelf_bracket"), ("shelf_bracket", "gate_door"), ("shelf", "gate_door"), ("sled", "carrier"), ("sled", "sled_post"), ("carrier", "coupon"), ("sled", "tube"), ("x_arm_key", "sled_post"),
         ("y_arm_key", "sled_post"), ("x_arm_rod", "x_arm_key"), ("y_arm_rod", "y_arm_key")}


def touching(a, b) -> bool:
    return (a, b) in TOUCH or (b, a) in TOUCH or a.split("_")[0:2] == b.split("_")[0:2] and a.startswith("furnace")


def interference(P: dict, tol: float = 1.0) -> list[tuple[str, str, float]]:
    keys = [k for k in P if P[k]["bom"] is not None]
    sol = {k: solid(P, k) for k in keys}
    bb = {k: sol[k].BoundingBox() for k in keys}
    hits = []
    for a, b in itertools.combinations(keys, 2):
        if touching(a, b) or not bb_overlap(bb[a], bb[b]):
            continue
        v = vol(sol[a], sol[b])
        if v > tol:
            hits.append((a, b, round(v, 1)))
    return hits


def min_dist(a: cq.Shape, b: cq.Shape) -> float:
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape
    d = BRepExtrema_DistShapeShape(a.wrapped, b.wrapped)
    d.Perform()
    return d.Value()


def check(p: Params = P0, quick: bool = False) -> list[tuple[str, bool, str]]:
    R: list[tuple[str, bool, str]] = []
    xs, ys = x_positions(p), y_positions(p)
    # 1. interference in every configuration
    for cfg, t in (("run", 1.0), ("park", 1.0), ("handoff", 1.0)):
        P = build(p, cfg, t)
        hits = interference(P)
        R.append((f"interference ({cfg})", not hits, "none" if not hits else "; ".join(f"{a}/{b} {v} mm3" for a, b, v in hits[:6])))
    # 2. transfer path clearance: sled + carrier (no runners) to every fixed part, along both moves
    fixed_skip = {"sled", "sled_post", "carrier", "coupon", "x_arm_key", "y_arm_key", "x_arm_rod", "y_arm_rod",
                  "x_arm_carriage", "y_arm_carriage", "x_arm", "y_arm", "camera_field", "backlight_field", "forest"}
    worst, worst_t = [1e9, ""], [1e9, ""]
    n = 6 if quick else 24
    P_run = build(p, "run")
    fixed = {k: solid(P_run, k) for k in P_run if k not in fixed_skip and P_run[k]["bom"] is not None
             and not k.startswith("gate_")}
    for cfg, ts in (("insert", [i / n for i in range(n + 1)]), ("present", [i / (n // 2) for i in range(n // 2 + 1)])):
        for t in ts:
            Pm = build(p, cfg, t)
            # moving envelope above the runners: carrier, coupon, post and the sled body
            S = sled_solids(p)
            sx, sy = sled_pose(p, cfg, t)
            mv = cq.Vector(sx, sy, p.carrier_top_z)
            body = S["sled"].cut(box(-100, 100, -100, 100, S["z_floor"] - 1, S["z_floor"] + p.runner_h)).translate(mv)
            for nm, sh in (("carrier", S["carrier"].translate(mv)), ("sled body", body), ("post", S["sled_post"].translate(mv))):
                B = sh.BoundingBox()
                for k, f in fixed.items():
                    if not bb_overlap(B, f.BoundingBox(), pad=p.clearance + 5):
                        continue
                    d = min_dist(sh, f)
                    w = worst_t if k in ("tube", "shelf") else worst
                    if d < w[0]:
                        w[:] = [d, f"{nm} to {k} at {cfg} t = {t:.2f}"]
    R.append(("transfer clearance inside the quartz tube and over the shelf (limit 1.5 mm)", worst_t[0] >= p.clearance_tube,
              f"{worst_t[0]:.2f} mm, {worst_t[1]}"))
    R.append(("transfer clearance to everything else (limit 3.0 mm)", worst[0] >= p.clearance, f"{worst[0]:.2f} mm, {worst[1]}"))
    # 3. the window flats leave the floor round: their chords stay above the runners' contact (no runner step), and
    #    the tube stays inside its 50 mm OD (the square section's corners did not; check 2 covers the sled's sides)
    z_chord = math.sqrt((p.tube_id / 2) ** 2 - p.win_y_in ** 2)                 # inner chord half-height
    z_runner = -math.sqrt((p.tube_id / 2) ** 2 - (p.runner_y + p.runner_w / 2) ** 2)  # outer runner edge's contact
    tb = solid(build(p, "run"), "tube").BoundingBox()
    r_env = max(abs(tb.ymin), abs(tb.ymax), abs(tb.zmin), abs(tb.zmax))
    ok3 = (-z_chord > z_runner + 1.0) and r_env <= p.tube_od / 2 + 1e-3
    R.append(("window flats leave the floor round (no runner step) and the tube inside its 50 mm OD", ok3,
              f"flats' chords at z = +-{z_chord:.1f} mm, runners touch at z = {z_runner:.1f} mm; tube envelope +-{r_env:.2f} mm"))
    # 4. camera line of sight: the telecentric field through the slots must miss every opaque part
    Pe = build(p, "run", envelopes=True)
    for fname, label in (("camera_field", "camera"), ("backlight_field", "backlight")):
        field_s = solid(Pe, fname)
        blocked = []
        for k in Pe:
            if k in ("lens", "camera", "backlight", "tube", "coupon", "carrier", "sled") or Pe[k]["bom"] is None:
                continue
            v = vol(field_s, solid(Pe, k)) if bb_overlap(field_s.BoundingBox(), solid(Pe, k).BoundingBox()) else 0.0
            if v > 0.5:
                blocked.append(f"{k} {v:.0f} mm3")
        R.append((f"{label} sees the forest band through the slot (coupon top to 9.6 mm above it)", not blocked,
                  "clear" if not blocked else "; ".join(blocked)))
    # 5. lens working distance and standoff from the furnace shell (rear chamber face at y = +135)
    y_flange = p.coupon / 2 + 347.86 + p.focus_shift
    y_lens_front = y_flange - 174.86
    stand = y_lens_front - 135.0
    R.append((f"lens front 15 mm or more outside the furnace (WD 173 mm + {p.focus_shift} mm through the window flat)", stand >= p.standoff,
              f"lens front at y = {y_lens_front:.1f} mm, {stand:.1f} mm outside the chamber's rear face"))
    # 6. O-rings 100 mm or more from the furnace end caps
    o_out = xs["cpl0"] + 15.0
    o_in = p.x_in + p.cpl_seat - 15.0
    d_out = o_out - (p.x_growth + 165.0)
    d_in = (p.x_preheat - 165.0) - o_in
    R.append(("outlet O-ring to the growth furnace (limit 100 mm)", d_out >= p.seal_rule, f"{d_out:.1f} mm"))
    R.append(("inlet O-ring to the preheat furnace (limit 100 mm)", d_in >= p.seal_rule, f"{d_in:.1f} mm"))
    # 7. the sled passes the gate valves' bores (radius of its cross-section corners about each bore's axis)
    S = sled_solids(p)
    zf = S["z_floor"] + p.carrier_top_z
    rad_x = math.hypot(p.sled_w / 2 + 0.0, zf)                     # crossing the inner gate along x
    rad_y = max(math.hypot(p.sled_l / 2, zf), math.hypot(p.carrier_wx / 2 + p.seat_gap + p.post_l, zf + 8.0))  # along y
    R.append(("sled corner inside the 4 in. inner gate's bore (3 mm margin)", rad_x + p.clearance <= p.gv4_bore / 2,
              f"{rad_x:.1f} mm of {p.gv4_bore / 2:.1f}"))
    R.append(("sled corner inside the robot door's bore (3 mm margin)", rad_y + p.clearance <= p.gv4_bore / 2,
              f"{rad_y:.1f} mm of {p.gv4_bore / 2:.1f}"))
    # 8. arm strokes reach both ends of each move
    x_off = p.carrier_wx / 2 + p.seat_gap + p.post_l / 2
    x_need = (xs["x_ll"] + 40.0 + x_off) - (p.carrier_wx / 2 + p.seat_gap + p.post_l)
    y_need = (14.6 + 5.0) - (ys["handoff"] + 14.6)
    R.append(("x arm stroke covers the load lock to the growth zone", x_need <= p.xarm_stroke,
              f"needs {x_need:.0f} mm of {p.xarm_stroke:.0f}"))
    R.append(("y arm stroke covers the load lock to the hand-off", y_need <= p.yarm_stroke,
              f"needs {y_need:.0f} mm of {p.yarm_stroke:.0f}"))
    # 9. rod sag where the sled meets the tube's end (it must climb a 1 mm fire-polished bevel) and at the hand-off
    sag_tube = rod_sag(p, xs["x_ll"] + p.c6_c2f + 22 - (p.x_out - p.sled_l / 2))
    sag_hand = rod_sag(p, p.c6_c2f + 22 - (ys["gv_front"] + p.sled_w / 2))
    R.append(("x rod sag as the sled re-enters the tube (limit 1.0 mm, the bevel)", sag_tube <= 1.0, f"{sag_tube:.2f} mm"))
    R.append(("y rod sag as the sled reaches the shelf (limit 1.0 mm, the shelf's bevel)", sag_hand <= 1.0,
              f"{sag_hand:.2f} mm (rod alone; the magnetic coupling's tilt adds to it: measure in POC-C2); at the hand-off "
              "the sled rests on the shelf, so the gripper's push goes into the shelf"))
    return R


def rod_sag(p: Params, L: float, extra_n: float = 0.0) -> float:
    """Cantilever sag (mm) of the arm's rod at length L from its support: own weight plus the sled (35 g) and any
    extra force at the tip. Rod: 304 stainless tube, rod_od x 1.0 mm wall (agent-proposed), E = 193 GPa."""
    E = 193000.0
    do, di = p.rod_od, p.rod_od - 2.0
    I = math.pi / 64 * (do ** 4 - di ** 4)
    w = math.pi / 4 * (do ** 2 - di ** 2) * 7.9e-6 * 9.81           # N/mm
    F = 0.035 * 9.81 + extra_n
    return w * L ** 4 / (8 * E * I) + F * L ** 3 / (3 * E * I)


def info(p: Params = P0) -> dict:
    xs, ys = x_positions(p), y_positions(p)
    P = build(p, "run")
    allbb = None
    for k, v in P.items():
        if v["bom"] is None:
            continue
        b = solid(P, k).BoundingBox()
        allbb = b if allbb is None else allbb.add(b)
    return dict(x_positions={k: round(v, 1) for k, v in xs.items()}, y_positions={k: round(v, 1) for k, v in ys.items()},
                module_extent_mm=dict(x=(round(allbb.xmin), round(allbb.xmax)), y=(round(allbb.ymin), round(allbb.ymax)),
                                      z=(round(allbb.zmin), round(allbb.zmax))),
                length_mm=round(allbb.xlen), depth_mm=round(allbb.ylen),
                carrier_seat_above_deck_mm=round(p.carrier_top_z - p.carrier_t - p.deck_top, 1),
                robot_handoff_seat_above_floor_mm=1059.0,
                tube_axis_above_floor_mm=round(1059.0 - (p.carrier_top_z - p.carrier_t), 1),
                deck_top_above_floor_mm=round(1059.0 - (p.carrier_top_z - p.carrier_t) + p.deck_top, 1))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=HERE / "out")
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--no-step", action="store_true")
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    R = check(P0, quick=a.quick)
    I = info(P0)
    ok = all(r[1] for r in R)
    lines = ["# Option C model checks", "", f"Generated by `model_c.py` ({time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime())}),"
             f" {time.time() - t0:.0f} s. Agent-proposed geometry; envelopes where no vendor CAD exists (FIDELITY in the code).",
             "", "| Check | Result | Detail |", "|---|---|---|"]
    lines += [f"| {n} | {'pass' if r else 'FAIL'} | {d} |" for n, r, d in R]
    lines += ["", "## Layout", "", "```json", json.dumps(I, indent=1), "```"]
    (a.out / "report_c.md").write_text("\n".join(lines) + "\n")
    (a.out / "info_c.json").write_text(json.dumps(dict(checks=[dict(name=n, ok=r, detail=d) for n, r, d in R], **I), indent=1))
    if not a.no_step:
        P = build(P0, "run")
        comp = cq.Compound.makeCompound([solid(P, k) for k in P if P[k]["bom"] is not None])
        cq.exporters.export(cq.Workplane("XY").newObject([comp]), str(a.out / "option_c_revA.step"))
    print("\n".join(lines))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
