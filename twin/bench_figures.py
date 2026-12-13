"""Figures of the benchmark grids (twin child 5), Doumont style (.claude/skills/doumont-figures/SKILL.md): one
message per figure as a full-sentence title, direct labels instead of legends, one emphasis color, a SIMULATED tag.

    python -m twin.bench_figures            # twin/out/bench/figures/*.png and summary_*.json from the committed rows

1. ``tradeoff_c70_1y`` and ``tradeoff_twin_1y``: each arm's model error against how close its recommended recipe
   is to the true best, after one year (median over seeds, bars from the 25th to the 75th percentile).
2. ``row_cost``: CPU-minutes of a one-year row by arm (every seed a dot): what the sizing rests on.
3. ``sizing``: one ten-year row's CPU-hours by twin arm (twin/sizing.py), measured or extrapolated.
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
EMPH = "#0072B2"       # the one emphasis color (Okabe-Ito blue); everything else gray
GRAY = "#7f7f7f"
LABEL = {"sobol": "Sobol", "grid": "3-level grid", "qnipv": "qNIPV", "qnipv_cost": "qNIPV per minute",
         "ucb": "UCB", "ei": "log EI", "hybrid": "qNIPV, then log EI",
         "proposed+random": "cell, random", "proposed+sobol": "cell, Sobol", "proposed+heuristic": "cell, grower",
         "proposed+tiered": "cell, funnel", "proposed+conventional": "cell, one factor at a time",
         "proposed+sparse_qnipv": "cell, sparse qNIPV", "proposed+sparse_ucb": "cell, sparse UCB",
         "proposed+sparse_hybrid": "cell, sparse qNIPV then EI", "proposed+qnipv": "cell, qNIPV",
         "proposed+qlognei": "cell, qLogNEI", "proposed+ucb": "cell, UCB",
         "proposed+nipv_then_lognei": "cell, qNIPV then qLogNEI", "proposed+mf_qnipv": "cell, multi-fidelity qNIPV",
         "proposed+pigp_qlognei": "cell, physics GP qLogNEI", "proposed+hybrid_ucb": "cell, hybrid model UCB",
         "conventional+conventional": "manual lab, one factor at a time", "conventional+heuristic":
         "manual lab, grower", "conventional+nipv_then_lognei": "manual lab, qNIPV then qLogNEI"}
LABEL.update({f"{a}-w24": f"{v}, daily plan" for a, v in list(LABEL.items()) if a.startswith("proposed+")})
KEYS = {"campaign70": ("rmse_logH_forest", "rec_frac"), "twin": ("model_rmse_logH", "model_rec_frac")}


def _style(plt):
    plt.rcParams.update({"font.size": 14, "axes.titlesize": 16, "axes.spines.top": False,
                         "axes.spines.right": False, "axes.titlelocation": "left", "figure.dpi": 100})


def _tag(fig, text="SIMULATED"):
    fig.text(0.01, 0.01, text, color=GRAY, fontsize=11, ha="left", va="bottom")


def _q(v):
    v = np.asarray([x for x in v if x is not None and np.isfinite(x)], float)
    if len(v) == 0:
        return None
    return [float(np.median(v)), float(np.percentile(v, 25)), float(np.percentile(v, 75)), int(len(v))]


def _engine_rows(engine: str, years: float = 1.0) -> list:
    return [r for r in B.rows().values() if r["cfg"]["engine"] == engine and abs(r["cfg"]["years"] - years) < 1e-6]


def summary(engine: str, year: str = "1y") -> dict:
    ek, rk = KEYS[engine]
    out = {}
    for r in _engine_rows(engine):
        rep = r["reports"].get(year) or {}
        d = out.setdefault(r["cfg"]["arm"], dict(err=[], rec=[], cpu_min=[], best=[]))
        d["err"].append(rep.get(ek))
        d["rec"].append(rep.get(rk))
        d["best"].append(rep.get("best_tested_frac"))
        t = r["timing"]
        d["cpu_min"].append((t.get("cpu_s") or t["total_s"]) / 60.0)
    return {a: {k: _q(v) for k, v in d.items()} | dict(n=len(d["cpu_min"])) for a, d in out.items()}


def fig_tradeoff(S: dict, engine: str, path: Path):
    import matplotlib.pyplot as plt
    _style(plt)
    arms = [a for a in S if S[a]["err"] and S[a]["rec"]]
    if not arms:
        return None
    fig, ax = plt.subplots(figsize=(12, 7.2))
    best_rec = max(arms, key=lambda a: S[a]["rec"][0])
    best_err = min(arms, key=lambda a: S[a]["err"][0])
    for a in arms:
        e, r = S[a]["err"], S[a]["rec"]
        c = EMPH if a in (best_rec, best_err) else GRAY
        ax.errorbar(e[0], 100 * r[0], xerr=[[e[0] - e[1]], [e[2] - e[0]]],
                    yerr=[[100 * (r[0] - r[1])], [100 * (r[2] - r[0])]], fmt="o", color=c, ms=8, capsize=0, lw=1.4)
        ax.annotate(LABEL.get(a, a), (e[0], 100 * r[0]), xytext=(7, 5), textcoords="offset points", color=c,
                    fontsize=12)
    what = "forests" if engine == "campaign70" else "recipes"
    ax.set_xlabel(f"model's RMSE of ln(height) on held-out {what} after one year")
    ax.set_ylabel("recommended recipe's true height (% of the true best)")
    n = min(S[a]["n"] for a in arms)
    eng = ("the campaign engine (simulation/campaign)" if engine == "campaign70" else
           "the twin (child 1's facility, child 2's truth, child 4's policies)")
    if best_rec == best_err:
        title = f"After a year, {LABEL.get(best_rec, best_rec)} both models best and finds the tallest forest"
    else:
        title = (f"After a year, {LABEL.get(best_err, best_err)} models best; "
                 f"{LABEL.get(best_rec, best_rec)} finds the tallest ({100 * S[best_rec]['rec'][0]:.0f} %)")
    ax.set_title(title, loc="left")
    fig.text(0.99, 0.01, f"{eng}; {n} or more seeds an arm; points: medians, bars: 25th to 75th percentile",
             color=GRAY, fontsize=10, ha="right", va="bottom")
    _tag(fig)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return title


def fig_cost(path: Path):
    import matplotlib.pyplot as plt
    _style(plt)
    by = {}
    for eng in ("campaign70", "twin"):
        for r in _engine_rows(eng):
            t = r["timing"]
            key = ("campaign: " if eng == "campaign70" else "twin: ") + LABEL.get(r["cfg"]["arm"], r["cfg"]["arm"])
            by.setdefault(key, []).append((t.get("cpu_s") or t["total_s"]) / 60.0)
    if not by:
        return None
    arms = sorted(by, key=lambda a: np.median(by[a]))
    fig, ax = plt.subplots(figsize=(12, max(5.0, 0.42 * len(arms) + 1.5)))
    for i, a in enumerate(arms):
        v = np.array(by[a])
        ax.plot(v, np.full(len(v), i) + np.linspace(-0.15, 0.15, len(v)), "o", color=GRAY, ms=4, alpha=0.7)
        ax.plot([np.median(v)], [i], "|", color=EMPH, ms=18, mew=3)
        ax.text(v.max() * 1.08, i, f"{np.median(v):.1f} min", va="center", color=EMPH, fontsize=11)
    ax.set_xscale("log")
    ax.set_yticks(range(len(arms)), arms, fontsize=11)
    ax.set_xlabel("CPU-minutes of one one-year row (one core, portable pin)")
    lo, hi = min(np.median(by[a]) for a in arms), max(np.median(by[a]) for a in arms)
    title = f"A one-year row takes {lo:.1f} to {hi:.0f} CPU-minutes on the runner"
    ax.set_title(title, loc="left")
    fig.text(0.99, 0.01, "campaign rows: wall seconds with 4 to 9 rows on 4 cores (an upper bound); twin rows: CPU "
             "seconds; dots: seeds, bars: medians", color=GRAY, fontsize=10, ha="right", va="bottom")
    _tag(fig)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return title


def fig_sizing(sz: dict, path: Path):
    import matplotlib.pyplot as plt
    _style(plt)
    arms = {a[5:]: d for a, d in (sz.get("arms") or {}).items() if a.startswith("twin:") and d.get("10y")}
    if not arms:
        return None
    names = sorted(arms, key=lambda a: arms[a]["10y"]["cpu_h"])
    planned = set(B.TWIN_DECADE) | set(B.TWIN_GP_WINDOW)
    fig, ax = plt.subplots(figsize=(12, max(5.0, 0.42 * len(names) + 1.5)))
    for i, a in enumerate(names):
        v = arms[a]["10y"]["cpu_h"]
        ex = arms[a]["10y"]["extrapolated"]
        ax.barh(i, v, color=EMPH if a in planned else GRAY, height=0.6)
        ax.text(v * 1.1, i, (f"{v:,.0f} h" if v >= 10 else f"{v:.1f} h" if v >= 1 else f"{60 * v:.0f} min")
                + ("" if ex else " (measured)"),
                va="center", fontsize=11, color=EMPH if a in planned else "black")
    ax.set_xscale("log")
    ax.set_yticks(range(len(names)), [LABEL.get(a, a) for a in names], fontsize=11)
    for t, a in zip(ax.get_yticklabels(), names):
        t.set_color(EMPH if a in planned else "black")
    ax.set_xlabel("CPU-hours of one ten-year row on the runner (log scale)")
    pairs = [(a, a + "-w24") for a in names if a + "-w24" in arms]
    if pairs:
        a, w = max(pairs, key=lambda p: arms[p[0]]["10y"]["cpu_h"] / max(arms[p[1]]["10y"]["cpu_h"], 1e-9))
        what = LABEL.get(a, a).partition(", ")[2] or LABEL.get(a, a)
        title = (f"A daily plan cuts a {what} decade from {arms[a]['10y']['cpu_h']:,.0f} to "
                 f"{arms[w]['10y']['cpu_h']:,.0f} CPU-hours")
    else:
        cheap = [a for a in names if arms[a]["10y"]["cpu_h"] < 24]
        title = f"{len(cheap)} of {len(names)} twin arms run a decade in under a CPU-day"
    ax.set_title(title, loc="left")
    fig.text(0.99, 0.01, "blue: run by the ORC brief; gray: as written, not planned; extrapolated unless "
             "marked (twin/sizing.py)",
             color=GRAY, fontsize=10, ha="right", va="bottom")
    _tag(fig)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return title


def main() -> int:
    FIG.mkdir(parents=True, exist_ok=True)
    titles = {}
    for eng, tag in (("campaign70", "c70"), ("twin", "twin")):
        S = summary(eng)
        (FIG / f"summary_{tag}_1y.json").write_text(json.dumps(S, indent=1) + "\n")
        if S:
            titles[f"tradeoff_{tag}_1y"] = fig_tradeoff(S, eng, FIG / f"tradeoff_{tag}_1y.png")
    titles["row_cost"] = fig_cost(FIG / "row_cost.png")
    p = B.OUT / "sizing.json"
    if p.exists():
        titles["sizing"] = fig_sizing(json.loads(p.read_text()), FIG / "sizing.png")
    (FIG / "titles.json").write_text(json.dumps(titles, indent=1) + "\n")
    print(json.dumps(titles, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
