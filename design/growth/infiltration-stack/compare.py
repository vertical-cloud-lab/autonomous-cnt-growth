#!/usr/bin/env python3
"""The stacked, robot-loaded infiltration furnace against route C (PR 123): parts cost, pace, minutes in air (issue 119).

Estimate, nothing bought or built. The stack is proposed (Rob, issue 119 comment); the parts split, the extra parts and
the step times are agent-proposed. Route C's parts and steps are imported from
metrology/pore-structure/infiltration/routes.py (read only), so the two stay on the same inputs; the heat numbers
(cooling time) come from out/heat.json (heat.py) and the geometry from cad/model.py's parameters.

    python design/growth/infiltration-stack/compare.py     # writes out/compare.md and out/compare.json
"""
from __future__ import annotations

import importlib.util
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = HERE / "out"
_spec = importlib.util.spec_from_file_location("routes", ROOT / "metrology/pore-structure/infiltration/routes.py")
RT = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(RT)

# ---- parts (item, low, high, basis, record: keep / change / drop / add) -------------------------------------------
# PS50 to PS56 are route C's lines (metrology/bom.csv, qty 0); IS01 to IS10 are the new lines (PS70 to PS79 in records-proposals.md)
# (records-proposals.md). Route C's own numbers are routes.py's PARTS["c"].
STACK = [
    ("PS50", "Tube furnace for infiltration, 2 in. (50 mm OD) tube, 120 V: the same furnace as option C's GC01", 3498, 3498,
     "GC01 fetched 2026-12-15 (MTI OTF1200XS50V110). PS50 now names OTF1200XS25V110, the 1 in. tube furnace (as G1, "
     "3,396), which cannot take option C's sled: change (route C too)", "change"),
    ("PS51", "Quartz tube, 50 mm OD x 1,000 mm, and two KF50 couplings", 500, 1500, "estimate (routes.py)", "keep"),
    ("PS52", "Load lock and magnetic transfer arm", 0, 0, "dropped: the robot loads a drawer at the tube's open end",
     "drop"),
    ("PS53", "C2H4 and H2 mass flow controllers (2, as G24 and G25)", 3682, 3682, "2 x 1,841, fetched 2026-12-09",
     "keep"),
    ("PS54", "Valves, fittings, filters, lines from the gas cabinet", 1500, 3500, "estimate (routes.py)", "keep"),
    ("PS55", "Exhaust tie-in (the hood's 4 in. duct to the ceiling) and a second flammable-gas detector", 1500, 4000,
     "estimate (routes.py)", "keep"),
    ("PS56", "Controller I/O, thermocouples, enclosure and bench (route C)", 0, 0,
     "not in the stacked variant: replaced by PS79, PS76 and PS77", "drop"),
    ("IS01", "Argon purge mass flow controller, 2 SLPM (as G26)", 1841, 1841,
     "Alicat MC-2SLPM-D-DB9M kit, fetched 2026-12-09 (G26)", "add"),
    ("IS02", "Furnace slide: two guide rails, 1,000 mm, four carriages, 12.7 mm carriage plate", 450, 1200,
     "estimate (agent): rails 100 to 250 each, carriages 50 to 125 each, plate 50 to 200", "add"),
    ("IS03", "Slide drive: 450 mm stroke screw or belt actuator, stepper and driver, home and end switches, flat "
     "cable chain for the furnace's power and thermocouple", 500, 1500, "estimate (agent)", "add"),
    ("IS04", "Drawer: full-extension slide, 450 mm, and an electric actuator, 400 mm stroke, with position feedback",
     200, 700, "estimate (agent)", "add"),
    ("IS05", "Drawer cap (KF50 blank, machined), 10 mm alumina rod, 300 mm, cap bracket and sled key", 150, 400,
     "estimate (agent)", "add"),
    ("IS06", "Second quartz sled with alumina post (GC17, one more)", 400, 1200, "GC17's quote placeholder", "add"),
    ("IS07", "Frame: 40 mm T-slot posts and beams, feet, brackets, and the 12.7 mm aluminum hood floor", 850, 1500,
     "estimate (agent): about 12 m of 40 mm T-slot at 0.35 to 0.45 USD/cm plus 250 to 500 of plate", "add"),
    ("IS08", "Hood: aluminum walls and roof, polycarbonate door with a coded door switch (as SF20), port shutter and "
     "actuator, exhaust flow switch (as SF19)", 1200, 3000,
     "estimate (agent); SF20 194 fetched 2026-12-10, SF19 32 to 46 search snippet 2026-12-09", "add"),
    ("IS09", "Percent-level O2 sensor on the upper tube's exhaust (REQ-905: O2 at or below 1 % before the flammable "
     "valves open; the drawer lets air into the tube every run)", 400, 1500, "estimate (agent)", "add"),
    ("IS10", "Controller I/O and thermocouples for the upper tube", 800, 2000,
     "estimate (agent): route C's PS56 (1,500 to 4,000) less its enclosure and bench", "add"),
]
# suggested ids in metrology/bom.csv, next to route C's lines (records-proposals.md)
PS_ID = {f"IS{i:02d}": f"PS{69 + i}" for i in range(1, 11)}


