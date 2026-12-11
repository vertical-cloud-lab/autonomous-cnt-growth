#!/usr/bin/env python3
"""Cross-source synthesis figures for Run 10's validation data (no new numbers, only re-plots).

    python simulation/validation-data/synthesis/plot_synthesis.py [out_dir]

Reads the CSVs in this folder's parent (simulation/validation-data/) and writes three PNGs:

1. growth_insitu_small_multiples.png: in-situ forest height against time from six published studies
   (Hart 2006 thesis, Plata 2009 thesis, Meshot 2008, Bedewy 2009, Li 2016, Meshot 2020).
2. preheat_effect.png: (a) growth rate relative to each study's lowest preheat, (b) terminal height,
   both against the gas preheat temperature (Nessim 2009 thesis, Plata 2009, Meshot 2008 and 2009).
3. modulus_vs_density.png: modulus against density for as-grown, densified, carbon-infiltrated and
   ceramic-coated forests (Cebeci 2014, Yaglioglu 2012, Sypherd 2019, Brieland-Shoultz 2014), with
   E ~ rho^2 and rho^3 guides; color encodes the treatment and marker shape the source.

Colors: the dataviz skill's reference palette (categorical slots 1-3 validated all-pairs; the blue
ordinal ramp validated with --ordinal), recessive grid and axes, direct labels plus legends.
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

VD = Path(__file__).resolve().parents[1]
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "out"

INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
CAT = ["#257de0", "#f47230", "#00b894"]  # slots 1-3 (all-pairs safe)
RAMP5 = ["#84b9f3", "#519ced", "#257de0", "#1b64be", "#0e3d7e"]  # ordinal, light -> dark
RAMP4 = ["#84b9f3", "#338ced", "#1b64be", "#0e3d7e"]

plt.rcParams.update({
    "font.size": 9, "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "xtick.color": INK2,
    "ytick.color": INK2, "axes.titlecolor": INK, "axes.titlesize": 9.5, "axes.grid": True,
    "grid.color": GRID, "grid.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False,
    "legend.frameon": False, "legend.fontsize": 7.5, "legend.labelcolor": INK2,
    "savefig.dpi": 160, "figure.facecolor": "white",
})


def read(rel: str) -> pd.DataFrame:
    return pd.read_csv(VD / rel, comment="#")


def end_label(ax, x, y, text, color):
    """Direct label at a curve's end, in text ink with a small colored tick beside it."""
    ax.annotate(text, (x, y), xytext=(4, 0), textcoords="offset points", va="center",
                fontsize=7, color=INK2)
    ax.plot([x], [y], marker="o", ms=3.5, color=color, zorder=5)


