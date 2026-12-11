"""Inputs of the infiltration runs, each with its source (simulation skill, rule 4).

Every value is a (central, low, high, source) tuple or a dict with those keys. Values marked
"agent-proposed" are judgments, not measurements. The literature behind the rest is in
literature/ (survey.md, data-extract.csv, pi/extract-pi.csv); access tags there say whether the
full text was read.

Run-wide conventions: SI units; temperatures in K unless the name says C.
"""
from __future__ import annotations

import math

import cvi_model as cm
import gas_props as gp

C2K = 273.15

# ---------------------------------------------------------------------------------------------
# Process: REQ-312 (Wood 2011 BYU thesis, sec. 3.6): 800 to 900 C, 199.5 sccm Ar + 189.9 sccm C2H4,
# 30 to 120 min, about 1 atm. The cell runs at the local atmospheric pressure: standard atmosphere
# at Provo's 1390 m is 86 kPa.
# ---------------------------------------------------------------------------------------------
FEED = {"C2H4": 189.9 / (189.9 + 199.5), "AR": 199.5 / (189.9 + 199.5)}
P_CELL = 86.0e3

# ---------------------------------------------------------------------------------------------
# Forest: BYU forests from 4 nm Fe at 750 C (the recipe REQ-311 reproduces).
# ---------------------------------------------------------------------------------------------
FOREST = {
    "d_out": (8e-9, 7.5e-9, 10e-9, "Roberts 2026 Table 1 (7.5 +/- 1.6 nm as grown, BYU recipe); Song 2011 p. 30 (8-10 nm)"),
    "d_in": (4e-9, 3e-9, 5e-9, "agent-proposed: half the outer diameter (few-wall MWCNT); sets only the as-grown density"),
    "spacing": (150e-9, 90e-9, 160e-9, "hex-equivalent center spacing. Noyce 2019 FIB counts 70-152 tubes/um2 (87-128 nm); Song 2011 p. 30 states 100-150 nm; validate_published.py V3 "
                "(Song's measured Si depth profile) fits 150 nm and over-depletes at 100 nm (with tau = 1; at Noyce's spacing it implies an "
                "along-tube Knudsen diffusivity 1.5-2.5x the isotropic-chord value); Fagergren 2018 (1009 kg/m3 at 125 nm "
                "top diameter) gives about 160 nm. Hutchison 2010's 'about 600 nm' is a different (2010) forest"),
    "H": (300e-6, 50e-6, 1000e-6, "agent-proposed range of BYU forest heights (cantilevers to tall forests); Sypherd 2019 beams 300-425 um"),
    "tau": (1.0, 0.54, 4.4, "tortuosity factor of the forest's gas diffusivity (bulk and Knudsen alike), sampled log-uniform. "
            "Low: Ofori and Sotirchos 1996 parallel fibers, axial Knudsen (0.541), which Song 2011's Si depth profile needs "
            "at 125-150 nm spacing (diffusivity_check.py: best 0.2-0.9). High: Kane 2018's TMA diffusivity in a 1.3 mm BYU "
            "forest (0.3 cm2/s, +/-75 %) against the model's 1.32 cm2/s for that forest (diffusivity_check.py: 4.4, range "
            "2.5-18). Central 1 (isotropic chord), which calibrate_byu.py and validate_published.py V3 use"),
    "eps_p": (0.05, 0.02, 0.15, "pore-closure porosity: Hutchison 2010 7 vol% voids; Devlin 1990 final porosity 7-17 %; fixed in calibrate_byu.py"),
    "alpha": (0.66, 0.5, 0.75, "Tomadakis-Sotirchos exponent for 3-D random fibers (0.661)"),
}

# ---------------------------------------------------------------------------------------------
# Deposit
# ---------------------------------------------------------------------------------------------
RHO_PYC = (1800.0, 1600.0, 2100.0, "Snow 2020 p. 11 converts BYU beam density with 1800 kg/m3; Devlin 1990 used 1740 kg/m3 "
           "(PI-037); 2100 is dense pyrocarbon")

# ---------------------------------------------------------------------------------------------
# Kinetics (first order in each species, per unit carbon surface), calibrated in calibrate_byu.py
# on 15 BYU beam densities (Sypherd 2019 / Snow 2020), out/calibrate_byu.json.
# ---------------------------------------------------------------------------------------------
KIN = {
    # bulk deposition from the C2H4 feed as it arrives at the forest in BYU's hot-wall furnace (lumps
    # whatever C2H4 has become in about 1.5 s in the hot zone)
    "C2H4": {"k_ref": 1.2e-6 / 0.545, "Ea": 244e3, "T_ref": 900 + C2K,
             "k_low": 1.2e-6, "k_high": 4.0 * 1.2e-6 / 0.545, "Ea_low": 155e3, "Ea_high": 265e3,
             "k_byu_h2_recipe": 1.2e-6,
             "source": "calibrate_byu.py fit in BYU's H2 + C2H4 recipe (1.2e-6 m/s at 900 C, log SD 0.13; Ea 244 +/- 21 kJ/mol), "
                       "divided by Li 2008's H2 inhibition factor 1.104/(1.104 + H2/C2H4) = 0.545 at H2/C2H4 = 0.92 for REQ-312's "
                       "H2-free Ar recipe. Low: no inhibition correction. High: 4x, the radial rates of short BYU forests at 900 C "
                       "(Bowden 2023 11 nm/min, Roberts 2026 15 nm/min) against the fit's 4.4 nm/min. Ea low: Li 2008 (155 kJ/mol)"},
    # lumped capping precursor (stands for the reactive species the hot zone makes from C2H4; benzene
    # transport properties); its reaction probability is fixed, its level fitted
    "C6H6": {"gamma": 1e-3, "gamma_low": 1e-4, "gamma_high": 1e-2, "Ea": 0.0,
             "source": "calibrate_byu.py: reaction probability fixed (benzene-like 1e-4 to radical-like 1e-2); sets the cap thickness only"},
}
MATURED = {"x900": 7.3e-5, "E": 389e3, "tau_byu_s": 1.5, "x900_log_sd": 0.19, "E_sd": 33e3,
           "source": "calibrate_byu.py fit: precursor mole fraction at the sample in BYU's 24 mm hot-wall furnace (649 sccm, "
                     "sample at the center of a 30 cm hot zone, about 1.5 s hot: simulation/reactor/ gives 3.4 s over 30 cm at 750 C)"}


