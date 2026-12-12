"""Figures of the twin's benchmark grid (twin child 5), Doumont style (.claude/skills/doumont-figures/SKILL.md): one
message per figure as a full-sentence title, direct labels, one emphasis color, a SIMULATED tag.

    python -m twin.bench_figures            # twin/out/bench/figures/*.png and summary.json from the committed rows

1. ``tradeoff_1y``: each arm's model error on forests against how close its recommended recipe is to the true best,
   after one year (median over seeds, bars from the 25th to the 75th percentile).
2. ``row_seconds``: measured seconds per one-year row, by arm (every seed a dot): what the grid's sizing rests on.
3. ``sizing``: the full grid in core-hours by arm (twin/sizing.py), with the measured part and the extrapolated part.
"""
from __future__ import annotations

import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from twin import repro as R  # noqa: E402

R.apply()

import json  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

from twin import bench as B  # noqa: E402

FIG = B.OUT / "figures"
EMPH = "#0072B2"       # one emphasis color (Okabe-Ito blue); everything else gray
GRAY = "#7f7f7f"
LABEL = {"sobol": "Sobol", "grid": "3-level grid", "qnipv": "qNIPV", "qnipv_cost": "qNIPV per minute",
         "ucb": "UCB", "ei": "log EI", "hybrid": "qNIPV, then log EI"}


def _style(plt):
    plt.rcParams.update({"font.size": 15, "axes.titlesize": 17, "axes.spines.top": False,
                         "axes.spines.right": False, "axes.titlelocation": "left", "figure.dpi": 100})


def _tag(fig, text="SIMULATED"):
    fig.text(0.01, 0.01, text, color=GRAY, fontsize=11, ha="left", va="bottom")


def _q(v):
    v = np.asarray([x for x in v if x is not None and np.isfinite(x)], float)
    if len(v) == 0:
        return None
    return float(np.median(v)), float(np.percentile(v, 25)), float(np.percentile(v, 75)), len(v)


def summary(name="initial", year="1y") -> dict:
    out = {}
    for r in B.rows(name).values():
        a = r["cfg"]["arm"]
        rep = r["reports"].get(year) or {}
        d = out.setdefault(a, dict(err=[], rec=[], secs=[], rmse=[], cover=[]))
        d["err"].append(rep.get("rel_err_forest_pct"))
        d["rec"].append(rep.get("rec_frac"))
        d["rmse"].append(rep.get("rmse_logH_forest"))
        d["cover"].append(rep.get("cover90_forest"))
        d["secs"].append(r["timing"]["total_s"])
    return {a: {k: _q(v) for k, v in d.items()} | dict(n=len(d["secs"])) for a, d in out.items()}


def fig_tradeoff(S: dict, path: Path):
    import matplotlib.pyplot as plt
    _style(plt)
    fig, ax = plt.subplots(figsize=(12, 7.2))
    arms = [a for a in B.C70_ARMS if a in S and S[a]["err"] and S[a]["rec"]]
    best_rec = max(arms, key=lambda a: S[a]["rec"][0])
    best_err = min(arms, key=lambda a: S[a]["err"][0])
    for a in arms:
        e, r = S[a]["err"], S[a]["rec"]
        c = EMPH if a in (best_rec, best_err) else GRAY
        ax.errorbar(e[0], 100 * r[0], xerr=[[e[0] - e[1]], [e[2] - e[0]]],
                    yerr=[[100 * (r[0] - r[1])], [100 * (r[2] - r[0])]], fmt="o", color=c, ms=9, capsize=0, lw=1.5)
        ax.annotate(LABEL.get(a, a), (e[0], 100 * r[0]), xytext=(8, 6), textcoords="offset points", color=c,
                    fontsize=15)
    ax.set_xlabel("height model's typical error on forests after one year (%)")
    ax.set_ylabel("recommended recipe's true height (% of the best)")
    n = min(S[a]["n"] for a in arms)
    ax.set_title(f"After a year, {LABEL[best_err]} models forests best ({S[best_err]['err'][0]:.0f} % error); "
                 f"{LABEL[best_rec]} finds the tallest ({100 * S[best_rec]['rec'][0]:.0f} %)", loc="left")
    fig.text(0.99, 0.01, f"campaign engine (simulation/campaign), {n} seeds an arm, 5,854 runs = one year; "
             "points: medians, bars: 25th to 75th percentile", color=GRAY, fontsize=11, ha="right", va="bottom")
    _tag(fig)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(path, dpi=150)
    plt.close(fig)


