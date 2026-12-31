#!/usr/bin/env python3
"""P2: the cross-check's 'convection-corrected' stage power against the repo's own coupled gas-solid models.

Reads committed outputs only (nothing is written into the repo):
- simulation/integration/xcheck-thermal-flow-power/out/crosscheck.json   (T2 hand calculation, 2026-12-11)
- simulation/thermal-fea/out/cell/coarse/*.json                           (run 1, gas as a stagnant conductor)
- simulation/cfd/cell3d/out/summary_base-m4.json                          (run 2, fixed wall temperatures, no radiation)
- simulation/coupled-cht/out/cht/*.json                                   (coupled gas-solid model, 2026-12-12/13)
- simulation/coupled-cht/out/coupled/heatup_h2ar60.json                   (two-way OpenFOAM/CalculiX heat-up)
"""
import json
import math
from pathlib import Path

REPO = Path(__file__).resolve().parents[5]
j = lambda p: json.loads((REPO / p).read_text())  # noqa: E731

x = j("simulation/integration/xcheck-thermal-flow-power/out/crosscheck.json")["hand_calculations"][
    "run2_convection_on_run1_stage"]
r1 = lambda c: j(f"simulation/thermal-fea/out/cell/coarse/{c}.json")["result"]  # noqa: E731
run1_950 = r1("h2ar60_950_bare")
run1_950_ar = r1("ar_950_bare")
run1_950_rh = r1("h2ar60_950_bare_RH")
run2 = j("simulation/cfd/cell3d/out/summary_base-m4.json")["heat_to_gas_W"]
cht = {c: j(f"simulation/coupled-cht/out/cht/{c}.json") for c in
       ("base_h2ar60", "byua_950_coarse_bare", "byua_950_medium_bare3", "byua_950_xcoarse_bare", "base_byua")}
two = j("simulation/coupled-cht/out/coupled/heatup_h2ar60.json")

print("== Same operating point: 950 C set point, 1200 sccm, cold gas inlet (42 C) ==")
p1 = run1_950["energy_W"]["heater"]
print(f"run 1 FEA, H2/Ar 60/40, gas as a stagnant conductor      : {p1:7.2f} W  (argon: "
      f"{run1_950_ar['energy_W']['heater']:.2f} W; Raithby-Hollands gas: {run1_950_rh['energy_W']['heater']:.2f} W)")
print(f"cross-check T2 'with run 2's convection' (hand)          : {x['run1_heater_if_run2_convection_950_W']:7.2f} W"
      f"  = {p1:.2f} - {x['run1_gas_share_lower_bound_950_W']:.2f} + {x['run2_convection_scaled_to_run1_950_W']:.2f}")
for c, d in cht.items():
    s = d["spec"]
    gw = d["gas_wall_W"]
    stage = sum(gw.get(k, 0.0) for k in ("gas_to_alumina", "gas_to_carrier", "gas_to_coupon", "gas_to_moly"))
    print(f"coupled CHT {c:22s} gas {str(s['gas']):28s}: {d['heater_W']:7.2f} W  (set point {s['T_set_C']:.0f} C, "
          f"coupon center {d['coupon_top']['center_C']:.1f} C; stage faces to the gas side incl. radiation {stage:.1f} W; "
          f"leaving the cell {d['outside_total_W']:.1f} W)")
last = two["vs_run1"][-1]
print(f"two-way OpenFOAM/CalculiX heat-up at t = {last['t_s']} s (H2/Ar) : {last['heater_W'][0]:7.2f} W  "
      f"(run 1's transient at the same time: {last['heater_W'][1]:.2f} W; coupon {last['substrate_C'][0]} against "
      f"{last['substrate_C'][1]} C)")

print()
print("== Run 2's stage-to-gas heat that T2 adds (fixed wall temperatures, no radiation) ==")
stage2 = run2["heater"] + run2["carrier"] + run2["substrate"]
print(f"run 2: heater {run2['heater']:.2f} + carrier {run2['carrier']:.2f} + coupon {run2['substrate']:.2f} = "
      f"{stage2:.2f} W with the button surface at {x['run2_BC_K']['button'] - 273.15:.0f} C, the whole carrier at "
      f"{x['run2_BC_K']['carrier'] - 273.15:.0f} C")
c = cht["byua_950_coarse_bare"]["parts"]
r = run1_950
print("part means (C)            run 2 BC   run 1 FEA   coupled CHT (BYU A)")
print(f"  button                  {x['run2_BC_K']['button'] - 273.15:7.0f}   {r['BUTTON']['mean']:8.1f}   "
      f"{c['BUTTON']['mean_C'] if 'mean_C' in c['BUTTON'] else c['BUTTON']['mean']:8.1f}")
for part in ("CARRIER", "STEM", "SHIELD_UP"):
    cm = c[part].get("mean_C", c[part].get("mean"))
    bc = f"{x['run2_BC_K']['carrier'] - 273.15:7.0f}" if part == "CARRIER" else "      -"
    print(f"  {part.lower():22s}  {bc}   {r[part]['mean']:8.1f}   {cm:8.1f}")

print()
print("== Size of the effect ==")
ratio_t2 = x["run1_heater_if_run2_convection_950_W"] / p1
models = [cht["base_h2ar60"]["heater_W"] / p1, cht["byua_950_coarse_bare"]["heater_W"] / p1,
          last["heater_W"][0] / last["heater_W"][1]]
print(f"T2 correction factor at the 950 C set point: x{ratio_t2:.2f}; the coupled models against run 1: "
      + ", ".join(f"x{m:.2f}" for m in models))
p950 = x["run1_heater_for_950C_substrate_W"]
p950_t2 = x["run1_heater_if_run2_convection_950C_substrate_W"]
i950_t2 = x["current_950C_substrate_A"]
R = p950_t2 / i950_t2 ** 2
print(f"950 C substrate: run 1 alone {p950:.1f} W; T2 {p950_t2:.1f} W at {i950_t2:.2f} A (so R = {R:.3f} ohm)")
lo, hi = p950 * min(models), p950 * max(models)
print(f"950 C substrate with the coupled models' factors: {lo:.0f} to {hi:.0f} W, {math.sqrt(lo / R):.1f} to "
      f"{math.sqrt(hi / R):.1f} A; margin on the 20 A supply {100 * (1 - math.sqrt(hi / R) / 20):.0f} to "
      f"{100 * (1 - math.sqrt(lo / R) / 20):.0f} % (T2: {100 * (1 - i950_t2 / 20):.0f} %)")
p750_t2, i750_t2 = x["run1_heater_if_run2_convection_750C_substrate_W"], x["current_750C_substrate_A"]
R7 = p750_t2 / i750_t2 ** 2
print(f"750 C substrate: T2 {p750_t2:.1f} W at {i750_t2:.2f} A (R = {R7:.3f} ohm); the coupled model holds a "
      f"{cht['byua_950_coarse_bare']['coupon_top']['center_C']:.0f} C coupon with "
      f"{cht['byua_950_coarse_bare']['heater_W']:.1f} W = {math.sqrt(cht['byua_950_coarse_bare']['heater_W'] / R7):.1f} A")
