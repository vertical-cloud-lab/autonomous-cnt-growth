#!/usr/bin/env python3
"""Option C: gas-phase chemistry along the 1D thermal history (options/c_gas1d.py), from the inlet coupling to the
coupon, for each preheat setting. CRECK C1-C3 HT (chem/mechanisms.py, run 3's mechanism, the one chem/loop.py uses).

A Lagrangian plug flow: the gas parcel steps through the 5 mm rings of c_gas1d_<setting>.csv, each ring an isothermal
constant-pressure batch reactor at the ring's mean gas temperature for the ring's residence time (the same reactor
chem/loop.py uses for option A's preheat tube). The species reaching the coupon's center (x = 0) are reported, with
option A's 29 ppm (preheater off) and 576 ppm (on, 750 C) acetylene for comparison. As a check of the method, option
A's preheat tube (isothermal 750 C for 0.881 s) is rerun here and compared with chem/loop.py's "X_after_tube".

    python options/c_chem1d.py            # needs chem/mech-cache/creck.yaml (python chem/mechanisms.py creck)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
OUT = HERE / "out"
MECH = ROOT / "chem" / "mech-cache" / "creck.yaml"
X_IN = {"H2": 500.0, "C2H4": 700.0}
P_ATM = 101325.0
SPECIES = ("C2H4", "H2", "C2H2", "CH4", "C2H6", "C3H6", "C4H4", "C4H6", "C6H6", "C2H3", "H")


def march(g, T_K, dt_s, record_every=1):
    import cantera as ct
    g.TPX = 300.0, P_ATM, X_IN
    Y = g.Y.copy()
    hist = []
    for i, (T, dt) in enumerate(zip(T_K, dt_s)):
        g.TPY = float(T), P_ATM, Y
        if T > 500.0:                    # below 500 K nothing reacts on these time scales
            r = ct.IdealGasConstPressureReactor(g, energy="off")
            net = ct.ReactorNet([r])
            net.advance(float(dt))
            Y = r.thermo.Y.copy()
            g.TPY = float(T), P_ATM, Y
        if i % record_every == 0:
            hist.append([g.X[g.species_index(s)] * 1e6 for s in ("C2H2", "CH4", "C2H6", "C3H6", "C4H4", "C6H6")])
    return Y, np.array(hist)


def ppm(g, Y):
    g.TPY = 300.0, P_ATM, Y
    return {s: round(float(g.X[g.species_index(s)] * 1e6), 2) for s in SPECIES if s in g.species_names}


def main():
    import cantera as ct
    g = ct.Solution(str(MECH))
    res = {}
    for label in ("off", "750", "850", "950"):
        d = np.loadtxt(OUT / f"c_gas1d_{label}.csv", delimiter=",", skiprows=1)
        x, Tg, t = d[:, 0], d[:, 4] + 273.15, d[:, 5]
        dt = np.diff(np.concatenate([[0.0], 0.5 * (t[1:] + t[:-1]), [t[-1] + 0.5 * (t[-1] - t[-2])]]))
        m = x < 0.0                                  # up to the coupon's center (the ring edges fall on x = 0)
        Y, hist = march(g, Tg[m], dt[m])
        sp = ppm(g, Y)
        # along the coupon: its leading edge (-7.5 mm) and trailing edge (+7.5 mm)
        m2 = x < 7.5
        Y2, _ = march(g, Tg[m2], dt[m2])
        res[label] = dict(at_coupon_center_ppm=sp, at_coupon_trailing_edge_ppm=ppm(g, Y2),
                          time_inlet_to_coupon_s=round(float(dt[m].sum()), 2))
        np.savetxt(OUT / f"c_chem1d_{label}.csv", np.column_stack([x[m], Tg[m] - 273.15, hist]), delimiter=",",
                   fmt="%.5g", header="x_mm,gas_C,C2H2_ppm,CH4_ppm,C2H6_ppm,C3H6_ppm,C4H4_ppm,C6H6_ppm", comments="")
        print(label, sp["C2H2"], sp["CH4"], sp["C2H6"])
    # method check: option A's preheat tube, isothermal 750 C for chem/loop.py's 0.881 s
    Ya, _ = march(g, np.array([1023.15]), np.array([0.881]))
    ref = json.loads((ROOT / "out" / "chem" / "byua_950_pre_it1.json").read_text())["X_after_tube"]
    check = dict(this_script_ppm={k: v for k, v in ppm(g, Ya).items() if k in ("C2H2", "CH4", "C2H6", "C3H6")},
                 chem_loop_X_after_tube_ppm={k: round(ref[k] * 1e6, 1) for k in ("C2H2", "CH4", "C2H6", "C3H6")})
    out = dict(mechanism="CRECK C1-C3 HT (2003), chem/mech-cache/creck.yaml", gas="BYU recipe A, H2/C2H4 500/700 sccm",
               method=__doc__.split("\n")[0], results=res, option_A_reference_ppm=dict(C2H2_preheater_off=29.37,
                                                                                      C2H2_preheater_750C=576.15),
               check_option_A_tube=check)
    (OUT / "c_chem1d.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(check))


if __name__ == "__main__":
    main()
