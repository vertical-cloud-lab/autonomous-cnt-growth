#!/usr/bin/env python3
"""Hand checks and read-backs behind the 'Checked and found correct' list. Reads committed outputs only."""
import csv
import json
import math
from pathlib import Path

REPO = Path(__file__).resolve().parents[5]
j = lambda p: json.loads((REPO / p).read_text())  # noqa: E731

print("1. Quartz tube bending under the inlet cap (design/growth/analysis/out/supports.md: 2.09 MPa against 6.8 MPa)")
D, d = 25.0, 20.5                                            # mm, MTI TQ25D1000
Z = math.pi * (D ** 4 - d ** 4) / (32 * D)                   # mm3
M_cap = 0.85 * 9.81 * 204.0                                  # N mm
w_tube = 2.2e-6 * math.pi / 4 * (D ** 2 - d ** 2) * 9.81     # N/mm, fused quartz 2.2 g/cm3
M_self = w_tube * 179.0 ** 2 / 2
print(f"   Z = {Z:.1f} mm3; cap moment {M_cap:.0f} N mm (+ {M_self:.0f} N mm self-weight over the 179 mm overhang): "
      f"{M_cap / Z:.2f} MPa cap alone, {(M_cap + M_self) / Z:.2f} MPa with self-weight; ratio to 6.8 MPa "
      f"{(M_cap + M_self) / Z / 6.8:.2f}")

print("2. Viewport glass (Kodial 7056): committed stress results against the free-disc hand formula")
for f in ("simulation/thermal-fea/out/stress/h2ar60_950_bare_fine.json",
          "simulation/thermal-fea/out/stress/h2ar60_1200_bare.json",
          "simulation/coupled-cht/out/stress/heatup_h2ar60_t900s.json"):
    s = j(f)
    dT = s["thermal_model_glass_C"]["dT_max_min"]
    aE = s["analytic"]["alpha_E_MPa_per_K"]
    print(f"   {Path(f).name:32s} glass hot-to-cold {dT:5.1f} K; FE peak tension (sleeve mount) "
          f"{s['headline']['sleeve']['peak_s1_MPa']:.2f} MPa; repo's free-disc rim hoop "
          f"{s['analytic']['free_disc_mid_plane']['hoop_rim_MPa']:.2f} MPa; alpha E dT / 2 = {aE * dT / 2:.2f} MPa "
          f"(parabolic profile, alpha E = {aE} MPa/K = 5.15e-6 x 64 GPa); allowable "
          f"{s['allowable']['low_MPa']:.0f} to {s['allowable']['high_MPa']:.0f} MPa")

print("3. Run 1 energy balance, 950 C set point (simulation/thermal-fea/out/cell/coarse/h2ar60_950_bare.json)")
e = j("simulation/thermal-fea/out/cell/coarse/h2ar60_950_bare.json")["result"]["energy_W"]
print(f"   heater {e['heater']} = coil {e['coil']} + outside convection {e['outside_convection']} + outside radiation "
      f"{e['outside_radiation']} + residual {e['residual']} (sum of exits "
      f"{e['coil'] + e['outside_convection'] + e['outside_radiation']:.2f})")

print("4. Coupled chemistry: acetylene at the catalyst (simulation/coupled-cht/out/chem)")
for c in ("base_byua", "byua_950_coarse_bare", "byua_950_pre_it1", "byua_950_pre_it2", "rays_byua_3x4", "rays_byua_4x6"):
    k = j(f"simulation/coupled-cht/out/chem/{c}.json")
    print(f"   {c:22s} inlet {k['T_inlet']:7.2f} K, tube residence {k['tube_residence_s']:.3f} s, C2H2 "
          f"{k['carbon_species_ppm']['C2H2']:7.2f} ppm, steady residual {k['steady_residual']:.1e}")

print("5. Two-way heat-up (simulation/coupled-cht/out/coupled/heatup_h2ar60.json)")
h = j("simulation/coupled-cht/out/coupled/heatup_h2ar60.json")
v = h["vs_run1"][-1]
print(f"   at {v['t_s']} s: coupon {v['substrate_C'][0]} C against run 1's {v['substrate_C'][1]} C "
      f"({v['substrate_C'][1] - v['substrate_C'][0]:.1f} K lower); heater {v['heater_W'][0]} W against {v['heater_W'][1]} W "
      f"(+{100 * (v['heater_W'][0] / v['heater_W'][1] - 1):.0f} %)")

print("6. Options table (simulation/coupled-cht/options/out/options_summary.csv)")
with open(REPO / "simulation/coupled-cht/options/out/options_summary.csv") as fh:
    for r in csv.DictReader(fh):
        print(f"   {r['case']:22s} coupon {r['coupon_center_C'] or '-':>6s} C, 15 mm spread {r['spread_15mm_K'] or '-':>5s} K, "
              f"window {r['window_MPa'] or '-':>5s} MPa, C2H2 {r['C2H2_ppm'] or '-':>10s} ppm, preheater residence "
              f"{r['preheat_residence_s'] or '-':>6s} s")
print(f"   option B window scaling (b_post.py:74): 7.9 MPa x (B's glass difference / A's) -> 14.1 to 15.4 MPa; "
      f"14.8 / 7.9 = {14.8 / 7.9:.2f}")

print("7. Run 5 purge-out before unloading: 6 volume changes of 2.92 L at 1000 sccm, 22 C, 88 kPa")
q = 1000.0 * (295.15 / 273.15) * (101.325 / 88.0)             # actual mL/min
print(f"   actual flow {q:.1f} mL/min -> {6 * 2920.0 / q:.2f} min (run 5: 14.08 min)")

print("8. Thermal growth of the stage posts (cross-check: 153.7 um of the 210 um)")
print(f"   64.8 mm x 16.57e-6 /K x (165.1 - 22.0) K = {64.8e3 * 16.57e-6 * (165.1 - 22.0):.1f} um")

print("9. Run-time table (design/growth/options/cycle-time.md)")
print(f"   A: 2.0 + 3.0 + 5.0 + 5.0 + 10.0 + 37.5 + 2.8 = {2.0 + 3.0 + 5.0 + 5.0 + 10.0 + 37.5 + 2.8:.1f} min")
print(f"   C: low {1.0 + 1.0 + 3.0 + 1.0 + 2.0 + 5.0 + 10.0 + 1.0 + 7.4 + 1.0:.1f}, high "
      f"{2.0 + 1.5 + 6.0 + 2.0 + 5.0 + 5.0 + 10.0 + 2.0 + 17.2 + 2.0:.1f} min")

print("10. Coil water side (simulation/coupled-cht/props.py coil_water_side, about 70 W/m K): 1 L/min in a 4.83 mm bore")
dq, mu, k, Pr, rho = 4.83e-3, 1.0e-3, 0.60, 7.0, 998.0
u = (1e-3 / 60) / (math.pi / 4 * dq ** 2)
Re = rho * u * dq / mu
fr = (0.79 * math.log(Re) - 1.64) ** -2
Nu = (fr / 8) * (Re - 1000) * Pr / (1 + 12.7 * math.sqrt(fr / 8) * (Pr ** (2 / 3) - 1))
print(f"   u = {u:.2f} m/s, Re = {Re:.0f}, Gnielinski Nu = {Nu:.1f}, h = {Nu * k / dq:.0f} W/m2 K, per meter of tube "
      f"{Nu * k * math.pi:.0f} W/m K")
