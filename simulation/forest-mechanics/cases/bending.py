"""Four-point bending of a forest on stainless foil: how much does the forest add, and can it be resolved?

Question (REQ-507, SQ-55, DEC-505/507): bending 25 and 50 um 304 foil strips 5 mm wide over a 15 mm span
(inner span 5 mm, rollers on bare foil only; design/mechanical/README.md), what stiffness increase does an
as-grown forest add, and an infiltrated one? The hand calculation (design/mechanical/calc/sizing.py)
assumes a perfectly bonded Euler-Bernoulli composite; an as-grown forest is also very compliant in shear
(G_zt), which this CalculiX model includes (CPS8, plane stress via a 1 um section scaled to 5 mm, as in
validation V6, where the same setup matched beam theory to 0.05 %).

Forest layer (patch over 98 % of the inner span, on top of the foil):
  as grown: in-plane modulus E_x = 0.01, 1, 10 MPa with G_xz = E_x / 10 (lower bound 0.01 MPa),
            E_z = 10 MPa (class S); no source measures E_x or G of a dry MWCNT forest in open full text
            (simulation/validation-data/forest-mechanics/forest_mechanics_anisotropy.csv: Won 2013 SWCNT
            layers about 10 MPa in plane; Maschmann 2014 closed), so this is a range;
  infiltrated: 4 and 16 GPa, isotropic (G = E / 2.6); BYU carbon-infiltrated forests (Fazio 2012,
            Sypherd 2019 in the same file; literature/calibration-data.csv).
Also the cool-down curl of an infiltrated layer on foil (Timoshenko 1925, validated in V6 to 0.003 %).
Writes out/bending/bending.json, out/bending/bending.csv and figures/bending.png.
Run from simulation/forest-mechanics: python cases/bending.py
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from forestfe import analytic as AN  # noqa: E402
from forestfe import ccx as C  # noqa: E402

OUT = ROOT / "out" / "bending"
OUT.mkdir(parents=True, exist_ok=True)
ES, NUS = 193e9, 0.29          # 304 stainless (annealed foil; ASM handbook room-temperature values)
L, LI, B = 15e-3, 5e-3, 5e-3
WFE = 1e-6
SC = B / WFE
A_ = (L - LI) / 2
WORK = Path("/tmp/fm-ccx/bending")


def k_fe(tf, hc, mat, nx=300, nt=2, nh=8):
    inp, _ = C.bilayer_bend_inp(L, LI, tf, hc, 0.98 * LI if hc > 0 else 0.0, mat, ES, NUS, nx, nt, nh if hc > 0 else 0,
                                delta=10e-6, width=WFE)
    dat = C.run(inp, WORK, "k")
    return -C.read_totals(dat)[0][1] / 10e-6 * SC


def k_beam(tf, hc, Ex):
    """Perfectly bonded composite over the inner span only (the patch), Euler-Bernoulli."""
    EI0 = ES * B * tf ** 3 / 12
    EI1 = AN.composite_EI([(ES, tf), (Ex, hc)]) * B if hc > 0 else EI0
    # four-point bending, load-point deflection with EI0 in the outer spans and EI1 in the inner span:
    # unit total force F, moment M(x) = F/2 x (x < a), F/2 a (inner); unit-load method at the load point
    a = A_
    d = (a ** 3 / 3) / EI0 * 0.5 * 0.5 * 2 + (0.5 * a) * (0.5 * a) * LI / EI1 * 1.0 / 1.0
    # (the unit-load moment at a load point under two equal loads F/2 is m(x) = x/2 for x < a and a/2 inside)
    return 1.0 / d


def main():
    rows = []
    bare = {}
    for tf in (25e-6, 50e-6):
        kb = k_fe(tf, 0.0, {})
        bare[tf] = kb
        rows.append({"foil_um": tf * 1e6, "layer": "bare", "h_mm": 0, "E_x_MPa": 0, "G_MPa": 0, "k_N_per_m": kb,
                     "k_beam_N_per_m": k_beam(tf, 0, 0), "increase_FE": 0.0, "increase_beam": 0.0})
        for hc in (0.1e-3, 0.5e-3, 1e-3):
            for Ex in (0.01e6, 1e6, 10e6):
                G = max(Ex / 10, 0.01e6)
                k = k_fe(tf, hc, {"E_x": Ex, "E_z": 10e6, "G_xz": G})
                kbm = k_beam(tf, hc, Ex)
                rows.append({"foil_um": tf * 1e6, "layer": "as-grown", "h_mm": hc * 1e3, "E_x_MPa": Ex / 1e6, "G_MPa": G / 1e6,
                             "k_N_per_m": k, "k_beam_N_per_m": kbm, "increase_FE": k / kb - 1,
                             "increase_beam": kbm / k_beam(tf, 0, 0) - 1})
                print(rows[-1], flush=True)
        for hc in (0.05e-3, 0.1e-3, 0.5e-3):
            for Ec in (4e9, 16e9):
                k = k_fe(tf, hc, {"E_x": Ec, "E_z": Ec, "G_xz": Ec / 2.6, "nu_xz": 0.3, "nu_xy": 0.3})
                kbm = k_beam(tf, hc, Ec)
                rows.append({"foil_um": tf * 1e6, "layer": "infiltrated", "h_mm": hc * 1e3, "E_x_MPa": Ec / 1e6, "G_MPa": Ec / 2.6e6,
                             "k_N_per_m": k, "k_beam_N_per_m": kbm, "increase_FE": k / kb - 1,
                             "increase_beam": kbm / k_beam(tf, 0, 0) - 1})
                print(rows[-1], flush=True)
    # mesh check on one soft and one stiff case
    mesh = {}
    for lab, tf, hc, mat in (("as-grown 1 MPa, 0.5 mm, 25 um", 25e-6, 0.5e-3, {"E_x": 1e6, "E_z": 10e6, "G_xz": 0.1e6}),
                             ("infiltrated 4 GPa, 0.1 mm, 25 um", 25e-6, 0.1e-3, {"E_x": 4e9, "E_z": 4e9, "G_xz": 4e9 / 2.6})):
        k1 = k_fe(tf, hc, mat)
        k2 = k_fe(tf, hc, mat, nx=600, nt=4, nh=16)
        mesh[lab] = {"k_coarse": k1, "k_fine": k2, "change": abs(k2 - k1) / k2,
                     "increase_coarse": k1 / bare[tf] - 1, "increase_fine": k2 / k_fe(tf, 0.0, {}, nx=600, nt=4) - 1}
    # force and deflection budget of the test (REQ-507: 0.05 mN, 1 um)
    budget = {}
    for tf in (25e-6, 50e-6):
        eps_y = 215e6 / ES          # annealed 304 yield strain (ASTM A240 minimum 205 MPa; 215 typical)
        kappa_y = 2 * eps_y / tf
        delta_y = kappa_y * A_ * (3 * L - 4 * A_) / 6
        budget[f"{tf * 1e6:g} um"] = {"k_bare_N_per_m": bare[tf], "elastic_limit_deflection_mm": delta_y * 1e3,
                                      "force_at_100um_mN": bare[tf] * 100e-6 * 1e3,
                                      "smallest_increase_resolved_at_100um_3x_noise": 3 * 5e-5 / (bare[tf] * 100e-6)}
    # cool-down curl and layer strain of an infiltrated layer on foil (900 C to 20 C)
    curl = []
    dT = -880.0
    for tf in (25e-6, 50e-6):
        for hc in (0.05e-3, 0.1e-3, 0.5e-3):
            for Ec in (4e9, 16e9):
                mis = (2.0e-6 - 18.0e-6) * dT       # layer minus foil: alpha 2e-6 (carbon) and 18e-6 (304, 20-900 C mean)
                kap = AN.timoshenko_bimetal_curvature(ES, tf, Ec, hc, mis)
                curl.append({"foil_um": tf * 1e6, "layer_mm": hc * 1e3, "E_layer_GPa": Ec / 1e9, "mismatch_strain": mis,
                             "curvature_1_per_m": kap, "radius_mm": (1 / abs(kap)) * 1e3 if kap else None,
                             "midspan_rise_over_15mm_um": abs(kap) * L ** 2 / 8 * 1e6})
    out = {"bare": {f"{k * 1e6:g} um": v for k, v in bare.items()}, "rows": rows, "mesh": mesh, "budget": budget, "curl": curl}
    (OUT / "bending.json").write_text(json.dumps(out, indent=1))
    with open(OUT / "bending.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(json.dumps({"mesh": mesh, "budget": budget}, indent=1))
    for c in curl:
        print(c)


if __name__ == "__main__":
    main()
