"""One name per species across the mechanisms (each mechanism names isomers its own way)."""
from __future__ import annotations

import math

import numpy as np

# canonical name -> {mechanism: [names summed]}; "*" applies to every mechanism that has the name
MAP = {
    "H2": {"*": ["H2"]},
    "CH4": {"*": ["CH4"]},
    "C2H2": {"*": ["C2H2"]},          # acetylene (ethyne)
    "C2H4": {"*": ["C2H4"]},
    "C2H6": {"*": ["C2H6"]},
    "C3H6": {"*": ["C3H6"]},          # propene (ABF has none)
    "C3H8": {"*": ["C3H8"]},
    "propyne": {"abf": ["PC3H4"], "norinaga": ["PC3H4"], "*": ["C3H4-P"]},
    "allene": {"abf": ["AC3H4"], "norinaga": ["AC3H4"], "*": ["C3H4-A"]},
    "1-butene": {"norinaga": ["C4H8"], "*": ["C4H8-1"]},   # Norinaga-Deutschmann has a single C4H8
    "n-butane": {"aramco3": ["C4H10"], "*": ["NC4H10"]},     # none in Norinaga-Deutschmann
    "C4H2": {"*": ["C4H2"]},          # diacetylene (1,3-butadiyne)
    "C4H4": {"*": ["C4H4"]},          # vinylacetylene (1-buten-3-yne)
    "C4H6": {"*": ["C4H6"]},          # 1,3-butadiene
    "C5H6": {"*": ["C5H6"]},          # 1,3-cyclopentadiene
    "C6H6": {"abf": ["A1"], "*": ["C6H6"]},   # benzene
    "C10H8": {"abf": ["A2"], "norinaga": ["A2"], "*": ["C10H8"]},  # naphthalene (CRECK lumps heavier PAH into it)
    "H2O": {"*": ["H2O"]},
    "O2": {"*": ["O2"]},
    "CO": {"*": ["CO"]},
    "CO2": {"*": ["CO2"]},
    "CH2O": {"*": ["CH2O"]},
}
REPORT = ["C2H4", "H2", "CH4", "C2H2", "C2H6", "C3H6", "propyne", "C4H4", "C4H6", "C4H2", "C5H6", "C6H6",
          "C10H8", "H2O", "CO", "CO2", "O2", "CH2O"]
LABEL = {"C2H4": "ethylene", "H2": "hydrogen", "CH4": "methane", "C2H2": "acetylene", "C2H6": "ethane",
         "C3H6": "propene", "propyne": "propyne", "C4H4": "vinylacetylene", "C4H6": "1,3-butadiene",
         "C4H2": "diacetylene", "C5H6": "cyclopentadiene", "C6H6": "benzene", "C10H8": "naphthalene",
         "H2O": "water", "CO": "CO", "CO2": "CO2", "O2": "O2", "CH2O": "formaldehyde", "C3H8": "propane",
         "allene": "allene", "1-butene": "1-butene", "n-butane": "n-butane"}

# names used in the extracted literature CSVs -> canonical
LIT = {"hydrogen": "H2", "ethene": "C2H4", "ethylene": "C2H4", "ethane": "C2H6", "methane": "CH4",
       "propene": "C3H6", "propylene": "C3H6", "propane": "C3H8", "propyne": "propyne",
       "1-buten-3-yne": "C4H4", "vinylacetylene": "C4H4", "C4H4": "C4H4", "1,3-butadiene": "C4H6",
       "1,3-C4H6": "C4H6", "1_3-C4H6": "C4H6", "1,3-butadiyne": "C4H2", "benzene": "C6H6", "C6H6": "C6H6",
       "1,3-cyclopentadiene": "C5H6", "naphthalene": "C10H8", "C2H2": "C2H2", "acetylene": "C2H2",
       "ethyne": "C2H2", "CH4": "CH4", "C2H4": "C2H4", "H2": "H2", "C2H6": "C2H6"}


def mech_key(mech_path: str) -> str:
    base = mech_path.rsplit("/", 1)[-1].replace(".yaml", "")
    return base


def names(gas, mech: str, canon: str) -> list[str]:
    m = MAP.get(canon, {"*": [canon]})
    cand = m.get(mech, m.get("*", []))
    return [n for n in cand if n in gas.species_names]


def value(gas, mech: str, X: np.ndarray, canon: str) -> float:
    ns = names(gas, mech, canon)
    if not ns:
        return math.nan
    return float(sum(X[gas.species_index(n)] for n in ns))


def table(gas, mech: str, X: np.ndarray, keys=REPORT) -> dict:
    return {k: value(gas, mech, X, k) for k in keys}
