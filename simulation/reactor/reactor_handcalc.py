#!/usr/bin/env python3
"""Hand calculations for the growth reactor's gas flow, before any CFD.

Question: in a hot-wall tube CVD reactor of the size a lab builds (1- or 2-inch quartz tube,
30 cm hot zone, 700-850 C, 1 atm, a few hundred to a few thousand sccm of ethylene, hydrogen and
argon or helium), is the flow laminar, does buoyancy stir it, how long is the gas hot before it
reaches the substrate, and how far does ethylene decompose on the way? Decides whether reactor CFD
and a gas preheater belong in the instrument and its simulation plan (simulation skill, model B),
and gives the growth-system task numbers to check its reactor choice against.

Method (simulation skill, "hand calculation first"): mixture density, viscosity, conductivity and
heat capacity from Cantera's GRI-Mech 3.0 transport data (fine for these properties); residence
time = hot volume / actual flow (the controller's standard flow corrected to temperature and
pressure; standard = 0 C and 1 atm, check each MFC's reference); Reynolds number; laminar thermal
entrance length ~ 0.05 Re Pr D; Gr/Re^2 for buoyancy (near 1 or above means buoyancy matters).
Ethylene conversion: a constant-temperature, constant-pressure reactor for the residence time with
GRI-Mech 3.0. GRI-Mech was built for natural-gas combustion, not ethylene pyrolysis at 1 atm and
750 C, so the conversion and product numbers are QUALITATIVE (an order of magnitude); a validated
pyrolysis mechanism must replace it before any number is used (plan.md, model C).

Known answer in the script: the ideal-gas density of argon at 1023 K and 1 atm from Cantera must
match P M / (R T) within 0.1 %.

    python reactor_handcalc.py [--out out/]
"""
from __future__ import annotations

import argparse
import json
import math
import platform
import subprocess
import sys
import time
from pathlib import Path

import cantera as ct
import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
G = 9.81
P_ATM = 101325.0
T_STD = 273.15

# Agent-proposed cases spanning what a lab reactor would run. Flows in sccm (0 C, 1 atm). GRI-Mech 3.0 has
# no helium, so argon stands in for the carrier; helium (higher kinematic viscosity) lowers Re and Gr.
CASES = [
    {"name": "1-inch tube, C2H4/H2/Ar 100/100/300 sccm, 750 C", "D_mm": 22.0, "L_hot_cm": 30.0, "T_C": 750.0,
     "flows": {"C2H4": 100, "H2": 100, "AR": 300}},
    {"name": "1-inch tube, C2H4/H2 200/300 sccm (no carrier), 750 C", "D_mm": 22.0, "L_hot_cm": 30.0, "T_C": 750.0,
     "flows": {"C2H4": 200, "H2": 300}},
    {"name": "1-inch tube, C2H4/H2/Ar 100/400/500 sccm, 800 C", "D_mm": 22.0, "L_hot_cm": 30.0, "T_C": 800.0,
     "flows": {"C2H4": 100, "H2": 400, "AR": 500}},
    {"name": "2-inch tube, C2H4/H2/Ar 400/400/1200 sccm, 750 C", "D_mm": 46.0, "L_hot_cm": 30.0, "T_C": 750.0,
     "flows": {"C2H4": 400, "H2": 400, "AR": 1200}},
    {"name": "2-inch tube, C2H4/H2/Ar 100/100/300 sccm, 750 C (low flow)", "D_mm": 46.0, "L_hot_cm": 30.0,
     "T_C": 750.0, "flows": {"C2H4": 100, "H2": 100, "AR": 300}},
    # BYU's published growth recipe: 24 mm ID tube, 750 C, H2 311 + C2H4 338 sccm (S. D. Sypherd, MS thesis,
    # BYU 2019, https://scholarsarchive.byu.edu/etd/7733, PDF pp. 12-13); the hot-zone length is not stated
    # there, so 30 cm (agent-proposed) as in the other cases.
    {"name": "BYU published recipe: 24 mm tube, C2H4/H2 338/311 sccm, 750 C", "D_mm": 24.0, "L_hot_cm": 30.0,
     "T_C": 750.0, "flows": {"C2H4": 338, "H2": 311}},
]


