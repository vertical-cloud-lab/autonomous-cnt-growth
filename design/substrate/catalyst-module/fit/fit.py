#!/usr/bin/env python3
"""Does the robot-loaded e-beam catalyst evaporator fit beside option C's growth module in the lab room?

Plan-view fit (issue 84, call of 2026-12-28). Sterling's leaning arrangement: a separate evaporator module that the
mobile robot (MiR250 + UR12e + Hand-E, ping A's cell) serves, carrying coupons through room air between the
evaporator's load lock and option C's growth module (the hot-wall tube, DEC-340).

What this script does, with nothing in the lab-layout task's files changed:

- takes the lab plan's rules, products and robot-motion code from design/lab-layout/layout.py and its 31 plan-view
  rules from check_layout.py (imported, not copied);
- replaces ping A's 1.8 x 0.75 m growth enclosure with option C's module as modeled (3,130 x 1,251 mm behind its face
  plus the 150 mm hand-off shelf; design/growth/options/cad/out/info_c.json), face and shelf toward the robot lane;
- adds the evaporator as modeled (design/substrate/cad/model.py, read through CadQuery and cached in
  out/evap_parts.json): frame, both 10 in. crosses, turbo, gate valve, load lock and the transfer arm's 1,119 mm air
  side, plus its 19 in. rack (Telemark ST-6 supply, sweep, controllers) and chiller as boxes, and a robot dock with
  its VL-marker beside the load lock;
- adds the robot's trips to and from the evaporator and five rules the evaporator brings (its own VL-marker zone, the
  HV keep-out, the rack's service space, the chiller's air space, the HV cable's reach);
- searches for the smallest room one side at a time, as check_layout.py --search does.

    CNT_VENDOR_CAD=off python design/substrate/catalyst-module/fit/fit.py           # check, search, write out/
    CNT_VENDOR_CAD=off python design/substrate/catalyst-module/fit/fit.py --quick   # check only, nothing written

(Python 3.12 with CadQuery, shapely and matplotlib; the cad-and-visualization skill sets it up.)

Frame: the lab plan's (x east, y north, origin at the room's south-west inside corner), millimeters.
Every design choice made here is marked agent-proposed; every number without a source is marked an assumption.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
import sys
import time
from pathlib import Path

from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = HERE / "out"
sys.path.insert(0, str(ROOT / "design" / "lab-layout"))
import check_layout as CL  # noqa: E402
import layout as LY  # noqa: E402
from layout import CHARGER_GAP, CHG, PRODUCTS, ROBOT, Fixture, Plan, R, marker_poly, rect  # noqa: E402

# ---------------------------------------------------------------------------------------------------------------
# Option C's module (design/growth/options/cad/model_c.py, info_c.json): frame x along the gas flow, -y toward the
# robot, the face plane at y = -345, the shelf 150 mm out of it (x_ll +-60, its bracket +-70), the hand-off seat
# 1,059 mm above the floor
# ---------------------------------------------------------------------------------------------------------------
INFO_C_PATH = ROOT / "design" / "growth" / "options" / "cad" / "out" / "info_c.json"
INFO_C = json.loads(INFO_C_PATH.read_text())
C_X0, C_X1 = INFO_C["module_extent_mm"]["x"]
C_Y0, C_Y1 = INFO_C["module_extent_mm"]["y"]
C_XLL = INFO_C["x_positions"]["x_ll"]
C_FACE = INFO_C["y_positions"]["face"]
C_BEHIND = C_Y1 - C_FACE            # 1,251 mm from the face plane to the y arm's motor
C_SHELF = C_FACE - C_Y0             # 150 mm: the shelf out of the face
C_SHELF_HALF = 70.0                 # model_c.py: shelf_bracket at x_ll +-70 (the shelf itself +-60)

# ---------------------------------------------------------------------------------------------------------------
# Evaporator (design/substrate/cad/model.py): x along the tray's travel (+x toward the load lock and the transfer
# arm), z up, origin at the process cross's center, 1,000 mm above the floor. Plan boxes are read from the CAD.
# ---------------------------------------------------------------------------------------------------------------
EVAP_MODEL = ROOT / "design" / "substrate" / "cad" / "model.py"
POST = 40.0         # agent-proposed: the T-slot frame (BOM SB53) stands 40 mm outside the hardware it carries
TC400 = 118.0       # Pfeiffer HiPace 300 manual via design/substrate/research/evaporator_parts_notes.md: the TC 400
                    # drive reaches 118 mm from the pump's axis (the CAD draws only the pump's housing)
ARM_SUPPORT = 60.0  # agent-proposed: a post under the transfer arm's motor end, 120 mm wide
RACK = dict(w=600.0, d=800.0, h=900.0, mass_kg=150.0,
            src="agent-proposed: 19 in. rack cabinet, 600 W x 800 D x about 900 H (16U) on the floor, holding the "
                "Telemark ST-6 HV supply (5U, 482.6 x 598.9 mm deep, 25.4 kg) and its 1U controller (ST manual "
                "sec. 2.2, design/substrate/research/ebeam_source_raw.md), the 2U Digital Sweep, the OmniControl "
                "turbo supply, the gauge and QCM units and the interlock box (BOM SB17, SB18, SB35, SB41, SB28, "
                "SB54); mass an assumption (rack about 60 kg plus about 40 kg of units plus margin)")
RACK_FRONT = (914.0, "agent-proposed by analogy to NEC 110.26(A)(1): 36 in. clear in front of the 208 V three-phase "
                     "supply for service while energized (BYU Facilities to confirm whether 110.26 applies)")
CHILLER = dict(w=559.0, d=838.0, h=838.0, mass_kg=80.0,
               src="PolyScience DuraChill CA03A1P1-41AA1N (BOM SB45): 22 W x 33 D x 33 H in. as TEquipment lists it "
                   "(read 2026-12-29; possibly the shipping size, to confirm on PolyScience's sheet); 120 V; mass an "
                   "assumption")
CHILLER_AIR = (305.0, "assumption: 12 in. clear at the chiller's air inlet and outlet (front and back) until the "
                      "DuraChill manual is read")
HV_CABLE = (4572.0, "Telemark cable kit 122-5104-1: HV output and filament cables 15 ft (4.57 m) each "
                    "(ebeam_source_raw.md section 3.1; whether the kit ships with the ST-6 is not confirmed)")
HV_ZONE = (500.0, "agent-proposed: HV keep-out 500 mm around the evaporator's hardware (gun, HV feedthroughs and "
                  "their cable entry under the source cross), where the robot goes only to dock at the evaporator, "
                  "which the interlock allows only with HV off (RISK-201; design/substrate/README.md section 5: the "
                  "robot is kept out while HV is on). The rack is a closed supply; its output cable runs in a "
                  "covered tray along the wall to the frame")
EVAP_DOCK_GAP = (500.0, "MiR250 Specifications via layout.py R['vl_wall_left']: the docking axis 500 mm from the "
                        "station face, as at the hotel")


def evap_parts(refresh: bool = False) -> dict:
    """Plan and height boxes of every evaporator part in its own frame, read from the CAD (cached with its sha256)."""
    cache = OUT / "evap_parts.json"
    sha = hashlib.sha256(EVAP_MODEL.read_bytes()).hexdigest()
    if cache.exists() and not refresh:
        d = json.loads(cache.read_text())
        if d.get("model_sha256") == sha:
            return d
    spec = importlib.util.spec_from_file_location("evap_model", EVAP_MODEL)
    M = importlib.util.module_from_spec(spec)
    sys.modules["evap_model"] = M
    spec.loader.exec_module(M)
    load, over = M.tray_positions()
    parts = M.build(tray_x=load, lid_open=True, gate_open=False)
    bb, vol, mat = {}, {}, {}
    for k, v in parts.items():
        s = v["shape"]
        sv = s.val() if hasattr(s, "val") else s
        b = sv.BoundingBox()
        bb[k] = [round(b.xmin, 2), round(b.xmax, 2), round(b.ymin, 2), round(b.ymax, 2), round(b.zmin, 2),
                 round(b.zmax, 2)]
        vol[k] = round(sum(x.Volume() for x in s.vals()) if hasattr(s, "vals") else sv.Volume(), 1)
        mat[k] = v["material"]
    V = M.V
    pockets = [round(load + (k - (V["n_pockets"] - 1) / 2) * V["pitch"], 2) for k in range(V["n_pockets"])]
    d = dict(model="design/substrate/cad/model.py", model_sha256=sha,
             config="loading: tray at its load position in the load lock, lid open, gate valve shut",
             frame="x along the tray's travel (+x toward the load lock), z up, origin at the process cross's center",
             z_center_above_floor=V["z_center"], tray_load_x=round(load, 2), pocket_x=pockets,
             carrier_bottom_z=round(V["tray_z"] - 0.8, 2), carrier=[V["dc_l"], V["dc_w"], V["dc_t"]],
             pitch=V["pitch"], n_pockets=V["n_pockets"], arm_stroke=V["arm_stroke"],
             arm_body_len=V["arm_body_len"], parts=bb, volume_mm3=vol, material=mat, density_g_cm3=M.DENSITY)
    OUT.mkdir(exist_ok=True)
    cache.write_text(json.dumps(d, indent=1))
    return d


def evap_local(E: dict, turbo_side: str = "robot") -> dict:
    """The evaporator's plan footprint in its own frame (robot on its -y side): hardware (frame, crosses, turbo, gate
    valve, load lock, transfer arm) as one polygon, the robot-side face line, and the points that matter."""
    b = E["parts"]
    x_min = b["ext_blank"][0]
    x_cross1 = b["gv_reducer"][1]
    y_back = max(b["src_viewport"][3], b["view_flange"][3], b["src_port_py"][3])
    y_cross = -min(b["src_port_ny"][2], b["turbo_reducer"][2])
    y_ll = max(-b["load_lock"][2], b["gate_valve"][3], b["load_lock"][3])
    x_ll1 = b["load_lock"][1]
    arm = b["transfer_arm"]
    tb = b["turbo"]
    frame_a = box(x_min - POST, -y_cross - POST, x_cross1 + POST, y_back + POST)       # both crosses
    frame_b = box(x_cross1 + POST, -y_ll - POST, x_ll1 + POST, y_back + POST)          # gate valve and load lock
    if turbo_side == "robot":           # as drawn: the turbo on the process cross's -y port, toward the robot
        turbo = box(-TC400, tb[2], TC400, tb[3])
    else:                               # agent-proposed swap: turbo on the +y port (back), view flange on -y
        turbo = box(-TC400, -tb[3], TC400, -tb[2])
    tarm = box(arm[0], -ARM_SUPPORT, arm[1], ARM_SUPPORT)
    hw = unary_union([frame_a, frame_b, turbo, tarm])
    gun_ft = b["src_feedthroughs"]
    return dict(hardware=hw, face=-y_ll - POST, back=hw.bounds[3], x_min=hw.bounds[0], x_max=hw.bounds[2],
                feedthrough=((gun_ft[0] + gun_ft[1]) / 2, 0.0, E["z_center_above_floor"] + gun_ft[4]),
                parts=dict(frame_crosses=frame_a.bounds, frame_loadlock=frame_b.bounds, turbo=turbo.bounds,
                           transfer_arm=tarm.bounds))


def to_world(geom, X0, Y0, wall):
    """Evaporator frame -> world: north wall (robot heads east, +x_e = east), south wall (rotated 180 deg)."""
    from shapely import affinity
    g = geom if wall == "N" else affinity.rotate(geom, 180.0, origin=(0, 0))
    return affinity.translate(g, X0, Y0)


# ---------------------------------------------------------------------------------------------------------------
# The plan
# ---------------------------------------------------------------------------------------------------------------
FIT_DEFAULTS = dict(LY.DEFAULTS)
FIT_DEFAULTS.update(
    xg=3250.0,          # option C's hand-off (shelf) x
    c_mirror=False,     # False: C as drawn (gas flows east); True: built mirror-image (gas flows west)
    c_margin=0.0,       # enclosure wall beyond C's hardware at the sides and the back (0: info_c.json's box)
    c_rear_gap=0.0,     # C's back to the north wall
    gas_x=None,         # gas cabinet's west edge (None: 45 mm east of C and of C's VL-marker, as layout.py does)
    cons=None,          # consumables cabinet (x0, y0, x1, y1); None: the north-east corner, as layout.py
    bin_x=None,         # waste bin's west edge; None: 60 mm east of bench S1
    bin=None,           # waste bin (x0, y0, x1, y1), overriding bin_x
    evap=True,
    evap_wall="N",      # "N" or "S": which line the evaporator stands on, robot side toward the lane
    x_ev=None,          # world x of the tray's load position (the robot's arm base sits over it, plus dock_dx)
    evap_wall_gap=0.0,  # the evaporator's back to its wall
    evap_dock_gap=EVAP_DOCK_GAP[0],
    dock_dx=0.0,        # arm base along the tray from its center (+ toward the transfer arm)
    turbo_side="robot",
    rack=None,          # (x0, y0, x1, y1, front) front in "N", "S", "E", "W"; None: none drawn
    chiller=None,       # (x0, y0, x1, y1, axis) axis "x" or "y": the direction its air flows
    panel_wall="E",     # "E": layout.py's place (east wall, panel_y); "S": on the south wall at panel_x
    panel_x=None,
    trips=None,
)
TRIPS_EVAP = [("charger", "hotel"), ("hotel", "evaporator"), ("evaporator", "hotel"), ("evaporator", "growth"),
              ("hotel", "growth"), ("growth", "mechanical"), ("mechanical", "hotel"), ("hotel", "charger")]


def c_world(p, W):
    """Option C's footprint in the room: body behind the face plane and the shelf (one fixture, 'growth_enclosure',
    so the lab plan's own-station rules apply to it as to ping A's enclosure)."""
    m = p["c_margin"]
    face = W - p["c_rear_gap"] - m - C_BEHIND
    xg = p["xg"]
    if not p["c_mirror"]:
        x0, x1 = xg + (C_X0 - C_XLL) - m, xg + (C_X1 - C_XLL) + m
    else:
        x0, x1 = xg - (C_X1 - C_XLL) - m, xg - (C_X0 - C_XLL) + m
    body = rect(x0, face, x1, W - p["c_rear_gap"])
    shelf = rect(xg - C_SHELF_HALF, face - C_SHELF, xg + C_SHELF_HALF, face)
    return unary_union([body, shelf]), face, (x0, x1)


def build_fit(p=None) -> Plan:
    p = dict(FIT_DEFAULTS, **(p or {}))
    L, W, yc = p["L"], p["W"], p["yc"]
    pl = Plan(L=L, W=W, yc=yc, params=p)
    F = pl.fixtures
    b30, b36 = PRODUCTS["bench_72x30"], PRODUCTS["bench_72x36"]
    hw = ROBOT["width"] / 2
    # --- south line, as layout.build ------------------------------------------------------------------------------
    F["bench_s1"] = Fixture("bench_s1", rect(0, 0, b30["w"], b30["d"]), "bench", (0, b30["h"]),
                            "Bench S1: Uline H-11220 (hotel, balance)")
    xa = p["x_a"]
    s2x0 = xa - p["s2_west"]
    F["bench_s2"] = Fixture("bench_s2", rect(s2x0, 0, s2x0 + b36["w"], b36["d"]), "bench", (0, b36["h"]),
                            "Bench S2: Uline H-11221 (at-line indenter)")
    pl.faces["hotel"] = (b30["d"], "S")
    pl.faces["mechanical"] = (900.0, "S")
    pl.docks["hotel"] = (p["x_h"] + ROBOT["arm_x"], b30["d"] + LY.STATION_FACE_GAP["hotel"] + hw, 180.0)
    pl.docks["mechanical"] = (xa + ROBOT["arm_x"], 900.0 + LY.STATION_FACE_GAP["mechanical"] + hw, 180.0)
    # --- option C on the north wall --------------------------------------------------------------------------------
    cpoly, cface, (cx0, cx1) = c_world(p, W)
    F["growth_enclosure"] = Fixture("growth_enclosure", cpoly, "floor", (0, 2100.0),
                                    "Option C module (hot-wall tube, load lock, transfer arms) and its shelf", "growth")
    pl.faces["growth"] = (cface, "N")
    xg = p["xg"]
    pl.docks["growth"] = (xg - ROBOT["arm_x"], cface - LY.STATION_FACE_GAP["growth"] - hw, 0.0)
    pl.notes.append(dict(c_x=(round(cx0), round(cx1)), c_face=round(cface)))
    # --- hood --------------------------------------------------------------------------------------------------------
    hood, base = PRODUCTS["hood"], PRODUCTS["hood_base"]
    hx = p["hood_x"]
    if p["hood"]:
        F["hood"] = Fixture("hood", rect(hx, W - hood["d"], hx + hood["w"], W), "floor", (0, base["h"] + hood["h"]),
                            "Fume hood: Labconco XStream 4 ft on its base cabinet")
        pl.hood = dict(x0=hx, x1=hx + hood["w"], face_y=W - hood["d"])
        pl.zones["hood_face"] = rect(hx, W - hood["d"] - R["hood_face"], hx + hood["w"], W - hood["d"])
    # --- evaporator --------------------------------------------------------------------------------------------------
    if p["evap"]:
        E = evap_parts()
        loc = evap_local(E, p["turbo_side"])
        wall = p["evap_wall"]
        load_x = E["tray_load_x"]
        if wall == "N":
            X0 = p["x_ev"] - load_x
            Y0 = W - p["evap_wall_gap"] - loc["back"]
            face = Y0 + loc["face"]
            arm_base_x = p["x_ev"] + p["dock_dx"]
            dock = (arm_base_x - ROBOT["arm_x"], face - p["evap_dock_gap"], 0.0)
        else:
            X0 = p["x_ev"] + load_x
            Y0 = p["evap_wall_gap"] + loc["back"]
            face = Y0 - loc["face"]
            arm_base_x = p["x_ev"] - p["dock_dx"]
            dock = (arm_base_x + ROBOT["arm_x"], face + p["evap_dock_gap"], 180.0)
        hwpoly = to_world(loc["hardware"], X0, Y0, wall)
        F["evap_hardware"] = Fixture("evap_hardware", hwpoly, "floor", (0, 1383.0),
                                     "Catalyst evaporator: frame, crosses, turbo, gate valve, load lock, transfer arm",
                                     "evaporator")
        pl.faces["evaporator"] = (face, wall)
        pl.docks["evaporator"] = dock
        ft = loc["feedthrough"]
        pl.notes.append(dict(evap_origin=(round(X0, 1), round(Y0, 1)), evap_face=round(face, 1),
                             feedthrough_world=(round(X0 + (ft[0] if wall == "N" else -ft[0]), 1),
                                                round(Y0, 1), round(ft[2], 1))))
        pl.zones["hv_keepout"] = hwpoly.buffer(HV_ZONE[0], join_style=2).intersection(rect(0, 0, L, W))
        if p["rack"]:
            x0, y0, x1, y1, front = p["rack"]
            F["evap_rack"] = Fixture("evap_rack", rect(x0, y0, x1, y1), "floor", (0, RACK["h"]),
                                     "Evaporator rack: ST-6 HV supply, sweep, controllers", "evaporator")
            d = RACK_FRONT[0]
            pl.zones["rack_front"] = {"N": rect(x0, y1, x1, y1 + d), "S": rect(x0, y0 - d, x1, y0),
                                      "E": rect(x1, y0, x1 + d, y1), "W": rect(x0 - d, y0, x0, y1)}[front]
        if p["chiller"]:
            x0, y0, x1, y1, axis = p["chiller"]
            F["evap_chiller"] = Fixture("evap_chiller", rect(x0, y0, x1, y1), "floor", (0, CHILLER["h"]),
                                        "Evaporator chiller: PolyScience DuraChill 1.4 kW", "evaporator")
            a = CHILLER_AIR[0]
            pl.zones["chiller_air"] = (unary_union([rect(x0, y0 - a, x1, y0), rect(x0, y1, x1, y1 + a)]) if axis == "y"
                                       else unary_union([rect(x0 - a, y0, x0, y1), rect(x1, y0, x1 + a, y1)]))
    # --- gas cabinet: east of C and of C's VL-marker (layout.py puts it 45 mm east of the marker) -------------------
    vg = marker_poly(pl.docks["growth"]).bounds
    gx = p["gas_x"] if p["gas_x"] is not None else max(vg[2], cx1) + p["gas_dx"]
    F["gas_cabinet"] = Fixture("gas_cabinet", rect(gx, W - 516.0, gx + 1016.0, W), "floor", (0, 2400.0),
                               "1179F gas cabinet")
    pl.zones["gas_front"] = rect(gx, W - 516.0 - R["gas_cab_front"], gx + 1016.0, W - 516.0)
    # --- entries on the travel line ----------------------------------------------------------------------------------
    for n, d in pl.docks.items():
        sgn = 1.0 if abs(d[2]) < 1 else -1.0
        pl.entries[n] = (d[0] - sgn * R["lane_len"], yc, d[2])
    for n, d in pl.docks.items():
        F["vl_" + n] = Fixture("vl_" + n, marker_poly(d), "marker", (0, 300.0), f"VL-marker ({n})", n)
    # --- charger on the east wall, as layout.build --------------------------------------------------------------------
    ych = p["y_ch"]
    uy = ych + CHG["plate_y"]
    F["charger"] = Fixture("charger", rect(L - CHG["depth"], uy - CHG["width"] / 2, L, uy + CHG["width"] / 2),
                           "floor", (0, CHG["height"]), "MiR Charge 48V")
    pl.docks["charger"] = (L - CHG["depth"] - CHARGER_GAP - ROBOT["length"] / 2, ych, 0.0)
    pl.entries["charger"] = (pl.docks["charger"][0] - 1200.0, ych, 0.0)
    pl.zones["charger_sides"] = unary_union([
        rect(L - CHG["plate_total"], uy + CHG["width"] / 2, L, uy + CHG["width"] / 2 + R["charger_side"]),
        rect(L - CHG["plate_total"], uy - CHG["width"] / 2 - R["charger_side"], L, uy - CHG["width"] / 2)])
    pl.zones["charger_front"] = rect(L - CHG["depth"] - R["charger_front"], uy - CHG["width"] / 2 - R["charger_side"],
                                     L - CHG["depth"], uy + CHG["width"] / 2 + R["charger_side"])
    pl.charger = dict(unit_y=uy, marker_y=uy - CHG["v_apex_y"])
    # --- door, extinguisher, panel, consumables, waste ---------------------------------------------------------------
    pl.door = (p["door_x"], p["door_x"] + 915.0)
    pl.zones["door_landing"] = rect(pl.door[0], 0, pl.door[1], 1000.0)
    F["extinguisher"] = Fixture("extinguisher", rect(pl.door[1] + 135.0, 0, pl.door[1] + 365.0, 220.0), "wall_low",
                                (450.0, 1060.0), "Amerex 330 CO2 extinguisher by the door")
    wsw = max(R["nec_width"], 610.0)
    if p["panel_wall"] == "E":
        py0 = p["panel_y"]
        F["panel"] = Fixture("panel", rect(L - 209.0, py0, L, py0 + 610.0), "wall", (968.0, 1794.0),
                             "Safety panel on the east wall")
        pl.panel = dict(y0=py0, y1=py0 + 610.0)
        pc = py0 + 305.0
        pl.zones["panel_working_space"] = rect(L - 209.0 - R["nec_depth"], pc - wsw / 2, L - 209.0, pc + wsw / 2)
    else:                               # agent-proposed alternative: on the south wall, facing north
        px0 = p["panel_x"]
        F["panel"] = Fixture("panel", rect(px0, 0, px0 + 610.0, 209.0), "wall", (968.0, 1794.0),
                             "Safety panel on the south wall")
        pl.panel = dict(x0=px0, x1=px0 + 610.0)
        pc = px0 + 305.0
        pl.zones["panel_working_space"] = rect(pc - wsw / 2, 209.0, pc + wsw / 2, 209.0 + R["nec_depth"])
    cons = p["cons"] or (L - 520.0, W - 900.0, L, W)
    F["consumables"] = Fixture("consumables", rect(*cons), "floor", (0, 900.0), "Consumables cabinet")
    bx = p["bin_x"] if p["bin_x"] is not None else b30["w"] + 60.0
    bin_box = p.get("bin") or (bx, 20.0, bx + 400.0, 340.0)
    F["waste_bin"] = Fixture("waste_bin", rect(*bin_box), "floor", (0, 460.0), "Sealed CNT waste container")
    return pl


# ---------------------------------------------------------------------------------------------------------------
# Checks: the lab plan's 31 rules (check_layout.check) on this plan, with the evaporator's trips, plus its own rules
# ---------------------------------------------------------------------------------------------------------------
def trip_swept(pl, trip):
    a, b, hub, poses = trip
    polys = [LY.footprint(*q) for q in poses[::2] + [poses[-1]]]
    polys += [Point(c).buffer(math.hypot(ROBOT["length"], ROBOT["width"]) / 2, 48) for c in LY.pivots(poses)]
    return unary_union(polys)


def check_fit(pl, quick=False):
    trips = pl.params.get("trips") or (TRIPS_EVAP if "evaporator" in pl.docks else LY.TRIPS)
    saved = LY.TRIPS
    LY.TRIPS = trips
    try:
        res = CL.check(pl, quick=quick)
    finally:
        LY.TRIPS = saved
    if "evaporator" not in pl.docks:
        return res
    out = []
    for r in res:
        if r["rule"].startswith("VL-marker zone") and r["detail"].startswith("evaporator"):
            continue
        out.append(r)

    def add(rule, ok, detail, value=None, limit=None):
        out.append(dict(rule=rule, ok=bool(ok), detail=detail, value=value, limit=limit))

    F = pl.fixtures
    own = [n for n, f in F.items() if f.station == "evaporator" and not n.startswith("vl_")]
    z = LY.marker_front_zone(pl.docks["evaporator"])
    hits = [f.name for f in pl.obstacles(kinds=("bench", "floor", "marker", "wall_low"))
            if f.name != "vl_evaporator" and f.name not in own and f.poly.intersects(z)]
    depth = own_depths(pl)
    add("VL-marker zone (2,400 mm front, 150 mm sides)", not hits,
        "evaporator (its own frame, rack and chiller excluded, as each station's own bench or enclosure is; how far "
        "each station's own body reaches into its zone, mm: " + ", ".join(f"{k} {v:.0f}" for k, v in depth.items()) +
        ")" + (f": {', '.join(hits)}" if hits else ""))
    if quick and not all(r["ok"] for r in out):
        return out
    # HV keep-out: no other station's dock and no trip that does not serve the evaporator enters it
    hv = pl.zones["hv_keepout"]
    bad, dmin = [], 9e9
    for t in pl.trips:
        if "evaporator" in (t[0], t[1]):
            continue
        sw = trip_swept(pl, t)
        dmin = min(dmin, sw.distance(pl.fixtures["evap_hardware"].poly))
        if sw.intersection(hv).area > 1.0:
            bad.append(f"{t[0]}->{t[1]}")
    for n, d in pl.docks.items():
        if n != "evaporator" and LY.footprint(*d).intersects(hv):
            bad.append(f"dock {n}")
    add("HV keep-out 500 mm: only the evaporator's own trips enter it", not bad,
        ("clear; closest other trip " + f"{dmin:.0f} mm from the evaporator") if not bad else ", ".join(bad),
        value=round(dmin), limit=HV_ZONE[0])
    for zn, rule in (("rack_front", "rack front 914 mm clear (208 V three-phase supply)"),
                     ("chiller_air", "chiller air space 305 mm front and back")):
        if zn not in pl.zones:
            continue
        zz = pl.zones[zn]
        h2 = [f.name for f in pl.obstacles(kinds=("bench", "floor", "marker", "wall_low"))
              if f.poly.intersection(zz).area > 1.0]
        d_in = [n for n, d in pl.docks.items() if LY.footprint(*d).intersection(zz).area > 1.0]
        room = rect(0, 0, pl.L, pl.W)
        inside = room.buffer(1.0).contains(zz)
        add(rule, not h2 and not d_in and inside,
            "clear" if not (h2 or d_in or not inside) else ", ".join(h2 + [f"robot docked at {n}" for n in d_in] +
                                                                     ([] if inside else ["wall"])))
    if "evap_rack" in F:
        ft = [q for q in pl.notes if "feedthrough_world" in q][0]["feedthrough_world"]
        rc = F["evap_rack"].poly.centroid
        run = abs(rc.x - ft[0]) + abs(rc.y - ft[1]) + (RACK["h"] / 2) + ft[2] + 300.0
        add("HV and filament cables reach (15 ft kit)", run <= HV_CABLE[0],
            f"rack to the gun's feedthroughs along the floor: {run:.0f} mm (rack's mid-height down, floor run, up to "
            f"the feedthroughs at {ft[2]:.0f} mm, 300 mm slack)", value=round(run), limit=HV_CABLE[0])
    return out


OWN = {"hotel": ["bench_s1"], "mechanical": ["bench_s2"], "growth": ["growth_enclosure"],
       "evaporator": ["evap_hardware", "evap_rack", "evap_chiller"]}


def own_depths(pl):
    """How far each station's own body (excluded from its VL-marker zone, as check_layout.py does) reaches into the
    zone, measured across the lane from the zone's wall-side edge."""
    out = {}
    for n, names in OWN.items():
        if n not in pl.docks:
            continue
        z = LY.marker_front_zone(pl.docks[n])
        wall = pl.faces[n][1]
        for f in names:
            if f not in pl.fixtures:
                continue
            g = pl.fixtures[f].poly.intersection(z)
            if g.is_empty or g.area < 1.0:
                continue
            d = (g.bounds[3] - z.bounds[1]) if wall == "S" else (z.bounds[3] - g.bounds[1])
            out[f"{n}: {f}"] = round(d, 1)
    return out


