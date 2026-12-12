#!/usr/bin/env python3
"""Enclosures: the growth module's controls enclosure (door cut-outs, DIN rows, hung on the bench) and the
safety and control panel (drilled and tapped subpanel, rails and ducts cut to length, the battery tray and
its batteries, the DIN rows) (PR 70, ping B).

Growth controls enclosure: the growth model's controls group (design/growth/cad/groups/controls.py), in the
order of the growth assembly instructions' step 3 (design/growth/build/ASSEMBLY.md). Safety panel: the safety
task's panel model (design/safety/cad/panel.py), drawn there in the enclosure's frame and turned upright here
(meshcache.safety). The panel has no written instructions; the clip follows a panel builder's usual order
(subpanel drilled and tapped on the bench, rails and ducts cut and screwed down, the tray and batteries, the
devices snapped on, then the subpanel into the box), with the screws, slots and seats the model draws: M6 x 10
cap screws (E827) into tapped holes, duct screws through the ducts' own base slots. Custom pieces: the door
cut-outs and DIN rails (G80, G80b), the drilled subpanel and cut rails and ducts (E817 to E821), and the bent
battery tray (E828). The tray's BOM line says two 8-32 screws; the model draws two M6 x 10 (E827); the clip
shows the model and the README lists the mismatch.

    xvfb-run -a -s "-screen 0 1920x1080x24" python design/build-animations/clips/enclosures.py [--quick]
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import engine as E  # noqa: E402

G, S = "growth", "safety"


def group(c, model, part, name, test):
    sol = [s for s in c.data[model][part]["solids"] if test(s[0].min(0), s[0].max(0))]
    return c.add(name, E.mesh_of(sol), c.data[model][part]["color"], c.data[model][part]["opacity"])


def main(quick: bool) -> dict:
    c = E.Clip("enclosures", "Enclosures: controls box and safety panel", quick=quick)
    c.load(G)
    c.load(S)
    c.ground = set()

    def drive(screws, title, line1, line2="Snug; no torque given", **kw):
        c.fasten(screws, [], c.screw_dir(screws[0]), title, line1, line2, star=False, thread=8.0, each=0.3,
                 **kw)

    # ================================================================ growth controls enclosure
    body = group(c, G, "controls_box", "box_body", lambda lo, hi: hi[1] > 56 and lo[1] < 250)
    door = group(c, G, "controls_box", "box_door", lambda lo, hi: hi[1] <= 56)
    feet = group(c, G, "controls_box", "box_feet", lambda lo, hi: lo[1] >= 250)
    c.parts(G, ["controls_subpanel", "controls_din", "contactors", "breakers", "psu_24v", "terminal_blocks",
                "limit_controllers", "limit_controller_adapters", "controls_hangers"])
    hs = c.solids(G, "controls_hanger_screws", "hang_scr")
    hang = [c.add(f"foot_screw{k}", E.mesh_of([c.data[G]["controls_hanger_screws"]["solids"][2 * k],
                                               c.data[G]["controls_hanger_screws"]["solids"][2 * k + 1]]),
                  c.data[G]["controls_hanger_screws"]["color"]) for k in range(4)]
    for n in hs:
        c.items[n].shown = False

    c.card("Enclosures: controls box and safety panel",
           ["Two steel enclosures are fitted out here: the growth module's controls box, hung on the bench, "
            "and the safety and control panel on the wall.",
            "Controls box: the growth assembly instructions, step 3. Safety panel: the safety task's panel "
            "model, in a panel builder's usual order."])
    db = np.array(c.items[door].mesh.bounds)
    door_blank = c.box("door_blank", (db[0], db[1], db[2] + 7, db[3], db[4], db[5]), color="#9a9c9e")
    c.stock([door], [door_blank], "Punch the controls box's door",
            "Saginaw SCE-16H1208LP, 16 x 12 x 8 in.: two 45 mm cutouts",
            "For the two E5CC limit controllers", prefer=(250, 15), keep=False)
    c.show(["controls_subpanel"], state="plain")
    c.fit(["controls_din"], (0, 1, 0), 60, "Screw three DIN rails to the subpanel",
          "35 mm rail cut into three 200 mm pieces", "Off the bench, before the subpanel goes in",
          focus=["controls_din", "controls_subpanel"], prefer=(250, 15), margin=1.2)
    c.fit(["contactors"], (0, 1, 0), 60, "Snap on the top row: four safety contactors",
          "WEG CWBS12-33-30C03 contactors", "An end bracket at both ends of each row",
          focus=["contactors", "controls_subpanel"], prefer=(250, 15), margin=1.2)
    c.fit(["breakers", "psu_24v"], (0, 1, 0), 60, "Snap on the middle row",
          "20 A and 6 A breakers and the 24 V supply", focus=["breakers", "psu_24v", "controls_subpanel"],
          prefer=(250, 15), margin=1.2)
    c.fit(["terminal_blocks"], (0, 1, 0), 60, "Snap on the bottom row",
          "16 terminals, an end cover and 2 ground blocks", "No wiring yet: issue 24 wires it",
          focus=["terminal_blocks", "controls_subpanel"], prefer=(250, 15), margin=1.2)
    c.show(["controls_hangers"], state="plain")
    sub = ["controls_subpanel", "controls_din", "contactors", "breakers", "psu_24v", "terminal_blocks"]
    c.fit([body, feet], (0, 1, 0), 200, "Hold the enclosure against the hanger rails",
          "Saginaw enclosure, feet 436.6 mm apart on the two rails", focus=[body, "controls_hangers"],
          prefer=(240, 20), margin=1.15)
    c.fit(hang, (0, 1, 0), 30, "Fix the four feet to the rails",
          "M6 x 12 button heads with oversized washers · 4 mm hex key", "Feet flat on the rail faces",
          focus=hang + [feet], prefer=(60, 20), spread=80, margin=1.2)
    c.fit(sub, (0, 1, 0), 160, "Bolt the subpanel onto the enclosure's studs",
          "The populated subpanel, from the front", "Mains wiring stays inside the enclosure",
          focus=sub + [body], prefer=(250, 15), margin=1.15)
    c.fit([door], (0, 1, 0), 60, "Close the door", "Opened to 90°, it must clear the front-left leg", focus=[door, body], prefer=(250, 15), margin=1.15)
    c.fit(["limit_controllers"], (0, 1, 0), 80, "Push the two limit controllers into the cutouts",
          "Omron E5CC, packing on, from the front", "Each on its own thermocouple; its relay drops heater power",
          focus=["limit_controllers", door], prefer=(250, 15), margin=1.4)
    c.fit(["limit_controller_adapters"], (0, -1, 0), 60, "Slide each mounting adapter on from behind",
          "It can't pass the cutout: tighten its two screws", "Until the bezel seats on the door",
          focus=["limit_controller_adapters", "limit_controllers"], prefer=(70, 20), spread=80, margin=1.4)

    # ================================================================ safety and control panel
    for n in c.shown():
        c.items[n].shown = False
    names = list(c.data[S])
    rails = [n for n in names if n.endswith(" rail")]
    ducts = [n for n in names if n.endswith(" duct")]
    rail_scr = [n for n in names if " rail screw " in n]
    duct_scr = [n for n in names if " screw (" in n and not n.startswith("tray")]
    tray_scr = [n for n in names if n.startswith("tray screw")]
    fixed = set(rails + ducts + rail_scr + duct_scr + tray_scr + ["panel enclosure", "panel subpanel",
                                                                   "battery tray", "BT1", "BT2"])
    devices = [n for n in names if n not in fixed]
    for n in names:
        c.part(S, n)
    zr = {r: c.center([r])[2] for r in rails}
    rows = {r: [] for r in rails}
    for n in devices:
        z = c.center([n])[2]
        rows[min(rails, key=lambda r: abs(zr[r] - z))].append(n)

    sb = np.array(c.items["panel subpanel"].mesh.bounds)
    sub_blank = c.box("subpanel_blank", (sb[0], sb[1], sb[2], sb[3], sb[4], sb[5]), color="#f4f4f0")
    c.stock(["panel subpanel"], [sub_blank], "Drill and tap the safety panel's subpanel",
            "AutomationDirect SCE-30P24, 11 ga steel: drill and M6 tap",
            "Holes for the rails, ducts and battery tray", prefer=(270, 10))
    c.fit(rails, (0, 1, 0), 60, "Cut the DIN rails to length and lay them on",
          "35 mm slotted steel rail (DN-R35S1), three rows", "Lengths set by the devices on each row",
          focus=rails + ["panel subpanel"], prefer=(270, 10), margin=1.1)
    drive(rail_scr, "Screw the rails down", "M6 x 10 cap screws in free rail slots · 5 mm hex key",
          focus=rail_scr + rails, prefer=(265, 15), margin=1.1)
    c.fit(ducts, (0, 1, 0), 60, "Cut the wire ducts to length", "1.5 x 1.5 in. slotted duct (Iboco T1)",
          "Between the rows and down the right side", focus=ducts + ["panel subpanel"], prefer=(270, 10),
          margin=1.1)
    drive(duct_scr, "Screw the ducts down through their base slots",
          "M6 x 10 cap screws · 5 mm hex key", "Each clear of the subpanel's stud holes",
          focus=duct_scr + ducts, prefer=(265, 15), margin=1.1)
    tb = np.array(c.items["battery tray"].mesh.bounds)
    tray_blank = c.box("tray_blank", (tb[0] - 30, tb[1] + 30, tb[2], tb[2] + 1.9, tb[4] - 40, tb[5] + 40),
                       color="#5f6670")
    c.stock(["battery tray"], [tray_blank], "Cut and bend the battery tray", "14 ga steel sheet, shop-bent",
            "Base, back flange with a screw tab, side walls, front lip", prefer=(250, 25), keep=False)
    c.fit(["battery tray"], (0, 1, 0), 60, "Set the tray on the subpanel", "Lower right, beside the "
          "terminal rail", focus=["battery tray"], prefer=(250, 25), margin=1.4)
    drive(tray_scr, "Screw the tray down", "Two M6 x 10 cap screws through its tab · 5 mm hex key",
          focus=tray_scr + ["battery tray"], prefer=(250, 25), margin=1.4)
    c.fit(["BT1", "BT2"], (0, 0, -1), 60, "Set the two batteries in the tray",
          "Power-Sonic PS-1270 F2: 12 V 7 Ah, two in series for 24 V",
          "The UPS battery: tested yearly, replaced every 3 to 5 years",
          focus=["BT1", "BT2", "battery tray"], prefer=(250, 25), margin=1.3)
    for k, r in enumerate(sorted(rails, key=lambda r: -zr[r])):
        if rows[r]:
            c.fit(rows[r], (0, 1, 0), 50, f"Snap the devices onto rail {r.split()[0]}",
                  "Breakers, relays, I/O and terminals, as the panel model places them",
                  "Each row ends in an end bracket", focus=rows[r] + [r], prefer=(270, 10), margin=1.15)
    c.show(["panel enclosure"], state="plain")
    inside = ["panel subpanel"] + rails + ducts + rail_scr + duct_scr + tray_scr + ["battery tray", "BT1", "BT2"] \
        + devices
    c.fit(inside, (0, 1, 0), 220, "Hang the subpanel in the enclosure",
          "AutomationDirect SCE-30H2408LP, 30 x 24 x 8 in., NEMA 4/12", "On the enclosure's four studs",
          focus=inside + ["panel enclosure"], prefer=(250, 15), margin=1.08)
    c.orbit("The safety panel, ready to wire", "Rails, ducts, devices and batteries on the subpanel",
            "Wiring follows the safety task's drawings", seconds=5.0, degrees=80, el=15, az0=230)
    return c.close(dict(source="design/growth/cad/groups/controls.py; design/safety/cad/panel.py",
                        instructions="design/growth/build/ASSEMBLY.md step 3; safety panel: builder's order"))


if __name__ == "__main__":
    main(E.args_quick())
