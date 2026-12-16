#!/usr/bin/env python3
"""Downstream of option C's growth zone: where the tars, PAHs and water condense or deposit as the exhaust cools,
how much per run, and where a hot outlet, a cold trap or a set cooling rate would put it.

For a case's thermal history along the whole tube (run_geom.py's histories, tube1d.solve), this:

1. carries the gas past the coupon to the outlet coupling with two mechanisms: CRECK C1-C3 HT (PR 89's, up to
   naphthalene) and ABF (Appel, Bockhorn and Frenklach 2000, up to pyrene: A1 benzene, A2 naphthalene, A2R5
   acenaphthylene, A3 phenanthrene, A4 pyrene), each 5 mm ring an isothermal constant-pressure batch reactor;
2. from where the gas has cooled below 450 C (gas-phase chemistry frozen) to the end of the exhaust path, marches
   each condensable species with wall condensation limited by mass transfer: d(n_i)/dx = -k_m pi D (c_i - c_sat,i(T_w))
   where the wall is below the species' dew point, k_m = Sh D_im / D with Sh = 3.66 plus an entry term (Hausen's form
   in the Graetz number for mass), D_im from Fuller's correlation and Blanc's law in the local mixture;
3. reports each species' dew point at its partial pressure, the mass deposited per 10 min growth step in each part
   of the path, what passes on as vapor, and the largest supersaturation of the gas's core (a fog risk: when the gas
   cools faster than the vapor reaches the wall, the core supersaturates and can nucleate an aerosol that passes the
   walls and reaches the bubbler or trap).

Vapor pressures (solid below the melting point, the relevant phase at these dew points), Clausius-Clapeyron through
one anchor, each with its source:
- water: ice, Murphy and Koop 2005 (Q. J. R. Meteorol. Soc. 131, 1539), and liquid above 0 C (Buck 1981);
- benzene: solid below its triple point (278.7 K, 4.79 kPa; NIST WebBook) with a sublimation enthalpy of 44.4 kJ/mol;
  liquid above it (NIST WebBook's Antoine fit);
- naphthalene: 10.5 Pa at 298.15 K and 72.5 kJ/mol (NIST WebBook phase-change data: Ambrose et al. 1975, de Kruif
  et al. 1981; the literature's 298 K values run 10.4 to 11 Pa);
- acenaphthylene (A2R5): no checked value here; fluorene's curve (6.61e-2 Pa, 87.1 kJ/mol) stands in, which puts its
  dew point too high if anything (acenaphthylene is the more volatile);
- phenanthrene: 1.97e-2 Pa at 298.15 K, 94.9 kJ/mol; pyrene: 5.37e-4 Pa, 97.8 kJ/mol (Fu and Suuberg 2012, Environ.
  Toxicol. Chem. 31, 486, doi:10.1002/etc.1709, Table 4's literature values for the parent PAHs).

    python downstream.py                 # needs out/preheat_histories.json (run_geom.py --hist) and both mechanisms
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tube1d as T1  # noqa: E402
import common as C  # noqa: E402

OUT = HERE / "out"
MECH = {"creck": C.MECH, "abf": C.MECH.parent / "abf.yaml"}
R_GAS = 8.314462618
P_ATM = 101325.0
GROW_S = 600.0                  # the growth step: 10 min of ethylene (REQ-310; options/cycle-time.md)
FREEZE_C = 450.0                # below this the gas-phase chemistry is frozen on these time scales

# condensable species: name in each mechanism, molar mass (g/mol), vapor pressure model
SPECIES = {
    "water":          dict(creck="H2O", abf="H2O", M=18.015, C=0, H=2, ring=0, vp="water"),
    "benzene":        dict(creck="C6H6", abf="A1", M=78.11, C=6, H=6, ring=1, vp="benzene"),
    "naphthalene":    dict(creck="C10H8", abf="A2", M=128.17, C=10, H=8, ring=2,
                           vp=("cc", 10.5, 72.5e3, 353.4)),
    "acenaphthylene": dict(creck=None, abf="A2R5", M=152.19, C=12, H=8, ring=2,
                           vp=("cc", 6.61e-2, 87.1e3, 365.0)),
    "phenanthrene":   dict(creck=None, abf="A3", M=178.23, C=14, H=10, ring=3,
                           vp=("cc", 1.97e-2, 94.9e3, 372.4)),
    "pyrene":         dict(creck=None, abf="A4", M=202.25, C=16, H=10, ring=4,
                           vp=("cc", 5.37e-4, 97.8e3, 424.2)),
    # CRECK's C10H8 is a lumped sink for all molecular growth past benzene (ten irreversible routes, one way back):
    # the tar beyond benzene. Its mass is counted at naphthalene's molar mass; where it condenses is bracketed by
    # giving it naphthalene's (above), phenanthrene's or pyrene's volatility.
    "tar as phenanthrene": dict(creck="C10H8", abf=None, M=128.17, C=14, H=10, ring=3,
                                vp=("cc", 1.97e-2, 94.9e3, 372.4)),
    "tar as pyrene":       dict(creck="C10H8", abf=None, M=128.17, C=16, H=10, ring=4,
                                vp=("cc", 5.37e-4, 97.8e3, 424.2)),
}
# Fuller, Schettler and Giddings diffusion volumes (C 15.9, H 2.31, aromatic ring -18.3; H2 6.12, C2H4 41.04,
# CH4 25.14, C2H6 45.66, Ar 16.2, He 2.67, H2O 13.1)
FULLER = {"H2": 6.12, "C2H4": 41.04, "CH4": 25.14, "C2H6": 45.66, "AR": 16.2, "HE": 2.67, "H2O": 13.1, "C2H2": 34.2}
MOLAR = {"H2": 2.016, "C2H4": 28.05, "CH4": 16.04, "C2H6": 30.07, "AR": 39.95, "HE": 4.003, "H2O": 18.015,
         "C2H2": 26.04}


def p_sat(name: str, T: np.ndarray | float) -> np.ndarray:
    """Saturation pressure (Pa) over the condensed phase at T (K)."""
    T = np.asarray(T, float)
    vp = SPECIES[name]["vp"]
    if vp == "water":
        ice = np.exp(9.550426 - 5723.265 / T + 3.53068 * np.log(T) - 0.00728332 * T)
        tc = T - 273.15
        liq = 611.21 * np.exp((18.678 - tc / 234.5) * (tc / (257.14 + tc)))
        return np.where(T < 273.15, ice, liq)
    if vp == "benzene":
        Tt, Pt, dH = 278.68, 4785.0, 44.4e3
        sol = Pt * np.exp(-dH / R_GAS * (1.0 / T - 1.0 / Tt))
        liq = 1e5 * 10 ** (4.01814 - 1203.835 / (T - 53.226))
        return np.where(T < Tt, sol, liq)
    _, p298, dH, Tm = vp
    return p298 * np.exp(-dH / R_GAS * (1.0 / T - 1.0 / 298.15))


def dew_point_C(name: str, p_Pa: float) -> float:
    """Temperature (C) at which the species' partial pressure p reaches saturation (bisection)."""
    if p_Pa <= 0:
        return float("nan")
    lo, hi = 120.0, 800.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if p_sat(name, mid) > p_Pa:
            hi = mid
        else:
            lo = mid
    return 0.5 * (lo + hi) - 273.15


