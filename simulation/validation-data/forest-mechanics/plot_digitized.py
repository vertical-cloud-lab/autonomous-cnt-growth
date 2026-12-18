#!/usr/bin/env python3
"""Re-plot the digitized curves of this folder into out/ (our points, not the published figures).

    python3 -I plot_digitized.py
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"; OUT.mkdir(exist_ok=True)


def s9():
    d = pd.read_csv(HERE / "pathak2013si_figS9_micropillar_cycles.csv", comment="#")
    fig, axs = plt.subplots(1, 3, figsize=(12, 3.6), sharey=False)
    for ax, (c, g) in zip(axs, d.groupby("curve", sort=False)):
        for s, gg in g.groupby("segment", sort=False):
            gg = gg.copy()
            gap = gg.strain.diff().abs() > 0.03          # clipped stretch in the source: do not bridge it
            gg.loc[gap, ["strain", "stress_MPa"]] = float("nan")
            ax.plot(gg.strain, gg.stress_MPa, "-", lw=1.0, color="#1f5fa8" if s.startswith("load") else "#d2691e",
                    label=None)
        ax.set_title(c.replace("_", " "), fontsize=8)
        ax.set_xlabel("engineering strain"); ax.set_ylabel("engineering stress (MPa)")
        ax.set_xlim(0, 1); ax.grid(alpha=0.3)
    axs[0].plot([], [], color="#1f5fa8", label="loading"); axs[0].plot([], [], color="#d2691e", label="unloading")
    axs[0].legend(fontsize=8, frameon=False)
    fig.suptitle("Digitized from Pathak et al., ACS Nano 7, 8593 (2013), Supporting Information Fig. S9 (vector-extracted)", fontsize=9)
    fig.tight_layout(); fig.savefig(OUT / "pathak2013si_figS9_micropillar_cycles.png", dpi=130); plt.close(fig)


def density():
    d = pd.read_csv(HERE / "forest_mechanics_density_gradient.csv", comment="#")
    d = d[d.position_axis == "height above substrate"]
    fig, ax = plt.subplots(figsize=(4.2, 4.2))
    for (p, g), m in zip(d.groupby("profile"), ["o", "s"]):
        ax.plot(g.relative_count, g.position_um, m + "-", ms=4, lw=0.8, label=p)
    ax.set_xlabel("tube count / profile mean"); ax.set_ylabel("height above substrate (um)")
    ax.axvline(1, color="gray", lw=0.5); ax.legend(fontsize=7, frameon=False); ax.grid(alpha=0.3)
    ax.set_title("Digitized from Pathak et al. 2013 SI, Fig. S4\n(vector-extracted; counts normalized by the agent)", fontsize=8)
    fig.tight_layout(); fig.savefig(OUT / "pathak2013si_figS4_density_proxy.png", dpi=130); plt.close(fig)


def poelma():
    d = pd.read_csv(HERE / "poelma2014_fig2b_pillar_force_displacement.csv", comment="#")
    fig, ax = plt.subplots(figsize=(5, 4))
    for c, g in d.groupby("curve", sort=False):
        ax.plot(g.displacement_um, g.force_mN, ".-", ms=3, lw=0.6, label=c)
    ax.set_xlabel("displacement (um)"); ax.set_ylabel("force (mN)"); ax.grid(alpha=0.3)
    ax.legend(fontsize=7, frameon=False)
    ax.set_title("Digitized from Poelma et al., Adv. Funct. Mater. 24, 5737 (2014),\nFig. 2b (accepted manuscript, vector-extracted)", fontsize=8)
    fig.tight_layout(); fig.savefig(OUT / "poelma2014_fig2b_pillar_force_displacement.png", dpi=130); plt.close(fig)


if __name__ == "__main__":
    s9(); density(); poelma()
    print("wrote", sorted(p.name for p in OUT.glob("*.png")))
