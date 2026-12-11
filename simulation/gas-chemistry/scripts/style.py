"""Shared figure style: the dataviz skill's reference palette (validated for light mode, categorical slots in
fixed order), recessive grid and axes, direct labels, and a "simulation" stamp on every figure."""
from __future__ import annotations

import matplotlib.pyplot as plt

# categorical slots, fixed order (blue, orange, aqua, yellow, magenta, green, violet, red)
C = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
INK, INK2 = "#191919", "#666666"
GRID, AXIS = "#e7e7e7", "#c2c2c2"
MECH_COLOR = {"creck": C[0], "aramco3": C[1], "abf": C[2], "gri30": C[3], "norinaga": C[4]}
MECH_NAME = {"creck": "CRECK C1-C3 HT", "aramco3": "AramcoMech 3.0", "abf": "ABF", "gri30": "GRI-Mech 3.0",
             "norinaga": "Norinaga-Deutschmann 2005"}
LABEL = {"CH4": "methane", "C2H2": "acetylene", "C2H6": "ethane", "C2H4": "ethylene", "H2": "hydrogen",
         "C3H6": "propene", "propyne": "propyne", "C4H4": "vinylacetylene", "C4H6": "1,3-butadiene",
         "C6H6": "benzene", "C10H8": "naphthalene", "H2O": "water", "CO": "CO", "O2": "O2", "CH2O": "formaldehyde"}


def apply():
    plt.rcParams.update({
        "font.size": 10, "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
        "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
        "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False, "text.color": INK,
        "axes.titlecolor": INK, "axes.titlesize": 11, "figure.facecolor": "white", "axes.facecolor": "white",
        "lines.linewidth": 2, "lines.markersize": 6, "savefig.facecolor": "white",
    })


def stamp(fig, text="SIMULATION"):
    fig.text(0.995, 0.005, text, ha="right", va="bottom", fontsize=9, color=INK2, fontweight="bold")
