#!/usr/bin/env python3
"""Growth module of the autonomous CNT forest instrument: parametric CadQuery model with checks.

Concept (README section 4): a hot-wall preheater (1 in. quartz tube through an MTI OTF-1200X-S split tube
furnace, cad/library/mti/OTF-1200X-S) feeds a cold-wall reaction cell (a 4.5 in. CF 6-way cross) whose
substrate sits on a radiatively heated stage (HeatWave 102746 button heater on an Accu-Glass feedthrough
flange, cad/library/heatwave-labs/102746/stage.py). The quartz tube runs on through an O-ring compression seal into the cell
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
import importlib.util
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
    cross_c2f: float = 104.775       # center to flange face, 4.125 in.: Lesker C6-0450 reconstruction 11 (the page's Dim A
                                     #   4.12 in. rounds it); check() compares it with the library part
    cf45_od: float = 114.3           # 4.5 in. CF flange OD (CF standard)
    cf45_t: float = 17.272           # 0.68 in.: Lesker F0450X000N blank and RF450X275 reducer pages, 2026-12-09
    cf275_od: float = 69.85          # 2.75 in. CF flange OD (CF standard)
    cf275_t: float = 12.7            # 0.50 in. (CF standard)
    cf275_tube_od: float = 38.1      # 1.5 in. tube (CF standard)
    # --- stage: HeatWave 102746-01 button heater on its stem clamp, posts and Accu-Glass 100800 flange (fidelity
    #     task 9, cad/library/heatwave-labs/102746/stage.py, built in this model's frame from its own drawing)
    z_platen: float = -12.0          # heating surface, below the cell center so the forest sits on the viewport axis
                                     #   (agent-proposed; stage.py StageParams.z_face uses the same number)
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
    # --- preheater: MTI OTF-1200X-S split tube furnace and MTI TQ25D1000 quartz tube (fidelity task 8, library
    #     parts cad/library/mti/: tube axis 282.8 mm above the feet, 50 mm end-cap bore, 26 mm liner channel)
    tube_od: float = 25.0            # MTI TQ25D1000 quartz tube, 25 OD x 20.5 ID x 1000 mm (MTI page, 2026-12-09)
    tube_id: float = 20.5            # MTI TQ25D1000
    tube_len: float = 750.0          # cut from the 1000 mm tube by a glass shop (agent-proposed)
    tube_gap_to_carrier: float = 10.0  # tube outlet to the carrier's upstream edge (agent-proposed, POC-301 variable)
    furnace_open_deg: float = 0.0    # lid angle (0 closed; MTI's lid opens to 90 deg about its rear hinge)
    seal_len: float = 45.0           # O-ring compression seal for the tube (Ultra-Torr class, agent-proposed)
    seal_od: float = 44.0
    seal_bore_clear: float = 0.25    # radial, tube to seal bore (agent-proposed)
    furnace_to_seal: float = 100.0   # cool length of tube from the furnace's cell-side end cap to the O-ring (agent-proposed rule)
    # --- front: gate valve, 4.5 in. CF (vendor drawing needed)
    gv_adapter_len: float = 109.601  # 4.5 in. CF to ISO63-K full nipple, 4.315 in.: Lesker F0450XQF63 reconstruction 11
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
    exh_adapter_len: float = 49.657  # 4.5 in. CF to KF40, 1.955 in.: Lesker F0450XQF40 reconstruction 11 (inlet adapter too)
    tee_len: float = 130.0           # KF40 tee, Dim A 2.56 in. center to face: Lesker QF40-150-T, 2026-12-09
    pump_l: float = 357.91           # Agilent IDP-3, L x W x H to the NW16 face: drawing S5215 as measured in reconstruction 17
    pump_w: float = 139.70           #   (cad/library/agilent/IDP3B01: L, W, H; the data sheet rounds them to 358 x 140 x 181)
    pump_h: float = 181.12
    nipple_len: float = 125.197      # 2.75 in. CF full nipple, 4.929 in. face to face: Lesker FN-0275 reconstruction 11
    probe_hole_d: float = 12.0       # placeholder hole in the top blank (mechanical task replaces it)
    # --- bench
    z_deck: float = -300.0           # deck top: the MTI furnace's tube axis is 282.8 mm above its feet, so the deck sits
                                     #   300 mm under the cell center (12.7 mm platform + 4.5 mm shims under the feet);
                                     #   was -260 with the concept furnace (integration pass, 2026-12-10)
    deck_t: float = 12.7             # 1/2 in. aluminum plate
    deck_x0: float = -1050.0
    deck_x1: float = 420.0           # round 2: room for the 130 mm KF40 tee and the exhaust drop
    deck_y: float = 300.0            # deck from -300 to +300
    leg_h: float = 710.0             # 40 mm shorter with the lower deck, so the cell center stays about 1.02 m up
                                     #   (the robot's hand-off height, IF-03) and the floor and shelf do not move
    shelf_z: float = -900.0
    # --- checks (agent-proposed limits, each with its reason in README section 7)
    min_load_clearance: float = 3.0  # fork and carrier to anything fixed while loading (mobile-base placement error)
    min_tube_to_carrier: float = 5.0
    min_seal_from_furnace: float = 80.0   # Viton O-ring kept in the cool part of the tube
    min_glass_from_heater: float = 50.0
    furnace_shim_range: tuple = (0.0, 9.0)  # shims under the furnace feet: the axis can be set +-4.5 mm (DEC, task 8)
    min_gate_from_heater: float = 60.0
    min_insert_clearance: float = 3.0     # heater body to the cross bore while it goes in


# g/cm^3 for the mass table
DENSITY = {"fused quartz": 2.2, "stainless 304": 8.0, "silicon": 2.33, "aluminum 6061": 2.70,
           "copper": 8.96, "molybdenum": 10.2, "brass": 8.5, "PVC, clear": 1.25}
TRANSPARENT = {"preheat_tube", "viewport_glass", "carrier"}
LIB = Path(__file__).resolve().parents[3] / "cad" / "library"
# stage parts (stage.py names) -> (this model's name, growth BOM line); stage.py's own BOM tags map to G11 and G12 rows
STAGE_PARTS = {
    "heater_body": ("heater_body", "G11"), "heater_element": ("heater_element", "G11"),
    "heater_leads": ("heater_leads", "G11"),
    "tc_insulator": ("heater_tc", "G11a"), "tc_wires": ("heater_tc_wires", "G11a"), "tc_extension": ("heater_tc_extension", "G11a"),
    "inline_connectors": ("heater_inline_connectors", "G11b"), "beads": ("heater_beads", "G11c"),
    "stem_clamp_px": ("stage_clamp_px", "G12m"), "stem_clamp_mx": ("stage_clamp_mx", "G12m"),
    "screws_4_40": ("stage_screws", "G12h; G12i"), "post_studs": ("stage_post_studs", "G12j"),
    "mount_plate": ("stage_plate", "G12l"), "shield_lower": ("stage_shield_lower", "G12o"),
    "shield_upper": ("stage_shield_upper", "G12o"), "posts": ("stage_posts", "G12k"),
    "stage_flange": ("stage_flange", "G12"), "feedthrough_pins": ("stage_feedthrough_pins", "G12"),
    "uhv_connector": ("stage_connector", "G12a"), "contacts": ("stage_contacts", "G12b; G12c; G12d"),
    "power_wires": ("heater_power_wires", "G12n"),
}
# stage.py check(): designed contacts between its parts (stage.py names)
STAGE_CONTACTS = [
    ("heater_leads", "inline_connectors"), ("power_wires", "inline_connectors"), ("tc_insulator", "tc_wires"),
    ("tc_wires", "tc_extension"), ("power_wires", "beads"), ("tc_extension", "beads"), ("power_wires", "contacts"),
    ("tc_extension", "contacts"), ("stage_flange", "contacts"), ("feedthrough_pins", "contacts"),
    ("stage_flange", "uhv_connector"), ("posts", "post_studs"), ("stage_flange", "post_studs"),
    ("screws_4_40", "stem_clamp_px"), ("screws_4_40", "stem_clamp_mx"), ("screws_4_40", "posts"),
    ("heater_element", "heater_body"),
]
HEATER = "heater_body"           # the button the carrier rests on (was the concept 'heater')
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


def load_lib(rel: str, key: str):
    """A library module (cad/library/<vendor>/<part>/<file>.py), loaded once by path."""
    if key not in sys.modules:
        spec = importlib.util.spec_from_file_location(key, LIB / rel)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[key] = mod
        spec.loader.exec_module(mod)
    return sys.modules[key]


_STAGE: dict = {}
_FURNACE: dict = {}


def stage_parts() -> dict:
    """HeatWave stage in this model's frame (reconstructions only, so committed renders carry no vendor file)."""
    if not _STAGE:
        _STAGE.update(load_lib("heatwave-labs/102746/stage.py", "growth_lib_hw_stage").build(source="drawing"))
    return _STAGE


