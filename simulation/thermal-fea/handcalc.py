#!/usr/bin/env python3
"""Hand calculations before the FE model (simulation skill, rule 2): gas properties of the recipe mixtures,
a conduction-plus-convection-plus-radiation estimate of the stage heater's loss, the bare and bonded water
coil, and HeatWave's vacuum figures as a check on the radiation estimate.

    /tmp/venv312/bin/python simulation/thermal-fea/handcalc.py --out simulation/thermal-fea/out/handcalc

Writes handcalc.md (tables) and handcalc.json (numbers, versions). Cantera 3.2 mixture-averaged transport
with gri30.yaml's transport data (Lennard-Jones and polarizability) for H2, Ar and C2H4 only: gri30's
kinetics are not used. Every input below carries its source or is marked agent-proposed.
"""
from __future__ import annotations

import argparse
import json
import math
import platform
import sys
from pathlib import Path

import cantera as ct
import numpy as np

SIGMA = 5.670374419e-8  # W m-2 K-4 (CODATA 2018)
T_ROOM = 295.15         # K, 22 C (agent-proposed lab air)
T_WATER = 293.15        # K, 20 C chiller or tap water (agent-proposed)

# Gas cases: mole fractions. Sources: design/growth/analysis/sizing.py RECIPES and REQ-301/REQ-312.
GASES = {
    "BYU growth A (42 % H2, 58 % C2H4)": {"H2": 500, "C2H4": 700},          # Hutchison 2008, 1200 sccm at 750 C
    "REQ-301 limit (60 % H2, 40 % Ar)": {"H2": 60, "AR": 40},              # most conductive mixture REQ-301 allows
    "Infiltration (51 % Ar, 49 % C2H4)": {"AR": 199.5, "C2H4": 189.9},     # Wood 2011 sec. 3.6, REQ-312
    "Ar purge": {"AR": 1.0},
}
FLOWS_SCCM = {"BYU growth A (42 % H2, 58 % C2H4)": 1200, "REQ-301 limit (60 % H2, 40 % Ar)": 1200,
              "Infiltration (51 % Ar, 49 % C2H4)": 389.4, "Ar purge": 1000}


def gas_obj(X: dict) -> ct.Solution:
    g = ct.Solution("gri30.yaml", transport_model="mixture-averaged")
    tot = sum(X.values())
    g.TPX = 300.0, ct.one_atm, {k: v / tot for k, v in X.items()}
    return g


def props(X: dict, T: float) -> dict:
    g = gas_obj(X)
    g.TP = T, ct.one_atm
    return dict(T=T, k=g.thermal_conductivity, mu=g.viscosity, cp=g.cp_mass, rho=g.density,
                cp_mole=g.cp_mole / 1000.0, M=g.mean_molecular_weight)


def kirchhoff(X: dict, T1: float, T2: float, n: int = 200) -> float:
    """Phi = integral of k dT from T2 to T1 (W/m): conduction with k(T) through any shape is S * Phi."""
    Ts = np.linspace(T2, T1, n)
    ks = np.array([props(X, t)["k"] for t in Ts])
    return float(np.trapezoid(ks, Ts))


def raithby_hollands_spheres(X: dict, Ti: float, To: float, Di: float, Do: float) -> tuple[float, float]:
    """Effective-conductivity ratio for natural convection between concentric spheres (Raithby and
    Hollands, in Incropera, Fundamentals of Heat and Mass Transfer, 6th ed., eq. 9.58-9.60):
    k_eff/k = 0.74 (Pr/(0.861+Pr))^0.25 Ra_s^0.25, valid 10^2 <= Ra_s <= 10^4; properties at the mean
    temperature. Returns (ratio, Ra_s); the ratio is floored at 1 (conduction)."""
    Tm = 0.5 * (Ti + To)
    p = props(X, Tm)
    nu = p["mu"] / p["rho"]
    alpha = p["k"] / (p["rho"] * p["cp"])
    Pr = nu / alpha
    L = (Do - Di) / 2
    Ra_L = 9.81 * (1 / Tm) * (Ti - To) * L ** 3 / (nu * alpha)
    Ra_s = L * Ra_L / ((Di * Do) ** 4 * (Di ** -1.4 + Do ** -1.4) ** 5)
    return max(1.0, 0.74 * (Pr / (0.861 + Pr)) ** 0.25 * Ra_s ** 0.25), Ra_s