# --------------------------------------------------------------------------------------------
def growth_small_multiples(out: Path) -> None:
    fig, axs = plt.subplots(2, 3, figsize=(11.5, 6.6), constrained_layout=True)

    # (1) Hart 2006 thesis, Fig. 7-13: tube-furnace preheat 720-800 C, platform 810 C
    ax = axs[0, 0]
    h = read("growth/hart2006_insitu_kinetics.csv")
    h = h[h.figure.astype(str) == "7-13"]
    for i, (pt, d) in enumerate(sorted(h.groupby("pretreatment_T_C"), key=lambda kv: kv[0])):
        d = d.sort_values("time_min")
        ax.plot(d.time_min, d.thickness_mm, lw=1.6, color=RAMP5[i], label=f"preheat {pt:.0f} C")
    ax.set_title("Hart 2006 thesis, Fig. 7-13\nplatform 810 C, tube-furnace preheat, C2H4/H2 100/500")
    ax.legend(loc="upper left", title=None)

    # (2) Plata 2009 thesis: pre-heater 860-1200 C (about 130 ms transit)
    ax = axs[0, 1]
    p = read("growth/plata2009_preheat_kinetics.csv")
    for i, (pt, d) in enumerate(sorted(p.groupby("preheater_T_C"), key=lambda kv: kv[0])):
        d = d.sort_values("time_min")
        ax.plot(d.time_min, d.height_mm, lw=1.6, color=RAMP5[i], label=f"pre-heater {pt:.0f} C")
    ax.set_title("Plata 2009 thesis\nheated-pipe preheat (about 0.13 s), C2H4/H2 70/330")
    ax.legend(loc="upper left")

    # (3) Meshot 2008: heated pipe 1010-1120 C, substrate 825 C
    ax = axs[0, 2]
    m = read("growth/meshot2008_fig2_insitu_height.csv")
    for i, (pt, d) in enumerate(sorted(m.groupby("preheat_T_C"), key=lambda kv: kv[0])):
        d = d.sort_values("time_s")
        ax.plot(d.time_s / 60, d.height_mm, lw=1.6, color=RAMP4[i], label=f"preheat {pt:.0f} C")
    ax.set_title("Meshot 2008, Fig. 2\nsubstrate 825 C, heated-pipe preheat, C2H4/H2/He")
    ax.legend(loc="upper left")

    # (4) Bedewy 2009: three ways growth stops
    ax = axs[1, 0]
    b = read("growth/bedewy2009_fig2b_insitu_height.csv")
    order = ["self-termination", "gas-induced termination", "temperature-induced termination"]
    for i, c in enumerate(order):
        d = b[b.curve == c].sort_values("time_min")
        ax.plot(d.time_min, d.height_mm, lw=1.6, color=CAT[i], label=c)
        end_label(ax, d.time_min.iloc[-1], d.height_mm.iloc[-1], c.split()[0], CAT[i])
    ax.set_title("Bedewy 2009, Fig. 2B\nsubstrate 825 C, preheat 1040 C, C2H4/H2/He")
    ax.legend(loc="upper left")

    # (5) Li 2016: rapid insertion, hot-wall tube, 775 C (single series: no legend box)
    ax = axs[1, 1]
    li = read("growth/li2016_fig3a.csv")
    d = li[li.panel == "main"].sort_values("time_min")
    ax.plot(d.time_min, d.height_um / 1000, lw=1.6, color=CAT[0], marker="o", ms=4)
    ax.set_title("Li 2016, Fig. 3a: forest height\nhot-wall tube 775 C, rapid insertion, C2H4/H2/He")

    # (6) Meshot 2020: SWCNT, 80 mbar C2H2/H2/H2O, Fe vs Fe/Mo
    ax = axs[1, 2]
    s = read("growth/meshot2020_fig6b.csv")
    for i, c in enumerate(["Fe", "Fe/Mo"]):
        d = s[s.curve == c].sort_values("time_min")
        ax.plot(d.time_min, d.height_um / 1000, lw=1.6, color=CAT[i], label=f"{c} catalyst")
        end_label(ax, d.time_min.iloc[-1], d.height_um.iloc[-1] / 1000, c, CAT[i])
    ax.set_title("Meshot 2020, Fig. 6b (SWCNT)\n800 C, 80 mbar C2H2/H2/H2O, cold wall")
    ax.legend(loc="upper left")

    for ax in axs.flat:
        ax.set_xlabel("time (min)")
        ax.set_ylabel("forest height (mm)")
        ax.set_xlim(left=0)
        ax.set_ylim(bottom=0)
    fig.suptitle("In-situ CNT forest height against time: six published studies, re-plotted from "
                 "Run 10's digitized CSVs (each panel has its own scales)", color=INK, fontsize=10.5)
    fig.savefig(out / "growth_insitu_small_multiples.png")
    plt.close(fig)