def furnace_parts(open_deg: float = 0.0) -> dict:
    """MTI OTF-1200X-S parts in the furnace's own frame (origin on the tube axis at the heated-zone center)."""
    if open_deg not in _FURNACE:
        _FURNACE[open_deg] = load_lib("mti/OTF-1200X-S/build.py", "growth_lib_mti_furnace").build_parts(open_deg)
    return _FURNACE[open_deg]


def furnace_x(p: "Params", x_seal0: float) -> float:
    """Heated-zone center: the cell-side end-cap face sits furnace_to_seal short of the O-ring coupling."""
    D = load_lib("mti/OTF-1200X-S/build.py", "growth_lib_mti_furnace").DATUMS
    return x_seal0 - p.furnace_to_seal - D["tube_port_right"]["point"][0]


def load_group(name: str):
    """groups/<name>.py, loaded by path so the model imports the same way from every caller."""
    path = Path(__file__).resolve().parent / "groups" / f"{name}.py"
    key = f"growth_cad_group_{name}"
    if key not in sys.modules:
        spec = importlib.util.spec_from_file_location(key, path)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[key] = mod
        spec.loader.exec_module(mod)
    return sys.modules[key]


def build(p: Params = Params(), envelopes: bool = False, config: str = "run", load_t: float = 1.0,
          hose: str = "envelope") -> dict:
    """config: 'run' (gate shut, carrier on the stage), 'load' (gate open, fork carrying the carrier at
    fraction load_t of its path: 0 = outside, 1 = set down). Hardware only unless envelopes=True.
    hose: the exhaust bellows (MH-QF-B24) as its check envelope ('envelope', the default, for checks and assembly
    replays: a Boolean with its 103 convolutions takes about 55 s) or with every convolution ('full', for the STEP
    export and the renders)."""
    P = {}
    ro, ri = p.cross_tube_od / 2, p.cross_tube_od / 2 - p.cross_wall
    c, ft = p.cross_c2f, p.cf45_t
    R45 = p.cf45_od / 2

    # ---------------------------------------------------------------- reaction cell (fidelity task 1)
    # groups/cell.py: cross, port hardware, inlet adapter and tube seal, gate valve, viewport, top stack, coil.
    # stage_joint: the HeatWave stage's Accu-Glass 100800 flange (below) carries the CF bolt holes for the -Z joint
    cell, cell_info = load_group("cell").build(p, config, stage_joint=True)
    P.update(cell)

    # ---------------------------------------------------------------- stage on the bottom flange (fidelity task 9)
    # HeatWave 102746-01 on a groove clamp, plate, Mo shields and posts on the Accu-Glass 100800 feedthrough flange,
    # with the 100970 in-vacuum connector, its contacts and the wiring; the flange face meets the cross at z = -c
    for n, d in stage_parts().items():
        name, bom = STAGE_PARTS[n]
        P[name] = dict(shape=d["shape"], material=d["material"], color=d["color"], opacity=d.get("opacity", 1.0),
                       bom=bom, step=6, explode=(0, 0, -260))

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

    # ---------------------------------------------------------------- preheater: tube, seal, furnace (fidelity task 8)
    x_tube_end = -hx - p.tube_gap_to_carrier
    x_tube_start = x_tube_end - p.tube_len
    tro, tri = p.tube_od / 2, p.tube_id / 2
    tq = load_lib("mti/TQ25D1000/build.py", "growth_lib_mti_tube")
    tube = tq.shape(length=p.tube_len, od=p.tube_od, id_=p.tube_id).val().translate(cq.Vector(x_tube_start, 0, 0))
    P["preheat_tube"] = part(tube, "fused quartz", "#cfe8f3", "G2", 8, explode=(-700, 0, 0), opacity=0.35)

    x_seal0 = cell_info["x_seal0"]               # where the tube enters the O-ring coupling (groups/cell.py)

    # MTI's frame: origin on the tube axis at the heated-zone center, +X along the tube, +Y front (control panel) to
    # rear (hinges), +Z up, so it drops in with a translation: control panel toward the robot side (-Y), lid hinged
    # at the back, its terminal box and conduit on the cell side. The feet stand on shims on the riser (groups/frame.py).
    xf = furnace_x(p, x_seal0)
    groups = {"furnace": ("base",), "furnace_chamber": ("chamber_body",), "furnace_lid": ("lid",)}
    colors = {"furnace": "#ddd2b4", "furnace_chamber": "#5f8fc4", "furnace_lid": "#d6cba9"}
    fparts = furnace_parts(p.furnace_open_deg)
    for name, grp in groups.items():
        sol = [v["shape"].val() for v in fparts.values() if v["group"] in grp]
        comp = cq.Compound.makeCompound(sol).translate(cq.Vector(xf, 0, 0))
        P[name] = part(comp, None, colors[name], "G1", 7, explode=(0, 0, 420 + (60 if name == "furnace_lid" else 0)))

    # upstream inlet cap (KF-25 compression adapter and tee): the tube end seats 15 mm deep
    cap = cyl(22.0, (x_tube_start - 60, 0, 0), (1, 0, 0), 75).cut(
        cyl(tro + p.seal_bore_clear, (x_tube_start, 0, 0), (1, 0, 0), 15.1))
    P["inlet_cap"] = part(cap, "stainless 304", "#8fa0ae", "G15", 9, explode=(-200, 0, 0))

    # ---------------------------------------------------------------- exhaust and vacuum (fidelity task 1)
    # groups/exhaust.py: adapter, KF40 6-way, gauge, hygrometer, vent branch, angle valve, bellows, pump
    exhaust, exhaust_info = load_group("exhaust").build(p, cell_info, hose=hose)
    P.update(exhaust)

    # ---------------------------------------------------------------- bench and controls (fidelity task 3)
    P.update(load_group("frame").build(p, P, part, exhaust_info))   # groups/frame.py: frame, plates, stands, riser
    P.update(load_group("controls").build(p, P, part))    # groups/controls.py: enclosure, DIN rail, supplies
    P.update(load_group("gas").build(p, P, part))         # groups/gas.py: gas panel, run/vent block, feed (task 2)
    P.update(load_group("water").build(p, P, part))       # groups/water.py: chiller, hoses, flow switch (v4 note 2:15)

    if envelopes:
        zf0 = zs0 + p.sub_t
        fy = 4.0
        P["forest"] = part(box(-p.forest_w / 2, p.forest_w / 2, fy - p.forest_w / 2, fy + p.forest_w / 2, zf0,
                               zf0 + p.forest_h).translate(mv), None, "#1b1b1b", None, 99)
        P["camera_envelope"] = part(cyl(35, (0, c + ft + 40, 0), (0, 1, 0), 180), None, "#f4a259", None, 99)
        z_top = zf0 + p.forest_h
        zb0 = cell_info["z_top_blank"] - p.cf275_t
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
    allowed = {frozenset(x) for x in [("carrier", HEATER), ("forest", "substrate"), ("probe_envelope", "top_blank")]}
    # designed contacts inside the HeatWave stage, as stage.py's own check lists them (wires in their bores, crimps,
    # threaded joints drawn at major diameter), under this model's names
    allowed |= {frozenset(STAGE_PARTS[n][0] for n in x) for x in STAGE_CONTACTS}
    # bounded: the Accu-Glass flange's knife edge (tip 0.55 mm below its face, stage.py from the STEP section) bites
    # into the uncrushed 2.0 mm GA-0450 gasket drawn in hw_stage; that is the seal, about 90 mm3, not a clash.
    # A misplaced bolt or a flange in the wrong place gives thousands of mm3 and still fails.
    bounded = {frozenset(("hw_stage", "stage_flange")): 150.0}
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
        if v > bounded.get(frozenset((a, b)), 1e-3):
            overl.append(f"{a}/{b} {v:.2f} mm3")
    R.append(("interference, run configuration (all pairs)", not overl,
              f"{len(names) * (len(names) - 1) // 2} pairs; " + ("no overlap" if not overl else "; ".join(overl))))

    # robot load path: fork, carrier and substrate through the open gate valve
    worst, worst_at = 1e9, None
    fixed = ["cell_cross", "gate_adapter", "gate_valve", "gate_valve_gate", HEATER, "heater_tc", "stage_clamp_px",
             "stage_clamp_mx", "stage_shield_upper", "stage_screws", "viewport_flange", "viewport_glass",
             "preheat_tube", "inlet_adapter", "top_reducer", "stage_flange", "cooling_coil"]
    hits = []
    for i in range(0, 41):
        t = i / 40
        q = build(p, envelopes=True, config="load", load_t=t)
        movers = ["fork_envelope", "carrier", "substrate"]
        for m in movers:
            for f in fixed:
                if t >= 0.85 and frozenset((m, f)) == frozenset(("carrier", HEATER)):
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
    # the hot body is the chamber (shells, liner, end caps); the terminal box and conduit beside it stay cool
    hot = [v["shape"].val() for k, v in furnace_parts(0.0).items()
           if k.startswith(("endcap_", "shell_", "liner_", "split_plates_"))]
    xf = furnace_x(p, load_group("cell").build(p, "run")[1]["x_seal0"])
    hot = W(cq.Compound.makeCompound(hot).translate(cq.Vector(xf, 0, 0)))
    d = dist(hot, parts["tube_seal"]["shape"])
    R.append(("tube O-ring seal kept out of the hot zone", d >= p.min_seal_from_furnace,
              f"{d:.1f} mm from the furnace's end cap; limit {p.min_seal_from_furnace} mm"))
    v = sum(vol(parts["preheat_tube"]["shape"].intersect(parts[n]["shape"])) for n in ("furnace_chamber", "furnace_lid"))
    ch = load_lib("mti/OTF-1200X-S/build.py", "growth_lib_mti_furnace").DATUMS["tube_port_right"]["liner_channel_d"]
    R.append(("quartz tube runs through the furnace's liner channel and end-cap bores", v < 1e-3,
              f"tube {p.tube_od} mm OD (MTI: +-0.5 mm) in the {ch} mm liner channel; overlap {v:.3f} mm3"))
    d = dist(parts[HEATER]["shape"], parts["viewport_glass"]["shape"])
    R.append(("viewport glass distance from the heater", d >= p.min_glass_from_heater,
              f"{d:.1f} mm; limit {p.min_glass_from_heater} mm"))
    d = dist(parts[HEATER]["shape"], parts["gate_valve_gate"]["shape"])
    R.append(("gate seal distance from the heater", d >= p.min_gate_from_heater,
              f"{d:.1f} mm; limit {p.min_gate_from_heater} mm"))
    # the stage goes in from below: everything above the flange face must pass the cross's bore
    r_max = 0.0
    for name, _ in STAGE_PARTS.values():
        if name in ("stage_flange", "stage_feedthrough_pins"):
            continue
        for vx in parts[name]["shape"].vertices().vals():
            if vx.Z > -p.cross_c2f + 0.01:
                r_max = max(r_max, math.hypot(vx.X, vx.Y))
    rad = (p.cross_tube_od / 2 - p.cross_wall) - r_max
    R.append(("stage passes the cross bore", rad >= p.min_insert_clearance,
              f"{rad:.1f} mm radial (widest {2 * r_max:.1f} mm); limit {p.min_insert_clearance} mm"))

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
    R += load_group("frame").check(p, parts)              # groups/frame.py: screw reach, cut lengths
    R += reconstruction_checks(p, parts)
    return R