def churchill_sphere(X: dict, Ts: float, Tinf: float, D: float) -> tuple[float, float]:
    """Natural convection from an isolated sphere (Churchill 1983, Incropera eq. 9.35): Nu = 2 + 0.589
    Ra^0.25 / (1 + (0.469/Pr)^(9/16))^(4/9), Pr >= 0.7, Ra <= 1e11; film temperature. Returns (h, Ra)."""
    Tf = 0.5 * (Ts + Tinf)
    p = props(X, Tf)
    nu = p["mu"] / p["rho"]
    alpha = p["k"] / (p["rho"] * p["cp"])
    Pr = nu / alpha
    Ra = 9.81 * (1 / Tf) * (Ts - Tinf) * D ** 3 / (nu * alpha)
    Nu = 2 + 0.589 * Ra ** 0.25 / (1 + (0.469 / Pr) ** (9 / 16)) ** (4 / 9)
    return Nu * p["k"] / D, Ra


# ------------------------------------------------------------------ stage geometry (cad/library/heatwave-labs/102746)
BUTTON_D, BUTTON_T = 25.4e-3, 7.62e-3          # 102746-01: 1.00 in. x 0.30 in. (drawing 102746 rev A1, part.yaml)
STEM_D, STEM_L = 6.35e-3, 25.4e-3              # 0.25 in. x 1.00 in. alumina stem
CARRIER = (44e-3, 32e-3, 1.6e-3)               # fused quartz carrier (design/growth/cad/model.py Params)
HEATWAVE_VAC = {800: 49.8, 1000: 64.1, 1200: 88.4}  # W, 102746 rev A1 note 1 (estimated operation, vacuum)


def button_areas() -> dict:
    top = math.pi / 4 * BUTTON_D ** 2
    side = math.pi * BUTTON_D * BUTTON_T
    back = top - math.pi / 4 * STEM_D ** 2
    return dict(top=top, side=side, back=back)


def vacuum_check() -> list[dict]:
    """Effective emissivity that reproduces HeatWave's vacuum power with the whole button at set point and
    radiating to 300 K (stem conduction neglected): a plausibility check on the radiation estimate."""
    a = button_areas()
    A = a["top"] + a["side"] + a["back"]
    rows = []
    for tc, w in HEATWAVE_VAC.items():
        T = tc + 273.15
        rows.append(dict(T_C=tc, P_W=w, A_cm2=A * 1e4, eps_eff=w / (SIGMA * A * (T ** 4 - 300 ** 4))))
    return rows


def stage_loss(X: dict, tc: float, eps_hot: float, T_wall: float = 320.0, convection: bool = True) -> dict:
    """Heater plus carrier as an equivalent sphere of the same outside area (button top covered by the
    carrier; carrier both faces and edges; button side and back) inside a sphere of the cross's
    equivalent radius. Gas: conduction S*Phi, times the Raithby-Hollands ratio if convection. Radiation:
    eps_hot over the same area at set point (upper bound: the carrier's overhang runs cooler)."""
    T = tc + 273.15
    a = button_areas()
    cx, cy, ct_ = CARRIER
    A_car = 2 * cx * cy + 2 * (cx + cy) * ct_ - a["top"]          # carrier faces not touching the button
    A = A_car + a["side"] + a["back"]
    r1 = math.sqrt(A / (4 * math.pi))
    r2 = 0.050                                                    # cross: 30.1 mm tube radius, arms to 87 mm (agent-proposed)
    S = 4 * math.pi / (1 / r1 - 1 / r2)
    phi = kirchhoff(X, T, T_wall)
    ratio, Ra_s = raithby_hollands_spheres(X, T, T_wall, 2 * r1, 2 * r2) if convection else (1.0, 0.0)
    q_gas = S * phi * ratio
    q_rad = eps_hot * SIGMA * A * (T ** 4 - T_wall ** 4)
    return dict(T_C=tc, A_cm2=A * 1e4, r1_mm=r1 * 1e3, S_m=S, phi_W_m=phi, rh_ratio=ratio, Ra_s=Ra_s,
                q_gas=q_gas, q_rad=q_rad, q_tot=q_gas + q_rad)


