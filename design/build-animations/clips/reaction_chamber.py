#!/usr/bin/env python3
"""Centerpiece clip: the reaction chamber built from the bare CF cross to the leak check (PR 70, ping B).

Order and wording follow the growth module's assembly instructions (design/growth/build/ASSEMBLY.md and
steps.json, steps 6 to 15 and 18); every part is the growth model's own (design/growth/cad/model.py, cached
by meshcache.py). Re-cut for the v4 notes (issue 84): the stands are V-grooved and a locator stops the cross rolling
(1:58), the cooling coil is one tube connected to the chiller (2:15), and the gate valve goes on over a rest, after the
locator is set (2:21); supports.py and cooling.py in design/growth/analysis/ hold the numbers. Torques and tightening rules are the ones those instructions give with a source; where they
give none, the clip says how the joint is made instead of inventing a number.

    xvfb-run -a -s "-screen 0 1920x1080x24" python design/build-animations/clips/reaction_chamber.py [--quick]
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import engine as E  # noqa: E402

STAGE = ["stage_flange", "stage_feedthrough_pins", "stage_connector", "stage_contacts", "stage_post_studs",
         "stage_posts", "stage_plate", "stage_shield_lower", "stage_shield_upper", "stage_clamp_px", "stage_clamp_mx",
         "stage_screws", "heater_body", "heater_element", "heater_leads", "heater_tc", "heater_tc_wires",
         "heater_inline_connectors", "heater_power_wires", "heater_tc_extension", "heater_beads"]


def r_xy(c):
    return math.hypot(c[0], c[1])


class slow_moves:
    """Slow the camera's moves for a step or a few. On a long move at the engine's default time (at most 2.2 s), the
    frame posts near the camera shift by more than their own width per frame, which shows as judder and fails
    check_flicker.py (A-B-A blocks at 0:57, 1:52, 1:57, 2:01 and 3:11 of the first full render). Inside this block,
    each move takes `factor` times the default, up to `cap` seconds; the engine itself is unchanged."""

    def __init__(self, c: E.Clip, factor: float = 2.5, cap: float = 5.5):
        self.c, self.factor, self.cap = c, factor, cap

    def __enter__(self):
        c, orig = self.c, self.c.move_cam
        self.orig = orig

        def move_cam(shot, seconds=None):
            if seconds is None and c.cam is not None:
                (u0, c0, d0), (u1, c1, d1) = c.cam, shot
                big = E.angle_deg(u0, u1) + np.linalg.norm(c1 - c0) / max(d0, d1) * 60 + abs(math.log(d1 / d0)) * 40
                if big >= 2:
                    seconds = min(self.cap, self.factor * min(2.2, 0.7 + big / 60))
            return orig(shot, seconds)

        c.move_cam = move_cam
        return c

    def __exit__(self, *exc):
        self.c.move_cam = self.orig
        return False


def main(quick: bool) -> dict:
    c = E.Clip("reaction-chamber", "Reaction chamber: the full build", quick=quick)
    # the first frame of every step, so a re-cut can take one step out of the video (issue 84: V5-HANDOFF.md)
    starts, begin0 = [], c.begin

    def begin(title, line1="", line2="", tag="RENDER"):
        starts.append(dict(step=c.n_step + 1, title=title, frame=c.nframes))
        begin0(title, line1, line2, tag)
    c.begin = begin
    g = c.load("growth")
    # ---------------------------------------------------------------- items
    c.parts("growth", ["deck", "cell_stand", "cell_stand_screws", "cell_cross", "inlet_adapter", "exhaust_adapter",
                       "viewport_flange", "viewport_glass", "top_reducer", "top_nipple", "top_blank", "cooling_coil",
                       "carrier", "substrate", "gate_adapter", "gate_ring", "gate_valve", "gate_valve_gate",
                       "gate_claws", "tube_seal", "hw_inlet_kf", "furnace_riser", "furnace_riser_screws",
                       "furnace_shims", "furnace", "furnace_chamber", "furnace_lid", "preheat_tube", "inlet_cap",
                       "exhaust_cross", "pressure_gauge", "exhaust_blank", "hygrometer_flange", "hygrometer",
                       "vent_reducer", "vent_valve", "vent_reducer_2", "vent_check_valve", "pump_valve",
                       "pump_valve_solenoid", "drop_reducer", "exhaust_line", "pump_reducer", "pump", "cell_locator",
                       "cell_holddown", "cell_holddown_brackets", "cell_holddown_hw", "water_fittings", "flow_switch",
                       "water_hoses", "chiller", "shelf", "frame"] + STAGE)
    # stand stock: 4 x 4 in. 6061 bar (G60), one blank per stand, 3 mm over on the cut length
    sb = []
    for k, s in enumerate(g["cell_stand"]["solids"]):
        xc = float(s[0][:, 0].mean())
        sb.append(c.box(f"stand_stock{k}", (xc - 50.8, xc + 50.8, -50.8, 50.8, -300.0, -27.0)))
    stand_screws = c.fasteners("growth", "cell_stand_screws", (0, 0, 1), "stand", tol=3)
    c.hide(["cell_stand_screws"])
    j_stage = c.fasteners("growth", "hw_stage", (0, 0, -1), "cfz")
    j_vp = c.fasteners("growth", "hw_top", (0, 1, 0), "cfy", where=lambda q: q[1] > 80)
    j_top = c.fasteners("growth", "hw_top", (0, 0, 1), "cfz45",
                        where=lambda q: q[1] <= 80 and 80 < q[2] < 150 and (r_xy(q) > 38 or q[2] < 114))
    j_studs = c.fasteners("growth", "hw_top", (0, 0, -1), "stud",
                          where=lambda q: q[1] <= 80 and 113 <= q[2] < 200 and r_xy(q) <= 38)
    j_blank = c.fasteners("growth", "hw_top", (0, 0, -1), "cf275", where=lambda q: q[2] >= 200)
    j_in = c.fasteners("growth", "hw_ports", (-1, 0, 0), "cfmx", where=lambda q: q[0] < 0)
    j_ex = c.fasteners("growth", "hw_ports", (1, 0, 0), "cfpx", where=lambda q: q[0] > 0)
    j_gate = c.fasteners("growth", "hw_gate", (0, -1, 0), "cfmy")
    kf_ex = c.clusters("growth", "hw_exhaust_kf", "kfex", radius=30)
    kf_vent = c.clusters("growth", "hw_vent_kf", "kfvent", radius=30)
    kf_drop = c.clusters("growth", "hw_drop_kf", "kfdrop", radius=30)
    # the coil is one tube: its solids come in flow order (groups/water.py), so they are shown one after another
    coil_segs = c.solids("growth", "cooling_coil", "coilseg")
    c.hide(["cooling_coil"] + coil_segs)
    # locator: the posts' M6 screws come up through the deck, the M8 jack screws in along X (stands) and Y (posts)
    loc_items = c.solids("growth", "cell_locator_screws", "loc")
    def loc_dir(n):
        q = c.center([n])
        if abs(q[2] + 95.25) > 12:
            return (0, 0, 1)                                   # post screw, up through the deck
        return (-np.sign(q[0]), 0, 0) if abs(q[0]) > abs(q[1]) else (0, -np.sign(q[1]), 0)
    jack = [n for n in loc_items if abs(c.center([n])[2] + 95.25) <= 12]
    post_scr = [n for n in loc_items if n not in jack]
    # valve rest (assembly fixture G60l): 2 x 2 in. bar under the gate valve's body while its claws go on
    g_gv = c.bounds(["gate_valve"])
    yc = 0.5 * (g_gv[:, 1].min() + g_gv[:, 1].max())
    rest = c.box("valve_rest", (-25.4, 25.4, yc - 25.4, yc + 25.4, -300.0, float(g_gv[:, 2].min())), color="#c9b38a")
    c.items[rest].shown = False
    for n in ("shelf", "frame", "chiller", "water_fittings", "flow_switch", "water_hoses", "cell_locator",
              "cell_holddown", "cell_holddown_brackets", "cell_holddown_hw"):
        c.items[n].shown = False
    # the chiller stands on the floor beside the growth enclosure (groups/water.py): the floor, and the room its air
    # needs in front and behind (Laird NRC400 manual, section 9, fig. 6: 0.4 m each)
    g_ch = c.bounds(["chiller"])
    zf = -1022.7
    x0c, x1c = float(g_ch[:, 0].min()), float(g_ch[:, 0].max())
    floor = c.box("floor", (-2150.0, 520.0, -760.0, 470.0, zf - 4.0, zf), color="#e4e6e8")
    air = [c.box("air_front", (x0c, x1c, -624.0, -224.0, zf, zf + 410.0), color="#8fb8d8", opacity=0.22),
           c.box("air_back", (x0c, x1c, 50.0, 450.0, zf, zf + 410.0), color="#8fb8d8", opacity=0.22)]
    for n in [floor] + air:
        c.items[n].shown = False

    # ---------------------------------------------------------------- opening card
    c.card("Reaction chamber: the full build",
           ["A cold-wall growth cell: a 4.5 in. CF six-way cross on two V-grooved stands, built port by port: "
            "heater stage, viewport, top port, gas inlet, exhaust and gate valve.",
            "Every part is from the growth model (design/growth/cad/model.py). Order and tools follow the "
            "growth module's assembly instructions."])
    c.show(["deck"])
    c.ground = {"deck"}

    # ---------------------------------------------------------------- stands, from bar stock
    c.stock("cell_stand", sb, "Machine the two cell stands from 6061 bar",
            "4 x 4 in. bar: saw, mill to 2 x 4 in., mill a 90 deg V, drill M8, tap M6",
            "Stock: McMaster 9008K68 (BOM G60)", prefer=(235, 28))
    for b in sb:
        c.items[b].shown = False
    c.items["cell_stand"].shown = False
    c.fit(["cell_stand"], (0, 0, -1), 140, "Set the stands either side of the stage hole",
          "2 cell stands on the 1/2 in. deck plate", "V-grooves level within 0.1 mm (straightedge)",
          focus=["cell_stand"], prefer=(235, 28))
    c.fasten(stand_screws["heads"], stand_screws["nuts"], (0, 0, 1), "Screw the stands down from under the deck",
             "8 M6 x 25 button heads into the stands · 4 mm hex key", "Snug; no torque given",
             focus=["cell_stand"] + stand_screws["heads"], prefer=(235, -5), spread=80, star=False, thread=20)

    c.fit(["cell_locator"] + post_scr, {**{n: (0, 0, -1) for n in ["cell_locator"]}, **{n: (0, 0, 1) for n in post_scr}},
          120, "Screw the two locator posts down beside the stage hole",
          "2 posts from 1 x 2 in. 6061 bar · 4 M6 x 20 up through the deck",
          "They carry the jack screws that stop the cross rolling", focus=["cell_locator", "cell_stand"],
          prefer=(235, 28))
    c.fit(jack, {n: loc_dir(n) for n in jack}, 60, "Thread in the four M8 jack screws, backed off",
          "2 through the stands (along the cross), 2 through the posts (across it)",
          "Each with a thin M8 jam nut", focus=["cell_locator", "cell_stand"] + jack, prefer=(235, 28))

    # ---------------------------------------------------------------- the cross, then the locator
    c.fit(["cell_cross"], (0, 0, -1), 220, "Lower the 4.5 in. CF six-way cross into the V-grooves",
          "Lesker C6-0450 cross: front arm to the robot, left arm to the tube", "Each V holds its flange on two lines; "
          "clean gloves from here on", focus=["cell_cross", "cell_stand"], prefer=(235, 25))
    for n in jack:
        c.items[n].state = "active"
    c.look(jack + ["cell_locator"], "Set the locator: each jack screw 0.15 mm off the bottom flange",
           "Feeler gauge: 0.15 mm slides, 0.20 does not · jam nuts · 13 mm wrench",
           "Now the cross cannot roll or slide, and nothing holds it twice", prefer=(225, 14), seconds=2.6,
           margin=1.3)
    for n in jack:
        c.items[n].state = "fitted"

    # ---------------------------------------------------------------- heater stage into the bottom port
    gz = j_stage["gaskets"]
    stage_unit = STAGE + gz
    cut_front = ("cell_cross", E.direction(250, 0), (0, 0, 0))
    c.fit(stage_unit, (0, 0, 1), 230, "Raise the heater stage into the bottom port",
          "Stage on its Accu-Glass flange, new 4.5 in. copper gasket",
          "Built on the bench first (heater-stage clip); cross cut away here",
          focus=stage_unit + ["cell_cross"], prefer=(250, 12), spread=40, sections=[cut_front], seconds=2.2)
    c.fasten(j_stage["heads"], j_stage["nuts"], (0, 0, -1), "Bolt the stage flange to the cross",
             "8 bolt sets, 5/16-24 x 2 in., heads up · 1/2 in. socket",
             "Star pattern, small steps, until the flanges meet",
             focus=["stage_flange"] + j_stage["heads"], prefer=(250, 20), spread=60)
    tc = [n for n in ("heater_tc", "heater_tc_wires", "heater_tc_extension") if n in c.items and c.items[n].shown]
    for n in tc:                            # outline the thermocouple so it stands out from the power leads
        c.items[n].state = "active"
    c.look(["heater_tc", "heater_tc_wires", "heater_body", "stage_flange"],
           "The stage's thermocouple reads through the flange",
           "Type K at the heater (HeatWave 101689-01), on the flange's T-1 pins",
           "Check polarity before power: Chromel +, Alumel - (magnetic)", prefer=(250, 12), seconds=2.6,
           margin=1.25)
    for n in tc:
        c.items[n].state = "fitted"
    c.uncut("cell_cross")

    # ---------------------------------------------------------------- viewport (+y) and top port (+z)
    c.fit(j_vp["gaskets"], (0, -1, 0), 90, "Seat a new copper gasket in the back port",
          "4.5 in. CF copper gasket, Lesker GA-0450", "One use only: never reuse a CF gasket",
          focus=["cell_cross"] + j_vp["gaskets"], prefer=(60, 22), spread=60, seconds=1.2)
    c.fit(["viewport_flange", "viewport_glass"], (0, -1, 0), 160, "Fit the viewport on the back port",
          "Lesker VPZL-450 zero-length viewport, 65 mm clear view",
          "It looks across the stage to the gate valve", focus=["cell_cross", "viewport_flange"], prefer=(60, 22),
          spread=60)
    c.fasten(j_vp["heads"], j_vp["nuts"], (0, 1, 0), "Bolt the viewport: heads on the cross side",
             "8 bolt sets, 5/16-24 x 2 in. · 1/2 in. combination wrench",
             "Star pattern, small steps, until the flanges meet",
             focus=["viewport_flange"] + j_vp["heads"], prefer=(60, 22), spread=60)
    with slow_moves(c):
        c.fit(j_top["gaskets"] + ["top_reducer"], (0, 0, -1), 140, "Fit the reducer on the top port",
              "Lesker RF450X275, 4.5 to 2.75 in. CF, new gasket", "Zero length: the top stack stays short",
              focus=["cell_cross", "top_reducer"], prefer=(225, 30), spread=60)
    c.fasten(j_top["heads"], j_top["nuts"], (0, 0, 1), "Bolt the reducer to the top port",
             "8 bolt sets, 5/16-24 x 2 in. · 1/2 in. combination wrench",
             "Star pattern, small steps, until the flanges meet",
             focus=["top_reducer"] + j_top["heads"], prefer=(225, 30), spread=60)
    c.fit(j_studs["gaskets"] + j_studs["heads"] + j_studs["nuts"] + ["top_nipple"], (0, 0, -1), 160,
          "Stud the reducer, then drop the nipple over the studs",
          "6 studs, 1/4-28, 9 mm into the blind holes; 2.75 in. gasket",
          "Lesker FN-0275 nipple: its rotatable flange goes on the studs",
          focus=["top_reducer", "top_nipple"], prefer=(225, 30), spread=60)
    c.fit(j_blank["gaskets"] + ["top_blank"], (0, 0, -1), 120, "Close the top with the 2.75 in. blank",
          "Lesker F0275X000N blank, new 2.75 in. copper gasket",
          "Probe or laser port later: the blank comes off", focus=["top_nipple", "top_blank"], prefer=(225, 30),
          spread=60)
    c.fasten(j_blank["heads"], j_blank["nuts"], (0, 0, -1), "Bolt the blank: 6 sets, 1/4-28 x 1-3/8 in.",
             "6 bolt sets on the 2.75 in. flange · 7/16 in. wrench",
             "Bolts show 0.7 mm past the nut; use 1-1/2 in. if one won't start",
             focus=["top_blank"] + j_blank["heads"], prefer=(225, 30), spread=60)

    # ---------------------------------------------------------------- inlet (-x) and exhaust (+x) adapters
    c.fit(j_in["gaskets"] + ["inlet_adapter"], (1, 0, 0), 140, "Fit the inlet adapter on the left port",
          "Lesker F0450XQF40, 4.5 in. CF to KF40, new gasket", "The quartz preheat tube comes in through it",
          focus=["cell_cross", "inlet_adapter"], prefer=(200, 22), spread=60)
    c.fasten(j_in["heads"], j_in["nuts"], (-1, 0, 0), "Bolt the inlet adapter: heads on the cross side",
             "8 bolt sets, 5/16-24 x 2 in. · 1/2 in. combination wrench",
             "Star pattern, small steps, until the flanges meet",
             focus=["inlet_adapter"] + j_in["heads"], prefer=(200, 22), spread=60)
    c.fit(j_ex["gaskets"] + ["exhaust_adapter"], (-1, 0, 0), 140, "Fit the exhaust adapter on the right port",
          "Lesker F0450XQF40, 4.5 in. CF to KF40, new gasket", "The exhaust and pump hang off this side",
          focus=["cell_cross", "exhaust_adapter"], prefer=(330, 22), spread=60)
    c.fasten(j_ex["heads"], j_ex["nuts"], (1, 0, 0), "Bolt the exhaust adapter",
             "8 bolt sets, 5/16-24 x 2 in. · 1/2 in. combination wrench",
             "Star pattern, small steps, until the flanges meet",
             focus=["exhaust_adapter"] + j_ex["heads"], prefer=(330, 22), spread=60)

    # ---------------------------------------------------------------- cooling coil: one tube, bent in place
    c.fit([coil_segs[0]], (0, 0, -1), 0.0, "Bend the cooling coil from one copper tube",
          "1/4 in. soft copper, 3.6 m: 2 turns per side arm, 2.5 on top",
          "One tube, no joints on the cross; each turn pulled tight",
          focus=["cell_cross"] + coil_segs, prefer=(235, 25), spread=60, seconds=0.4, hold=0.05)
    for t in coil_segs[1:]:
        c.items[t].shown, c.items[t].state, c.items[t].fade = True, "active", 1.0
        c.shoot(c.nf(0.16))
        c.items[t].state = "fitted"
    c.shoot(c.nf(0.8), key=f"{c.n_step:02d}")              # the step's still shows the whole coil
    c.show(["shelf", "frame", floor])
    with slow_moves(c):
        c.fit(["chiller"], (0, 1, 0), 300, "Set the chiller on the floor beside the growth enclosure",
              "Laird NRC400 recirculating chiller: 400 W at 20 C, 1 L/min",
              "Its air needs 0.4 m clear in front and behind, so not on the shelf",
              focus=["chiller", "frame"], prefer=(215, 16), spread=40, margin=1.08)
        c.show(air, state="fitted")
        c.shoot(c.nf(1.2), key=f"{c.n_step:02d}")
        c.fit(["water_fittings", "flow_switch"], (0, 0, 1), 120, "Under the deck: adapters and the flow switch",
              "1/4 in. compression adapters · flow switch on the return, arrow down",
              "Below 0.57 L/min it opens, and the heater is cut",
              focus=["water_fittings", "flow_switch"], prefer=(215, -8), spread=40, margin=1.6)
        c.hide(air)
        c.fit(["water_hoses"], (0, 0, 1), 150, "Hoses to the chiller: supply out, return in",
              "3/8 in. ID PVC hose on brass barbs, clamped",
              "Run it: the flow switch closes; stop it: the switch opens", focus=["water_hoses", "chiller", "flow_switch"],
              prefer=(215, 16), spread=40)
    c.hide(["frame", floor])

    # ---------------------------------------------------------------- first carrier, then the gate valve
    cut_left = ("cell_cross", E.direction(200, 0), (0, 0, 0))
    c.fit(["carrier", "substrate"], (0, 1, 0), 260, "Set the first carrier on the heater by hand",
          "Fused quartz carrier, 44 x 32 mm, with a 20 mm Si coupon",
          "Robot loads every later run through the gate valve",
          focus=["carrier", "cell_cross"], prefer=(215, 25), spread=40, sections=[cut_left])
    c.uncut("cell_cross")
    c.fit(j_gate["gaskets"] + ["gate_adapter"], (0, 1, 0), 140, "Fit the CF to ISO63 nipple on the front port",
          "Lesker F0450XQF63 nipple, new 4.5 in. gasket", "The gate valve hangs on its ISO63 face",
          focus=["cell_cross", "gate_adapter"], prefer=(250, 22), spread=60)
    c.fasten(j_gate["heads"], j_gate["nuts"], (0, -1, 0), "Bolt the nipple: heads on the cross side",
             "8 bolt sets, 5/16-24 x 2 in. · 1/2 in. combination wrench",
             "Star pattern, small steps, until the flanges meet",
             focus=["gate_adapter"] + j_gate["heads"], prefer=(250, 22), spread=60)
    c.fit(["gate_ring"], (0, 1, 0), 80, "Set the ISO63 centering ring on the nipple",
          "Lesker QF63-SAVR centering ring with its O-ring", "Clean and dry: no grease on the O-ring",
          focus=["gate_adapter", "gate_ring"], prefer=(250, 22), spread=60, seconds=1.2)
    c.fit([rest], (0, 0, -1), 120, "Stand the valve rest on the deck",
          "2 x 2 in. 6061 bar, 235 mm: it carries the valve's 5 kg while the claws go on",
          "The locator is already set, so the valve cannot roll the cross", focus=[rest, "gate_adapter"],
          prefer=(250, 18), spread=60)
    c.fit(["gate_valve", "gate_valve_gate"], (0, 1, 0), 180, "Offer up the 2.5 in. gate valve onto the rest",
          "Lesker AGV0250PVIF pneumatic gate valve, 60 mm bore",
          "Sealing side toward the cell, per the valve manual",
          focus=["gate_adapter", "gate_valve", rest], prefer=(250, 18), spread=60)
    c.fit(["gate_claws"], (0, 1, 0), 70, "Pull the valve on with four claw clamps",
          "4 claw clamps, M8 into the valve's tapped face · 13 mm wrench", "Tighten evenly, opposite pairs",
          focus=["gate_valve", "gate_claws"], prefer=(270, 20), spread=25)
    take_out(c, rest, (1, 0, 0), 170, "Slide the rest out", "By hand, once all four claws are tight",
             "The V-grooves and the locator now carry the valve", focus=["gate_valve", rest],
             prefer=(240, 16))

    # ---------------------------------------------------------------- preheater and gas inlet
    kf_in = [n for n in ["hw_inlet_kf"]]
    c.fit(kf_in + ["tube_seal"], (1, 0, 0), 120, "Clamp the tube coupling to the inlet adapter",
          "Lesker QF40XVC100 O-ring coupling · KF40 ring and clamp", "KF clamps: wing nut hand tight",
          focus=["inlet_adapter", "tube_seal"], prefer=(200, 22), spread=60)
    c.fit(["furnace_riser", "furnace_shims", "furnace_riser_screws"], (0, 0, -1), 80,
          "Screw the furnace platform down and set its shims",
          "Platform and 4 shims from deck offcuts · 4 M6 x 20 · 4 mm hex key",
          "Shims set the tube axis 300.0 mm above the deck",
          focus=["furnace_riser", "cell_cross"], prefer=(235, 30), spread=50)
    c.fit(["furnace", "furnace_chamber", "furnace_lid"], (0, 0, -1), 260, "Lower the tube furnace onto the shims",
          "MTI OTF-1200X-S split tube furnace", "Two people lift it", focus=["furnace", "cell_cross"],
          prefer=(235, 25), spread=50)
    c.fit(["preheat_tube"], (1, 0, 0), 420, "Slide the quartz tube through the furnace",
          "25 mm fused quartz tube, 750 mm, cleaned with isopropanol",
          "Its end stops 10 mm short of the carrier", focus=["preheat_tube", "cell_cross", "furnace"],
          prefer=(235, 25), spread=50, seconds=2.2)
    c.look(["tube_seal", "preheat_tube", "inlet_adapter"], "Center the tube in the coupling before tightening it",
           "Feeler gauge at 12, 3, 6 and 9 o'clock: within 0.05 mm",
           "Shim the furnace's feet with 0.001 in. shim stock to get there", prefer=(200, 15), seconds=2.4,
           margin=1.3)
    c.fit(["inlet_cap"], (1, 0, 0), 120, "Fit the inlet coupling and tee upstream",
          "Lesker QF25XVC100 coupling and tee, thermocouple through it",
          "O-ring couplings: hand tight only", focus=["inlet_cap", "preheat_tube"], prefer=(215, 22), spread=60)

    # ---------------------------------------------------------------- spring hold-down on the inlet stand
    c.fit(["cell_holddown_brackets"], (0, 0, 1), 80, "Screw the hold-down brackets to the inlet stand",
          "2 angle brackets, 1-1/2 in. 6061 · 2 M6 x 16 each · 4 mm hex key",
          "One on each side of stand A", focus=["cell_holddown_brackets", "cell_stand"], prefer=(215, 28), spread=40)
    c.fit(["cell_holddown"], (0, 0, -1), 120, "Lay the hold-down bar across the inlet flange pair",
          "1/2 x 1 in. 6061 bar, 152 mm", "It presses the flanges into the V-groove",
          focus=["cell_holddown", "inlet_adapter"], prefer=(215, 28), spread=40)
    c.fit(["cell_holddown_hw"], (0, 0, -1), 90, "Rods, springs and nuts: 100 N on each side",
          "2 M6 rods · die springs compressed to 18 mm · nut and jam nut",
          "The pumped bellows pulls 77 N; without this it lifts the inlet stand",
          focus=["cell_holddown", "cell_holddown_hw", "cell_holddown_brackets"], prefer=(215, 28), spread=40)

    # ---------------------------------------------------------------- exhaust
    by = lambda items, f: [n for n, q in items if f(q)]  # noqa: E731
    k_main = by(kf_ex, lambda q: q[0] < 170)
    k_gauge = by(kf_ex, lambda q: q[0] >= 170 and q[2] > 30)
    k_blank = by(kf_ex, lambda q: q[0] >= 170 and q[2] < -30)
    k_hyg = by(kf_ex, lambda q: q[0] >= 170 and abs(q[2]) <= 30)
    with slow_moves(c):
        c.fit(k_main + ["exhaust_cross"], (1, 0, 0), 140, "Clamp the KF40 six-way cross to the exhaust adapter",
              "Lesker QF40-150-6X cross · KF40 centering ring and clamp", "KF clamps: wing nut hand tight",
              focus=["exhaust_adapter", "exhaust_cross"], prefer=(300, 22), spread=60)
    c.fit(k_gauge + ["pressure_gauge"], (0, 0, -1), 120, "Fit the convection gauge on top",
          "Lesker KJL275808 gauge, 1e-4 to 1000 Torr · KF40 clamp", "It reads the leak check at the end",
          focus=["exhaust_cross", "pressure_gauge"], prefer=(300, 25), spread=60)
    c.fit(k_blank + ["exhaust_blank"], (0, 0, 1), 100, "Blank the bottom port",
          "KF40 blank, centering ring and clamp", "Hand tight", focus=["exhaust_cross", "exhaust_blank"],
          prefer=(300, 15), spread=60, seconds=1.2)
    c.fit(k_hyg + ["hygrometer_flange", "hygrometer"], (0, 1, 0), 140, "Fit the hygrometer in the front port",
          "Vaisala DMT153 on its NW40 flange, copper sealing ring", "Torque: 25 N m on its 30 mm hex",
          focus=["exhaust_cross", "hygrometer"], prefer=(290, 22), spread=60)
    c.fit([n for n, _ in kf_vent] + ["vent_reducer", "vent_valve", "vent_reducer_2", "vent_check_valve"],
          (0, -1, 0), 150, "Build the vent branch on the back port",
          "KF40-KF25 reducers, vent valve, check valve · KF clamps",
          "Check valve points away from the cell (flow down)",
          focus=["exhaust_cross", "vent_valve", "vent_check_valve"], prefer=(40, 22), spread=60)
    k_angle = by(kf_drop, lambda q: q[0] < 320 and q[2] > -30)
    k_rest = by(kf_drop, lambda q: not (q[0] < 320 and q[2] > -30))
    c.fit(k_angle + ["pump_valve", "pump_valve_solenoid"], (-1, 0, 0), 140,
          "Fit the pump isolation valve on the right port",
          "Lesker KF40 right-angle valve, pneumatic, normally closed", "Its arrow points toward the pump",
          focus=["exhaust_cross", "pump_valve", "pump_valve_solenoid"] + k_angle, prefer=(320, 22), spread=60)
    c.fit(k_rest + ["drop_reducer", "exhaust_line", "pump_reducer"], (0, 0, 1), 120,
          "Run the bellows down through the deck to the pump",
          "KF25 bellows, 24 in. (MH-QF-B24), reducers · KF clamps", "No bend tighter than 51 mm radius; no twist",
          focus=k_rest + ["pump_valve", "drop_reducer", "exhaust_line", "pump_reducer"], prefer=(320, 12),
          spread=60)
    c.fit(["pump"], (0, 0, 1), 60, "Connect the dry scroll pump on the shelf",
          "Agilent IDP-3 scroll pump, NW16 inlet", "60 L/min; 0.25 Torr ultimate", focus=["exhaust_line", "pump"],
          prefer=(320, 15), spread=60, seconds=1.0)

    # ---------------------------------------------------------------- leak check (the procedure, not a result)
    vac = ["cell_cross", "pressure_gauge", "pump_valve", "exhaust_cross"]
    leak(c, vac)

    # ---------------------------------------------------------------- closing orbit
    c.orbit("The reaction chamber, ready for the gas lines",
            "Cross, heater stage, viewport, top port, gate valve, preheater, exhaust",
            "Next: gas panel and lines, then the electrical check",
            names=["cell_cross", "gate_valve", "furnace_chamber", "exhaust_cross", "pump_valve", "top_blank",
                   "viewport_flange", "cell_stand", "cell_locator", "cell_holddown"], seconds=7.0, degrees=100, el=24,
            az0=215)
    return c.close(dict(source="design/growth/cad/model.py", instructions="design/growth/build/ASSEMBLY.md",
                        step_starts=starts))


def take_out(c: E.Clip, name: str, along, dist: float, title: str, line1: str, line2: str, focus, prefer):
    """Slide a temporary fixture out along `along` and hide it (the reverse of fit; the rest leaves toward the open
    front, where nothing stands)."""
    c.begin(title, line1, line2)
    it = c.items[name]
    it.state = "active"
    shot = c.frame(c.bounds(focus), E.direction(*prefer), 1.2)
    c.move_cam(shot)
    d = E.unit(along)
    n = c.nf(1.4)
    for k in range(n + 1):
        x = E.smootherstep(k / n)
        it.M = E.T(d * dist * x)
        it.fade = max(0.0, 1.0 - 0.9 * x)
        c.shoot(key=f"{c.n_step:02d}" if k == n else None)
    it.shown = False
    c.shoot(c.nf(0.5))
    c._record("look", title, [name], dict(part=1.0, mate=1.0, ghosts=[], mates=[]))


def leak(c: E.Clip, vac: list[str]):
    """Step 18's cell leak check: pump to 1 Torr, isolate, log the rate of rise for 10 min against 4 mTorr/min
    (REQ-306). Drawn as the procedure with its pass line; no number is shown that has not been measured."""
    c.begin("Leak check: pump down, isolate, watch the rise",
            "Pump to 1 Torr, close the angle valve, log 10 min",
            "Pass: rise below 4 mTorr/min (REQ-306). Not yet measured")
    for n in c.shown():
        c.items[n].state = "fitted"
    for n in ("pressure_gauge", "pump_valve"):
        c.items[n].state = "active"
    shot = c.frame(c.bounds(["cell_cross", "exhaust_cross", "pump_valve", "pressure_gauge"]),
                   E.direction(300, 22), 1.06, left=0.56)
    c.move_cam(shot)
    n = c.nf(6.0)
    f_lbl = E.font(E.TEXT_PX)

    def inset(x):
        def draw(im):
            d = ImageDraw.Draw(im)
            x0, y0, w, h = 1150, 60, 700, 600            # inset box, right of the cell, inside the 3-D view
            d.rectangle([x0, y0, x0 + w, y0 + h], fill=(255, 255, 255), outline=(200, 200, 200), width=2)
            ax0, ay0, ax1, ay1 = x0 + 120, y0 + 90, x0 + w - 40, y0 + h - 120
            d.line([ax0, ay1, ax1, ay1], fill=E.DARK, width=3)
            d.line([ax0, ay0, ax0, ay1], fill=E.DARK, width=3)
            d.text((x0 + 20, y0 + 14), "Rise after isolation", font=f_lbl, fill=E.INK)
            d.text((ax0 - 30, ay1 + 14), "0", font=f_lbl, fill=E.GRAY)
            d.text((ax1 - 110, ay1 + 14), "10 min", font=f_lbl, fill=E.GRAY)
            # the pass line: 4 mTorr/min over 10 min = 40 mTorr at the end (y scale: 0 to 50 mTorr)
            yl = ay1 - (ay1 - ay0) * 40 / 50
            xe = ax0 + (ax1 - ax0) * min(1.0, x)
            ye = ay1 - (ay1 - ay0) * 40 / 50 * min(1.0, x)
            d.polygon([(ax0, ay1), (xe, ye), (xe, ay1)], fill=(220, 234, 245))
            d.line([ax0, ay1, xe, ye], fill=E.EMPH, width=5)
            if x > 0.6:
                d.text((ax0 + 30, yl - 70), "limit: 40 mTorr", font=f_lbl, fill=E.EMPH)
                d.text((ax0 + 140, ay1 - 80), "pass", font=f_lbl, fill=E.DARK)
        return draw

    for k in range(n + 1):
        x = k / n
        c.overlay = inset(x)
        c.shoot(key=f"{c.n_step:02d}" if k == n else None)
    c.shoot(c.nf(1.5))
    c.overlay = None
    c._record("look", "Leak check: pump down, isolate, watch the rise", ["pressure_gauge", "pump_valve"],
              dict(part=1.0, mate=1.0, ghosts=[], mates=[]))


if __name__ == "__main__":
    main(E.args_quick())
