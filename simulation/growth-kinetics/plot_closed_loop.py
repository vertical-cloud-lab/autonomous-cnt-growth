#!/usr/bin/env python3
"""Figure for the plan's section 6.4: both closed-loop scores in every benchmark scenario.

Reads the JSON files that closed_loop.py writes (no simulation here) and draws, per scenario, the
median over campaigns of (top) the true final height of the recipe the planner would recommend and
(bottom) the best recipe tested so far, each as a fraction of the optimum. Interquartile ranges are in
the JSON (top row only); bands for five overlapping series made the figure unreadable.

    python plot_closed_loop.py [--inputs out/closed_loop.json out/closed_loop_softcliff.json]
                               [--out out/closed_loop_summary.png]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
# Fixed categorical order (dataviz reference palette, slots 1-5; validated for light mode with
# validate_palette.js: CVD worst adjacent dE 11.8, normal-vision floor 20.5; contrast below 3:1 for
# slots 2-5, so the plan gives the numbers in a table as well).
COLORS = {"grid": "#257de0", "random": "#f47230", "bo_end": "#00b894", "bo_insitu": "#f2a600",
          "bo_prior": "#ee7fac"}
LABELS = {"grid": "4 × 7 grid, random order", "random": "random recipes",
          "bo_end": "closed loop, final height only", "bo_insitu": "closed loop, in-situ curve",
          "bo_prior": "closed loop, in-situ curve + wrong physics prior"}


def scenario_title(settings: dict, case: str) -> str:
    noise = case.split("_x")[1]
    cliff = settings.get("cliff_n")
    shape = "cliff as fitted" if cliff is None else f"softer cliff (n = {cliff:g})"
    return f"{shape}; run-to-run scatter ×{noise}"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--inputs", nargs="+", type=Path,
                    default=[HERE / "out/closed_loop.json", HERE / "out/closed_loop_softcliff.json"])
    ap.add_argument("--out", type=Path, default=HERE / "out/closed_loop_summary.png")
    a = ap.parse_args(argv)

    panels, seeds = [], set()
    for path in a.inputs:
        d = json.loads(path.read_text())
        seeds.add(d["settings"]["seeds"])
        for case, strats in d["cases"].items():
            panels.append((scenario_title(d["settings"], case), strats, d["settings"]["target"]))

    fig, axs = plt.subplots(2, len(panels), figsize=(4.6 * len(panels), 7.4), dpi=120, sharey=True, squeeze=False)
    for col, (title, strats, target) in enumerate(panels):
        for row, key in enumerate(["median_fraction_by_run", "best_tested_median_fraction_by_run"]):
            ax = axs[row, col]
            for strat, v in strats.items():
                y = np.asarray(v[key])
                n = np.arange(1, y.size + 1)
                ax.plot(n, y, color=COLORS[strat], lw=1.6, label=LABELS[strat])
            ax.axhline(target, color="0.35", ls=":", lw=0.9)
            ax.set_ylim(0.2, 1.02)
            ax.set_xlim(1, y.size)
            ax.grid(color="0.92", lw=0.6)
            ax.spines[["top", "right"]].set_visible(False)
            if row == 0:
                ax.set_title(title, fontsize=9.5)
            else:
                ax.set_xlabel("growth runs")
        axs[0, 0].set_ylabel("recommended recipe\n(true final height / optimum)")
        axs[1, 0].set_ylabel("best recipe tested so far\n(true final height / optimum)")
    axs[0, 0].text(1.5, 0.915, "90 % target", fontsize=7.5, color="0.35")
    handles, labels = axs[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=3, fontsize=8.5, frameon=False)
    n_seeds = "/".join(str(x) for x in sorted(seeds))
    fig.suptitle(f"Simulation: closed loop vs grid on the fitted growth model (median of {n_seeds} campaigns "
                 "per strategy)", fontsize=10)
    fig.tight_layout(rect=(0, 0.07, 1, 0.97))
    a.out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(a.out)
    print(f"wrote {a.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
