#!/usr/bin/env python3
"""Re-plot the digitized gravimetric sets (our own points, no published image) for a visual check.

    python gravimetric_replot.py            # writes out/gravimetric_digitized_replots.png

Reads the gravimetric_*.csv files in this folder with pandas (comment="#").
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600"]       # validated categorical order (light mode)


def style(ax, title, xlabel, ylabel):
    ax.set_title(title, fontsize=9, color=INK, loc="left")
    ax.set_xlabel(xlabel, fontsize=8, color=INK2)
    ax.set_ylabel(ylabel, fontsize=8, color=INK2)
    ax.tick_params(labelsize=7, colors=INK2, length=3)
    ax.grid(color=GRID, linewidth=0.6)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(INK2)


def main():
    rd = lambda n: pd.read_csv(HERE / n, comment="#")
    fig, axs = plt.subplots(2, 2, figsize=(10, 7.2))

    b = rd("gravimetric_bedewy2011_fig6_areal_mass_kinetics.csv")
    ax = axs[0, 0]
    m = b[b.curve == "areal_density_markers"]
    f = b[b.curve == "gompertz_fit"]
    ax.plot(m.time_s, m.areal_density_mg_per_cm2, "o", ms=3, color=SERIES[0], alpha=0.5, label="measured (band center)")
    ax.plot(f.time_s, f.areal_density_mg_per_cm2, "-", lw=2, color=SERIES[1], label="authors' Gompertz fit")
    style(ax, "A. Forest mass per area, cold-wall C2H4/H2, 775 C\ndigitized from Bedewy et al., ACS Nano 5, 8974 (2011), Fig. 6",
          "growth time (s)", "areal density (mg/cm2)")
    ax.legend(fontsize=7, frameon=False, loc="lower right")

    z = rd("gravimetric_zas2025_fig8_methane_femo_thermobalance.csv")
    ax = axs[0, 1]
    for i, cat in enumerate(["0.5M", "1M", "2M", "4M"]):
        d = z[z.catalyst == cat]
        ax.plot(d.time_min, d.mC_per_mcat, "-", lw=2, color=SERIES[i], label=cat)
        ax.annotate(cat, (d.time_min.iloc[-1], d.mC_per_mcat.iloc[-1]), xytext=(4, 0), textcoords="offset points",
                    fontsize=7, color=INK, va="center")
    ax.set_xlim(0, 200)
    style(ax, "B. Thermobalance carbon uptake, CH4 on Mo-Fe-Mg, 775 C\ndigitized from Zas Terciana, TFM Univ. Zaragoza (2025), Fig. 8",
          "time (min)", "carbon per catalyst (gC/gcat)")
    ax.legend(fontsize=7, frameon=False, loc="upper left", title="precursor", title_fontsize=7)

    w = rd("gravimetric_martinezhansen2021_figII13_thermobalance_run.csv")
    w = w[w.curve == "weight"]
    ax = axs[1, 0]
    ax.plot(w.time_min, w.weight_mg, "-", lw=1.5, color=SERIES[0])
    for t, lab in ((142.8, ""), (154.8, ""), (216.7, ""), (231.5, "")):
        ax.axvline(t, color=INK2, lw=0.8, ls=(0, (3, 3)))
    for x, y, lab in ((60, 101.2, "oxidation\n800 C, 200"), (185, 101.2, "reduction\n700 C, 200"), (252, 104.5, "ethane\n800 C, 600")):
        ax.text(x, y, lab, fontsize=7, color=INK2, ha="center")
    ax.annotate("+1.8 mg when the flow goes\nfrom 200 to 600 N mL/min (N2)", (216.7, 101.4), xytext=(120, 106.5), fontsize=7,
                color=INK, arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8))
    style(ax, "C. Complete thermobalance run, 316L mesh (flows in N mL/min)\ndigitized from Martinez Hansen, PhD thesis Univ. Zaragoza (2021), Fig. II-13",
          "time (min)", "sample weight (mg)")

    ax = axs[1, 1]
    h = w[(w.time_min >= 165) & (w.time_min <= 212)]
    ref = np.median(h.weight_mg)
    ax.plot(h.time_min, (h.weight_mg - ref) * 1000, "-", lw=1.5, color=SERIES[0], drawstyle="steps-post")
    ax.axhspan(-10, 10, color=SERIES[2], alpha=0.12, lw=0)
    ax.text(166, 11.5, "+/-10 ug band (REQ-404 1-sigma target, for scale)", fontsize=7, color=INK2)
    ax.set_ylim(-30, 30)
    style(ax, "D. Zoom of C: reduction hold 165-212 min, 700 C, 200 N mL/min\nthe plotted trace is quantized at 9.2 ug per level",
          "time (min)", "weight - median (ug)")
    fig.tight_layout()
    out = HERE / "out" / "gravimetric_digitized_replots.png"
    fig.savefig(out, dpi=150)
    print(out)


if __name__ == "__main__":
    main()
