#!/usr/bin/env python3
"""Preliminary regret and dataset-quality comparison of the twin's policies (twin child 4, issue 72).

    python twin/policy_loop.py --arms <arms> --seeds 0-11 --runs 140 --workers 4 --out /tmp/policy_runs
    python twin/figures/policies_regret.py /tmp/policy_runs          # -> twin/out/policies/

Reads the per-campaign JSON files of policy_loop.py's grid mode, writes one aggregate JSON and CSV (every curve,
every seed, the seeds and versions of each row) and two figures in the doumont-figures style: a dot plot of every
arm at the last checkpoint (true height of the recommended recipe as a share of the true maximum; held-out RMSE of
ln(H + 1)) and the curves of a few arms against runs. Medians over seeds, with each seed shown.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "twin" / "out" / "policies"

LABEL = {
    "random": "random", "sobol": "Sobol design", "grid": "3-level grid", "heuristic": "grower's hill-climb",
    "tiered": "screen, then rule of thumb", "tiered_mis": "same, rule of thumb off", "cost_aware": "EI per minute",
    "qnipv": "qNIPV", "qnipv_cost": "qNIPV per minute", "qlognei": "qLogNEI", "ucb": "UCB",
    "pigp_qnipv": "qNIPV, physics-mean GP", "pigp_qlognei": "qLogNEI, physics-mean GP", "pigp_ucb": "UCB, physics-mean GP",
    "hybrid_ucb": "UCB, kinetic + MLP", "mf_qnipv": "multi-fidelity qNIPV", "nipv_then_lognei": "qNIPV, then qLogNEI",
    "conventional": "conventional lab (one factor at a time)", "sparse_qnipv": "qNIPV, sparse GP (campaign engine)",
    "sparse_ei": "EI, sparse GP (campaign engine)", "sparse_ucb": "UCB, sparse GP (campaign engine)",
}
GOAL = {"qnipv": "data", "qnipv_cost": "data", "pigp_qnipv": "data", "mf_qnipv": "data", "sparse_qnipv": "data",
        "sobol": "data", "grid": "data", "random": "data"}


def load(d):
    rows = []
    for p in sorted(Path(d).glob("*.json")):
        try:
            rows.append(json.loads(p.read_text()))
        except Exception:
            pass
    return rows


def aggregate(rows):
    arms = sorted({r["policy"] for r in rows})
    agg = {}
    for a in arms:
        rs = [r for r in rows if r["policy"] == a]
        agg[a] = dict(
            seeds=sorted(r["seed"] for r in rs),
            final=[dict(seed=r["seed"], **r["curve"][-1]) for r in rs],
            curves={str(r["seed"]): [[c["n_runs"], c["rec_frac"], c["obs_frac"], c.get("rmse"), c.get("rmse_forest"),
                                      c.get("cover90"), c["n_indent"]] for c in r["curve"]] for r in rs},
            timing_s=[r["timing"]["total_s"] for r in rs],
            describe=rs[0]["describe"], versions=rs[0]["versions"], seeds_record=rs[0]["seeds"],
        )
    return agg


def _final(agg, a, key):
    return np.array([f[key] if f[key] is not None else np.nan for f in agg[a]["final"]], float)


def figure_dots(agg, path, n_runs):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 13, "font.family": "DejaVu Sans"})
    arms = sorted(agg, key=lambda a: np.nanmedian(_final(agg, a, "rec_frac")))
    best = arms[-1]
    fig, axes = plt.subplots(1, 2, figsize=(18, 7.75), dpi=200, gridspec_kw=dict(wspace=0.55))
    gray, emph, dark = "#9a9a9a", "#0072B2", "#333333"
    y = np.arange(len(arms))
    for ax, key, xl, scale in ((axes[0], "rec_frac", "True height of the recommended recipe (% of the tallest)", 100.0),
                               (axes[1], "rmse", "Model error on 512 held-out recipes (RMSE of ln height)", 1.0)):
        for i, a in enumerate(arms):
            v = _final(agg, a, key) * scale
            c = emph if a == best else (dark if a == "conventional" else gray)
            ax.scatter(v, np.full(len(v), i) + np.random.default_rng(i).uniform(-0.18, 0.18, len(v)), s=12,
                       color=c, alpha=0.55, lw=0)
            m = np.nanmedian(v)
            q1, q3 = np.nanpercentile(v, [25, 75])
            ax.plot([q1, q3], [i, i], color=c, lw=3, solid_capstyle="butt")
            ax.plot([m], [i], "o", color=c, ms=8)
        ax.set_yticks(y)
        ax.set_yticklabels([LABEL.get(a, a) for a in arms])
        for t, a in zip(ax.get_yticklabels(), arms):
            t.set_color(emph if a == best else (dark if a == "conventional" else "#555555"))
        ax.set_xlabel(xl)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        ax.tick_params(axis="y", length=0)
        ax.grid(axis="x", color="#eeeeee", lw=0.8)
        ax.set_axisbelow(True)
    axes[0].set_xlim(0, 100)
    m_best = np.nanmedian(_final(agg, best, "rec_frac")) * 100
    m_conv = np.nanmedian(_final(agg, "conventional", "rec_frac")) * 100 if "conventional" in agg else np.nan
    n_seeds = min(len(agg[a]["seeds"]) for a in agg)
    fig.suptitle(f"After {n_runs} runs, {LABEL.get(best, best)} recommends a recipe at {m_best:.0f} % of the tallest "
                 f"forest; the conventional sweep, {m_conv:.0f} %", fontsize=17, x=0.02, ha="left", y=0.99)
    fig.text(0.02, 0.01, f"SIMULATED, PRELIMINARY: the campaign run's virtual lab (simulation/campaign), {n_seeds} seeds "
                         f"per arm, batches of 7 (the conventional lab: one sweep of 10), median and quartiles",
             color="#888888", fontsize=11)
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return best, m_best, m_conv


def figure_curves(agg, path, arms):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 13, "font.family": "DejaVu Sans"})
    fig, axes = plt.subplots(1, 2, figsize=(18, 7.75), dpi=200, gridspec_kw=dict(wspace=0.35))
    gray, emph, dark = "#9a9a9a", "#0072B2", "#333333"
    arms = [a for a in arms if a in agg]
    for ax, col, yl, scale in ((axes[0], 1, "True height of the recommended recipe (% of the tallest)", 100.0),
                               (axes[1], 3, "Model error on held-out recipes (RMSE of ln height)", 1.0)):
        for a in arms:
            cs = agg[a]["curves"]
            grid = sorted({row[0] for c in cs.values() for row in c})
            M = np.full((len(cs), len(grid)), np.nan)
            for i, c in enumerate(cs.values()):
                for row in c:
                    if row[col] is not None:
                        M[i, grid.index(row[0])] = row[col] * scale
            med = np.nanmedian(M, 0)
            c = emph if a == arms[0] else (dark if a == "conventional" else gray)
            if a == arms[0]:
                ax.fill_between(grid, *np.nanpercentile(M, [25, 75], 0), color=emph, alpha=0.15, lw=0)
            ax.plot(grid, med, color=c, lw=2.5 if c != gray else 1.8)
            ok = np.isfinite(med)
            ax.text(grid[np.nonzero(ok)[0][-1]] + 2, med[ok][-1], LABEL.get(a, a), color=c, va="center", fontsize=12)
        ax.set_xlabel("Runs (one 15 mm coupon each)")
        ax.set_ylabel(yl)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.set_xlim(0, None)
    fig.suptitle("Median of 12 seeds: model-based arms pull ahead within the first 50 runs", fontsize=17, x=0.02,
                 ha="left", y=0.99)
    fig.text(0.02, 0.01, "SIMULATED, PRELIMINARY: the campaign run's virtual lab; the shaded band is the first arm's "
                         "quartiles", color="#888888", fontsize=11)
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)


def main(d):
    rows = load(d)
    agg = aggregate(rows)
    n_runs = max(r["n_runs"] for r in rows)
    OUT.mkdir(parents=True, exist_ok=True)
    tag = f"virtual_{n_runs}"
    (OUT / f"prelim_{tag}.json").write_text(json.dumps(agg, indent=0, default=str))
    with open(OUT / f"prelim_{tag}.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["arm", "seed", "n_runs", "rec_frac", "obs_frac", "rmse_logH", "rmse_logH_forest", "cover90",
                    "n_indent"])
        for a, g in agg.items():
            for s, c in g["curves"].items():
                for row in c:
                    w.writerow([a, s] + [("" if v is None else (round(v, 5) if isinstance(v, float) else v))
                                         for v in row])
    best, m_best, m_conv = figure_dots(agg, OUT / f"prelim_{tag}_dots.png", n_runs)
    figure_curves(agg, OUT / f"prelim_{tag}_curves.png",
                  [best, "conventional", "qnipv", "nipv_then_lognei", "sobol", "random"])
    summ = {a: dict(rec_frac_median=float(np.nanmedian(_final(agg, a, "rec_frac"))),
                    rec_frac_q25_q75=[float(q) for q in np.nanpercentile(_final(agg, a, "rec_frac"), [25, 75])],
                    rmse_median=float(np.nanmedian(_final(agg, a, "rmse"))),
                    cover90_median=float(np.nanmedian(_final(agg, a, "cover90"))),
                    n_seeds=len(agg[a]["seeds"]), median_s=float(np.median(agg[a]["timing_s"])))
            for a in agg}
    (OUT / f"prelim_{tag}_summary.json").write_text(json.dumps(summ, indent=1))
    for a, v in sorted(summ.items(), key=lambda kv: -kv[1]["rec_frac_median"]):
        print(f"{a:22s} rec {100 * v['rec_frac_median']:5.1f} % [{100 * v['rec_frac_q25_q75'][0]:4.1f}, "
              f"{100 * v['rec_frac_q25_q75'][1]:4.1f}]  rmse {v['rmse_median']:.3f}  cover {v['cover90_median']:.2f} "
              f"n={v['n_seeds']} {v['median_s']:.0f}s")
    return summ


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/tmp/policy_runs")