def d_im(name: str, X: dict, T: float, P: float = P_ATM) -> float:
    """Diffusivity (m2/s) of species `name` in the mixture X (mole fractions of the carriers): Fuller pairs and
    Blanc's law."""
    s = SPECIES[name]
    va = 15.9 * s["C"] + 2.31 * s["H"] - 18.3 * s["ring"] if s["C"] else 13.1
    inv = 0.0
    tot = 0.0
    for sp, y in X.items():
        if sp not in FULLER or y <= 0:
            continue
        D = 1.0e-3 * T ** 1.75 * math.sqrt(1.0 / s["M"] + 1.0 / MOLAR[sp]) / (
            (P / P_ATM) * (va ** (1 / 3) + FULLER[sp] ** (1 / 3)) ** 2) * 1e-4
        inv += y / D
        tot += y
    return tot / inv


# ------------------------------------------------------------------ chemistry along the tube
_GAS = {}


def gas(mech: str):
    import cantera as ct
    if mech not in _GAS:
        _GAS[mech] = ct.Solution(str(MECH[mech]))
    return _GAS[mech]


def march_all(mech: str, X_in: dict, T_K, dt_s) -> np.ndarray:
    """Plug flow through the rings (run1d.march's method); returns mole fractions after every ring [n, n_species]."""
    import cantera as ct
    g = gas(mech)
    X_in = {("A1" if (mech == "abf" and k == "C6H6") else k): v for k, v in X_in.items()}
    if mech == "abf":
        X_in = {k.replace("AR", "AR").replace("HE", "HE"): v for k, v in X_in.items()}
    g.TPX = 300.0, P_ATM, X_in
    Y = g.Y.copy()
    out = np.empty((len(T_K), g.n_species))
    for i, (T, dt) in enumerate(zip(T_K, dt_s)):
        g.TPY = float(T), P_ATM, Y
        if T > 500.0:
            r = ct.IdealGasConstPressureReactor(g, energy="off", clone=False)
            net = ct.ReactorNet([r])
            net.advance(float(dt))
            Y = r.phase.Y.copy()
            g.TPY = float(T), P_ATM, Y
        out[i] = g.X
    return out


