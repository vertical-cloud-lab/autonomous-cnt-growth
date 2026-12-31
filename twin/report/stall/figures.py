#!/usr/bin/env python3
"""The stall study's figures (issue 72, 2026-12-31), drawn with the doumont-figures rules (a full-sentence title,
direct labels, one emphasis color, a SIMULATED tag).

    python twin/report/stall/figures.py --rows twin/report/out_stall/rows --seeds 4-15 --out twin/report/out_stall/fig

1. ``tp_slice.png``: the stand-in's true height along the preheat through the true optimum, the window within 5 %,
   and the preheat of each seed's best recipe tested in year one (from ``tp_slice.json``).
2. ``best_recipe.png``: the recommended recipe's true height along the year (median over seeds) for the unchanged
   cell, each fix shown, and the ORC rows of one factor at a time and random search on the same seeds; the fixes' best
   recipe tested (dashed) beside it.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import summarize as SM  # noqa: E402

OUT = HERE.parent / "out_stall"
EMPH = "#0072B2"     # the one emphasis color (Okabe-Ito blue)
GRAY = "#7f7f7f"
plt.rcParams.update({"font.size": 13, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titlesize": 15, "axes.titleweight": "bold", "axes.titlelocation": "left"})


def tag(fig):
    fig.text(0.01, 0.01, "SIMULATED", color=GRAY, fontsize=10, ha="left", va="bottom")


def fig_tp(src: Path, out: Path):
    d = json.loads(src.read_text())
    tp = np.array(d["T_p_C"])
    f = 100 * np.array(d["slices"]["T_p"])
    w = d["windows95"]["T_p"]
    lo_c, hi_c = np.interp(w[0], d["grid"], tp), np.interp(w[1], d["grid"], tp)
    fig, ax = plt.subplots(figsize=(10, 5.4))
    ax.plot(tp, f, color=GRAY, lw=2)
    m = f >= 95
    ax.plot(tp[m], f[m], color=EMPH, lw=4)
    ax.axhline(95, color=GRAY, lw=0.8, ls=":")
    ax.text(tp[0] + 5, 95.8, "within 5 % of the tallest", color=GRAY, fontsize=11, va="bottom")
    ax.text((lo_c + hi_c) / 2, 101.5, f"{lo_c:.0f} to {hi_c:.0f} °C", color=EMPH, ha="center", fontsize=12)
    seeds = d["seeds"]
    xs = [np.interp(s["T_p"], d["grid"], tp) for s in seeds]
    ys = [100 * s["best_tested"] for s in seeds]
    ax.scatter(xs, ys, s=28, color="black", zorder=3)
    ax.text(max(xs) + 12, np.median(ys) - 1.5, "each seed's best recipe\ntested in year one (16 seeds)", fontsize=11,
            va="top")
    ax.set_xlabel("Preheat temperature (°C), other inputs at the true optimum")
    ax.set_ylabel("True height, % of the tallest")
    ax.set_ylim(20, 104)
    ax.set_xlim(tp[0], tp[-1])
    gain = np.median([100 * (s["only_T_p"]["best"] - s["best_tested"]) for s in seeds])
    ax.set_title(f"The tallest forests need {lo_c:.0f} to {hi_c:.0f} °C preheat;\nevery seed's year-one search "
                 f"stopped below {10 * np.ceil(max(xs) / 10):.0f} °C", loc="left")
    ax.text(0.99, 0.04, f"changing only the preheat of each best recipe: +{gain:.0f} points (median)",
            transform=ax.transAxes, ha="right", fontsize=11, color=GRAY)
    tag(fig)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    out.mkdir(parents=True, exist_ok=True)
    fig.savefig(out / "tp_slice.png", dpi=150)
    plt.close(fig)


def median_curve(rows, key, days):
    M = np.array([[SM.at(r[key], t) for t in days] for r in rows.values() if key in r])
    return np.nanmedian(M, 0) if len(M) else None


def spread(ys, gap=2.6):
    """End-label heights moved apart by at least ``gap`` (same order), so direct labels don't overlap."""
    order = np.argsort(ys)
    out = np.array(ys, float)
    for a, b in zip(order[:-1], order[1:]):
        if out[b] - out[a] < gap:
            out[b] = out[a] + gap
    return out


def fig_best(arms: dict, show: list, labels: dict, title: str, out: Path, end_day=365.25):
    days = np.linspace(60, end_day, 120)
    fig, ax = plt.subplots(figsize=(10, 5.6))
    ends = []
    for name in show:
        if name not in arms:
            continue
        rows = arms[name]
        y = median_curve(rows, "best_curve", days)
        emph = name == show[-1]
        col = EMPH if emph else ("black" if name in ("base", "orc_auto") else GRAY)
        ls = "--" if name.startswith("orc_") and name != "orc_auto" else "-"
        ax.plot(days, 100 * y, color=col, lw=3 if emph else 1.8, ls=ls)
        ends.append((100 * y[-1], labels.get(name, name), col))
        if emph:
            bt = median_curve(rows, "best_tested_curve", days)
            if bt is not None:
                ax.plot(days, 100 * bt, color=col, lw=1.5, ls=":")
                ends.append((100 * bt[-1], "its best recipe tested (judged by the truth)", col))
    for yv, (_, lab, col) in zip(spread([e[0] for e in ends]), ends):
        ax.text(days[-1] + 4, yv, lab, color=col, va="center", fontsize=11)
    ax.hlines(95, days[0], days[-1], color=GRAY, lw=0.8, ls=":")   # stops where the end labels start
    ax.text(days[0], 95.5, "within 5 % of the tallest", color=GRAY, fontsize=11, va="bottom")
    ax.set_xlim(days[0], days[-1] + 150)
    ax.set_ylim(30, 100)
    ax.set_xlabel("Days of the campaign (the cell starts on day 71)")
    ax.set_ylabel("Recommended recipe's true height,\n% of the tallest (median over seeds)")
    ax.set_title(title, loc="left")
    tag(fig)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    out.mkdir(parents=True, exist_ok=True)
    fig.savefig(out / "best_recipe.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", nargs="+", default=[str(OUT / "rows")])
    ap.add_argument("--seeds", default="4-15")
    ap.add_argument("--show", default="orc_random,orc_ofat,base")
    ap.add_argument("--labels", default="{}")
    ap.add_argument("--title", default="")
    ap.add_argument("--out", default=str(OUT / "fig"))
    a = ap.parse_args()
    fig_tp(OUT / "tp_slice.json", Path(a.out))
    seeds = SM.parse_seeds(a.seeds)
    arms = {}
    for r in a.rows:
        for k, v in SM.load(Path(r), seeds).items():
            arms.setdefault(k, {}).update(v)
    arms.update(SM.load_orc(seeds))
    if a.title:
        fig_best(arms, a.show.split(","), json.loads(a.labels), a.title, Path(a.out))
