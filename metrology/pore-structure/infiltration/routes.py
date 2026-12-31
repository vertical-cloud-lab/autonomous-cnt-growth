#!/usr/bin/env python3
"""Three ways to infiltrate the forests without spoiling the next growth: time per run, runs a day, added parts cost
(issue 122, follow-up of 2026-12-31: "infiltrate first, then droplet").

    python metrology/pore-structure/infiltration/routes.py      # writes out/routes.md and out/routes.json

Every step time and price below is agent-proposed (an estimate with its basis), except where a source is named. Low and
high ends are added up separately, so the range is the widest plausible, not a confidence interval. The growth cycle
and the runs a day are the option C tube's (design/substrate/sputter-module/README.md section 3: 34 to 57 min).
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
DAY_MIN = 24 * 60
BASE = (34.0, 57.0)            # option C growth cycle, min (low, high)

# (step, low, high, basis)
STEPS = {
    "ramp": ("Ramp from growth (750 C) to infiltration (900 C)", 7.5, 15.0,
             "150 K at 10 to 20 K/min (assumed for the MTI OTF-1200X-S)"),
    "infiltrate": ("Partial infiltration at 900 C", 2.0, 10.0,
                   "BYU coats about 11 to 25 nm/min (Bowden 2023, Roberts 2026, via simulation/infiltration/README.md "
                   "item 5); Westover et al. 2022 infiltrated for about 10 min"),
    "cool": ("Extra cooling from 900 C to 750 C", 5.0, 10.0, "about 15 to 30 K/min near 800 to 900 C (assumed)"),
    "burn": ("Burn-off of the wall carbon: Ar purge, air at 850 to 900 C, Ar purge to below 1 ppm O2", 17.0, 32.0,
             "2 + 10 to 20 + 5 to 10 min; 0.1 to 0.3 um of wall carbon from 2 to 10 min of infiltration (assumed, "
             "the same order as the coating rate)"),
    "liner_swap": ("Liner change, spread over the runs between changes", 2.4, 6.0,
                   "1.5 to 3 h of a person's time and a cold tube every 30 to 40 runs (assumed)"),
    "robot": ("Robot carries the carrier to a second furnace and back", 3.0, 5.0,
              "two hand-offs like the growth load lock's (design/lab-layout cycle times S1 to S3: 106 to 131 s each)"),
}

# (item, low, high, basis)
PARTS = {
    "a": [("Dry-air mass flow controller, 2 SLPM (as G26)", 1841, 1841, "Alicat MC-2SLPM-D-DB9M, fetched 2026-12-09 "
           "(design/growth/bom.csv G26)"),
          ("Air supply: zero-air cylinder and regulator, or the house air line with a dryer", 400, 1500, "estimate"),
          ("Normally closed valve and check valve on the air line, interlocked off unless the tube holds only Ar",
           300, 800, "estimate (Swagelok, as G32)"),
          ("Oxygen sensor on the exhaust to end the purge (below 1 ppm before C2H4)", 1500, 4000, "estimate")],
    "b": [("Quartz liner, 45 mm OD in the 50 mm tube, with a slot for the camera's line of sight (6 spares)", 900, 2400,
           "150 to 400 each, estimate"),
          ("Liner puller and stand for a person", 100, 300, "estimate")],
    "c": [("Tube furnace for infiltration (as G1)", 3396, 3396, "MTI OTF-1200X-S, fetched 2026-12-09 (G1)"),
          ("Quartz tube 50 mm and flanges", 500, 1500, "estimate"),
          ("Load lock and magnetic transfer arm for one carrier, hot loading", 10000, 20000,
           "estimate, the same parts as option C's load lock (design/growth/options/)"),
          ("C2H4 and H2 mass flow controllers (as G24, G25)", 3682, 3682, "2 x 1,841, fetched 2026-12-09"),
          ("Valves, fittings, filters, lines from the gas cabinet", 1500, 3500, "estimate"),
          ("Exhaust tie-in and a second flammable-gas detector", 1500, 4000, "estimate"),
          ("Controller I/O, thermocouples, enclosure and bench", 1500, 4000, "estimate")],
}

ROUTES = [
    dict(key="a", name="A. In the growth tube, with a burn-off after every infiltration",
         steps=["ramp", "infiltrate", "cool", "burn"],
         next_growth="Every growth starts from the same burned-clean tube: tube history is reset each run, which may "
                     "narrow the spread (SQ-08) or lose the seasoning some groups rely on. The air step leaves an O2 "
                     "and moisture transient that the purge must remove.",
         windows="The burn-off also clears option C's fused windows.",
         risk="Air and flammable gas in one tube: needs an interlock that opens air only after an Ar purge, and a "
              "BYU EHS review."),
    dict(key="a0", name="A0. In the growth tube, no burn-off (BYU's practice)",
         steps=["ramp", "infiltrate", "cool"],
         next_growth="Wall carbon builds up run by run, so every growth sees a different tube: the history the "
                     "instrument is meant to control.",
         windows="Option C's windows darken run by run; the height camera loses contrast.",
         risk="none new"),
    dict(key="b", name="B. In the growth tube, inside a removable liner",
         steps=["ramp", "infiltrate", "cool", "liner_swap"],
         next_growth="Between changes the liner's carbon builds up as in A0; a fresh liner is a step change in history.",
         windows="A liner needs a slot or its own window for the camera; deposits still reach the windows through it.",
         risk="A person opens the tube every 30 to 40 runs."),
    dict(key="c", name="C. A second furnace for infiltration only",
         steps=["robot"],
         next_growth="The growth tube never sees infiltration; only the forest's minutes in air between the tubes "
                     "are new (untested, POC item).",
         windows="Unaffected.",
         risk="A second point of flammable-gas use: gas lines, detection, interlocks, room space (RISK-343)."),
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    res = []
    for r in ROUTES:
        add_lo = sum(STEPS[s][1] for s in r["steps"])
        add_hi = sum(STEPS[s][2] for s in r["steps"])
        if r["key"] == "c":           # infiltration runs in parallel; only the robot's extra time competes
            cyc = BASE
            note = "growth cycle unchanged; the second furnace's own cycle (15 to 30 min) keeps up"
        else:
            cyc = (BASE[0] + add_lo, BASE[1] + add_hi)
            note = ""
        parts = PARTS.get(r["key"], [])
        cost = (sum(p[1] for p in parts), sum(p[2] for p in parts))
        runs = (DAY_MIN / cyc[1], DAY_MIN / cyc[0])
        res.append(dict(r, add_min=(add_lo, add_hi), cycle_min=cyc, runs_day=runs, cost_usd=cost, note=note,
                        parts=parts))
    base_runs = (DAY_MIN / BASE[1], DAY_MIN / BASE[0])
    md = ["# Infiltration routes: time, runs a day, parts (generated by `routes.py`; do not edit)", "",
          f"Base: option C's growth cycle {BASE[0]:.0f} to {BASE[1]:.0f} min, {base_runs[0]:.0f} to {base_runs[1]:.0f} "
          "runs a day if the tube never waits (agent-proposed estimates; sources in the step and parts tables).", "",
          "| Route | Added per run (min) | Cycle (min) | Runs a day | Added parts (USD) | Next growth | Windows | New risk |",
          "|---|---|---|---|---|---|---|---|"]
    for r in res:
        add = f"{r['add_min'][0]:.0f} to {r['add_min'][1]:.0f}" + (" (robot only)" if r["key"] == "c" else "")
        md.append(f"| {r['name']} | {add} | {r['cycle_min'][0]:.0f} to {r['cycle_min'][1]:.0f} | "
                  f"{r['runs_day'][0]:.0f} to {r['runs_day'][1]:.0f} | {r['cost_usd'][0]:,.0f} to {r['cost_usd'][1]:,.0f} | "
                  f"{r['next_growth']} | {r['windows']} | {r['risk']} |")
    md += ["", "## Steps", "", "| Step | Low (min) | High (min) | Basis |", "|---|---|---|---|"]
    for k, (name, lo, hi, basis) in STEPS.items():
        md.append(f"| {name} | {lo:g} | {hi:g} | {basis} |")
    md += ["", "## Parts", "", "| Route | Item | Low (USD) | High (USD) | Basis |", "|---|---|---|---|---|"]
    for r in res:
        for name, lo, hi, basis in r["parts"]:
            md.append(f"| {r['key'].upper()} | {name} | {lo:,.0f} | {hi:,.0f} | {basis} |")
    md += ["", "Inputs: `STEPS`, `PARTS` and `ROUTES` in [`routes.py`](../routes.py)."]
    (OUT / "routes.md").write_text("\n".join(md) + "\n")
    (OUT / "routes.json").write_text(json.dumps(res, indent=1) + "\n")
    for r in res:
        print(f"{r['key']:3s} add {r['add_min']} cycle {r['cycle_min']} runs/day {tuple(round(x, 1) for x in r['runs_day'])} "
              f"cost {r['cost_usd']}")
    print("base runs/day", tuple(round(x, 1) for x in base_runs))


if __name__ == "__main__":
    main()
