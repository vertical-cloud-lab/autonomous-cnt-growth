"""Material and gas properties for the coupled model.

Solids: run 1's tables (simulation/thermal-fea/cell/run.py MAT, from its literature/properties.yaml) at 300, 800 and
1200 K, fitted exactly by quadratics in T for OpenFOAM's polynomial solid transport and hPolynomial thermo. Gas:
Cantera 3.2 mixture-averaged properties (gri30.yaml transport data) of any recipe, fitted by polynomials in T from
280 to 1450 K (the same method as run 2's preheat-tube model).
"""
from __future__ import annotations

import math

from pathlib import Path

import numpy as np

# k (W/m K) and cp (J/kg K) at 300, 800 and 1200 K; rho (kg/m3): run 1's MAT, ids in its properties.yaml
MAT = {
    "ss304": dict(k=(14.32, 21.75, 25.77), cp=(477, 575, 640), rho=7900),
    "kodial": dict(k=(1.20, 1.45, 1.6), cp=(750, 1050, 1150), rho=2280),
    "kovar": dict(k=(17.3, 19.5, 21.0), cp=(439, 520, 600), rho=8360),
    "al6061": dict(k=(167, 167, 167), cp=(896, 1000, 1000), rho=2700),
    "alumina": dict(k=(32.69, 11.18, 7.83), cp=(761, 1170, 1242), rho=3890),
    "moly_foil": dict(k=(138 * 0.25, 118 * 0.25, 105 * 0.25), cp=(250, 286, 307), rho=10220 * 0.25),
    "moly": dict(k=(138, 118, 105), cp=(250, 286, 307), rho=10220),
    "quartz": dict(k=(1.39, 2.22, 2.65), cp=(773, 966, 1050), rho=2200),
    "silicon": dict(k=(148, 42.2, 25.7), cp=(714, 903, 968), rho=2330),
    "peek": dict(k=(0.25, 0.25, 0.25), cp=(1340, 1340, 1340), rho=1300),
    "forest": dict(k=(0.5, 0.5, 0.5), cp=(700, 1300, 1600), rho=20),
    "sapphire": dict(k=(27.2, 10.0, 6.0), cp=(761, 1170, 1242), rho=3970),
    # design variant (run 2's best stage option): sintered SiC carrier, k 60 W/m K taken flat as run 2 did
    # (simulation/cfd/cell3d/coupon_conduction.py); cp and rho typical of sintered alpha-SiC (agent-proposed)
    "sic": dict(k=(60.0, 60.0, 60.0), cp=(690, 1080, 1180), rho=3150),
}
# emissivity inside the cell (clean) and outside: run 1's EPS_CLEAN and EPS_OUT
EPS_IN = {"ss304": 0.25, "kodial": 0.90, "kovar": 0.30, "al6061": 0.10, "alumina": 0.45, "moly_foil": 0.12,
          "moly": 0.15, "quartz": 0.75, "silicon": 0.65, "peek": 0.90, "forest": 0.98, "sapphire": 0.85, "sic": 0.90}
EPS_OUT = {"ss304": 0.25, "kodial": 0.90, "kovar": 0.30, "al6061": 0.30, "quartz": 0.75, "peek": 0.90,
           "sapphire": 0.85}
# OpenFOAM region -> material (run 1's PART_MAT, grouped)
REGION_MAT = {"steel": "ss304", "alu": "al6061", "glass": "kodial", "kovar": "kovar", "quartz": "quartz",
              "carrier": "quartz", "alumina": "alumina", "element": "alumina", "moly": "moly_foil", "peek": "peek",
              "coupon": "silicon", "forest": "forest", "gap": "gap",
              "element_top": "alumina"}   # options-B: the top heater's layer (its own region and set point)

T3 = np.array([300.0, 800.0, 1200.0])


def quad3(vals) -> list[float]:
    """Exact quadratic through the three table points, as 8 OpenFOAM polynomial coefficients."""
    c = np.polyfit(T3, np.asarray(vals, float), 2)[::-1]
    return [float(x) for x in c] + [0.0] * 5


# ------------------------------------------------------------------------------------------------ gas
GAS_T = np.linspace(280.0, 1450.0, 60)


_TG = {}


