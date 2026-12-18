"""Steady thermal stress in the quartz preheat tube from the conjugate tube runs (Run 2).

MTI limits gas flow through the TQ25D1000 tube to "<200 SCCM" for thermal shock (REQ-302's note). This script reads
the converged quartz inner and outer wall temperatures of each tube case (`tube/out/profile_*-medium.csv`) and reports,
per case: the largest temperature drop across the 2.25 mm wall, the radial thermal stress it causes, and the largest
axial temperature gradient in the quartz (at the furnace's end caps, where gas and furnace disagree most).

Radial stress: for a thin-walled cylinder with a linear temperature drop dT across the wall, the hoop and axial
stresses at the surfaces are +/- E alpha dT / (2 (1 - nu)) (Timoshenko and Goodier, Theory of Elasticity, section on
thermal stress in a long cylinder; Roark's Formulas for Stress and Strain, thermal-stress table, thin-walled tube). Fused
quartz: E 72 GPa, alpha 0.55e-6 /K, nu 0.17 (manufacturer data sheets, for example Heraeus HSQ and Momentive 214);
manufacturers give a design tensile strength of about 50 MPa (7000 psi). The largest wall drop is at the furnace's
inlet end-cap face, where the model's outer boundary switches from the furnace profile to free convection; the
axial gradient there is set by that switch (the end-cap brackets in README section 4 move it) and is reported only
as a pointer to where a transient analysis should look.

The steady state is computed from the CFD. For the transient MTI's limit is presumably about (room-temperature gas
switched into a tube already at the set point), a one-dimensional bound is added: the wall's Biot number h t/k is
below 0.15, so the drop across it follows the inner heat flux quasi-steadily, dT = h (T_set - 25 C) t / k_quartz,
with h the developed laminar film coefficient (Nu 3.66, gas conductivity from Cantera at the film temperature) and,
as an upper bound for the entry region, 100 W/m2K. Axial gradients and the furnace's own heating rate are not
included.

Usage: python tube/quartz_stress.py   (writes tube/out/quartz_stress.json and prints a table)
"""
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
E, ALPHA, NU = 72e9, 0.55e-6, 0.17


def main() -> None:
    out = {"method": "steady radial stress E alpha dT / (2 (1 - nu)) from the quartz inner and outer wall temperatures "
                     "of the conjugate runs; E 72 GPa, alpha 0.55e-6 /K, nu 0.17; steady state only",
           "cases": {}}
    print(f"{'case':38s} {'wall dT max (K)':>15s} {'at x (mm)':>9s} {'stress (MPa)':>12s} {'axial grad max (K/mm)':>21s}")
    for f in sorted((HERE / "out").glob("profile_*-medium.csv")):
        d = np.genfromtxt(f, delimiter=",", names=True)
        dT = d["T_quartz_inner_K"] - d["T_quartz_outer_K"]
        i = int(np.argmax(np.abs(dT)))
        g = np.abs(np.gradient(d["T_quartz_inner_K"], d["x_mm"]))
        j = int(np.argmax(g))
        name = f.stem.replace("profile_", "")
        sig = E * ALPHA * abs(dT[i]) / (2 * (1 - NU)) / 1e6
        out["cases"][name] = {"wall_dT_max_K": round(float(dT[i]), 2), "at_x_mm": round(float(d["x_mm"][i]), 1),
                              "radial_stress_MPa": round(float(sig), 3),
                              "axial_gradient_max_K_per_mm": round(float(g[j]), 2),
                              "axial_gradient_at_x_mm": round(float(d["x_mm"][j]), 1)}
        print(f"{name:38s} {dT[i]:15.1f} {d['x_mm'][i]:9.1f} {sig:12.2f} {g[j]:21.2f}")
    # one-dimensional bound for a step of room-temperature BYU A gas into a tube at the set point
    import cantera as ct
    gas = ct.Solution("gri30.yaml", transport_model="mixture-averaged")
    k_q, t_w, d_in = 1.9, 2.25e-3, 20.5e-3
    out["cold_gas_step_bound"] = {}
    print("\ncold-gas step into a hot tube (1D bound): set point, h developed, dT, stress; h 100 W/m2K: dT, stress")
    for t_set in (750.0, 1000.0):
        gas.TPX = 0.5 * (t_set + 25.0) + 273.15, ct.one_atm, {"H2": 500.0, "C2H4": 700.0}
        h_dev = 3.66 * gas.thermal_conductivity / d_in
        row = {}
        for tag, h in (("developed", h_dev), ("entry_bound_100", 100.0)):
            dT = h * (t_set - 25.0) * t_w / k_q
            row[tag] = {"h_W_m2K": round(h, 1), "wall_dT_K": round(dT, 1),
                        "radial_stress_MPa": round(E * ALPHA * dT / (2 * (1 - NU)) / 1e6, 2)}
        out["cold_gas_step_bound"][f"{t_set:g}C"] = row
        print(f"{t_set:6.0f} C  {h_dev:5.1f} W/m2K  {row['developed']['wall_dT_K']:5.1f} K  "
              f"{row['developed']['radial_stress_MPa']:5.2f} MPa;  {row['entry_bound_100']['wall_dT_K']:5.1f} K  "
              f"{row['entry_bound_100']['radial_stress_MPa']:5.2f} MPa")
    (HERE / "out" / "quartz_stress.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
