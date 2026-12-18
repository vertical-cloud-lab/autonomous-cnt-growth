#!/usr/bin/env python3
"""Bench and frame: the T-slot frame, shelf and deck plates, gas-panel posts, furnace platform and shims, and
the cell stands (PR 70, ping B).

Order and wording follow the growth module's assembly instructions, steps 1, 2, 4, 5 and 6
(design/growth/build/ASSEMBLY.md); parts are the growth model's frame group (design/growth/cad/groups/frame.py).
Custom pieces: the deck plates (G71, G71a) and shelf plates (G72, G72a) cut and machined from 6061 sheet, the
furnace platform (G61) and its four faced shims (G61a), the two cell stands (G60), and the T-slot rails that
McMaster cuts to length and taps (G70 to G70d). Tools and checks are the instructions' own; no torque is given
for the T-slot fasteners ("snug").

    xvfb-run -a -s "-screen 0 1920x1080x24" python design/build-animations/clips/bench_frame.py [--quick]
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import engine as E  # noqa: E402


def split(c, model, part, groups: dict) -> dict:
    """Split a part's solids into named items by a test on (lo, hi, center) of each solid."""
    sol = c.data[model][part]["solids"]
    col = c.data[model][part]["color"]
    out = {}
    taken = set()
    for name, test in groups.items():
        pick = []
        for k, s in enumerate(sol):
            if k in taken:
                continue
            lo, hi = s[0].min(0), s[0].max(0)
            if test(lo, hi, np.asarray(s[2])):
                pick.append(s)
                taken.add(k)
        if pick:
            out[name] = c.add(name, E.mesh_of(pick), col)
    left = [s for k, s in enumerate(sol) if k not in taken]
    if left:
        out["rest"] = c.add(f"{part}_rest", E.mesh_of(left), col)
    return out