# --------------------------------------------------------------------------------------------
def preheat_effect(out: Path) -> None:
    fig, (a, b) = plt.subplots(1, 2, figsize=(11.0, 5.2), constrained_layout=True)

    # (a) growth rate relative to each study's lowest preheat
    ne = read("gas-chemistry/Nessim2009thesis_height_vs_preheat.csv")
    ne = ne[ne.growth_zone_setpoint_C == 475].copy()
    base = float(ne.loc[ne.preheat_on == 0, "mean_growth_rate_nm_s"].iloc[0])
    ne = ne[ne.preheat_on == 1].sort_values("preheat_C")
    pl = read("growth/plata2009_preheat_summary.csv").sort_values("preheater_T_C")
    me = read("gas-chemistry/Meshot2009_growth_vs_preheat.csv")
    me["rate"] = me.rate_fig8a_um_s.fillna(me.rate_fig8d_um_s)

    series = [
        ("Nessim 2009: growth zone 475 C,\ntube-furnace preheat (x no preheat)", ne.preheat_C,
         ne.mean_growth_rate_nm_s / base, CAT[0], "o"),
        ("Plata 2009: pre-heater about 0.13 s\n(x rate at 860 C)", pl.preheater_T_C,
         pl.avg_growth_rate_mm_per_min / pl.avg_growth_rate_mm_per_min.iloc[0], CAT[1], "s"),
    ]
    for i, ts in enumerate([725, 825]):
        d = me[(me.Ts_C == ts) & me.rate.notna()].sort_values("Tp_C")
        series.append((f"Meshot 2009: substrate {ts} C, pipe < 0.1 s\n(x rate at {d.Tp_C.iloc[0]:.0f} C)",
                       d.Tp_C, d.rate / d.rate.iloc[0], [CAT[2], "#6a4ce2"][i], ["^", "D"][i]))
    for lab, x, y, c, mk in series:
        a.plot(x, y, lw=1.6, color=c, marker=mk, ms=5.5, label=lab)
    a.axhline(1, color=AXIS, lw=0.8)
    a.set_yscale("log")
    a.set_xlabel("gas preheat temperature (C)")
    a.set_ylabel("growth rate relative to the study's\nno-preheat or lowest-preheat case")
    a.set_title("(a) Growth rate against preheat, relative to each study's lowest preheat")
    a.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=2, fontsize=7)

    # (b) terminal height against preheat (lifetime trade-off)
    m8 = read("growth/meshot2008_fig2_insitu_height.csv").groupby("preheat_T_C").height_mm.max()
    b.plot(pl.preheater_T_C, pl.terminal_thickness_mm, lw=1.6, color=CAT[1], marker="s", ms=5.5,
           label="Plata 2009 (terminal thickness)")
    for i, ts in enumerate([725, 825]):
        d = me[(me.Ts_C == ts) & me.terminal_height_mm.notna()].sort_values("Tp_C")
        b.plot(d.Tp_C, d.terminal_height_mm, lw=1.6, color=[CAT[2], "#6a4ce2"][i],
               marker=["^", "D"][i], ms=5.5, label=f"Meshot 2009, substrate {ts} C")
    b.plot(m8.index, m8.values, lw=1.6, color=CAT[0], marker="o", ms=5.5, ls="--",
           label="Meshot 2008, substrate 825 C (max. digitized height)")
    b.set_xlabel("gas preheat temperature (C)")
    b.set_ylabel("terminal forest height (mm)")
    b.set_ylim(bottom=0)
    b.set_title("(b) Terminal height peaks at an intermediate preheat")
    b.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=2, fontsize=7)

    fig.suptitle("Gas preheat in published decoupled-CVD studies (C2H4/H2, Fe/Al2O3), re-plotted from "
                 "Run 10's CSVs", color=INK, fontsize=10.5)
    fig.savefig(out / "preheat_effect.png")
    plt.close(fig)