# ------------------------------------------------------------------ the exhaust path past the tube
# option C's exhaust as modeled (design/growth/options/cad/model_c.py, design/growth/bom.csv): the KF50 coupling and
# tee (GC04, GC06), the KF50 to KF40 reducer and the 6-way KF40 cross (G22), the 24 in. KF25 bellows (G23), then a
# line to the check valve or bubbler (the gas-ends run designs it; 2 m of 10 mm bore assumed here). All at room
# temperature unless a variant heats or chills a part.
PATH = [
    dict(part="KF50 coupling and tee", D=0.0475, L=0.150, T_C=25.0),
    dict(part="KF40 cross and reducer", D=0.0348, L=0.130, T_C=25.0),
    dict(part="KF25 bellows", D=0.0254, L=0.610, T_C=25.0),
    dict(part="line to the bubbler (assumed)", D=0.010, L=2.0, T_C=25.0),
]


def condense(case_name: str, hist: dict, comp_abf: np.ndarray, comp_creck: np.ndarray, Q_sccm: float, X_feed: dict,
             variant: dict | None = None) -> dict:
    """Wall condensation from the freeze point to the end of the exhaust path. comp_*: mole fractions per ring."""
    variant = variant or {}
    x = np.asarray(hist["x_mm"]) / 1e3
    Tg = np.asarray(hist["gas_C"]) + 273.15
    Tw = np.asarray(hist["wall_C"]) + 273.15
    D_tube = np.asarray(hist["bore_mm"]) / 1e3
    # a heated outlet: the tube from x_h on and the parts listed are held at T_h (a tracing jacket)
    if "outlet_trace_C" in variant:
        xh = variant.get("outlet_trace_from_mm", 220.0) / 1e3
        Th = variant["outlet_trace_C"] + 273.15
        Tw = np.where(x >= xh, np.maximum(Tw, Th), Tw)
        Tg = np.where(x >= xh, np.maximum(Tg, Th - 10.0), Tg)
    path = [dict(p) for p in PATH]
    for p in path:
        if p["part"] in variant.get("parts_C", {}):
            p["T_C"] = variant["parts_C"][p["part"]]
    if "trap" in variant:
        path.insert(1 if variant.get("trap_after", "tee") == "tee" else len(path), dict(variant["trap"]))
    mdot_mol = Q_sccm * 1e-6 / 60.0 * P_ATM / (R_GAS * 273.15)           # mol/s (sccm at 0 C, 1 atm)
    i0 = int(np.where((x > 0.0) & (Tg < FREEZE_C + 273.15))[0][0])
    # carrier for diffusivities: the frozen gas
    names = {}
    out = {}
    for sp, s in SPECIES.items():
        src = "abf" if s["abf"] and (s["creck"] is None or sp in ("naphthalene", "benzene", "water")) else "creck"
        res = {}
        for mech, comp in (("abf", comp_abf), ("creck", comp_creck)):
            key = s[mech]
            if key is None:
                continue
            g = gas(mech)
            if key not in g.species_names:
                continue
            res[mech] = float(comp[i0, g.species_index(key)])
        names[sp] = res
    carrier = {k: float(comp_creck[i0, gas("creck").species_index(k)]) for k in ("H2", "C2H4", "CH4", "C2H6", "C2H2")}
    for k in ("AR", "HE", "H2O"):
        if k in X_feed:
            carrier[k] = X_feed[k]
    # segments: the tube's rings from i0, then the path
    seg = []
    for i in range(i0, len(x)):
        seg.append(dict(where="quartz tube, x %.0f mm" % (x[i] * 1e3), part="quartz tube", x_mm=x[i] * 1e3,
                        D=D_tube[i], L=T1.DX, Tw=Tw[i], Tg=Tg[i]))
    xs = x[-1] * 1e3
    Tg_run = Tg[-1]
    for p in path:
        n = max(1, int(round(p["L"] / 0.005)))
        dl = p["L"] / n
        for k in range(n):
            Tw_k = p["T_C"] + 273.15
            # the gas relaxes to the part's wall (laminar, Nu 3.66: length mdot cp / (pi k Nu), about 40 mm)
            Tg_run = Tw_k + (Tg_run - Tw_k) * math.exp(-dl / 0.04)
            xs += dl * 1e3
            seg.append(dict(where=p["part"], part=p["part"], x_mm=xs, D=p["D"], L=dl, Tw=Tw_k, Tg=Tg_run))
    for sp, src in names.items():
        for mech, y0 in src.items():
            n_i = y0 * mdot_mol                         # mol/s of the species entering the frozen section
            dep = {}
            dep_x = []
            peak = 0.0
            S_max = 0.0
            sink_start = None
            for sgm in seg:
                Tw_, Tg_, D_ = sgm["Tw"], sgm["Tg"], sgm["D"]
                V = mdot_mol * R_GAS * Tg_ / P_ATM       # m3/s
                c_b = n_i / V                            # mol/m3 in the bulk
                c_w = p_sat(sp, Tw_) / (R_GAS * Tw_)
                y_b = n_i / mdot_mol
                S = y_b * P_ATM / p_sat(sp, Tg_)
                S_max = max(S_max, float(S))
                dm = 0.0
                if c_b > c_w:
                    if sink_start is None:
                        sink_start = sgm["x_mm"]
                    Dm = d_im(sp, carrier, 0.5 * (Tw_ + Tg_))
                    u = V / (math.pi * D_ * D_ / 4)
                    Sc_Re = u * D_ / Dm                  # Re Sc = Pe for mass
                    xe = max((sgm["x_mm"] - sink_start) / 1e3, 0.005)
                    Gz = Sc_Re * D_ / xe
                    Sh = 3.66 + 0.0668 * Gz / (1 + 0.04 * Gz ** (2 / 3))
                    km = Sh * Dm / D_
                    ntu = km * math.pi * D_ * sgm["L"] / V
                    c_out = c_w + (c_b - c_w) * math.exp(-ntu)
                    dm = (c_b - c_out) * V               # mol/s to the wall
                    dm = min(dm, n_i)
                n_i -= dm
                dep[sgm["part"]] = dep.get(sgm["part"], 0.0) + dm
                if dm > 0:
                    dep_x.append((sgm["x_mm"], dm))
                    area = math.pi * D_ * sgm["L"] * 1e4            # cm2
                    peak = max(peak, dm / area)
            M = SPECIES[sp]["M"]
            to_mg = M * 1e3 * GROW_S
            total_in = y0 * mdot_mol
            xs_ = np.array([a for a, _ in dep_x]) if dep_x else np.array([])
            ws_ = np.array([b for _, b in dep_x]) if dep_x else np.array([])
            if len(ws_) and ws_.sum() > 0:
                cw = np.cumsum(ws_) / ws_.sum()
                x10, x50, x90 = (float(np.interp(q, cw, xs_)) for q in (0.1, 0.5, 0.9))
            else:
                x10 = x50 = x90 = float("nan")
            out.setdefault(sp, {})[mech] = dict(
                ppm_entering=y0 * 1e6, dew_point_C=dew_point_C(sp, y0 * P_ATM),
                mg_per_run_entering=total_in * to_mg,
                mg_per_run_deposited={k: v * to_mg for k, v in dep.items()},
                mg_per_run_passing=n_i * to_mg, deposit_x_mm_10_50_90=[x10, x50, x90],
                peak_deposit_mg_per_cm2_per_run=peak * to_mg,
                max_core_supersaturation=S_max)
    return dict(case=case_name, freeze_x_mm=float(x[i0] * 1e3), Q_sccm=Q_sccm, variant=variant, species=out,
                path=PATH)


