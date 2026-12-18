#!/usr/bin/env python3
"""Gas panel: the machined plate, spacers and brackets, the valves and MFCs, the bent tubing and the
pressure-decay check (PR 70, ping B).

Order and wording follow the growth module's assembly instructions, steps 5, 16, 17 and 18
(design/growth/build/ASSEMBLY.md); parts are the growth model's gas group (design/growth/cad/groups/gas.py).
Custom pieces: the 1/4 in. 6061 panel plate (G73), the valve, MFC and manual-valve spacers (G93, G77), the
metering-valve channel and vent brackets (G94), the V8 base plate (G93b) and the 43 tubes of the cut list
(design/growth/cad/out/gas_cut_list.csv). Torques and turns are the instructions' own: M5 into the valve bodies
2.5 N m; Swagelok 1/4 in. nuts 1-1/4 turns past finger-tight with a back-up wrench.

    xvfb-run -a -s "-screen 0 1920x1080x24" python design/build-animations/clips/gas_panel.py [--quick]
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import engine as E  # noqa: E402

PANEL = ["gas_spacers", "gas_spacers_mfc", "gas_spacers_hv", "gas_valves", "gas_valves_sw", "gas_valves_no",
         "mfc_c2h4", "mfc_h2", "mfc_o2mix", "mfc_he", "mfc_ar", "gas_manual_valves", "gas_filters",
         "gas_check_valves", "gas_tees", "gas_cross", "gas_metering_valve", "gas_brackets", "gas_mfc_connectors",
         "screws_m5x16", "nuts_m5"]
DECK = ["gas_spacers_deck", "screws_m5x8", "screws_m5x16_deck", "gas_valves_deck", "gas_valves_no_deck",
        "gas_brackets_deck", "screws_m5x12_deck", "screws_m5x18", "gas_bulkhead", "gas_tees_deck", "gas_kf_adapter",
        "gas_kf_ring", "gas_kf_clamp"]


def main(quick: bool) -> dict:
    c = E.Clip("gas-panel", "Gas panel: plate, valves, MFCs and tubing", quick=quick)
    c.load("growth")
    c.parts("growth", ["deck", "gas_panel_posts", "gas_panel"] + PANEL + DECK)
    c.ground = {"deck"}
    m5 = c.solids("growth", "screws_m5x20", "m5_")
    s832 = c.solids("growth", "screws_832", "s832_")
    panel_scr = c.solids("growth", "gas_panel_screws", "m6_")
    cols = c.part("growth", "gas_lines", "lines_columns", where=lambda q: q[2] > -170 and q[1] > 150)
    header = c.part("growth", "gas_lines", "lines_header", where=lambda q: q[2] <= -170 and q[1] > 150)
    feed = c.part("growth", "gas_lines", "lines_feed", where=lambda q: q[1] <= 150)

    b = np.array(c.items["gas_panel"].mesh.bounds)
    plate_stock = c.box("plate_stock", (b[0] - 3, b[1] + 3, b[2], b[3], b[4] - 3, b[5] + 3))
    c.card("Gas panel: plate, valves, MFCs and tubing",
           ["Five gases come down five columns on a machined aluminum plate: lockable valve, filter, mass flow "
            "controller, shutoff valve and check valve, into one header and down to the run/vent block.",
            "Built in the order of the growth module's assembly instructions."])
    c.show(["deck"])
    c.stock("gas_panel", plate_stock, "Machine the gas panel plate",
            "1/4 in. 6061 plate (McMaster 89155K116), 710 x 523 mm",
            "CNC: M5 and 8-32 clearance holes for every valve and MFC", prefer=(270, 15), keep=False)
    c.fit(["gas_panel_posts"], (0, 0, -1), 200, "Bolt the two T-slot posts to the deck",
          "480 mm posts, 2 gusset brackets each · 4 mm hex key", "Posts plumb within 1 mm over their height",
          focus=["gas_panel_posts"], prefer=(250, 20), spread=60)
    c.fit(["gas_panel"], (0, -1, 0), 160, "Hang the plate on the posts",
          "Gas panel plate, machined from 1/4 in. 6061", "From behind: the parts go on its front face",
          focus=["gas_panel", "gas_panel_posts"], prefer=(70, 20), spread=60)
    c.fasten(panel_scr, [], c.screw_dir(panel_scr[0]), "Screw the plate to the posts and back rail",
             "9 M6 x 12 button heads into T-nuts · 4 mm hex key", "Snug; no torque given",
             focus=["gas_panel"] + panel_scr, prefer=(250, 15), spread=60, star=False, each=0.3)

    # ---------------------------------------------------------------- spacers, valves, MFCs (step 16)
    c.fit(["gas_spacers", "gas_spacers_mfc", "gas_spacers_hv"], (0, 1, 0), 80, "Set the machined spacers on the plate",
          "15 spacers, 6061: valves, MFCs and lockable valves", "They stand each part off the plate to the tube plane",
          focus=["gas_panel", "gas_spacers_hv", "gas_spacers"], prefer=(250, 15), spread=60)
    c.fit(["gas_valves", "gas_valves_sw", "gas_valves_no"], (0, 1, 0), 120,
          "Fit the diaphragm valves, flow arrows down",
          "Swagelok DP valves: V1, V2, V3, purge V6 and V7", "Lowest first, so nothing fitted is in the way",
          focus=["gas_valves", "gas_valves_sw", "gas_valves_no"], prefer=(250, 15), spread=60)
    c.fit(["mfc_c2h4", "mfc_h2", "mfc_o2mix", "mfc_he", "mfc_ar"], (0, 1, 0), 140,
          "Fit the five mass flow controllers",
          "Alicat MC MFCs: C2H4, H2, O2 mix, He, Ar from left to right", "Flow arrows down, toward the header",
          focus=["mfc_c2h4", "mfc_ar", "gas_spacers_mfc"], prefer=(250, 15), spread=60)
    c.fit(["gas_manual_valves", "gas_filters"], (0, 1, 0), 120, "Fit the lockable valves and filters on top",
          "Swagelok lockable valves HV1 to HV5, 7 µm filters", "Closed and locked before any line holds gas",
          focus=["gas_manual_valves", "gas_filters"], prefer=(250, 15), spread=60)
    c.fasten(m5, [], c.screw_dir(m5[0]), "Screw the valves on from behind",
             "40 M5 x 20 through plate and spacers · 4 mm hex key", "Torque: 2.5 N m into the valve bodies",
             focus=["gas_panel"] + m5, prefer=(70, 15), spread=60, star=False, each=0.25)
    c.fasten(s832, [], c.screw_dir(s832[0]), "Screw the MFCs on from behind",
             "10 8-32 x 7/8 in. socket heads · 9/64 in. hex key", "Into the MFC bases; snug",
             focus=["gas_spacers_mfc"] + s832, prefer=(70, 15), spread=60, star=False, each=0.3)

    # ---------------------------------------------------------------- inline parts and the run/vent block (step 17)
    c.fit(["gas_check_valves", "gas_tees", "gas_cross", "gas_mfc_connectors"], (0, 1, 0), 100,
          "Fit check valves, tees, the cross and MFC connectors",
          "1/3 psig check valves CV1 to CV6; union tees and cross",
          "PTFE tape on the MFCs' 1/8 NPT threads only: two wraps",
          focus=["gas_check_valves", "gas_tees", "gas_cross", "gas_mfc_connectors"], prefer=(250, 15), spread=60,
          margin=1.08)
    c.fit(["gas_brackets", "gas_metering_valve", "screws_m5x16", "nuts_m5"], (0, 1, 0), 90,
          "Mount the purge metering valve in its channel",
          "Swagelok S-series metering valve on a bent 5052 channel", "It sets the purge flow (REQ-921)",
          focus=["gas_metering_valve", "gas_brackets"], prefer=(250, 20), spread=60)
    c.fit(["gas_spacers_deck", "screws_m5x8", "screws_m5x16_deck", "gas_valves_deck"], (0, 0, -1), 90,
          "Set the run valve V8 on its base plate",
          "Machined V8 base plate: 4 M5 x 8 from below, 2 M5 x 16 down", "V8 closes on loss of power or air",
          focus=["gas_valves_deck", "gas_spacers_deck"], prefer=(240, 30), spread=60)
    c.fit(["gas_brackets_deck", "screws_m5x12_deck", "gas_bulkhead", "gas_valves_no_deck", "screws_m5x18"],
          (0, 0, -1), 90, "Fit the vent angle, bulkhead and vent valve V9",
          "Machined vent angle and V9 bracket · 4 mm hex key", "V9 opens to the vent on loss of power",
          focus=["gas_brackets_deck", "gas_valves_no_deck", "gas_bulkhead"], prefer=(240, 30), spread=60)
    c.fit(["gas_tees_deck", "gas_kf_adapter", "gas_kf_ring", "gas_kf_clamp"], (0, 0, 1), 60,
          "Fit the run/vent tee and the feed into the inlet",
          "Union tees, KF25 adapter, centering ring and clamp", "The feed rises into the inlet tee's branch",
          focus=["gas_tees_deck", "gas_kf_adapter", "gas_kf_ring", "gas_kf_clamp"], prefer=(240, 25), spread=60)

    # ---------------------------------------------------------------- tubing
    for nm, title, l1, l2, foc in (
            (cols, "Cut, bend and fit the column tubes",
             "1/4 in. 316 tube: cutter, deburring tool, MS-HTB-4 bender",
             "Nuts 1-1/4 turns past finger-tight, back-up wrench", ["gas_panel"]),
            (header, "Run the header along the bottom", "Tubes bent to the cut list, 3/4 in. bend radius",
             "Gap-gauge every nut (Swagelok MS-IG-468)", ["gas_check_valves", "gas_cross"]),
            (feed, "Run the feed and vent lines on the deck", "43 tubes in all, each marked 15.2 mm from its ends",
             "Trace each line from cylinder to MFC before opening a valve", ["gas_tees_deck", "gas_valves_deck"])):
        c.fit([nm], (0, 1, 0), 0.0, title, l1, l2, focus=[nm] + foc, prefer=(250, 18), spread=60, seconds=1.2,
              hold=1.0)

    # ---------------------------------------------------------------- pressure-decay check (step 18, procedure)
    c.look(["gas_panel", "gas_valves_deck", "mfc_c2h4", "mfc_ar"], "Leak check: argon pressure decay",
           "Argon only: pressurize, close in, watch the gauge",
           "Pass limit comes from the lab's gas SOP (issue 25), not set", seconds=3.0, prefer=(250, 18))
    c.orbit("The gas panel, ready for its cylinders", "Five columns into one header, run/vent block on the deck",
            "The O2 mix is connected only after the SOP is approved", seconds=6.0, degrees=90, el=20, az0=230,
            names=["gas_panel", "gas_panel_posts", "gas_valves_deck", "gas_kf_adapter"])
    return c.close(dict(source="design/growth/cad/groups/gas.py", instructions="design/growth/build/ASSEMBLY.md "
                        "steps 5, 16, 17, 18"))


if __name__ == "__main__":
    main(E.args_quick())
