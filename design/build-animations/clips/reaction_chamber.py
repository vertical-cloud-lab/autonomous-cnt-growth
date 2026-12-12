#!/usr/bin/env python3
"""Centerpiece clip: the reaction chamber built from the bare CF cross to the leak check (PR 70, ping B).

Order and wording follow the growth module's assembly instructions (design/growth/build/ASSEMBLY.md and
steps.json, steps 6 to 15 and 18); every part is the growth model's own (design/growth/cad/model.py, cached
by meshcache.py). Torques and tightening rules are the ones those instructions give with a source; where they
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


def main(quick: bool) -> dict:
    c = E.Clip("reaction-chamber", "Reaction chamber: the full build", quick=quick)
    g = c.load("growth")
    # ---------------------------------------------------------------- items
    c.parts("growth", ["deck", "cell_stand", "cell_stand_screws", "cell_cross", "inlet_adapter", "exhaust_adapter",
                       "viewport_flange", "viewport_glass", "top_reducer", "top_nipple", "top_blank", "cooling_coil",
                       "carrier", "substrate", "gate_adapter", "gate_ring", "gate_valve", "gate_valve_gate",
                       "gate_claws", "tube_seal", "hw_inlet_kf", "furnace_riser", "furnace_riser_screws",
                       "furnace_shims", "furnace", "furnace_chamber", "furnace_lid", "preheat_tube", "inlet_cap",
                       "exhaust_cross", "pressure_gauge", "exhaust_blank", "hygrometer_flange", "hygrometer",
                       "vent_reducer", "vent_valve", "vent_reducer_2", "vent_check_valve", "pump_valve",
                       "pump_valve_solenoid", "drop_reducer", "exhaust_line", "pump_reducer", "pump"] + STAGE)
    # stand stock: 4 x 4 in. 6061 bar (G60), one blank per stand, 3 mm over on the cut length
    sb = []
    for k, s in enumerate(g["cell_stand"]["solids"]):
        xc = float(s[0][:, 0].mean())
        sb.append(c.box(f"stand_stock{k}", (xc - 50.8, xc + 50.8, -50.8, 50.8, -300.0, -37.0)))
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
    arms = {"-x": lambda q: q[0] < -20, "+x": lambda q: q[0] > 20, "-y": lambda q: q[1] < -20,
            "+y": lambda q: q[1] > 20, "+z": lambda q: q[2] > 20}
    coil_turns = [c.part("growth", "cooling_coil", name=f"coil{a}", where=f) for a, f in arms.items()]
    c.hide(["cooling_coil"])

    # ---------------------------------------------------------------- opening card
    c.card("Reaction chamber: the full build",
           ["A cold-wall growth cell: a 4.5 in. CF six-way cross on two machined stands, built port by port: "
            "heater stage, viewport, top port, gas inlet, exhaust and gate valve.",
            "Every part is from the growth model (design/growth/cad/model.py). Order and tools follow the "
            "growth module's assembly instructions."])
    c.show(["deck"])
    c.ground = {"deck"}

    # ---------------------------------------------------------------- stands, from bar stock
    c.stock("cell_stand", sb, "Machine the two cell stands from 6061 bar",
            "4 x 4 in. bar: saw, mill to 2 x 4 in., bore the cradle, tap M6",
            "Stock: McMaster 9008K68 (BOM G60)", prefer=(235, 28))
    for b in sb:
        c.items[b].shown = False
    c.items["cell_stand"].shown = False
    c.fit(["cell_stand"], (0, 0, -1), 140, "Set the stands either side of the stage hole",
          "2 cell stands on the 1/2 in. deck plate", "Cradle bottoms level within 0.1 mm (straightedge)",
          focus=["cell_stand"], prefer=(235, 28))
    c.fasten(stand_screws["heads"], stand_screws["nuts"], (0, 0, 1), "Screw the stands down from under the deck",
             "8 M6 x 25 button heads into the stands · 4 mm hex key", "Snug; no torque given",
             focus=["cell_stand"] + stand_screws["heads"], prefer=(235, -5), spread=80, star=False, thread=20)

    # ---------------------------------------------------------------- the cross
    c.fit(["cell_cross"], (0, 0, -1), 220, "Lower the 4.5 in. CF six-way cross onto the cradles",
          "Lesker C6-0450 cross: front arm to the robot, left arm to the tube", "Clean gloves for every vacuum part "
          "from here on", focus=["cell_cross", "cell_stand"], prefer=(235, 25))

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

    # ---------------------------------------------------------------- cooling coil, wound in place
    for k, (a, t) in enumerate(zip(arms, coil_turns)):
        if k == 0:
            c.fit([t], (0, 0, -1), 0.0, "Wind the cooling coil: two turns on each arm",
                  "1/4 in. soft copper tube, wound by hand, then clamped", "Water in at the bottom arm, out at the "
                  "top", focus=["cell_cross"] + coil_turns, prefer=(235, 25), spread=60, seconds=0.5, hold=0.1)
        else:
            c.items[t].shown, c.items[t].state, c.items[t].fade = True, "active", 1.0
            c.shoot(c.nf(0.5))
            c.items[t].state = "fitted"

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
    c.fit(["gate_valve", "gate_valve_gate"], (0, 1, 0), 180, "Offer up the 2.5 in. gate valve",
          "Lesker AGV0250PVIF pneumatic gate valve, 60 mm bore",
          "Sealing side toward the cell, per the valve manual",
          focus=["gate_adapter", "gate_valve"], prefer=(250, 18), spread=60)
    c.fit(["gate_claws"], (0, 1, 0), 70, "Pull the valve on with four claw clamps",
          "4 claw clamps, M8 into the valve's tapped face · 13 mm wrench", "Tighten evenly, opposite pairs",
          focus=["gate_valve", "gate_claws"], prefer=(270, 20), spread=25)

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
    c.fit(["inlet_cap"], (1, 0, 0), 120, "Fit the inlet coupling and tee upstream",
          "Lesker QF25XVC100 coupling and tee, thermocouple through it",
          "O-ring couplings: hand tight only", focus=["inlet_cap", "preheat_tube"], prefer=(215, 22), spread=60)

    # ---------------------------------------------------------------- exhaust
    by = lambda items, f: [n for n, q in items if f(q)]  # noqa: E731
    k_main = by(kf_ex, lambda q: q[0] < 170)
    k_gauge = by(kf_ex, lambda q: q[0] >= 170 and q[2] > 30)
    k_blank = by(kf_ex, lambda q: q[0] >= 170 and q[2] < -30)
    k_hyg = by(kf_ex, lambda q: q[0] >= 170 and abs(q[2]) <= 30)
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
                   "viewport_flange", "cell_stand"], seconds=7.0, degrees=100, el=24, az0=215)
    return c.close(dict(source="design/growth/cad/model.py", instructions="design/growth/build/ASSEMBLY.md"))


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
