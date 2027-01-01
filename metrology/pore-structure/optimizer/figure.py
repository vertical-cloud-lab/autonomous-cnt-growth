#!/usr/bin/env python3
"""The comparison's figure (issue 122, item 6): height against on-target runs, per arm and scoring.

    python metrology/pore-structure/optimizer/figure.py      # reads out/results.csv, writes out/fig_compare.png

Doumont rules (.claude/skills/doumont-figures): the title states the message, points are labeled directly, one
emphasis color (the configurations that score the target), the rest gray, a gray SIMULATED tag bottom-left.
"""
from __future__ import annotations

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt          # noqa: E402
import numpy as np                       # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
EMPH = "#0b62a4"                         # the one emphasis color
DARK, MID, LIGHT = "#333333", "#777777", "#b0b0b0"
ARMS = [("random", "Random search"), ("ofat", "One factor at a time"), ("bo", "Bayesian optimization")]
# configuration: row label, color, filled
SHOW = {
    "height": ("height only (default)", DARK, True),
    "target_only": ("+ density target", EMPH, True),
    "option": ("+ target and repeatability, 30 recipes × 2", EMPH, False),
    "target_only_droplet": ("+ target, density from the drop's area", LIGHT, False),
}


def load(path=OUT / "results.csv"):
    rows = list(csv.DictReader(path.open()))
    for r in rows:
        for k in ("true_H_um", "true_hit"):
            r[k] = float(r[k])
    return rows


def stats(rows, arm, cfg):
    rs = [r for r in rows if r["arm"] == arm and r["config"] == cfg]
    H = np.array([r["true_H_um"] for r in rs]) / 1000.0
    h = np.array([r["true_hit"] for r in rs]) * 100.0
    return dict(n=len(rs), H=np.quantile(H, [0.25, 0.5, 0.75]), hit=np.quantile(h, [0.25, 0.5, 0.75]))


def main():
    rows = load()
    n_seeds = len({r["seed"] for r in rows})
    ref_t, ref_h = stats(rows, "ref_composite", "reference"), stats(rows, "ref_height", "reference")
    plt.rcParams.update({"font.size": 12, "font.family": "DejaVu Sans"})
    fig, (a_hit, a_H) = plt.subplots(1, 2, figsize=(14, 7.2), sharey=True, gridspec_kw=dict(wspace=0.08))
    yt, yl, ycol = [], [], []
    for b, (arm, title) in enumerate(ARMS):
        y0 = -b * (len(SHOW) + 1.6)
        a_hit.text(-0.02, y0 + 0.05, title, transform=a_hit.get_yaxis_transform(), ha="right", va="center",
                   fontsize=12.5, weight="bold", color=DARK)
        for c, (cfg, (lab, col, filled)) in enumerate(SHOW.items()):
            y = y0 - 1.0 - c
            s = stats(rows, arm, cfg)
            for ax, v in ((a_hit, s["hit"]), (a_H, s["H"])):
                ax.plot(v[[0, 2]], [y, y], color=col, lw=2.0, alpha=0.55, solid_capstyle="butt")
                ax.plot(v[1], y, "o", ms=9, mec=col, mew=2, mfc=col if filled else "white", zorder=3)
            a_hit.annotate(f"{s['hit'][1]:.0f} %", (s["hit"][1], y), xytext=(0, 7), textcoords="offset points",
                           ha="center", va="bottom", fontsize=9.5, color=col if col != LIGHT else MID)
            h_lab = f"{s['H'][1]:.1f} mm" if s["H"][1] >= 1 else f"{s['H'][1]:.2f} mm"
            a_H.annotate(h_lab, (s["H"][1], y), xytext=(0, 7), textcoords="offset points",
                         ha="center", va="bottom", fontsize=9.5, color=col if col != LIGHT else MID)
            yt.append(y)
            yl.append(lab)
            ycol.append(col if col != LIGHT else MID)
    a_hit.set_yticks(yt)
    a_hit.set_yticklabels(yl)
    for t, c in zip(a_hit.get_yticklabels(), ycol):
        t.set_color(c)
    a_hit.tick_params(axis="y", length=0)
    ylo, yhi = min(yt) - 0.8, 0.9
    # references from the truth
    a_hit.axvline(ref_t["hit"][1], color=MID, lw=1.0, ls=(0, (4, 3)), zorder=0)
    a_hit.text(ref_t["hit"][1] - 1.0, yhi - 0.15, f"best recipe in the truth: {ref_t['hit'][1]:.0f} %\n"
               "(22 % run-to-run density scatter)", ha="right", va="top", fontsize=10, color=MID)
    for v in (ref_t["H"][1], ref_h["H"][1]):
        a_H.axvline(v, color=MID, lw=1.0, ls=(0, (4, 3)), zorder=0)
    a_H.text(ref_t["H"][1] / 1.06, yhi - 0.15, f"best on target\nin the truth:\n{ref_t['H'][1]:.1f} mm", ha="right",
             va="top", fontsize=10, color=MID)
    a_H.text(ref_h["H"][1] * 1.06, yhi - 0.15, f"tallest\nin the\ntruth:\n{ref_h['H'][1]:.0f} mm", ha="left",
             va="top", fontsize=10, color=MID)
    a_hit.set_xlim(0, 85)
    a_hit.set_ylim(ylo, yhi)
    a_hit.set_xlabel("runs within 25 % of the target density (%)")
    a_H.set_xscale("log")
    a_H.set_xlim(0.08, 25)
    a_H.set_xticks([0.1, 0.3, 1, 3, 10])
    a_H.set_xticklabels(["0.1", "0.3", "1", "3", "10"])
    a_H.set_xlabel("true mean forest height (mm)")
    for ax in (a_hit, a_H):
        for sp in ("top", "right", "left"):
            ax.spines[sp].set_visible(False)
    a_H.tick_params(axis="y", length=0)
    fig.suptitle("A density target lifts Bayesian optimization's on-target runs from 9 to 64 %;\n"
                 "two-run repeatability scoring mostly costs height", x=0.01, ha="left", fontsize=15, color="black")
    fig.text(0.01, 0.012, "SIMULATED", color=MID, fontsize=11, ha="left", va="bottom", weight="bold")
    fig.text(0.99, 0.012, f"Twin truth, {n_seeds} seeds, 60 runs per campaign, target 0.023 g/cm³. Dots: medians; "
             "bars: interquartile ranges. Density by weighing (0.02 mg) unless marked.",
             color=MID, fontsize=9.5, ha="right", va="bottom")
    fig.subplots_adjust(left=0.28, right=0.985, top=0.86, bottom=0.11)
    fig.savefig(OUT / "fig_compare.png", dpi=150)
    print(OUT / "fig_compare.png")


if __name__ == "__main__":
    main()
