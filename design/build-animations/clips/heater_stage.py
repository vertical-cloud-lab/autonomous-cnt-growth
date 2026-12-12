#!/usr/bin/env python3
"""Heater stage, built on the bench from raw stock (PR 70, ping B).

The custom pieces (posts, plate, stem clamp, Mo shields, copper leads) are cut from the Accu-Glass and Thermo
stock the heater task chose (cad/library/heatwave-labs/102746/stage.py and part.yaml); the stack goes together in
the order the heater task's own build-up uses (render.py), with one physical change: the upper Mo shield goes on
over the stem before the clamp, because its 7 mm hole cannot pass the 26 mm button. Parts are the growth
model's (the stage in the cell frame, design/growth/cad/model.py). Tools: 3/32 in. hex key for every 4-40
socket head (the stage's tool-access check, README), 0.050 in. hex key for the 4-40 set-screw studs, Accu-Glass's
T-1 (100190) and T-3 (101080) crimp tools. No torque is given in the repo for these screws, so none is shown.

    xvfb-run -a -s "-screen 0 1920x1080x24" python design/build-animations/clips/heater_stage.py [--quick]
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import engine as E  # noqa: E402

IN = 25.4


def main(quick: bool) -> dict:
    c = E.Clip("heater-stage", "Heater stage: from stock to a wired stage", quick=quick)
    g = c.load("growth")
    c.parts("growth", ["stage_flange", "stage_feedthrough_pins", "stage_connector", "stage_contacts",
                       "stage_post_studs", "stage_posts", "stage_plate", "stage_shield_lower", "stage_shield_upper",
                       "stage_clamp_px", "stage_clamp_mx", "heater_body", "heater_element", "heater_leads", "heater_tc",
                       "heater_tc_wires", "heater_inline_connectors", "heater_power_wires", "heater_tc_extension",
                       "heater_beads"])
    # the 7 vented socket heads, by where they sit (stage.py screw_placements)
    post_scr = c.solids("growth", "stage_screws", "post_screw", where=lambda q: math.hypot(q[0], q[1]) > 15)
    mount_scr = c.solids("growth", "stage_screws", "mount_screw",
                         where=lambda q: math.hypot(q[0], q[1]) <= 15 and q[2] < -35)
    clamp_scr = c.solids("growth", "stage_screws", "clamp_screw",
                         where=lambda q: math.hypot(q[0], q[1]) <= 15 and q[2] >= -35)
    studs = c.solids("growth", "stage_post_studs", "stud")

    # ---------------------------------------------------------------- stock, laid out on the bench
    custom = ["stage_posts", "stage_plate", "stage_clamp_px", "stage_clamp_mx", "stage_shield_lower",
              "stage_shield_upper"]
    z_bench = -130.0
    lay, blanks, x = {}, [], -120.0
    for n in custom:
        b = np.array(c.items[n].mesh.bounds)
        cx, cy = (b[0] + b[1]) / 2, (b[2] + b[3]) / 2
        w = b[1] - b[0]
        off = np.array([x + w / 2 - cx, 160.0 - cy, z_bench - b[4]])
        lay[n] = off
        if n == "stage_posts":            # 111309 rod, 0.250 in. OD: one length per post, 2 mm over
            for k, s in enumerate(g["stage_posts"]["solids"]):
                p = s[0]
                px, py = p[:, 0].mean(), p[:, 1].mean()
                nm = c.rod(f"rod{k}", (px, py, p[:, 2].min() - 1.0), (0, 0, 1), 0.125 * IN, float(np.ptp(p[:, 2])) + 2.0)
                lay[nm], blanks = off, blanks + [nm]
        elif n == "stage_plate":          # 111307 sheet, 0.120 in.: a 58 mm square cut from the 6 x 6 in. sheet
            nm = c.box("sheet", (cx - 29, cx + 29, cy - 29, cy + 29, b[4], b[4] + 0.120 * IN))
            lay[nm], blanks = off, blanks + [nm]
        elif n.startswith("stage_clamp"):  # 111301 bar, 0.375 x 1 in.: one 16 mm length per half
            nm = c.box(f"bar_{n[-2:]}", (cx - 0.1875 * IN, cx + 0.1875 * IN, cy - 0.5 * IN, cy + 0.5 * IN,
                                         b[4] - 2, b[4] + 9.5))
            lay[nm], blanks = off, blanks + [nm]
        else:                              # Mo foil, 0.25 mm: sheared 40 mm squares
            nm = c.box(f"foil_{n[-5:]}", (cx - 20, cx + 20, cy - 20, cy + 20, b[4], b[4] + 0.25), color="#9a9ca1")
            lay[nm], blanks = off, blanks + [nm]
        x += w + 26.0

    c.ground = {"stage_flange", "stage_feedthrough_pins"}
    c.card("Heater stage: from stock to a wired stage",
           ["The 1 in. HeatWave button heater on its custom stage: posts, plate, stem clamp and two molybdenum "
            "shields cut from stock, on an Accu-Glass feedthrough flange.",
            "Every blind hole vents, so no trapped air leaks back during growth."])
    c.stock(custom, blanks, "Cut the stage parts from stock",
            "Posts: 1/4 in. rod · plate: 0.120 in. sheet · clamp: bar",
            "304 from Accu-Glass; shields sheared from 0.25 mm Mo foil", prefer=(250, 35), layout=lay, keep=False,
            seconds=1.6, hold=1.2)

    # ---------------------------------------------------------------- the flange and its connector
    c.fit(["stage_flange", "stage_feedthrough_pins"], (0, 0, -1), 60, "Start from the feedthrough flange",
          "Accu-Glass 15D-4TC2P-450: 2 Type K pairs, 2 power pins",
          "Three blind 4-40 holes added on the vacuum face", prefer=(250, 35), spread=50)
    c.fit(["stage_contacts"], (0, 0, 1), 40, "Crimp the sockets onto the wires",
          "T-1 sockets: Accu-Glass 100190 tool · T-3: 101080 tool",
          "Chromel (+) in the 100980, Alumel (-, magnetic) in the 100990", focus=["stage_contacts", "stage_flange"],
          prefer=(250, 30), spread=50)
    c.fit(["stage_connector"], (0, 0, -1), 50, "Seat the in-vacuum connector on the insert",
          "Accu-Glass 100970 PEEK connector, captive vented 4-40 screws",
          "Sockets trapped between the two PEEK halves", focus=["stage_connector", "stage_flange"],
          prefer=(250, 30), spread=50)

    # ---------------------------------------------------------------- studs, posts, plate, shields
    c.fasten(studs, [], (0, 0, -1), "Thread the three studs into the flange",
             "Vented 4-40 x 1/2 in. set screws (210426) · 0.050 in. hex key",
             "The vent runs along each stud: no trapped air", focus=studs + ["stage_flange"],
             prefer=(250, 30), spread=50, star=False, thread=8.0, each=0.6)
    c.fit(["stage_posts"], (0, 0, -1), 50, "Spin the posts onto the studs",
          "3 posts, 2.551 in., cross-drilled vents · by hand, snug", "Vents face out", prefer=(250, 25), spread=50)
    c.fit(["stage_plate"], (0, 0, -1), 40, "Set the 54 mm plate on the posts", "304 plate with stem and lead holes",
          "3.1 mm to the cross bore once inside", focus=["stage_plate", "stage_posts"], prefer=(250, 30), spread=50)
    c.fasten(post_scr, [], (0, 0, -1), "Screw the plate to the posts",
             "3 vented 4-40 x 1/4 in. socket heads (210003) · 3/32 in. hex key", "Snug; no torque given",
             focus=post_scr + ["stage_plate"], prefer=(250, 35), spread=50, star=False, thread=6.0, each=0.6)
    c.fit(["stage_shield_lower"], (0, 0, -1), 25, "Lay the lower Mo shield on the plate",
          "Molybdenum disc, 0.25 mm: holes for the stem, leads and screws", "It sends the heat back toward the button",
          focus=["stage_shield_lower", "stage_plate"], prefer=(250, 35), spread=50)

    # ---------------------------------------------------------------- heater, clamp, thermocouple
    heater = ["heater_body", "heater_element", "heater_leads"]
    c.fit(heater, (0, 0, -1), 70, "Bring in the HeatWave button heater",
          "HeatWave 102746-01, 1 in. button on an alumina stem", "Handle it by the stem; no bare fingers on the button",
          focus=heater + ["stage_plate"], prefer=(250, 25), spread=50)
    c.fit(["stage_shield_upper"], (0, 0, 1), 25, "Slide the upper Mo shield up the stem",
          "Molybdenum disc, 0.25 mm, 7 mm stem hole", "It goes on before the clamp: it can't pass the button",
          focus=["stage_shield_upper", "heater_body"], prefer=(250, 15), spread=50)
    c.fit(["stage_clamp_px", "stage_clamp_mx"], {"stage_clamp_px": (-1, 0, 0), "stage_clamp_mx": (1, 0, 0)}, 30,
          "Close the clamp halves on the stem's groove",
          "Split 304 clamp: its rib sits in the stem's clip groove", "The stem is the only heat path into the mount",
          focus=["stage_clamp_px", "stage_clamp_mx", "heater_body"], prefer=(250, 20), spread=50)
    sides = {n: ((-1, 0, 0) if c.center([n])[0] > 0 else (1, 0, 0)) for n in clamp_scr}
    c.fit(clamp_scr, sides, 18, "Clamp the stem: two screws across the split",
          "2 vented 4-40 x 3/8 in. socket heads (210005) · 3/32 in. hex key",
          "Heads on alternate sides, in counterbores",
          focus=clamp_scr + ["stage_clamp_px", "stage_clamp_mx", "heater_body"], prefer=(90, 30), spread=50, margin=1.3)
    c.fasten(mount_scr, [], (0, 0, 1), "Screw the clamp down through plate and shield",
             "2 vented 4-40 x 1/4 in. socket heads, up from below · 3/32 in. hex key",
             "The key fits between the posts", focus=mount_scr + ["stage_plate", "stage_clamp_px"],
             prefer=(250, -10), spread=50, star=False, thread=6.0, each=0.6)
    c.fit(["heater_tc", "heater_tc_wires"], (0, 0, 1), 45, "Push the thermocouple up the stem bore",
          "HeatWave 101689-01 Type K, to the top of the bore", "It reads the button from inside the stem",
          focus=["heater_tc", "heater_body"], prefer=(250, 15), spread=50)

    # ---------------------------------------------------------------- wiring
    c.fit(["heater_inline_connectors"], (0, 0, 1), 20, "Join the heater leads to the inline connectors",
          "HeatWave 101470-03 connectors on both leads", "Leads stay straight; no sharp bends at the stem",
          focus=["heater_inline_connectors", "heater_leads"], prefer=(250, 15), spread=50)
    c.fit(["heater_power_wires", "heater_tc_extension"], (0, 0, 1), 0.0, "Run the copper and thermocouple wires down",
          "16 AWG OFE copper (111321) to the T-3 sockets", "Thermocouple wires to the T-1 sockets, polarity checked",
          focus=["heater_power_wires", "stage_connector", "heater_inline_connectors"], prefer=(250, 15), spread=50)
    c.fit(["heater_beads"], (0, 0, 1), 0.0, "Thread ceramic beads over the copper runs",
          "HeatWave 101471-01 fish-spine beads", "Bare copper never touches the posts or plate",
          focus=["heater_beads", "stage_connector", "stage_plate"], prefer=(250, 15), spread=50)
    c.orbit("The heater stage, ready to go into the cell", "Raised into the bottom port as one piece",
            "Every blind hole vents: vented screws, studs and posts", seconds=6.0, degrees=140, el=22, az0=240)
    return c.close(dict(source="design/growth/cad/model.py (stage from cad/library/heatwave-labs/102746/stage.py)",
                        order="cad/library/heatwave-labs/102746/render.py build-up, upper shield before the clamp"))


if __name__ == "__main__":
    main(E.args_quick())
