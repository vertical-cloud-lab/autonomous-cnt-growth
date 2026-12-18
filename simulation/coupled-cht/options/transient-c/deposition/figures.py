#!/usr/bin/env python3
"""Figures for option C's deposition study, in the Doumont frame (media/figures-v3/style.py; one message as a
full-sentence title, direct labels, gray plus one emphasis color, 1920 x 1080, SIMULATED tag naming the tools).

    python options/transient-c/deposition/figures.py      # writes out/figures/<name>.png and .json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
sys.path.insert(0, str(REPO / "media" / "figures-v3"))
import style as S  # noqa: E402

S.HERE = HERE
OUT = HERE / "out"
FIG = OUT / "figures"
TAG = "SIMULATED  |  1D tube model, Cantera CRECK, Li 2008 kinetics"
SRC = lambda path, what: dict(commit="file", path=f"simulation/coupled-cht/options/transient-c/deposition/{path}",  # noqa
                              what=what)
NAMES = {"center": "center, 1,500 sccm, 750 °C", "low": "low flow, 650 °C preheat", "high725": "1,700 sccm, 725 °C",
         "high775": "1,700 sccm, 775 °C"}


def along(point):
    a = np.genfromtxt(OUT / f"deposition_{point}.csv", delimiter=",", names=True)
    return a["x_mm"], a["nm_per_run_high"]


def fig_wall(D):
    pts = D["points"]
    c = pts["center"]
    title = (f"Each run coats the hot tube with up to {c['wall_peak_nm_per_run_high']:.0f} nm of carbon, "
             f"its flats up to {c['flats_slot_mean_nm_per_run_high']:.0f} nm")
    fig, ax = S.frame(title, tag=TAG + " (upper bound)", rect=(0.10, 0.20, 0.55, 0.56))
    ax.axvspan(-100, 100, color=S.FAINT, zorder=0)
    ax.text(0, 46, "growth furnace, heated 200 mm", ha="center", va="bottom", fontsize=S.TEXT, color=S.GRAY)
    order = ("high775", "center", "low", "high725")
    ends = {}
    for p in order:
        x, y = along(p)
        m = (x > -300) & (x < 300)
        col, lw, z = (S.EMPH, S.LW, 3) if p == "center" else (S.LIGHT, S.LW * 0.6, 2)
        ax.plot(x[m], y[m], color=col, lw=lw, zorder=z)
        ends[p] = float(np.interp(240.0, x, y))
    fl = c["flats_slot_mean_nm_per_run_high"]
    ax.plot([-35, 35], [fl, fl], color=S.INK, lw=S.LW, solid_capstyle="butt", zorder=4)
    ax.text(0, fl + 1.0, f"flats: {fl:.1f} nm", fontsize=S.TEXT, color=S.INK, ha="center", va="bottom")
    ax.set_xlim(-300, 300)
    ax.set_ylim(0, 45)
    ax.set_xticks([-300, -200, -100, 0, 100, 200, 300])
    ax.set_yticks([0, 10, 20, 30, 40])
    ax.set_xlabel("distance from the coupon along the tube (mm)", fontsize=S.TEXT, color=S.DARK)
    ax.set_ylabel("carbon per run (nm)", fontsize=S.TEXT, color=S.DARK)
    # direct labels at the right
    lab = {"high775": "775 °C", "center": "center recipe", "low": "650 °C preheat",
           "high725": "725 °C"}
    peaks = {p: pts[p]["wall_peak_nm_per_run_high"] for p in order}
    ypos = {"high775": 39.5, "center": 30.0, "low": 22.0, "high725": 14.0}
    for p in order:
        ax.text(1.02, ypos[p] / 45, f"{lab[p]}: {peaks[p]:.0f} nm", transform=ax.transAxes, fontsize=S.TEXT,
                color=S.EMPH if p == "center" else S.GRAY, va="center", ha="left")
    ax.text(1.02, 4.0 / 45, "BYU's rate: one tenth", transform=ax.transAxes, fontsize=S.TEXT,
            color=S.DARK, va="center", ha="left")
    nums = {f"{p}_wall_peak_nm_per_run": round(peaks[p], 2) for p in order}
    nums["center_flats_nm_per_run"] = round(fl, 2)
    nums["center_flats_over_wall_peak"] = round(c["flats_vs_wall_peak"], 3)
    nums["low_factor"] = D["constants"]["low_factor"]
    S.save(fig, "deposition_per_run", out=FIG, numbers=nums,
           sources=[SRC("out/deposition_center.csv", "carbon per run along the tube, center point"),
                    SRC("out/deposition.json", "peaks, flats, the other points"),
                    SRC("deposition.py", "Li 2008 Table 1 kinetics with Li 2007's hydrogen inhibition")],
           notes="Upper bound: Li 2008's constants as published. BYU's own coating rates on nanotubes (Fagergren 2018) "
                 "are one tenth of Li 2008 at 800 and 900 C. Flats: the inner face over the slot, from PR 89's 3D map.")


def fig_transmission(D):
    cur = json.loads((OUT / "transmission_curves.json").read_text())["center"]
    plan = D["bake_plan"]["center"]
    o = D["points"]["center"]["optics"]
    runs = lambda tk, b: [int(o[f][f"runs_to_{tk}_{b}"]) for f in o]  # noqa: E731
    n10h, n10l = min(runs("10pct_drop", "high")), max(runs("10pct_drop", "low"))
    n50h, n50l = min(runs("50pct_drop", "high")), max(runs("50pct_drop", "low"))
    title = (f"Without a bake, the backlight falls 10 % within {n10h} to {n10l} runs, half within "
             f"{n50h} to {n50l}")
    fig, ax = S.frame(title, tag=TAG + ", thin-film optics", rect=(0.10, 0.20, 0.55, 0.56))
    n = np.arange(0, 121)
    for bound, col in (("high", S.EMPH), ("low", S.EMPH)):
        a = np.array(cur[f"soot-like 1.95+0.79i|{bound}"])
        b = np.array(cur[f"graphite-like 2.62+1.32i|{bound}"])
        ax.fill_between(n, 100 * b, 100 * a, color=S.EMPH_LIGHT, alpha=0.6, lw=0, zorder=2)
        ax.plot(n, 100 * a, color=col, lw=S.LW * (1.0 if bound == "low" else 0.7), zorder=3)
    ax.axhline(90, color=S.DARK, ls=(0, (6, 4)), lw=S.LW_REF, zorder=1)
    ax.axhline(50, color=S.DARK, ls=(0, (6, 4)), lw=S.LW_REF, zorder=1)
    ax.set_xlim(0, 40)
    ax.set_ylim(0, 100)
    ax.set_xticks([0, 10, 20, 30, 40])
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_xlabel("growth runs since the last bake", fontsize=S.TEXT, color=S.DARK)
    ax.set_ylabel("backlight seen (% of clean)", fontsize=S.TEXT, color=S.DARK)
    ax.text(1.02, 0.90, "PR 87's bake trigger", transform=ax.transAxes, fontsize=S.TEXT, color=S.DARK, va="center")
    ax.text(1.02, 0.50, "proposed trigger", transform=ax.transAxes, fontsize=S.TEXT, color=S.DARK, va="center")
    lo = np.array(cur["soot-like 1.95+0.79i|low"])
    ax.text(1.02, float(lo[40]) + 0.03, "BYU-anchored rate", transform=ax.transAxes, fontsize=S.TEXT, color=S.EMPH,
            va="center")
    ax.text(1.02, 0.04, "Li 2008 rate", transform=ax.transAxes, fontsize=S.TEXT, color=S.EMPH, va="center")
    ax.text(39.5, 72, "bands: a soot-like to\na graphite-like film", fontsize=S.TEXT, color=S.GRAY, va="bottom",
            ha="right", linespacing=1.1)
    nums = dict(runs_10pct_high=n10h, runs_10pct_low=n10l, runs_50pct_high=n50h, runs_50pct_low=n50l,
                backlight_after_10_runs_low_soot=round(100 * lo[10], 1))
    S.save(fig, "flats_transmission", out=FIG, numbers=nums,
           sources=[SRC("out/transmission_curves.json", "backlight through both flats against runs, center point"),
                    SRC("out/deposition.json", "runs to each trigger"),
                    SRC("deposition.py", "thin absorbing film on quartz at 460 nm; Bond and Bergstrom 2006, "
                                         "Djurisic and Li 1999")],
           notes="Center point. The camera's backlight passes two flats, each with a film on its inner face. "
                 "Film thickness from the slot footprint's temperature in PR 89's 3D map.")


def main() -> int:
    D = json.loads((OUT / "deposition.json").read_text())
    fig_wall(D)
    fig_transmission(D)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
