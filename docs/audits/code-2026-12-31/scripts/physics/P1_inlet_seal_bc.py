#!/usr/bin/env python3
"""P1 (inlet seals): the coupled model's 'preheater on' inlet boundary against run 2's tube CFD at the same place.

Reads committed outputs only:
- simulation/cfd/tube/out/profile_*.csv      run 2: gas and quartz temperatures along the as-drawn preheat tube
- simulation/cfd/geometry.py (constants)      where the furnace and the O-ring coupling sit (from the growth CAD)
- simulation/coupled-cht/out/cht/byua_950_pre.json, out/seals/byua_950_pre_settling.json   the coupled model
"""
import csv
import json
import math
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[5]
# simulation/cfd/geometry.py:20-37 at c0fa957
X_TUBE_END, X_FLANGE, X_KF, X_CPL, X_SEAL0 = -32.0, -104.775, -154.432, -158.369, -208.636
FURNACE_TO_SEAL = 100.0
X_FURNACE_C = X_SEAL0 - FURNACE_TO_SEAL - 165.0
print(f"as drawn (cfd/geometry.py): heated zone x = {X_FURNACE_C - 100:.1f} to {X_FURNACE_C + 100:.1f} mm, furnace end cap "
      f"at {X_FURNACE_C + 165:.1f}, tube enters the O-ring coupling at {X_SEAL0:.1f}, coupling's KF face {X_CPL:.1f}, "
      f"tube outlet in the cell {X_TUBE_END:.1f}")
print(f"  heated-zone end to the coupling's O-ring end: {X_SEAL0 - (X_FURNACE_C + 100):.0f} mm")
print()
print("run 2 tube CFD (quartz wall and gas solved together), temperatures in C:")
print("case                                  where                         gas bulk   quartz inner   quartz outer")
for case in ("byuA-1200sccm-750C-medium", "byuA-1200sccm-1000C-medium", "byuA-600sccm-750C-medium"):
    with open(REPO / f"simulation/cfd/tube/out/profile_{case}.csv") as fh:
        rows = list(csv.DictReader(fh))
    x = np.array([float(r["x_mm"]) for r in rows])
    col = lambda k: np.array([float(r[k]) for r in rows]) - 273.15  # noqa: E731
    Tb, Tqi, Tqo = col("T_bulk_K"), col("T_quartz_inner_K"), col("T_quartz_outer_K")
    for name, xx in (("heated-zone center", X_FURNACE_C), ("furnace end cap", X_FURNACE_C + 165),
                     ("coupling, O-ring end", X_SEAL0), ("coupling, KF face", X_CPL), ("tube outlet in the cell", x.max())):
        print(f"{case:36s}  {name:26s}  {np.interp(xx, x, Tb):8.1f}   {np.interp(xx, x, Tqi):12.1f}   "
              f"{np.interp(xx, x, Tqo):12.1f}")
print()
pre = json.loads((REPO / "simulation/coupled-cht/out/cht/byua_950_pre.json").read_text())
off = json.loads((REPO / "simulation/coupled-cht/out/cht/byua_950_coarse_bare.json").read_text())
st = json.loads((REPO / "simulation/coupled-cht/out/seals/byua_950_pre_settling.json").read_text())["parts"]
print(f"coupled model, 'preheater on' (byua_950_pre): gas enters the model at T_inlet = "
      f"{pre['spec']['T_inlet'] - 273.15:.0f} C (preheater off: {off['spec'].get('T_inlet', 315.0) - 273.15:.0f} C)")
print(f"  inlet coupling settles at {st['IN_COUPLING']['settled_C']} C, KF ring {st['IN_KFRING']['settled_C']} C "
      f"(FKM limit 204 C); heat leaving the cell {pre['outside_total_W']} W against the heater's {pre['heater_W']} W, "
      f"so {pre['outside_total_W'] - pre['heater_W']:.1f} W comes in with the inlet (gas and the 750 C black inlet face)")
print()
print("hand estimate of what the as-drawn tube brings to the coupling (run 2's 750 C case):")
with open(REPO / "simulation/cfd/tube/out/profile_byuA-1200sccm-750C-medium.csv") as fh:
    rows = list(csv.DictReader(fh))
x = np.array([float(r["x_mm"]) for r in rows])
Tb = np.array([float(r["T_bulk_K"]) for r in rows])
Tq = np.array([float(r["T_quartz_outer_K"]) for r in rows])
mdot, cp = pre["mdot_kg_s"], 2900.0                           # J/kg K, BYU A near 400 K (about 2.2 to 3.4 from 300 to 1000 K)
t_in, t_out = np.interp(X_SEAL0, x, Tb), np.interp(X_KF, x, Tb)
q_gas = mdot * cp * (t_in - t_out)
dTdx = (np.interp(X_SEAL0 - 10, x, Tq) - np.interp(X_SEAL0, x, Tq)) / 0.010
q_cond = 1.6 * math.pi / 4 * (0.025 ** 2 - 0.0205 ** 2) * dTdx  # quartz k about 1.6 W/m K
L = (X_SEAL0 - (X_FURNACE_C + 100)) / 1e3
R = 0.01025
X = 2 + (L / R) ** 2
F = 0.5 * (X - math.sqrt(X * X - 4))
q_rad = 5.670374419e-8 * 1023.15 ** 4 * math.pi * R ** 2 * F
print(f"  gas cooling across the coupling: {mdot * 1e6:.2f} mg/s x {cp:.0f} J/kg K x ({t_in - 273.15:.0f} - "
      f"{t_out - 273.15:.0f}) K = {q_gas:.1f} W")
print(f"  conduction along the quartz into the coupling: {q_cond:.2f} W; radiation down the bore from a black 750 C disc "
      f"at the heated zone's end ({L * 1e3:.0f} mm away, disc-to-disc view factor {F:.4f}): {q_rad:.2f} W")
tot = q_gas + q_cond + q_rad
rise = (st["IN_COUPLING"]["settled_C"] - 31.0) * tot / 44.0
print(f"  total about {tot:.1f} W, against the 44 W the coupled model puts into the tube there (README, Seals section); "
      f"scaling the coupled model's rise ({st['IN_COUPLING']['settled_C']} - 31 C) by {tot:.1f}/44 gives a coupling near "
      f"{31 + rise:.0f} C")

print()
print("independent hand check of run 2's gas temperature at the coupling (100 mm of bare tube past the end cap):")
h_in = 3.66 * 0.08 / 0.0205                                  # laminar Nu 3.66, BYU A k about 0.08 W/m K near 550 K
h_out = 10.0 + 0.8 * 5.670374419e-8 * 4 * 500.0 ** 3          # run 2's h = 10 W/m2K plus linearized radiation, eps 0.80
U = 1.0 / (1.0 / h_in + (0.0205 / 0.025) / h_out)             # per inner area; the 2.25 mm quartz wall adds little
ntu = U * math.pi * 0.0205 * 0.100 / (mdot * 3000.0)
t_cap = 492.3
print(f"  h_in = {h_in:.1f}, h_out = {h_out:.1f}, U = {U:.1f} W/m2 K, NTU over 100 mm = {ntu:.2f}: gas "
      f"{t_cap:.0f} C at the end cap -> {25 + (t_cap - 25) * math.exp(-ntu):.0f} C at the coupling (run 2: 129 C)")