def summary(pl, res):
    fails = [r for r in res if not r["ok"]]
    return dict(L_mm=pl.L, W_mm=pl.W, area_m2=round(pl.L * pl.W / 1e6, 2), yc=pl.yc,
                n_checks=len(res), n_fail=len(fails), fails=fails, checks=res,
                docks={k: [round(v, 1) for v in d] for k, d in pl.docks.items()},
                entries={k: [round(v, 1) for v in d] for k, d in pl.entries.items()},
                hubs={f"{a}->{b}": [[round(v, 1) for v in q] for q in LY.hub_points(h)] for a, b, h, _ in pl.trips},
                notes=pl.notes)


def run(p, quick=False):
    pl = build_fit(p)
    res = check_fit(pl, quick=quick)
    return pl, res


def shrink(base, dim, step=25.0, span=2500.0):
    """check_layout.shrink on this plan: shrink one side from the arrangement's size until a rule fails."""
    v, last_ok, fails = base[dim], None, []
    while v > base[dim] - span:
        pl, res = run(dict(base, **{dim: v}), quick=True)
        fails = [r for r in res if not r["ok"]]
        if fails:
            break
        last_ok = v
        v -= step
    return dict(dim=dim, start=base[dim], min_pass=last_ok, fails_at=v,
                rules=sorted({f"{r['rule']}: {r['detail']}" for r in fails}))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--refresh-cad", action="store_true")
    a = ap.parse_args()
    if a.refresh_cad:
        evap_parts(refresh=True)
    import arrangements  # noqa: E402  (the candidate arrangements and the report, next to this file)
    sys.exit(arrangements.main(quick=a.quick))
