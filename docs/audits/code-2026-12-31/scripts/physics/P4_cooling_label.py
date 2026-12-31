#!/usr/bin/env python3
"""P4: which case the 120.6 W in design/growth/analysis/cooling.py comes from, and what the '235 W at 950 C' is.

Reads the script's text and committed outputs only (cooling.py itself is not run: it writes into the repo).
"""
import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[5]
src = (REPO / "design/growth/analysis/cooling.py").read_text().splitlines()
for n in (28, 29, 30, 58, 59, 60, 61, 62, 63):
    print(f"cooling.py:{n}: {src[n - 1].rstrip()[:170]}")
print()
readme = (REPO / "simulation/coupled-cht/README.md").read_text().splitlines()
for n in (119, 120):
    print(f"coupled-cht/README.md:{n}: {readme[n - 1]}")
print()
d = json.loads((REPO / "simulation/coupled-cht/out/cht/base_h2ar60.json").read_text())
print(f"out/cht/base_h2ar60.json: T_set_C = {d['spec']['T_set_C']}, heater_W = {d['heater_W']}, coupon center = "
      f"{d['coupon_top']['center_C']} C, into the water coil = {d['outside_W']['steel:coil']} W, "
      f"leaving the cell in total = {d['outside_total_W']} W")
for c in ("byua_950_coarse_bare", "byua_950_pre"):
    e = json.loads((REPO / f"simulation/coupled-cht/out/cht/{c}.json").read_text())
    print(f"out/cht/{c}.json: T_set_C = {e['spec']['T_set_C']}, heater_W = {e['heater_W']}, into the water coil = "
          f"{e['outside_W']['steel:coil']} W, leaving the cell in total = {e['outside_total_W']} W")
print()
m = re.search(r'"cht_heater_W_750": \(([\d.]+)', "\n".join(src))
p = float(m.group(1))
s5 = {650: 290.0, 750: 369.0, 900: 521.0, 1000: 648.0}
s5_950 = s5[900] + (s5[1000] - s5[900]) * 0.5
ratio = s5_950 / s5[750]
print(f"what cooling.py computes: {p} W x ({s5_950} / {s5[750]} = {ratio:.3f}) = {p * ratio:.1f} W, + 44 W = "
      f"{p * ratio + 44:.0f} W  (the '235 W at 950 C' of out/cooling.md and the v5 narration)")
x = json.loads((REPO / "simulation/integration/xcheck-thermal-flow-power/out/crosscheck.json").read_text())[
    "hand_calculations"]["run2_convection_on_run1_stage"]
print(f"for comparison, run 1's heater power for a 950 C SUBSTRATE (set point "
      f"{x['run1_set_point_for_950C_substrate_C']:.0f} C): {x['run1_heater_for_950C_substrate_W']:.1f} W")
print("so the 120.6 W is the 950 C SET-POINT case (coupon 773 C), not a 750 C set point; scaled by the hand ratio it "
      "lands on run 1's 950 C-substrate power, and 235 W is a design load for a 950 C substrate, not a model output")
