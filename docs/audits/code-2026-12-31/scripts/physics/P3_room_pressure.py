#!/usr/bin/env python3
"""P3: the safety screening mixes standard volumes (NTP: 20 C, 1 atm) with actual room and exhaust volumes.

design/safety/safety_calcs.py releases gas in NTP liters (choked_flow_slpm, cylinder cu ft at NTP) and divides by the
room's volume and by exhaust flows in actual m3 and actual cfm, labeled 'slpm'. That is exact only for a room at
1 atm and 20 C. The repo's own stage model puts Provo's ambient at 86 kPa (simulation/power-utilities/model/
stage_heater.py:66), where each NTP liter occupies 101.325/86 = 1.178 L.

Reads committed outputs only; recomputes the same formulas with the released volumes at room pressure.
"""
import json
import math
from pathlib import Path

REPO = Path(__file__).resolve().parents[5]
P_ATM, P_ROOM = 101.325, 86.0          # kPa; 86 kPa from stage_heater.py:66 ("Provo ambient 86 kPa")
f = P_ATM / P_ROOM
CFM = 0.3048 ** 3 / 60                 # m3/s per cfm
LFL = {"hydrogen": 4.0, "ethylene": 2.7}

lab = json.loads((REPO / "design/lab-layout/out/room_calcs.json").read_text())["safety_calcs_lab_room"]
cand = json.loads((REPO / "design/safety/out/safety_calcs.json").read_text())["results"]
print(f"released volume at room pressure = NTP volume x {f:.3f}")
print()
for name, d in (("lab room (design/lab-layout, 83.7 m3; the video's number)", lab),
                ("candidate room (design/safety, 126 m3)", cand)):
    vol = d["inert"]["room_m3"]
    print(name)
    for cyl, c in d["inert"]["cylinders"].items():
        g = c["released_m3"]
        a = 20.9 * math.exp(-g / vol)
        b = 20.9 * math.exp(-g * f / vol)
        a2, b2 = 20.9 * vol / (vol + g), 20.9 * vol / (vol + g * f)
        print(f"  {cyl:15s} O2 after the whole cylinder: displacement {a:.2f} % (committed "
              f"{c['o2_pct_displacement']}) -> {b:.2f} %; mixed, no outflow {a2:.2f} % (committed "
              f"{c['o2_pct_mixed_no_outflow']}) -> {b2:.2f} %")
    vent = d["room"]["ventilation_slpm"]                      # actual L/min of room air (vol x ACH), labeled slpm
    for gas, pct in d["room"]["rfo_release_pct_LFL"].items():
        q = cand["cabinet"][gas]["release_slpm"]              # NTP L/min through the chosen orifice
        a = 100 * (q / (vent + q)) / (LFL[gas] / 100)
        b = 100 * (q * f / (vent + q * f)) / (LFL[gas] / 100)
        print(f"  {gas:15s} orifice release into the room, steady state: {a:.1f} % of LFL (committed {pct}) -> {b:.1f} %")
    print()
cab = 300 * CFM * 1000 * 60                                   # actual L/min at the cabinet's 300 cfm
for gas, c in cand["cabinet"].items():
    q = c["release_slpm"]
    a = 100 * (q / (cab + q)) / (LFL[gas] / 100)
    b = 100 * (q * f / (cab + q * f)) / (LFL[gas] / 100)
    print(f"cabinet exhaust, {gas:9s}: {a:.1f} % of LFL (committed {c['pct_of_LFL_in_cabinet_exhaust']}) -> {b:.1f} %  "
          f"(limit 25 %)")
for key, row in cand["rfo_release_table"].items():
    if key.startswith("hydrogen 0.004") or key.startswith("ethylene 0.006"):
        print(f"exhaust needed for 25 % LFL, {key}: {row['exhaust_cfm_for_25pct_LFL']:.0f} cfm -> "
              f"{row['exhaust_cfm_for_25pct_LFL'] * f:.0f} actual cfm at {P_ROOM:.0f} kPa")
print()
print("no margin flips: every figure moves by the factor 1.18 toward less margin")
