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
# 30 to 120 min, about 1 atm.
# ---------------------------------------------------------------------------------------------
FEED = {"C2H4": 189.9 / (189.9 + 199.5), "AR": 199.5 / (189.9 + 199.5)}
P_CELL = gp.P_ATM

# ---------------------------------------------------------------------------------------------
# Forests. Values filled from literature/ as the extraction lands; see the source strings.
# ---------------------------------------------------------------------------------------------
FOREST = {
    # Hutchison et al. 2010 (BYU, verified full text, PI-001, PI-010, PI-009): as-grown density
    # about 0.009 g/cm3; about 600 nm between tubes; < 300 nm of deposit fills the interstices.
    "rho_f": (9.0, 5.0, 30.0, "Hutchison 2010 Sec. I (0.009 g/cm3); range agent-proposed (5 to 30 kg/m3 spans the BYU Fe 3 to 10 nm forests, Hanna 2014: thicker Fe gives lower density)"),
    "spacing": (600e-9, 300e-9, 800e-9, "Hutchison 2010 Sec. V-B (about 600 nm, SEM of a cleaved Si-CNT composite); range agent-proposed"),
    "d_out": (20e-9, 8e-9, 45e-9, "PROVISIONAL: effective fiber (tube or bundle) diameter; to be set from the BYU extraction"),
    "H": (300e-6, 50e-6, 1000e-6, "agent-proposed range of BYU forest heights (cantilevers to tall forests)"),
    "tau": (1.0, 1.0, 1.5, "agent-proposed: diffusion along aligned, slightly wavy tubes"),
}

# ---------------------------------------------------------------------------------------------
# Deposit
# ---------------------------------------------------------------------------------------------
RHO_PYC = (1900.0, 1600.0, 2100.0, "PROVISIONAL: low-temperature pyrocarbon / amorphous carbon density; to be set from the literature")

# ---------------------------------------------------------------------------------------------
# Kinetics (first order in each species, per unit carbon surface).
# ---------------------------------------------------------------------------------------------
KIN = {
    "C2H4": {"k_ref": 1.0e-6, "Ea": 250e3, "T_ref": 900 + C2K,
             "source": "PROVISIONAL placeholder until the Becker-Huttinger / Norinaga-Huttinger values land"},
    "C2H2": {"k_ref": 1.0e-5, "Ea": 150e3, "T_ref": 900 + C2K, "source": "PROVISIONAL"},
    "C6H6": {"k_ref": 1.0e-5, "Ea": 150e3, "T_ref": 900 + C2K, "source": "PROVISIONAL"},
}

# Thermal (cold-wall cell, heated from below): forest axial conductivity and its top's losses.
THERMAL = {
    "k_forest": (2.0, 0.5, 10.0, "PROVISIONAL: VACNT forest effective axial conductivity, literature range about 0.1 to 15 W/(m K)"),
    "k_pyc": (6.0, 2.0, 15.0, "PROVISIONAL: low-temperature pyrocarbon conductivity"),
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


def forest(H=None, rho_f=None, spacing=None, d_out=None, arrangement="hex", tau=None, **kw) -> cm.Forest:
    """Forest from the measured density and spacing with an effective fiber diameter (the fiber's
    skeletal density closes the mass balance, n = 1 / spacing^2)."""
    H = H if H is not None else c("H")
    rho_f = rho_f if rho_f is not None else c("rho_f")
    s = spacing if spacing is not None else c("spacing")
    d = d_out if d_out is not None else c("d_out")
    n = 1.0 / s**2
    rho_skel = rho_f / n / (math.pi / 4 * d**2)
    return cm.Forest(H=H, d_out=d, d_in=0.0, rho_f=rho_f, rho_wall=rho_skel, arrangement=arrangement,
                     tau=tau if tau is not None else c("tau"), **kw)


def kinetics(species=("C2H4",), scale=None) -> dict:
    scale = scale or {}
    return {s: cm.Kinetics(KIN[s]["k_ref"] * scale.get(s, 1.0), KIN[s]["Ea"], KIN[s]["T_ref"]) for s in species}


def thermal(**over) -> cm.Thermal:
    vals = {k: v[0] for k, v in THERMAL.items()}
    vals.update(over)
    return cm.Thermal(**vals)