def main(quick: bool) -> dict:
    c = E.Clip("bench-frame", "Bench and frame: from cut rails to a level deck", quick=quick)
    c.load("growth")
    long_ = lambda lo, hi, cc: (hi - lo).max() > 400                       # noqa: E731
    vert = lambda lo, hi, cc: (hi - lo)[2] > 400                           # noqa: E731
    lower = split(c, "growth", "frame", {
        "legs": vert,
        "feet": lambda lo, hi, cc: cc[2] < -962,
        "ring_lower": long_,
        "tnuts_shelf": lambda lo, hi, cc: sorted((hi - lo).round())[:2] == [4.0, 15.0] and cc[2] > -910,
        "gussets_lower": lambda lo, hi, cc: True})
    top = split(c, "growth", "frame_top", {
        "ring_top": long_,
        "tnuts_deck": lambda lo, hi, cc: sorted((hi - lo).round())[:2] == [4.0, 15.0],
        "gussets_top": lambda lo, hi, cc: True})
    shelf_l = c.part("growth", "shelf", "shelf_left", where=lambda q: q[0] < -180)
    shelf_r = c.part("growth", "shelf", "shelf_right", where=lambda q: q[0] >= -180)
    deck_l = c.part("growth", "deck", "deck_left", where=lambda q: q[0] < -180)
    deck_r = c.part("growth", "deck", "deck_right", where=lambda q: q[0] >= -180)
    shelf_scr = c.solids("growth", "shelf_screws", "shelf_scr")
    deck_scr = c.solids("growth", "deck_screws", "deck_scr")
    c.parts("growth", ["controls_hangers", "gas_panel_posts", "gas_panel_screws", "furnace_riser", "furnace_shims",
                       "cell_stand"])
    riser_scr = c.solids("growth", "furnace_riser_screws", "riser_scr")
    stand_scr = c.solids("growth", "cell_stand_screws", "stand_scr")
    c.ground = {deck_l, deck_r, shelf_l, shelf_r}      # never ghosted as foreground clutter at the frame edge

    def drive(screws, title, line1, line2="Snug; no torque given", **kw):
        c.fasten(screws, [], c.screw_dir(screws[0]), title, line1, line2, star=False, thread=10.0, each=0.25,
                 **kw)

    c.card("Bench and frame: from cut rails to a level deck",
           ["The growth module stands on a 30 mm T-slot frame with a 1/4 in. aluminum shelf and a 1/2 in. "
            "aluminum deck. The deck carries the cell stands, the furnace platform and the gas-panel posts.",
            "Built in the order of the growth module's assembly instructions, steps 1, 2, 4, 5 and 6."])

    # ---------------------------------------------------------------- stock: the plates from sheet
    plates = [deck_l, deck_r, shelf_l, shelf_r]
    blanks, lay = [], {}
    for n in plates:
        b = np.array(c.items[n].mesh.bounds)
        dz = (-306.5 - (b[4] + b[5]) / 2)
        dy = 0.0 if n.startswith("deck") else -700.0
        lay[n] = (0.0, dy, dz)
        nm = c.box(f"blank_{n}", (b[0] - 5, b[1] + 5, b[2] - 5, b[3] + 5, b[4], b[5]))
        lay[nm] = lay[n]
        blanks.append(nm)
    c.stock(plates, blanks, "Cut and machine the deck and shelf plates",
            "Deck: 1/2 in. 6061 · shelf: 1/4 in. 6061 (McMaster sheet)",
            "Deck: 150 mm stage hole, 60 mm exhaust hole, M6 holes", prefer=(250, 45), layout=lay, keep=False)

    # ---------------------------------------------------------------- step 1: lower frame
    c.fit([lower["legs"], lower["feet"]], (0, 0, -1), 300, "Stand up the six legs on their leveling mounts",
          "30 mm T-slot rail, 717.5 mm, tapped M8 at the foot (McMaster)",
          "5.5 mm of stem under the jam nut: leg ends 32.5 mm up", prefer=(240, 25), margin=1.08)
    c.fit([lower["ring_lower"], lower["tnuts_shelf"]], (0, 0, -1), 160, "Join the legs with the shelf ring",
          "2 x 705, 2 x 675 and 5 x 540 mm rails; 22 T-nuts in the top slots",
          "Count the T-nuts before closing a rail: they can't be added later",
          focus=[lower["ring_lower"], lower["legs"]], prefer=(240, 30), margin=1.08)
    c.fit([lower["gussets_lower"]], (0, 0, 1), 60, "Fix every rail end with a gusset bracket",
          "18 gusset brackets, M6 button heads · 4 mm hex key, ball end",
          "Diagonals equal within 2 mm; level within 1 mm over the bench",
          focus=[lower["gussets_lower"], lower["ring_lower"]], prefer=(235, 10), spread=70, margin=1.2)
    # ---------------------------------------------------------------- step 2: shelf
    c.fit([shelf_l, shelf_r], (0, 0, -1), 200, "Drop in the two shelf plates",
          "1/4 in. 6061, notched at the legs", "Seam over the cross-rail pair",
          focus=[shelf_l, shelf_r, lower["legs"]], prefer=(240, 35), margin=1.08)
    drive(shelf_scr, "Screw the shelf down", "22 M6 x 12 button heads into the T-nuts · 4 mm hex key",
          "Snug: each screw pulls its nut up against the slot lip", focus=shelf_scr + [shelf_l, shelf_r],
          prefer=(240, 50), margin=1.08)
    c.fit(["controls_hangers"], (0, 0, -1), 160, "Fit the hanger rails for the controls enclosure",
          "Two 675 mm rails between the back legs, gusset brackets · 4 mm hex key",
          "436.6 mm apart: the enclosure feet's hole pitch", focus=["controls_hangers", lower["legs"]],
          prefer=(60, 20), spread=70, margin=1.08)
    # ---------------------------------------------------------------- step 4: top ring and deck
    c.fit([top["ring_top"], top["tnuts_deck"]], (0, 0, -1), 160, "Close the top ring",
          "2 x 705, 2 x 675 and 6 x 540 mm rails; T-nuts in the top slots",
          "30 T-nuts for the deck, 3 in the back rail for the gas panel",
          focus=[top["ring_top"], lower["legs"]], prefer=(240, 35), margin=1.08)
    c.fit([top["gussets_top"]], (0, 0, 1), 60, "Fix the top ring with 20 gusset brackets",
          "M6 button heads and drop-in nuts · 4 mm hex key, ball end", "Snug; no torque given",
          focus=[top["gussets_top"], top["ring_top"]], prefer=(235, 10), spread=70, margin=1.2)
    c.fit([deck_l, deck_r], (0, 0, -1), 220, "Lay the two deck plates",
          "1/2 in. 6061, stage hole right of the seam",
          "Seam step under 0.3 mm: shim the thinner plate if not",
          focus=[deck_l, deck_r, lower["legs"]], prefer=(240, 40), margin=1.08)
    drive(deck_scr, "Screw the deck down", "M6 x 20 button heads into the top-ring T-nuts · 4 mm hex key",
          "Stage and exhaust holes line up over the pump", focus=deck_scr + [deck_l, deck_r], prefer=(240, 55),
          margin=1.08)
    # ---------------------------------------------------------------- step 5: gas-panel posts
    c.fit(["gas_panel_posts"], (0, 0, -1), 200, "Bolt the two gas-panel posts to the deck",
          "480 mm T-slot posts, two gusset brackets each · 4 mm hex key",
          "Posts plumb within 1 mm over their height", focus=["gas_panel_posts", deck_l],
          prefer=(60, 25), spread=70, margin=1.10)
    # ---------------------------------------------------------------- step 6: furnace platform, shims, stands
    c.fit(["furnace_riser"], (0, 0, -1), 120, "Lay the furnace platform on the deck",
          "1/2 in. 6061 offcut, four counterbored M6 holes", "Over its four tapped holes in the deck",
          focus=["furnace_riser"], prefer=(240, 40), margin=1.25)
    drive(riser_scr, "Screw the platform down", "4 M6 x 20 button heads in the counterbores · 4 mm hex key",
          focus=riser_scr + ["furnace_riser"], prefer=(240, 50), margin=1.25)
    c.fit(["furnace_shims"], (0, 0, -1), 60, "Set a shim under each furnace foot",
          "32 mm 6061 discs, faced to the measured thickness",
          "4.5 mm nominal puts the tube axis 300.0 mm above the deck", focus=["furnace_shims", "furnace_riser"],
          prefer=(240, 40), margin=1.25)
    c.fit(["cell_stand"], (0, 0, -1), 150, "Set the cell stands either side of the stage hole",
          "Two 2 x 4 in. 6061 blocks with bored cradles", "Cradle bottoms coplanar within 0.1 mm (straightedge)",
          focus=["cell_stand"], prefer=(240, 30), margin=1.3)
    drive(stand_scr, "Screw the stands down from under the deck",
          "8 M6 x 25 button heads · 4 mm hex key, ball end", focus=stand_scr + ["cell_stand"],
          prefer=(235, -25), spread=80, margin=1.3)
    c.orbit("The bench, ready for the cell and the gas panel", "T-slot frame, shelf and deck, posts, platform "
            "and stands", "Next: the reaction chamber and gas-panel clips", seconds=6.0, degrees=100, el=25,
            az0=215)
    return c.close(dict(source="design/growth/cad/groups/frame.py",
                        instructions="design/growth/build/ASSEMBLY.md steps 1, 2, 4, 5, 6"))


if __name__ == "__main__":
    main(E.args_quick())