# --------------------------------------------------------------------------------------------
def modulus_vs_density(out: Path) -> None:
    # Color encodes the treatment (three slots, validated all-pairs for a scatter): as grown or
    # mechanically densified, carbon-infiltrated, ceramic-coated. Marker shape encodes the source.
    fig, ax = plt.subplots(figsize=(7.4, 5.2), constrained_layout=True)
    ce = read("forest-mechanics/cebeci2014_modulus_vs_volume_fraction.csv")
    for ind, mk in [("spherical", "o"), ("Berkovich", "^")]:
        d = ce[ce.indenter == ind]
        ax.errorbar(d.density_g_cm3, d.modulus_MPa, yerr=d.modulus_sd_MPa, fmt=mk, ms=6.5,
                    color=CAT[0], mec="white", mew=0.8, ecolor=CAT[0], elinewidth=1,
                    label=f"Cebeci 2014: as grown (1 vol. %) and densified, axial, {ind} tip")
    yg = read("forest-mechanics/yaglioglu2012_fixed_vs_floating_catalyst.csv")
    lo = (yg.modulus_MPa - yg.modulus_low_MPa).fillna(0)
    hi = (yg.modulus_high_MPa - yg.modulus_MPa).fillna(0)
    ax.errorbar(yg.density_kg_m3 / 1000, yg.modulus_MPa, yerr=[lo, hi], fmt="s", ms=6.5, color=CAT[0],
                mec="white", mew=0.8, ecolor=CAT[0], elinewidth=1,
                label="Yaglioglu 2012: as grown, fixed and floating catalyst, column compression")
    sy = read("infiltration/sypherd2019_infiltration_matrix.csv")
    sy = sy[sy.density.notna() & sy.modulus.notna()]
    # means only: the printed SDs are unreliable (several exceed their means; see the CSV header)
    ax.plot(sy.density / 1000, sy.modulus * 1000, "D", ms=5.5, color=CAT[2], mec="white", mew=0.6,
            label="Sypherd 2019: carbon-infiltrated (BYU), bending (means)")
    bs = read("forest-mechanics/brieland2014_ald_modulus_strength_vs_density.csv")
    for coated, col, lab in [("no", CAT[0], "Brieland-Shoultz 2014: as grown, micropillar compression"),
                             ("yes", CAT[1], "Brieland-Shoultz 2014: Al2O3-coated (ALD), micropillar compression")]:
        d = bs[bs.coated == coated]
        ax.plot(d.density_kg_m3 / 1000, d.modulus_GPa * 1000, "h", ms=7, color=col, mec="white", mew=0.7, label=lab)
    # guides through the as-grown spherical point
    r0, e0 = 0.017, 8.9
    rr = np.logspace(np.log10(0.006), np.log10(2.0), 50)
    for n, ls, xl in [(2, "--", 0.5), (3, ":", 0.16)]:
        ax.plot(rr, e0 * (rr / r0) ** n, color="#9c9c9c", lw=1, ls=ls)
        ax.annotate(f"E ~ rho^{n}", (xl, e0 * (xl / r0) ** n), fontsize=7, color=INK2,
                    xytext=(-44, 4), textcoords="offset points")
    ax.annotate("Sypherd 2019 (CI-CNT)", (0.6, 4.2e2), fontsize=7.5, color=INK2)
    ax.annotate("Cebeci 2014", (0.0195, 10.5), fontsize=7.5, color=INK2)
    ax.annotate("Yaglioglu 2012", (0.0068, 0.9), fontsize=7.5, color=INK2)
    ax.annotate("Brieland-Shoultz 2014\n(ALD Al2O3)", (0.5, 2.2e4), fontsize=7.5, color=INK2, ha="right")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(0.006, 2.5)
    ax.set_ylim(0.5, 1e5)
    ax.set_xlabel("forest density (g/cm3)")
    ax.set_ylabel("modulus (MPa)")
    ax.set_title("Forest modulus against density: as grown, densified, carbon-infiltrated and ceramic-coated\n"
                 "(axial indentation and compression vs transverse bending; guides through Cebeci's 1 vol. %)",
                 fontsize=9)
    ax.legend(loc="lower right", fontsize=6.6)
    fig.savefig(out / "modulus_vs_density.png")
    plt.close(fig)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    growth_small_multiples(OUT)
    preheat_effect(OUT)
    modulus_vs_density(OUT)
    print("wrote", sorted(p.name for p in OUT.glob("*.png")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
