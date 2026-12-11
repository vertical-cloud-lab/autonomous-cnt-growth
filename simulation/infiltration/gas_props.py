#!/usr/bin/env python3
"""Gas properties for carbon infiltration of a CNT forest (model I of simulation/plan.md).

Binary and mixture diffusion coefficients from Chapman-Enskog theory with Lennard-Jones parameters
(Neufeld et al. 1972 collision integral), mean free paths (Maxwell, test molecule in a mixture),
mean molecular speeds and Knudsen diffusivities. Standard library and numpy only, so the solver
does not need Cantera; `python gas_props.py --check` compares the binary diffusivities with
Cantera's mixture-averaged transport (GRI-Mech 3.0 transport data, used here for transport only,
not for chemistry) and fails if they differ by more than 5 %.

Units: SI throughout (m, s, kg, mol, Pa, K).
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from dataclasses import dataclass

R = 8.314462618        # J/(mol K)
KB = 1.380649e-23      # J/K
NA = 6.02214076e23     # 1/mol
P_ATM = 101325.0       # Pa


@dataclass(frozen=True)
class Species:
    name: str
    M: float        # molar mass, kg/mol
    sigma: float    # Lennard-Jones diameter, m
    eps_k: float    # Lennard-Jones well depth / k_B, K
    nC: int         # atoms deposited per molecule (carbon, or Si for silane)
    nH2: float      # H2 molecules released per molecule deposited


# Lennard-Jones parameters: the GRI-Mech 3.0 / Chemkin transport database values for
# C2H4, C2H2, H2, Ar, CH4 (Kee et al., Chemkin transport, Sandia report SAND86-8246; the same
# numbers Cantera ships in gri30.yaml), and benzene from the same Chemkin-format databases used for
# PAH mechanisms (sigma 5.349 A, eps/k 412.3 K; Reid, Prausnitz and Poling, The Properties of
# Gases and Liquids, 4th ed., Appendix B). Kinetic (hard-sphere) diameters for mean free paths are
# taken equal to the LJ sigma (a standard approximation; the mean free path enters only the
# Knudsen number reported, not the Bosanquet diffusivity, which uses D_m directly).
SPECIES = {
    "C2H4": Species("C2H4", 28.054e-3, 3.971e-10, 280.8, 2, 2.0),
    "C2H2": Species("C2H2", 26.038e-3, 4.100e-10, 209.0, 2, 1.0),
    "C6H6": Species("C6H6", 78.114e-3, 5.349e-10, 412.3, 6, 3.0),
    "H2":   Species("H2",   2.016e-3, 2.920e-10, 38.0, 0, 0.0),
    "AR":   Species("AR",   39.948e-3, 3.330e-10, 136.5, 0, 0.0),
    "CH4":  Species("CH4",  16.043e-3, 3.746e-10, 141.4, 1, 2.0),
    # silane, for the silicon LPCVD check against Hutchison et al. 2010 (one Si atom deposited per
    # molecule; nC here counts deposited atoms); Chemkin transport values sigma 4.084 A, eps/k 207.6 K
    "SIH4": Species("SIH4", 32.117e-3, 4.084e-10, 207.6, 1, 2.0),
}


def omega_d(tstar: float) -> float:
    """Collision integral for diffusion, Omega(1,1)*, Neufeld, Janzen and Aziz (1972)."""
    A, B, C, D, E, F, G, H = 1.06036, 0.15610, 0.19300, 0.47635, 1.03587, 1.52996, 1.76474, 3.89411
    return A / tstar**B + C / math.exp(D * tstar) + E / math.exp(F * tstar) + G / math.exp(H * tstar)


def d_binary(a: Species, b: Species, T: float, P: float) -> float:
    """Chapman-Enskog binary diffusion coefficient, m^2/s (first approximation)."""
    Mab = 2.0 / (1.0 / (a.M * 1e3) + 1.0 / (b.M * 1e3))           # g/mol
    sab = 0.5 * (a.sigma + b.sigma) * 1e10                          # Angstrom
    eab = math.sqrt(a.eps_k * b.eps_k)
    tstar = T / eab
    # Bird, Stewart and Lightfoot form: D [cm^2/s] = 0.00266 T^1.5 / (P[bar] Mab^0.5 sigma^2 Omega)
    d_cm2 = 0.00266 * T**1.5 / ((P / 1e5) * math.sqrt(Mab) * sab**2 * omega_d(tstar))
    return d_cm2 * 1e-4


def d_mix(i: str, x: dict[str, float], T: float, P: float) -> float:
    """Mixture-averaged diffusion coefficient of species i (Wilke-type, as in Cantera):
    D_im = (1 - x_i) / sum_{j != i} x_j / D_ij. Falls back to the binary with the main diluent
    if x_i = 1."""
    si = SPECIES[i]
    s = 0.0
    xi = x.get(i, 0.0)
    for j, xj in x.items():
        if j == i or xj <= 0:
            continue
        s += xj / d_binary(si, SPECIES[j], T, P)
    if s == 0.0:
        return d_binary(si, SPECIES["AR"], T, P)
    return max(1.0 - xi, 1e-12) / s


def mean_speed(i: str, T: float) -> float:
    """Mean molecular speed sqrt(8RT/(pi M)), m/s."""
    return math.sqrt(8.0 * R * T / (math.pi * SPECIES[i].M))


def mean_free_path(i: str, x: dict[str, float], T: float, P: float) -> float:
    """Mean free path of a test molecule i in the mixture (Maxwell): 1/sum_j n_j pi s_ij^2 sqrt(1+m_i/m_j)."""
    n = P / (KB * T)
    si = SPECIES[i]
    s = 0.0
    for j, xj in x.items():
        if xj <= 0:
            continue
        sj = SPECIES[j]
        sij = 0.5 * (si.sigma + sj.sigma)
        s += xj * n * math.pi * sij**2 * math.sqrt(1.0 + si.M / sj.M)
    return 1.0 / s


def d_knudsen(i: str, T: float, d_pore: float) -> float:
    """Knudsen diffusivity in a pore of (hydraulic) diameter d_pore: (d/3) * mean speed, m^2/s."""
    return d_pore / 3.0 * mean_speed(i, T)


def concentration(T: float, P: float) -> float:
    """Total molar concentration, mol/m^3."""
    return P / (R * T)


def check_against_cantera(tol: float = 0.05) -> dict:
    """Compare mixture-averaged diffusivities with Cantera's (GRI-Mech 3.0 transport data)."""
    import cantera as ct  # optional dependency, only for this check
    g = ct.Solution("gri30.yaml")
    out = {"cantera": ct.__version__, "cases": []}
    ok = True
    for T in (1073.15, 1173.15, 1223.15):
        for comp in ({"C2H4": 0.488, "AR": 0.512}, {"C2H4": 0.30, "H2": 0.30, "AR": 0.40}):
            g.TPX = T, P_ATM, comp
            # mole-fraction-based mixture-averaged coefficients, (1 - X_k) / sum_j X_j / D_kj, the same
            # definition as d_mix (Cantera's default mix_diff_coeffs is mass-based)
            dm_ct = dict(zip(g.species_names, g.mix_diff_coeffs_mole))
            bin_ct = g.binary_diff_coeffs
            for sp in comp:
                ours = d_mix(sp, comp, T, P_ATM)
                theirs = dm_ct[sp]
                rel = ours / theirs - 1.0
                ok &= abs(rel) < tol
                out["cases"].append({"T_K": T, "x": comp, "species": sp, "kind": "mixture (mole based)",
                                     "ours_m2_s": ours, "cantera_m2_s": theirs, "rel_diff": rel})
            for a_, b_ in (("C2H4", "AR"), ("C2H4", "H2"), ("C2H2", "AR"), ("H2", "AR")):
                ia, ib = g.species_index(a_), g.species_index(b_)
                ours = d_binary(SPECIES[a_], SPECIES[b_], T, P_ATM)
                theirs = bin_ct[ia, ib]
                rel = ours / theirs - 1.0
                ok &= abs(rel) < tol
                out["cases"].append({"T_K": T, "x": {a_: 0.5, b_: 0.5}, "species": f"{a_}-{b_}", "kind": "binary",
                                     "ours_m2_s": ours, "cantera_m2_s": theirs, "rel_diff": rel})
    out["pass"] = bool(ok)
    out["tolerance"] = tol
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="compare with Cantera and exit 1 on failure")
    ap.add_argument("--json", default=None, help="write the check to this JSON file")
    a = ap.parse_args()
    x = {"C2H4": 189.9 / (189.9 + 199.5), "AR": 199.5 / (189.9 + 199.5)}   # REQ-312 feed
    for T in (1073.15, 1123.15, 1173.15, 1223.15):
        lam = mean_free_path("C2H4", x, T, P_ATM)
        print(f"T = {T - 273.15:5.0f} C  D_m(C2H4) = {d_mix('C2H4', x, T, P_ATM):.3e} m2/s  "
              f"mean free path = {lam * 1e9:6.1f} nm  mean speed = {mean_speed('C2H4', T):6.1f} m/s")
    if a.check:
        res = check_against_cantera()
        for c in res["cases"]:
            print(f"  {c['T_K'] - 273.15:5.0f} C {c['kind']:20s} {c['species']:8s} {list(c['x'].items())}: ours {c['ours_m2_s']:.4e}"
                  f" Cantera {c['cantera_m2_s']:.4e} ({100 * c['rel_diff']:+.2f} %)")
        print("PASS" if res["pass"] else "FAIL", f"(tolerance {100 * res['tolerance']:.0f} %)")
        if a.json:
            with open(a.json, "w") as f:
                json.dump(res, f, indent=1)
        return 0 if res["pass"] else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