def coil(Q: float, Gp_contact: float, n_turns: int = 10, d_arm: float = 63.5e-3, d_tube: float = 6.35e-3,
         d_i: float = 4.57e-3, lpm: float = 1.0) -> dict:
    """Water coil: 10 turns (2 per arm on 5 arms, groups/cell.py) of 1/4 in. copper tube (0.035 in. wall,
    agent-proposed). Contact conductance per unit length Gp_contact (W/m K): bare wound about 1 to 3 (air
    wedge, see README), thermal epoxy 20 to 60, soft solder 150 to 500 (agent-proposed ranges, to be
    checked against the literature). Water side by Gnielinski (Incropera eq. 8.62)."""
    L = n_turns * math.pi * (d_arm + d_tube)
    m = lpm / 60.0                                   # kg/s, water about 1 kg/L
    v = m / 1000.0 / (math.pi / 4 * d_i ** 2)
    nu_w, k_w, pr_w = 1.0e-6, 0.598, 7.0             # water at 20 C (Incropera Table A.6)
    Re = v * d_i / nu_w
    f = (0.790 * math.log(Re) - 1.64) ** -2
    Nu = (f / 8) * (Re - 1000) * pr_w / (1 + 12.7 * (f / 8) ** 0.5 * (pr_w ** (2 / 3) - 1)) if Re > 3000 else 4.36
    h_w = Nu * k_w / d_i
    Gp_water = h_w * math.pi * d_i
    Gp = 1 / (1 / Gp_contact + 1 / Gp_water)
    return dict(L_m=L, Re=Re, h_water=h_w, Gp_water=Gp_water, Gp_total=Gp, UA=Gp * L,
                dT_wall_water=Q / (Gp * L), dT_water=Q / (m * 4182.0))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    rec: dict = dict(versions=dict(python=platform.python_version(), cantera=ct.__version__, numpy=np.__version__),
                     command=" ".join(sys.argv))
    L = ["# Hand calculations (simulation, not measurement)", "",
         "Generated by `handcalc.py`. Gas properties: Cantera " + ct.__version__ +
         ", mixture-averaged transport, gri30.yaml transport data for H2, Ar and C2H4 only.", ""]

    # gas properties
    L += ["## 1. Gas properties at 1 atm", "", "| Gas | T (K) | k (W/m K) | mu (uPa s) | cp (J/kg K) | rho (kg/m3) | Pr |",
          "|---|---|---|---|---|---|---|"]
    rec["gas"] = {}
    for name, X in GASES.items():
        rec["gas"][name] = []
        for T in (300, 600, 900, 1200):
            p = props(X, T)
            pr = p["mu"] * p["cp"] / p["k"]
            rec["gas"][name].append(dict(p, Pr=pr))
            L.append(f"| {name} | {T} | {p['k']:.4f} | {p['mu'] * 1e6:.1f} | {p['cp']:.0f} | {p['rho']:.3f} | {pr:.2f} |")
    # check against pure-gas reference points (NIST, Lemmon / Kestin), read by the literature helper
    L += ["", "Check: pure H2 and Ar at 300 K and 1000 K against reference values (Cantera / reference):", ""]
    for sp, ref in (("H2", {300: 0.1869, 1000: 0.432}), ("AR", {300: 0.01772, 1000: 0.0427})):
        for T, kref in ref.items():
            k = props({sp: 1.0}, T)["k"]
            L.append(f"- {sp} at {T} K: {k:.4f} / {kref:.4f} W/m K ({100 * (k / kref - 1):+.1f} %)")
    L += ["", "Reference values: H2 0.1869 (300 K) and Ar 0.01772 (300 K) from the NIST Webbook fluid tables "
          "(Leachman 2009 H2 and Tegeler 1999 Ar equations of state, with their transport models); "
          "1000 K values from Incropera Table A.4 (H2 0.432 at 1000 K) and Younglove and Hanley 1986 "
          "for Ar (0.0427 at 1000 K). Within a few percent is enough for this model.", ""]

    # HeatWave vacuum check
    L += ["## 2. HeatWave's vacuum figures as a radiation check", "",
          "The whole 102746-01 button (top, side and back, 16 cm2) at set point radiating to 300 K:", "",
          "| Set point (C) | HeatWave power (W) | Effective emissivity |", "|---|---|---|"]
    rec["vacuum_check"] = vacuum_check()
    for r in rec["vacuum_check"]:
        L.append(f"| {r['T_C']} | {r['P_W']} | {r['eps_eff']:.3f} |")
    L += ["", "An effective emissivity of 0.2 to 0.3 is what bare alumina (total hemispherical emissivity about "
          "0.3 to 0.45 near 1300 K, falling with temperature) with a cooler back and side would give, so "
          "HeatWave's figures are consistent with a bare button in vacuum. They do not include a carrier.", ""]

    # stage loss estimate
    L += ["## 3. Stage loss at 1 atm: heater plus the 44 x 32 mm carrier as an equivalent sphere", "",
          "Gas conduction S Phi (S = 4 pi / (1/r1 - 1/r2), r2 = 50 mm), times the Raithby-Hollands ratio for "
          "convection; radiation with the hot-side emissivity over the same area at set point (an upper bound, "
          "since the carrier's overhang runs cooler). Walls at 320 K.", "",
          "| Gas | Set point (C) | Ra_s | k_eff/k | Gas (W) | Radiation, eps 0.4 / 0.8 (W) | Total (W) |",
          "|---|---|---|---|---|---|---|"]
    rec["stage_loss"] = []
    for name, X in GASES.items():
        for tc in (550, 750, 950):
            lo = stage_loss(X, tc, 0.4)
            hi = stage_loss(X, tc, 0.8)
            rec["stage_loss"].append(dict(gas=name, lo=lo, hi=hi))
            L.append(f"| {name} | {tc} | {lo['Ra_s']:.0f} | {lo['rh_ratio']:.2f} | {lo['q_gas']:.0f} | "
                     f"{lo['q_rad']:.0f} / {hi['q_rad']:.0f} | {lo['q_tot']:.0f} to {hi['q_tot']:.0f} |")
    L += ["", f"Equivalent sphere: area {rec['stage_loss'][0]['lo']['A_cm2']:.1f} cm2, radius "
          f"{rec['stage_loss'][0]['lo']['r1_mm']:.1f} mm. The Raithby-Hollands correlation is stated for "
          "10^2 <= Ra_s <= 10^4; outside it the ratio is an extrapolation.", ""]

    # coil
    L += ["## 4. Water coil: wall-to-water temperature difference at 150 W", "",
          "| Contact | G' contact (W/m K) | G' water side (W/m K) | UA (W/K) | Wall minus water (K) | Water rise at 1 L/min (K) |",
          "|---|---|---|---|---|---|"]
    rec["coil"] = {}
    for lab, g in (("bare, wound (air wedge)", 2.0), ("thermal epoxy fillet", 40.0), ("soft solder fillet", 300.0)):
        c = coil(150.0, g)
        rec["coil"][lab] = c
        L.append(f"| {lab} | {g:.0f} | {c['Gp_water']:.0f} | {c['UA']:.1f} | {c['dT_wall_water']:.1f} | {c['dT_water']:.2f} |")
    c0 = rec["coil"]["bare, wound (air wedge)"]
    L += ["", f"Coil length {c0['L_m']:.2f} m (10 turns), water Re {c0['Re']:.0f} at 1 L/min in a 4.57 mm bore. "
          "A bare wound coil is limited by the air wedge at its contact line, not by the water: it removes "
          "little unless soldered or bonded. The FE model takes these three contacts as its coil cases.", ""]
    (a.out / "handcalc.md").write_text("\n".join(L) + "\n")
    (a.out / "handcalc.json").write_text(json.dumps(rec, indent=1, default=float) + "\n")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    sys.exit(main())
