"""Closed loop against a grid: how good a recipe each strategy recommends after a given number of
growth runs, on the growth model fitted to published data (scene 16).

Replots simulation/growth-kinetics/out/closed_loop.png (PR 65, scene 16), which drew five strategies
with legends and bands in two panels, as one comparison: the closed loop that uses the in-situ height
curve (bo_insitu) against the 4 x 7 grid, at the fitted run-to-run scatter (case noise_x1). The numbers
are read from closed_loop.json, which closed_loop.py wrote with the figure (16 campaigns of 30 runs
per strategy, 22 min on 4 workers); nothing is rerun. Lines are medians over the 16 campaigns and
bands the middle half (25th to 75th percentile), as in the old figure.

    python figs/closed_loop_vs_grid.py
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import style as S  # noqa: E402
from sources import MAIN  # noqa: E402

SRC = "simulation/growth-kinetics/out/closed_loop.json"
SCRIPT = "simulation/growth-kinetics/closed_loop.py"
CASE = "noise_x1"


def main():
    d = json.loads(S.git_show(MAIN, SRC))
    st = d["settings"]
    case = d["cases"][CASE]
    loop, grid = case["bo_insitu"], case["grid"]
    n = np.arange(1, st["runs"] + 1)
    pct = lambda v: 100 * np.asarray(v)  # noqa: E731
    L, G = pct(loop["median_fraction_by_run"]), pct(grid["median_fraction_by_run"])
    target = 100 * st["target"]
    grid_best = 100 * d["grid_best_fraction"]

    fig, ax = S.frame(f"After {st['runs']} runs, the closed loop's recipe grows {L[-1]:.0f} % of the best "
                      f"height; the grid's, {G[-1]:.0f} %",
                      tag=f"SIMULATED, growth model fitted to published data; {st['seeds']} campaigns each",
                      rect=(0.15, 0.20, 0.60, 0.56))
    ax.set_xlim(1, st["runs"])
    ax.set_ylim(0, 100)
    ax.fill_between(n, pct(grid["q25_fraction_by_run"]), pct(grid["q75_fraction_by_run"]),
                    color=S.LIGHT, alpha=0.45, lw=0, zorder=1)
    ax.fill_between(n, pct(loop["q25_fraction_by_run"]), pct(loop["q75_fraction_by_run"]),
                    color=S.EMPH_LIGHT, alpha=0.55, lw=0, zorder=2)
    ax.plot(n, G, color=S.GRAY, lw=S.LW, solid_capstyle="round", zorder=3)
    ax.plot(n, L, color=S.EMPH, lw=S.LW, solid_capstyle="round", zorder=4)
    S.ref_line(ax, target, "", axis="y")
    ax.axhline(grid_best, color=S.GRAY, ls=(0, (2, 4)), lw=S.LW_REF, zorder=1)
    # labels at the right, level with what they name (nudged apart where values are close)
    S.end_label(ax, st["runs"], target, f"target: {target:.0f} %", color=S.DARK, dx_px=24)
    S.end_label(ax, st["runs"], L[-1] + 3, f"closed loop: {L[-1]:.0f} %", color=S.EMPH, dx_px=24)
    S.end_label(ax, st["runs"], grid_best - 4, f"grid's best: {grid_best:.0f} %", color=S.GRAY, dx_px=24)
    S.end_label(ax, st["runs"], G[-1], f"grid: {G[-1]:.0f} %", color=S.GRAY, dx_px=24)
    ax.text(st["runs"], 3, "lines: median; bands: middle half", ha="right", va="bottom", fontsize=S.TEXT,
            color=S.DARK)
    ax.set_xticks([1, 10, 20, 30])
    ax.set_yticks([0, 50, 100])
    ax.set_yticklabels(["0 %", "50 %", "100 %"])
    ax.set_xlabel("growth runs", labelpad=12)
    ax.set_ylabel("recommended recipe's height", labelpad=16)

    def at(v, k):
        return round(100 * v[k], 1)

    S.save(fig, "closed_loop_vs_grid",
           sources=[dict(commit=MAIN, path=SRC, what=f"case {CASE}: bo_insitu and grid, median and 25th/75th "
                                                    f"percentiles by run; grid_best_fraction; settings"),
                    dict(commit=MAIN, path=SCRIPT, what="strategies, the recommendation rule and the score")],
           numbers=dict(campaigns=st["seeds"], runs=st["runs"], initial_random_runs=st["init"], target_pct=target,
                        grid_best_recipe_pct=round(grid_best, 1),
                        optimum=d["optimum"],
                        **{f"{name}_{stat}_pct_run{r}": at(v[key], r - 1)
                           for name, v in (("closed_loop_insitu", loop), ("grid", grid))
                           for stat, key in (("median", "median_fraction_by_run"), ("q25", "q25_fraction_by_run"),
                                             ("q75", "q75_fraction_by_run"))
                           for r in (10, 20, 30)},
                        closed_loop_final_height_only_median_pct_run30=at(case["bo_end"]["median_fraction_by_run"], -1),
                        random_median_pct_run30=at(case["random"]["median_fraction_by_run"], -1),
                        campaigns_staying_above_target=dict(
                            closed_loop_insitu=sum(r is not None for r in loop["runs_to_target"]),
                            grid=sum(r is not None for r in grid["runs_to_target"]))),
           replaces="604c598:simulation/growth-kinetics/out/closed_loop.png", scene="16",
           notes="Score: the true (noise-free) final height of the recipe each strategy would recommend "
                 "(the tested recipe with the highest Gaussian-process mean), as a share of the best on the "
                 f"model ({d['optimum']['H_um']:.1f} µm at {d['optimum']['T_C']:.0f} °C, "
                 f"{d['optimum']['P_Pa']:.0f} Pa ethanol). The grid is 4 temperatures by 7 pressures (28 "
                 "recipes, random order; runs 29 and 30 repeat its last score); its best recipe reaches "
                 f"{grid_best:.0f} % of the optimum, and its median falls late because the recommendation "
                 "rule picks a worse grid recipe on this sharp-cliffed landscape. Not drawn: the closed loop "
                 f"on the final height only ({at(case['bo_end']['median_fraction_by_run'], -1):.0f} % at run 30) "
                 f"and random recipes ({at(case['random']['median_fraction_by_run'], -1):.0f} %). The README "
                 "warns that differences of a few campaigns are not significant at 16, and that with a softer "
                 "lifetime cliff the grid reached 90 % in all 16. Simulation, not validated.")


if __name__ == "__main__":
    main()
