#!/usr/bin/env python3
"""Mean surface deposition rate of pyrolytic carbon from ethylene, computed from Norinaga et al. 2006.

Norinaga, Deutschmann, Huettinger, Carbon 44, 1790-1800 (2006), https://doi.org/10.1016/j.carbon.2005.12.050:
pure ethylene, 900 C, 2-15 kPa, deposition space 22 mm i.d. x 40 mm filled with a 400 cpsi cordierite
honeycomb, A/V = 3.2 /mm (p. 1791). Table 1 (p. 1794) gives the prescribed residence time
tau = V_R / v_u (free volume over upstream volumetric flow at 900 C and p), the expansion factor and
tau_eff; Table 2 (p. 1795) gives the C1-based yield of pyrolytic carbon deposited on the substrate (PyC),
which the authors calculated from deposit weights measured in Norinaga & Huettinger, Carbon 41, 1509 (2003).

Agent-derived (Run 10): the molar carbon feed is 2 * c0 * V_R / tau with c0 = p / (R T), and the
substrate area is (A/V) * V_R (assumes the paper's A/V refers to the free volume V_R that defines tau), so

    mean surface rate  R_C   = Y * 2 * c0 / (tau * A/V)        [mol C m-2 s-1]
    apparent first-order k_s = (R_C / 2) / c0 = Y / (tau * A/V) [m/s, per inlet C2H4 concentration]

averaged over the honeycomb (the gas composition changes along it). The apparent order in p is the
least-squares slope of ln R_C against ln p at each nominal tau (2, 4, 8, 15 kPa).

The numbers below were read from the full text (tables rendered and checked by eye). If the
gas-chemistry helper's transcription is present, it is compared as a check.

Usage: python compute_norinaga2006_pyc_rates.py [--csv]
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

R = 8.314462618  # J mol-1 K-1
T = 1173.15      # K (900 C)
AV = 3.2e3       # 1/m (3.2 /mm)
M_C = 12.011     # g/mol

# p_kPa, tau_s (Table 1), eps (Table 1), tau_eff_s (Tables 1 and 2), Y_PyC_pctC (Table 2)
ROWS = [
    (2, 0.25, 1.00, 0.25, 1.6), (2, 0.50, 1.02, 0.49, 1.9), (2, 0.75, 1.05, 0.71, 2.2), (2, 1.00, 1.09, 0.92, 2.5),
    (4, 0.25, 1.02, 0.24, 1.1), (4, 0.50, 1.03, 0.48, 1.3), (4, 0.75, 1.07, 0.70, 1.6), (4, 1.00, 1.11, 0.90, 1.9),
    (8, 0.25, 1.06, 0.24, 0.9), (8, 0.50, 1.05, 0.47, 1.1), (8, 0.75, 1.05, 0.71, 1.3), (8, 1.00, 1.05, 0.95, 1.5),
    (15, 0.25, 1.06, 0.24, 0.7), (15, 0.50, 1.08, 0.46, 0.9), (15, 0.75, 1.09, 0.69, 1.1), (15, 1.00, 1.08, 0.93, 1.4),
]


def li2008_k(T_K: float) -> float:
    """Li et al. 2008 Table 1, C2H4: A = 7.24E+01 m/s, EA = 155.0 kJ/mol."""
    return 72.4 * math.exp(-155.0e3 / (R * T_K))


def main() -> None:
    out = []
    for p, tau, eps, tau_eff, y in ROWS:
        c0 = p * 1e3 / (R * T)
        rc = (y / 100) * 2 * c0 / (tau * AV)
        k = (y / 100) / (tau * AV)
        out.append((p, tau, eps, tau_eff, y, rc, rc * M_C * 3600, k))
    orders = {}
    for tau in (0.25, 0.50, 0.75, 1.00):
        pts = [(math.log(o[0]), math.log(o[5])) for o in out if o[1] == tau]
        n = len(pts)
        mx = sum(x for x, _ in pts) / n
        my = sum(y for _, y in pts) / n
        orders[tau] = sum((x - mx) * (y - my) for x, y in pts) / sum((x - mx) ** 2 for x, _ in pts)
    if "--csv" in sys.argv:
        for o in out:
            print(f"{o[0]},{o[1]:.2f},{o[3]:.2f},{o[4]},{o[5]:.3e},{o[6]:.3g},{o[7]:.3e}")
        for tau, s in orders.items():
            print(f"order,{tau:.2f},{s:.2f}")
    else:
        print(f"Li 2008 k(C2H4) at {T:.2f} K = {li2008_k(T):.3e} m/s; at 1368 K = {li2008_k(1368):.3e} m/s (Table 1: 8.74E-05)")
        print("p_kPa tau_s tau_eff_s Y_pctC R_C_mol_m2_s R_g_m2_h k_app_m_s k_app/k_Li2008")
        for o in out:
            print(f"{o[0]:5} {o[1]:.2f} {o[3]:.2f} {o[4]:4} {o[5]:.3e} {o[6]:.3g} {o[7]:.3e} {o[7] / li2008_k(T):.2f}")
        for tau, s in orders.items():
            print(f"apparent order in p at tau = {tau:.2f} s: {s:.2f}")
    gc = Path(__file__).resolve().parent.parent / "gas-chemistry" / "Norinaga2006_c2h4_pyrolysis_1173K_carbon_yields.csv"
    if gc.exists():
        import csv
        rows = [r for r in csv.reader(l for l in gc.read_text().splitlines() if l and not l.startswith("#"))][1:]
        mism = [(r, o) for r, o in zip(rows, ROWS)
                if abs(float(r[0]) - o[0]) > 1e-9 or abs(float(r[1]) - o[1]) > 1e-9 or abs(float(r[10]) - o[4]) > 1e-9]
        print(f"check against gas-chemistry transcription: {len(rows)} rows, {len(mism)} mismatches", file=sys.stderr)


if __name__ == "__main__":
    main()