def fig_seconds(name: str, path: Path):
    import matplotlib.pyplot as plt
    _style(plt)
    rows = B.rows(name).values()
    by = {}
    for r in rows:
        by.setdefault(r["cfg"]["arm"], []).append(r["timing"]["total_s"] / 60.0)
    arms = sorted(by, key=lambda a: np.median(by[a]))
    fig, ax = plt.subplots(figsize=(12, 6.5))
    for i, a in enumerate(arms):
        v = np.array(by[a])
        ax.plot(v, np.full(len(v), i) + np.linspace(-0.15, 0.15, len(v)), "o", color=GRAY, ms=5, alpha=0.7)
        ax.plot([np.median(v)], [i], "|", color=EMPH, ms=26, mew=3)
        ax.text(v.max() + 0.08, i, f"{np.median(v):.1f} min", va="center", color=EMPH, fontsize=14)
    ax.set_yticks(range(len(arms)), [LABEL.get(a, a) for a in arms])
    ax.set_xlabel("minutes of one CPU core per one-year row (portable pin)")
    lo, hi = min(np.median(by[a]) for a in arms), max(np.median(by[a]) for a in arms)
    ax.set_title(f"A one-year campaign row takes {lo:.0f} to {hi:.0f} CPU-minutes on this runner", loc="left")
    cpu = next(iter(rows))["env"]["cpu"] if rows else ""
    fig.text(0.99, 0.01, f"{len(list(rows))} rows on {cpu}, 3 to 4 at once; dots: seeds, bars: medians",
             color=GRAY, fontsize=11, ha="right", va="bottom")
    _tag(fig)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(path, dpi=150)
    plt.close(fig)


def fig_sizing(sz: dict, path: Path):
    import matplotlib.pyplot as plt
    _style(plt)
    arms = sz.get("full_by_arm") or {}
    if not arms:
        return
    names = sorted(arms, key=lambda a: arms[a]["core_h"])
    fig, ax = plt.subplots(figsize=(12, 6.5))
    for i, a in enumerate(names):
        d = arms[a]
        ax.barh(i, d["core_h"], color=EMPH if d.get("measured_10y") else GRAY, height=0.6)
        ax.text(d["core_h"] * 1.01 + 0.5, i, f"{d['core_h']:.0f} h" + ("" if d.get("measured_10y") else
                                                                       " (scaled)"), va="center", fontsize=13)
    ax.set_yticks(range(len(names)), [LABEL.get(a, a) for a in names])
    ax.set_xlabel("core-hours for 16 seeds x 10 years")
    tot = sum(arms[a]["core_h"] for a in names)
    ax.set_title(f"The full ten-year grid needs about {tot:.0f} core-hours, no GPU", loc="left")
    fig.text(0.99, 0.01, "blue: arm measured to ten years; gray: scaled from its one-year rows by a measured arm's "
             "curve", color=GRAY, fontsize=11, ha="right", va="bottom")
    _tag(fig)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main() -> int:
    FIG.mkdir(parents=True, exist_ok=True)
    S = summary("initial")
    (FIG / "summary_initial_1y.json").write_text(json.dumps(S, indent=1) + "\n")
    if S:
        fig_tradeoff(S, FIG / "tradeoff_1y.png")
        fig_seconds("initial", FIG / "row_seconds.png")
    p = B.OUT / "sizing.json"
    if p.exists():
        fig_sizing(json.loads(p.read_text()), FIG / "sizing.png")
    print(json.dumps({a: dict(err=S[a]["err"], rec=S[a]["rec"], n=S[a]["n"]) for a in S}, indent=0)[:2000])
    return 0


if __name__ == "__main__":
    sys.exit(main())