def chemistry_along(hist: dict, X_feed: dict):
    x = np.asarray(hist["x_mm"])
    Tg = np.asarray(hist["gas_C"]) + 273.15
    t = np.asarray(hist["t_s"])
    dt = np.diff(np.concatenate([[0.0], t]))
    comp_c = march_all("creck", X_feed, Tg, dt)
    comp_a = march_all("abf", X_feed, Tg, dt)
    return comp_c, comp_a


def run(cases: dict, variants: dict) -> dict:
    hists = {}
    for f in OUT.glob("*_histories.json"):
        hists.update(json.loads(f.read_text()))
    res = {}
    for label, (hname, Q, X) in cases.items():
        h = hists[hname]
        comp_c, comp_a = chemistry_along(h, X)
        x = np.asarray(h["x_mm"])
        # the ABF and CRECK compositions at the coupon and the outlet, for the record
        ga, gc = gas("abf"), gas("creck")
        i_c = int(np.where(x < 0)[0][-1])
        rec = {}
        for nm, i in (("coupon", i_c), ("outlet", len(x) - 1)):
            rec[nm] = dict(abf={k: float(comp_a[i, ga.species_index(k)] * 1e6) for k in
                                ("A1", "A2", "A2R5", "A3", "A4", "P2", "A1C2H", "A1C2H3", "C2H2", "C2H4", "CH4")},
                           creck={k: float(comp_c[i, gc.species_index(k)] * 1e6) for k in
                                  ("C6H6", "C10H8", "C5H6", "C2H2", "C2H4", "CH4", "C2H6")})
        res[label] = dict(history=hname, Q_sccm=Q, ppm=rec,
                          variants={vn: condense(label, h, comp_a, comp_c, Q, X, v) for vn, v in variants.items()})
        # the gas and wall temperatures downstream, for the figure
        m = x > -10
        res[label]["downstream_profile"] = dict(x_mm=x[m].tolist(), gas_C=np.asarray(h["gas_C"])[m].tolist(),
                                                wall_C=np.asarray(h["wall_C"])[m].tolist())
    return res