def _hits(parts: dict, solid, skip=()) -> list[str]:
    """Parts (not in skip) that a solid overlaps by more than 1e-3 mm3, with the volume."""
    if hasattr(solid, "vals"):                            # a Workplane may hold several solids: check them all
        objs = [o for o in solid.vals() if isinstance(o, cq.Shape)]
        sol = objs[0] if len(objs) == 1 else cq.Compound.makeCompound(objs)
    else:
        sol = solid
    bb = sol.BoundingBox()
    out = []
    for n, d in parts.items():
        if n in skip:
            continue
        b = d["shape"].val().BoundingBox()
        if (b.xmax < bb.xmin or bb.xmax < b.xmin or b.ymax < bb.ymin or bb.ymax < b.ymin
                or b.zmax < bb.zmin or bb.zmax < b.zmin):
            continue
        v = vol(W(sol).intersect(d["shape"]))
        if v > 1e-3:
            out.append(f"{n} ({v:.1f} mm3)")
    return out


def reconstruction_checks(p: Params, parts: dict) -> list[tuple[str, bool, str]]:
    """What the PR 40 reconstructions ask of this model: its Params agree with the library parts it places, the
    bellows bends no tighter than its limit, and the room each part's cables, plugs and hose need is free."""
    R = []
    cell = load_group("cell")
    get = cell.get
    kjl = "kurt-j-lesker"
    stage = load_lib("heatwave-labs/102746/stage.py", "growth_lib_hw_stage").S
    pump = get("agilent", "IDP3B01")
    pairs = [("cross_c2f", p.cross_c2f, get(kjl, "C6-0450").C), ("gv_adapter_len", p.gv_adapter_len, get(kjl, "F0450XQF63").A),
             ("exh_adapter_len", p.exh_adapter_len, get(kjl, "F0450XQF40").A), ("nipple_len", p.nipple_len, get(kjl, "FN-0275").L),
             ("pump_l", p.pump_l, pump.L), ("pump_w", p.pump_w, pump.W), ("pump_h", p.pump_h, pump.H),
             ("stage.py z_flange", -stage.z_flange, p.cross_c2f), ("stage.py z_face", stage.z_face, p.z_platen)]
    off = [f"{n} {a:g} vs {b:g}" for n, a, b in pairs if abs(a - b) > 1e-3]
    R.append(("Params agree with the library parts (cross, adapters, nipple, pump, stage frame)", not off,
              f"{len(pairs)} numbers agree" if not off else "; ".join(off)))

    cell_info = cell.build(p, "run")[1]
    ex_info = load_group("exhaust").build(p, cell_info)[1]
    b = ex_info["bellows"]
    ok = b["min_bend_r"] >= b["limit"] and abs(b["length"] - b["rated"]) <= 0.5
    R.append(("exhaust bellows: route as long as the hose, no bend tighter than MH-QF-B24's single static bend", ok,
              f"tightest centerline radius {b['min_bend_r']} mm, limit {b['limit']} (Leybold DN25 rule; "
              f"{b['limit_repeated']} for repeated flexing); {b['length']} mm along the route for the {b['rated']} mm "
              f"hose (neither stretched nor compressed), bow {b['bow_mm']} mm, drop {b['drop']}, offset {b['offset']}"))

    def column(point, normal, length, d):
        return cq.Solid.makeCylinder(d / 2, length, cq.Vector(*point), cq.Vector(*normal))

    e = ex_info["pump_exhaust"]
    h = _hits(parts, column(e["point"], e["normal"], 80.0, 16.0), skip={"pump"})
    R.append(("pump exhaust: 80 mm in front of the hose barb free for its hose (16 mm)", not h,
              f"barb tip at ({e['point'][0]:.1f}, {e['point'][1]:.1f}, {e['point'][2]:.1f}) pointing "
              f"({e['normal'][0]:.0f}, {e['normal'][1]:.0f}, {e['normal'][2]:.0f}); " + ("clear" if not h else ", ".join(h))))
    g = ex_info["gauge_connector"]
    h = _hits(parts, column(g["point"], g["normal"], g["room"], 30.0), skip={"pressure_gauge"})
    R.append(("convection gauge DE-9P: 45 mm in front of it free for the plug (30 mm)", not h, "clear" if not h else ", ".join(h)))
    h = _hits(parts, cell_info["gate_valve_connectors"], skip={"gate_valve", "gate_valve_gate"})
    R.append(("gate valve position-switch cables and plugs (AGV0250PVIF part='connectors') clear", not h,
              "clear" if not h else ", ".join(h)))
    R += load_group("gas").room_checks(p, parts)         # MFC DB-9 and -CM-2 switch room (groups/gas.py)
    R += load_group("controls").check(p, parts)          # heater supply keep-out (groups/controls.py)
    R += cell.planted_faults(p)                          # the joint checks can fail (groups/cell.py)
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
        m = d.get("mass_g") or (v * rho if rho else None)      # a part's stated mass (e.g. Alicat's 544 g) wins
        L.append(f"| {n} | {d['material'] or 'envelope'} | {v:.1f} | {f'{m:.0f}' if m else 'not modeled'} | "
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
    hw = build(p, hose="full")      # the exported STEP, parts list and mass table carry the real bellows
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