def transport_gas(species: tuple):
    """gri30's species and transport data (its C2H4 viscosity matches NIST better than CRECK's), plus helium taken
    from CRECK C1-C3 (run 3's mechanism; helium's Lennard-Jones data are the standard 2.576 A, 10.2 K) when needed."""
    import cantera as ct
    key = "he" if "HE" in species else "gri"
    if key not in _TG:
        if key == "gri":
            g = ct.Solution("gri30.yaml")
        else:
            gri = ct.Solution("gri30.yaml")
            creck = Path(__file__).resolve().parent / "chem" / "mech-cache" / "creck.yaml"
            he = [sp for sp in ct.Species.list_from_file(str(creck)) if sp.name == "HE"]
            g = ct.Solution(thermo="ideal-gas", kinetics="none", transport_model="mixture-averaged",
                            species=list(gri.species()) + he)
        g.transport_model = "mixture-averaged"
        _TG[key] = g
    return _TG[key]


def gas_props(X: dict, P: float = 101325.0, T=GAS_T):
    import cantera as ct
    comp = {k.upper(): v for k, v in X.items() if v > 0}
    g = transport_gas(tuple(sorted(comp)))
    comp = {("AR" if k == "AR" else k): v for k, v in comp.items()}
    rows = []
    for t in T:
        g.TPX = float(t), P, comp
        rows.append((g.cp_mass, g.viscosity, g.thermal_conductivity, g.density))
    a = np.array(rows)
    return dict(T=np.asarray(T), cp=a[:, 0], mu=a[:, 1], k=a[:, 2], rho=a[:, 3], W=g.mean_molecular_weight,
                X=comp)


def fit(T, y, deg=5):
    """Least-squares polynomial in a scaled variable, returned as raw-T coefficients (8 entries) and max rel error."""
    s = 1000.0
    c = np.polyfit(T / s, y, deg)[::-1]
    raw = [float(ci / s ** i) for i, ci in enumerate(c)]
    yf = np.polyval(np.array(raw[::-1]), T)
    err = float(np.max(np.abs(yf - y) / np.abs(y)))
    return raw + [0.0] * (8 - len(raw)), err


def gas_fits(X: dict, P: float = 101325.0) -> dict:
    p = gas_props(X, P)
    out = dict(W=float(p["W"]), X=p["X"])
    for key in ("cp", "mu", "k"):
        c, e = fit(p["T"], p[key])
        out[key] = c
        out[key + "_maxrelerr"] = e
    out["at_300K"] = dict(cp=float(p["cp"][1]), mu=float(p["mu"][1]), k=float(p["k"][1]), rho=float(p["rho"][1]))
    i1000 = int(np.argmin(abs(p["T"] - 1000)))
    out["at_1000K"] = dict(cp=float(p["cp"][i1000]), mu=float(p["mu"][i1000]), k=float(p["k"][i1000]),
                           rho=float(p["rho"][i1000]))
    return out


def mass_flow(X: dict, sccm: float) -> float:
    """kg/s for a flow in sccm at 0 C and 1 atm (design/growth/analysis/sizing.py's convention)."""
    comp = {k.upper(): v for k, v in X.items() if v > 0}
    g = transport_gas(tuple(sorted(comp)))         # gri30, plus CRECK's helium when the mixture has it
    g.TPX = 300.0, 101325.0, comp
    n = sccm * 1e-6 / 60.0 * 101325.0 / (8.314462618 * 273.15)      # mol/s
    return n * g.mean_molecular_weight / 1000.0


# coil (run 1, simulation/thermal-fea/cell/run.py): per turn, contact conductance (W/m K per length of tube) in
# series with the water side (Gnielinski, 1 L/min, 4.57 mm bore), spread over the turn's 7 mm band
COIL_GP = {"none": 0.0, "bare": 2.0, "epoxy": 40.0, "solder": 300.0}


def coil_water_side(lpm=1.0, d_i=4.57e-3):
    m = lpm / 60.0
    v = m / 1000.0 / (math.pi / 4 * d_i ** 2)
    Re = v * d_i / 1.0e-6
    f = (0.790 * math.log(Re) - 1.64) ** -2
    Nu = (f / 8) * (Re - 1000) * 7.0 / (1 + 12.7 * (f / 8) ** 0.5 * (7.0 ** (2 / 3) - 1))
    return Nu * 0.598 / d_i * math.pi * d_i