def x_matured(T_C: float, tau_s: float, x_c2h4: float) -> float:
    """Capping-precursor mole fraction after tau_s at T_C, scaled from BYU's furnace (linear in time
    and in the C2H4 fraction: early, low-conversion maturation)."""
    T = T_C + C2K
    return MATURED["x900"] * math.exp(-MATURED["E"] / gp.R * (1.0 / T - 1.0 / (900 + C2K))) \
        * (tau_s / MATURED["tau_byu_s"]) * (x_c2h4 / 0.521)


# Gas residence at temperature before the forest, s. Cold-wall, preheater off: only the thermal
# boundary layer above the chip, about delta^2 / alpha = (3 mm)^2 / 2e-4 m2/s = 0.05 s (agent-proposed).
TAU_HOT = {"preheater_off": (0.05, 0.0, 0.2), "preheater_on": (1.5, 0.5, 3.0), "byu_furnace": (1.5, 1.0, 3.0)}

# Thermal (cold-wall cell, heated from below): forest axial conductivity and its top's losses.
THERMAL = {
    "k_forest": (2.0, 0.5, 10.0, "VACNT forest effective axial conductivity, literature range about 0.1 to 15 W/(m K) (agent-proposed central)"),
    "k_pyc": (6.0, 2.0, 15.0, "agent-proposed low-temperature pyrocarbon conductivity"),
    "emissivity": (0.95, 0.9, 0.99, "VACNT forests are near-black absorbers (agent-proposed central value)"),
    "T_wall": (300.0, 300.0, 400.0, "water-cooled CF cross (design/growth/README.md, sec. 4.2)"),
    "h": (20.0, 5.0, 50.0, "agent-proposed natural/forced convection from a small hot plate to cold gas"),
    "T_gas": (335.0, 300.0, 600.0, "Run 2 version-0 profiles: preheated gas leaves the tube at about 335 K (simulation/cfd/out/profiles.csv)"),
}

DELTA_BL = (3e-3, 1e-3, 10e-3, "agent-proposed boundary-layer thickness above a 10-20 mm chip in the cell (Run 2 CFD to refine)")


def c(name, table=None):
    """Central value of an entry."""
    t = (table or FOREST)[name]
    return t[0]


def forest(H=None, spacing=None, d_out=None, d_in=None, arrangement="random", tau=None, eps_p=None, **kw) -> cm.Forest:
    """BYU forest: tubes of d_out/d_in on a hex-equivalent spacing; the as-grown density follows."""
    H = H if H is not None else c("H")
    s = spacing if spacing is not None else c("spacing")
    d = d_out if d_out is not None else c("d_out")
    di = d_in if d_in is not None else c("d_in")
    n = 2.0 / (math.sqrt(3.0) * s**2)
    rho_f = n * 2100.0 * math.pi / 4 * (d**2 - di**2)
    return cm.Forest(H=H, d_out=d, d_in=di, rho_f=rho_f, rho_wall=2100.0, arrangement=arrangement,
                     tau=tau if tau is not None else c("tau"), eps_p=eps_p if eps_p is not None else c("eps_p"),
                     alpha=c("alpha"), **kw)


def kinetics(species=("C2H4",), scale=None, T_C=None) -> dict:
    """C2H4 bulk kinetics and, if listed, the capping precursor (k = gamma * vbar / 4 at T_C)."""
    scale = scale or {}
    out = {}
    for s in species:
        if s == "C6H6":
            T = (T_C if T_C is not None else 900.0) + C2K
            out[s] = cm.Kinetics(KIN[s]["gamma"] * scale.get(s, 1.0) * gp.mean_speed("C6H6", T) / 4.0, 0.0, T)
        else:
            out[s] = cm.Kinetics(KIN[s]["k_ref"] * scale.get(s, 1.0), KIN[s]["Ea"], KIN[s]["T_ref"])
    return out


def thermal(**over) -> cm.Thermal:
    vals = {k: v[0] for k, v in THERMAL.items()}
    vals.update(over)
    return cm.Thermal(**vals)