# the cases (along-tube histories kept by run_geom.py --hist, all at 1,300 sccm, recipe A's ratio, dry, 750 C)
CASES = {
    "preheat off": "pre_off_Q1300",
    "2 in. preheat, 200 mm, 750 C (PR 87's setting)": "pre_D50_L200_T750_Q1300",
    "10 mm preheat, 100 mm, 850 C": "pre_D10_L100_T850_Q1300",
    "10 mm preheat, 100 mm, 950 C (past the window)": "pre_D10_L100_T950_Q1300",
}
TRAP_WATER = dict(part="trap: water-cooled coil at 10 C (10 mm bore, 1 m)", D=0.010, L=1.0, T_C=10.0)
TRAP_COLD = dict(part="trap: cold coil at -40 C (10 mm bore, 1 m)", D=0.010, L=1.0, T_C=-40.0)
HOT = {"KF50 coupling and tee": 150.0}
VARIANTS = {
    "as drawn (no heating, no trap)": {},
    "outlet end and tee held at 150 C": dict(outlet_trace_C=150.0, outlet_trace_from_mm=220.0, parts_C=HOT),
    "outlet at 150 C, then a 10 C water-cooled trap": dict(outlet_trace_C=150.0, outlet_trace_from_mm=220.0,
                                                          parts_C=HOT, trap=TRAP_WATER),
    "outlet at 150 C, then a -40 C cold trap": dict(outlet_trace_C=150.0, outlet_trace_from_mm=220.0, parts_C=HOT,
                                                    trap=TRAP_COLD),
}


def main():
    import common as CC
    X = CC.mixture(1.4, 0.0, "Ar", 0.0)
    cases = {k: (v, 1300.0, X) for k, v in CASES.items()}
    res = run(cases, VARIANTS)
    meta = dict(method=__doc__.split("\n")[0], growth_step_s=GROW_S, freeze_C=FREEZE_C,
                vapor_pressure_sources=__doc__.split("Vapor pressures")[1].split("python downstream.py")[0].strip(),
                path_as_modeled=PATH)
    # water: its frost point at the window's water levels (it never condenses at room temperature)
    water = {f"{w} ppm": dew_point_C("water", w * 1e-6 * P_ATM) for w in (10, 50, 100, 200, 300)}
    meta["water_frost_point_C"] = water
    (OUT / "downstream.json").write_text(json.dumps(dict(meta=meta, cases=res), indent=1, default=float) + "\n")
    print(json.dumps(water))
    for lab, r in res.items():
        print("==", lab, "freeze at", r["variants"]["as drawn (no heating, no trap)"]["freeze_x_mm"])
        print("  ppm at the outlet", {k: round(v, 3) for k, v in r["ppm"]["outlet"]["abf"].items()})
        print("  creck outlet", {k: round(v, 2) for k, v in r["ppm"]["outlet"]["creck"].items()})
        for vn, v in r["variants"].items():
            print("  --", vn)
            for sp, d in v["species"].items():
                for mech, e in d.items():
                    if e["mg_per_run_entering"] < 1e-4:
                        continue
                    dep = {k: round(x, 3) for k, x in e["mg_per_run_deposited"].items() if x > 1e-4}
                    print(f"    {sp:14s} {mech:5s} {e['ppm_entering']:10.3f} ppm dew {e['dew_point_C']:7.1f} C "
                          f"in {e['mg_per_run_entering']:9.3f} mg/run, pass {e['mg_per_run_passing']:9.3f}, "
                          f"x10/50/90 {[round(a) if a == a else None for a in e['deposit_x_mm_10_50_90']]}, "
                          f"Smax {e['max_core_supersaturation']:.3g}; {dep}")


if __name__ == "__main__":
    main()