def analyze(case, dT_inlet=700.0):
    gas = ct.Solution("gri30.yaml")
    total = sum(case["flows"].values())
    X = {k: v / total for k, v in case["flows"].items()}
    T = case["T_C"] + 273.15
    gas.TPX = T, P_ATM, X
    rho, mu, k, cp = gas.density, gas.viscosity, gas.thermal_conductivity, gas.cp_mass
    D = case["D_mm"] / 1000.0
    A = math.pi * D ** 2 / 4
    Q_std = total * 1e-6 / 60.0                    # m^3/s at 0 C, 1 atm
    Q_hot = Q_std * (T / T_STD)                    # actual volumetric flow in the hot zone, 1 atm
    v = Q_hot / A
    V_hot = A * case["L_hot_cm"] / 100.0
    tau = V_hot / Q_hot
    nu = mu / rho
    Re = v * D / nu
    Pr = mu * cp / k
    L_th = 0.05 * Re * Pr * D
    # buoyancy at the hot-zone inlet: cold gas meeting walls dT hotter, film temperature
    T_film = T - dT_inlet / 2
    gas.TPX = T_film, P_ATM, X
    nu_f = gas.viscosity / gas.density
    Gr = G * (dT_inlet / T_film) * D ** 3 / nu_f ** 2
    Ri = Gr / Re ** 2
    # QUALITATIVE ethylene conversion over the residence time (GRI-Mech 3.0; see docstring)
    gas.TPX = T, P_ATM, X
    r = ct.IdealGasConstPressureReactor(gas, energy="off")
    net = ct.ReactorNet([r])
    net.advance(tau)
    x_c2h4_in = X.get("C2H4", 0.0)
    out = r.thermo
    conv = 1 - out["C2H4"].X[0] / x_c2h4_in if x_c2h4_in else 0.0
    top = sorted(((out.X[i], out.species_name(i)) for i in range(out.n_species)), reverse=True)
    products = {n: float(x) for x, n in top if n not in case["flows"] and x > 1e-6}
    return {"case": case["name"], "inputs": case, "density_kg_m3": rho, "viscosity_Pa_s": mu, "Pr": Pr,
            "actual_flow_cm3_s": Q_hot * 1e6, "mean_velocity_cm_s": v * 100, "residence_time_s": tau, "Re": Re,
            "thermal_entrance_length_mm": L_th * 1000, "Gr_inlet": Gr, "Gr_over_Re2": Ri,
            "inlet_wall_minus_gas_K": dT_inlet,
            "qualitative_C2H4_conversion": conv, "qualitative_top_products_mole_fraction": products}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=HERE / "out")
    a = ap.parse_args(argv)
    t0 = time.time()
    # known answer: ideal-gas density of argon
    g = ct.Solution("gri30.yaml")
    g.TPX = 1023.15, P_ATM, {"AR": 1.0}
    rho_ideal = P_ATM * 0.039948 / (8.314462618 * 1023.15)
    err = abs(g.density / rho_ideal - 1)
    assert err < 1e-3, err
    print(f"check: argon density at 750 C, Cantera {g.density:.4f} vs P M / R T {rho_ideal:.4f} kg/m3 "
          f"(difference {err:.1e})")
    res = [analyze(c) for c in CASES]
    print(f"\n{'case':<58} {'tau s':>6} {'v cm/s':>7} {'Re':>6} {'L_th mm':>8} {'Gr/Re^2':>8} {'C2H4 conv*':>10}")
    for r in res:
        print(f"{r['case']:<58} {r['residence_time_s']:6.2f} {r['mean_velocity_cm_s']:7.2f} {r['Re']:6.1f} "
              f"{r['thermal_entrance_length_mm']:8.1f} {r['Gr_over_Re2']:8.0f} {r['qualitative_C2H4_conversion']:10.1%}")
    print("* qualitative: GRI-Mech 3.0 is not validated for ethylene pyrolysis at these conditions")
    out = {"question": __doc__.split("\n\n")[1].replace("\n", " "), "check_argon_density_rel_error": err,
           "results": res, "versions": {"python": platform.python_version(), "cantera": ct.__version__,
                                        "numpy": np.__version__},
           "commit": subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], capture_output=True, text=True,
                                    cwd=REPO).stdout.strip(),
           "run_time_s": round(time.time() - t0, 2), "validation": "hand calculation; not validated"}
    a.out.mkdir(parents=True, exist_ok=True)
    (a.out / "reactor_handcalc.json").write_text(json.dumps(out, indent=1) + "\n")
    print(f"wrote {a.out / 'reactor_handcalc.json'} in {time.time() - t0:.1f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
