#!/usr/bin/env python3
"""Figure: expected measurement error of the droplet test and of weighing, per forest type (issue 122).

    python metrology/pore-structure/droplet/figure_error.py     # reads out/error_budget.csv, writes out/fig_error.png

Doumont rules (.claude/skills/doumont-figures): one message as the title, direct labels, one emphasis color, the
SIMULATED tag bottom left.
"""
from __future__ import annotations

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
ORDER = ["tlc", "tlc_inf", "coll", "coll_inf", "coll_inf2", "black"]
SHORT = {
    "tlc": "Chromatography, as grown*\n50 um, solid 0.6 %",
    "tlc_inf": "Chromatography, infiltrated\n50 um, 10 nm C, solid 7 %",
    "coll": "Collimator, as grown*\n500 um, solid 0.6 %",
    "coll_inf": "Collimator, infiltrated\n500 um, 10 nm C, solid 7 %",
    "coll_inf2": "Collimator, heavily infiltrated\n500 um, 25 nm C, solid 32 %",
    "black": "Ultra-black, as grown*\n700 um, solid 0.4 %",
}
EMPH = "#0072B2"      # one emphasis color (colorblind-safe blue)
GRAY = "#555555"
LIGHT = "#AAAAAA"


def load():
    rows = list(csv.DictReader(open(OUT / "error_budget.csv")))
    by = {}
    for r in rows:
        by.setdefault(r["forest"], {})[r["balance"]] = r
    return by


def main():
    by = load()
    plt.rcParams.update({"font.size": 13, "font.family": "DejaVu Sans"})
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 7.2), gridspec_kw=dict(width_ratios=[1.0, 1.0], wspace=0.08))
    y = np.arange(len(ORDER))[::-1]
    # ---- left: gap between tubes (pore size), with the microbalance rows (3 ug)
    for yi, k in zip(y, ORDER):
        r = by[k]["0.003 mg"]
        inst, rand = 100 * float(r["g_inst"]), 100 * float(r["g_rand"])
        after, before = 100 * float(r["g_abs_after"]), 100 * float(r["g_abs_before"])
        ax1.plot([inst, after], [yi, yi], color=LIGHT, lw=1.5, zorder=1)
        ax1.plot(inst, yi, "o", color=GRAY, ms=8, zorder=3)
        ax1.plot(rand, yi, "o", color=EMPH, ms=12, zorder=4)
        ax1.plot(after, yi, "s", color=GRAY, ms=8, mfc="white", zorder=3)
        ax1.text(rand + 1.0, yi - 0.12, f"{rand:.0f} %", color=EMPH, ha="left", va="top", fontsize=13, weight="bold")
        r2 = by[k].get("0.02 mg")
        if k == "tlc" and r2 is not None:
            v = 100 * float(r2["g_rand"])
            ax1.plot(v, yi, "o", color=EMPH, ms=12, mfc="white", zorder=4)
            ax1.text(v + 1.0, yi - 0.12, f"{v:.0f} % with the 0.02 mg balance", color=EMPH, ha="left", va="top",
                     fontsize=11)
    top = y[0]
    r = by[ORDER[0]]["0.003 mg"]
    # two tiers of direct labels above the top row, so neighbors never overlap
    tiers = [(100 * float(r["g_inst"]), 0.95, "instrument\nnoise only", GRAY, "normal"),
             (100 * float(r["g_abs_after"]), 0.95, "absolute, after\nSEM calibration", GRAY, "normal"),
             (100 * float(r["g_rand"]), 0.55, "run to run", EMPH, "bold")]
    for x, dy, t, c, wt in tiers:
        ax1.text(x, top + dy, t, color=c, ha="center", va="bottom", fontsize=11, weight=wt)
        ax1.plot([x, x], [top + 0.12, top + dy - 0.02], color=c, lw=0.6, alpha=0.6)
    ax1.set_yticks(y)
    ax1.set_yticklabels([SHORT[k] for k in ORDER], fontsize=12)
    ax1.set_xlim(0, 45)
    ax1.set_ylim(-0.8, len(ORDER) - 1 + 1.5)
    ax1.set_xlabel("Gap between tubes from the drop's soak-in speed: 1 sigma (%)")
    ax1.set_title("Pore size (gap between tubes)", loc="left", fontsize=14)
    # ---- right: solid fraction by weighing and by the wetted area (log scale)
    for yi, k in zip(y, ORDER):
        w2 = 100 * abs(float(by[k]["0.02 mg"]["phi_w_rand"]))
        w3 = 100 * abs(float(by[k]["0.003 mg"]["phi_w_rand"]))
        d = 100 * abs(float(by[k]["0.003 mg"]["phi_d_rand"]))
        ax2.plot([min(w2, w3, d), max(w2, w3, d)], [yi, yi], color=LIGHT, lw=1.5, zorder=1)
        ax2.plot(w3, yi, "o", color=EMPH, ms=12, zorder=4)
        ax2.plot(w2, yi, "o", color=EMPH, ms=12, mfc="white", zorder=3)
        ax2.plot(d, yi, "D", color=GRAY, ms=9, zorder=3)
        ax2.text(d * 1.12, yi, f"{d:.0f} %", color=GRAY, va="center", fontsize=11)
    r = by[ORDER[0]]
    ax2.text(100 * abs(float(r["0.003 mg"]["phi_w_rand"])), y[0] + 0.45, "weighing,\n3 ug", color=EMPH, ha="center",
             va="bottom", fontsize=11, weight="bold")
    ax2.text(100 * abs(float(r["0.02 mg"]["phi_w_rand"])), y[0] + 0.45, "weighing,\n0.02 mg", color=EMPH, ha="center",
             va="bottom", fontsize=11)
    ax2.text(100 * abs(float(r["0.003 mg"]["phi_d_rand"])), y[0] + 0.45, "wetted area\nof the drop", color=GRAY,
             ha="center", va="bottom", fontsize=11)
    ax2.set_xscale("log")
    ax2.set_xlim(1, 3000)
    ax2.set_ylim(-0.8, len(ORDER) - 1 + 1.5)
    ax2.set_yticks(y)
    ax2.set_yticklabels([])
    ax2.axvline(100, color=LIGHT, lw=1, ls=":")
    ax2.text(100, -0.7, "100 %: no information", color=GRAY, fontsize=10, ha="center")
    ax2.set_xlabel("Solid fraction (density), run to run: 1 sigma (%)")
    ax2.set_title("Porosity (solid fraction)", loc="left", fontsize=14)
    for ax in (ax1, ax2):
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        ax.tick_params(length=0, axis="y")
    fig.suptitle("A drop reads the gap between tubes to about 10 % per run; the balance, not the drop, reads density",
                 x=0.01, ha="left", fontsize=16, weight="bold")
    liquid = next(iter(by.values()))["0.003 mg"]["liquid"]
    fig.text(0.01, 0.01, f"SIMULATED  |  metrology/pore-structure/droplet/model.py, {liquid}, 1,500 draws per case; "
             "per-run model error 8 % (assumed)\n* only if the liquid front leaves a bare forest intact, which Zhao et al. 2016 did not see: infiltrate first.\nBefore SEM calibration the absolute error is a factor of about 2 (coated) to 4.5 (bare), because published models of the capillary pressure disagree.", color=GRAY, fontsize=10)
    fig.subplots_adjust(left=0.20, right=0.98, top=0.86, bottom=0.17)
    fig.savefig(OUT / "fig_error.png", dpi=150)
    print("wrote", OUT / "fig_error.png")


if __name__ == "__main__":
    main()