def tube_volume_l(bore_mm=44.0, length_mm=1000.0):
    return math.pi / 4 * (bore_mm / 1000) ** 2 * (length_mm / 1000) * 1000


def main() -> int:
    heat = json.loads((OUT / "heat.json").read_text())
    cool = heat["cool_minutes"]
    c_lo = sum(x[1] for x in RT.PARTS["c"])
    c_hi = sum(x[2] for x in RT.PARTS["c"])
    fix = 3498 - RT.PARTS["c"][0][1]                    # route C with PS50 as the 2 in. furnace (GC01)
    s_lo = sum(x[2] for x in STACK)
    s_hi = sum(x[3] for x in STACK)
    vol = tube_volume_l()
    purge = (5 * vol / 2.0, 1.5 * 5 * vol / 2.0)         # 5 volumes at 2 SLPM; high: a mixing factor of 1.5 (estimate)
    hand = (106 / 60, 131 / 60)                          # one robot hand-off, lab-layout S1 to S3 (routes.py)
    steps = [
        ("Drawer opens, the robot places the carrier, drawer shuts", *hand, "one hand-off, 106 to 131 s "
         "(design/lab-layout cycle times S1 to S3, as routes.py)"),
        ("Ar purge of the air the drawer let in (5 tube volumes, REQ-905)", *purge,
         f"{vol:.2f} L tube (44 mm bore, 1,000 mm) at 2 SLPM; high with a mixing factor of 1.5 (estimate)"),
        ("Furnace (held at 900 C) slides 250 mm over the sample; the sample comes up to temperature", 2.0, 4.0,
         "estimate (agent): quartz, sled and carrier, no furnace ramp"),
        ("Partial infiltration at 900 C", RT.STEPS["infiltrate"][1], RT.STEPS["infiltrate"][2],
         "routes.py STEPS (BYU's coating rates)"),
        ("Furnace slides back; Ar purge of the C2H4 while the sample cools", max(purge[0], cool["to_200C_then_shelf"]),
         max(purge[1], cool["still_air"]), "the longer of the purge and the cooling: 200 C (low) or 60 C in still air "
         "(high), heat.py"),
        ("Drawer opens, the robot picks the carrier, drawer shuts", *hand, "as above"),
    ]
    up_lo, up_hi = sum(s[1] for s in steps), sum(s[2] for s in steps)
    base_lo, base_hi = RT.BASE
    runs = (round(RT.DAY_MIN / base_hi), round(RT.DAY_MIN / base_lo))
    robot = RT.STEPS["robot"]
    out = dict(stack_parts_usd=[s_lo, s_hi], route_c_parts_usd=[c_lo, c_hi], saving_usd=[c_lo - s_lo, c_hi - s_hi],
               route_c_ps50_fixed_usd=[c_lo + fix, c_hi + fix],
               upper_tube_cycle_min=[round(up_lo, 1), round(up_hi, 1)], growth_cycle_min=list(RT.BASE),
               runs_per_day=list(runs), robot_extra_min=[robot[1], robot[2]], tube_volume_l=round(vol, 2))
    OUT.mkdir(exist_ok=True)
    (OUT / "compare.json").write_text(json.dumps(out, indent=1) + "\n")
    md = ["# Stacked, robot-loaded infiltration furnace against route C (generated by `compare.py`; do not edit)", "",
          "**Estimate, nothing bought or built.** The stack is proposed (Rob); the parts split and step times are "
          "agent-proposed. Route C's lines and steps are read from "
          "[`routes.py`](../../../../metrology/pore-structure/infiltration/routes.py).", "",
          "## Parts", "",
          f"**Stacked: {s_lo:,.0f} to {s_hi:,.0f} USD. Route C: {c_lo:,.0f} to {c_hi:,.0f} USD** (routes.py). The "
          f"stack saves {c_lo - s_lo:,.0f} to {c_hi - s_hi:,.0f} USD, mostly the load lock and transfer arm "
          "(PS52), less the slide, drawer, frame, hood, purge controller and O2 sensor it adds. With PS50 corrected "
          f"to the 2 in. furnace in both, route C is {c_lo + fix:,.0f} to {c_hi + fix:,.0f} USD and the saving "
          f"{c_lo + fix - s_lo:,.0f} to {c_hi + fix - s_hi:,.0f} USD.", "",
          "| Line | Item | Low (USD) | High (USD) | Basis | Record |", "|---|---|---|---|---|---|"]
    for i, item, lo, hi, basis, rec in STACK:
        md.append(f"| {PS_ID.get(i, i)} | {item} | {lo:,.0f} | {hi:,.0f} | {basis} | {rec} |")
    md += [f"| | **Total** | **{s_lo:,.0f}** | **{s_hi:,.0f}** | | |", "",
           "## Pace", "",
           f"The upper tube's cycle is {up_lo:.0f} to {up_hi:.0f} min per forest against the growth tube's "
           f"{base_lo:.0f} to {base_hi:.0f} min, so with infiltration run in parallel the growth tube never waits: "
           f"{runs[0]} to {runs[1]} runs a day, as route C. Only at the fastest growth and the slowest infiltration "
           f"({base_lo:.0f} against {up_hi:.0f} min) would the upper tube set the pace, by about {up_hi - base_lo:.0f} "
           "min. The robot's extra work is the same "
           f"as route C's: two hand-offs, {robot[1]:.0f} to {robot[2]:.0f} min a run (routes.py), and it stays at one "
           "parking spot for the lock's lid and the upper tube (robot_path.md), so it drives no farther than route "
           "C's robot does when route C's furnace stands beside the lock.", "",
           "| Upper tube step | Low (min) | High (min) | Basis |", "|---|---|---|---|"]
    for name, lo, hi, basis in steps:
        md.append(f"| {name} | {lo:.1f} | {hi:.1f} | {basis} |")
    md += [f"| **Cycle** | **{up_lo:.1f}** | **{up_hi:.1f}** | |", "",
           "## Minutes in air", "",
           "Both routes take the forest out of the lock's lid, weigh it on the balance (a separate dock, ping A) and "
           "set it in the infiltration tube: about 3 to 6 min in room air (estimate: a pick, two short drives, the "
           "balance's settling and a place). The difference comes after: route C's load lock pumps and purges only the "
           "lock, while the stack's drawer lets air into the whole upper tube, which the 5-volume Ar purge "
           f"({purge[0]:.1f} to {purge[1]:.1f} min) clears before heating. The forest sits in that thinning air at room "
           "temperature; no oxygen meets it hot if the O2 check (PS78) holds the furnace back. Untested either way "
           "(route C's POC item applies to both).", "",
           "## What stops when one furnace is down", "",
           "| Down | Stacked | Route C |", "|---|---|---|",
           "| Upper (infiltration) furnace, its slide or drawer | Growth goes on; forests that need infiltration wait "
           "in storage. Service is at 1.3 to 2.0 m above the floor, from a step platform, over the running growth "
           "enclosure (the hood's door switch cuts only the upper tube's flammable valves; to confirm with BYU EHS) | "
           "Growth goes on; service at bench height |",
           "| Growth furnace | Stored forests can still be infiltrated. The growth lid opens clear of the stack (50 mm "
           "at 60 deg, report.md) and the tube slides out along x under the hood's floor | The same, with no stack "
           "overhead |",
           "| Robot | Both stop being loaded (no other loader for either tube) | Both stop (the robot carries between "
           "the lock and the second furnace's load lock) |",
           "| A gas alarm or lost exhaust flow | The cabinet's shutoff stops both tubes' flammable gas; a hood-only "
           "exhaust fault (SF19 on the hood's duct) stops only the upper tube if its interlock is wired per tube | The "
           "same |",
           "| The upper hood's exhaust fan | The upper tube stops; the growth enclosure's exhaust is separate | The "
           "same |", ""]
    (OUT / "compare.md").write_text("\n".join(md))
    print(json.dumps(out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
