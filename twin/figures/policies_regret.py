#!/usr/bin/env python3
"""Preliminary regret and dataset-quality comparison of the twin's policies (twin child 4, issue 72).

    python twin/policy_loop.py --arms <arms> --seeds 0-11 --runs 140 --workers 4 --out /tmp/policy_runs
    python twin/figures/policies_regret.py /tmp/policy_runs [out_dir]   # -> twin/out/policies/

Reads the per-campaign JSON files of policy_loop.py's grid mode and writes:
  - every row (rows_<lab>_<runs>.jsonl), one aggregate JSON and CSV (every curve and seed), and a summary with the
    runs to within 5, 10 and 20 % of the true maximum;
  - three figures in the doumont-figures style: a dot plot of every arm at the last checkpoint (true height of the
    recommended recipe as a share of the true maximum; held-out RMSE of ln(H + 1)), the curves of a few arms
    against runs, and the trade-off between the two. Medians over seeds, with each seed or the quartiles shown.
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
LAB_NOTE = {
    "virtual": "the campaign run's virtual lab (simulation/campaign), one hidden truth for every seed",
    "truth2": "child 2's truth (twin/truth.py), hidden landscape s for seed s, maxima from its oracle",
    "stub": "the analytic stub truth",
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


def figure_dots(agg, path, n_runs, lab="virtual"):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 13, "font.family": "DejaVu Sans"})
    arms = sorted(agg, key=lambda a: np.nanmedian(_final(agg, a, "rec_frac")))
    best = arms[-1]
    fig, axes = plt.subplots(1, 2, figsize=(16, 7.75), dpi=200, gridspec_kw=dict(wspace=0.08))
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
        if ax is axes[0]:
            ax.set_yticklabels([LABEL.get(a, a) for a in arms])
            for t, a in zip(ax.get_yticklabels(), arms):
                t.set_color(emph if a == best else (dark if a == "conventional" else "#555555"))
        else:
            ax.set_yticklabels([])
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
    fig.text(0.02, 0.01, f"SIMULATED, PRELIMINARY: {LAB_NOTE.get(lab, lab)}; {n_seeds} seeds per arm, batches of 7 "
                         f"(the conventional lab: one sweep of 10); median, quartiles and every seed",
             color="#888888", fontsize=11)
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return best, m_best, m_conv


SHORT = {"conventional": "conventional lab", "nipv_then_lognei": "qNIPV, then qLogNEI", "sobol": "Sobol design",
         "sparse_qnipv": "qNIPV, sparse GP", "sparse_ei": "EI, sparse GP", "sparse_ucb": "UCB, sparse GP"}


OFFSETS = [(6, 5), (6, -16), (6, 18), (-6, 5), (-6, -16), (34, 5), (34, -16), (6, 30), (6, -28), (-6, 18),
           (62, 5), (62, -16), (-34, 5), (-34, -16), (90, 5), (90, -16)]


def declutter(fig, texts, marks=None):
    """Direct labels, placed top to bottom: each at the first of a few offsets from its dot (right, below, above,
    left, then further out; a label left of its dot is right-aligned) where it overlaps no label already placed and
    no other arm's dot or whisker (``marks``: (label, artist) pairs, the artists of each label's own arm, which it
    may touch), inside the axes. If no offset is clear, the offset with the least cost: a label overlapped counts
    10, leaving the axes 5, a mark overlapped 1. A thin leader line joins a moved label to its dot."""
    from matplotlib.text import Text
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    ext = lambda t: Text.get_window_extent(t, r)        # the text alone (an Annotation's extent includes its leader)
    obstacles = [(own, ext(m) if isinstance(m, Text) else m.get_window_extent(r)) for own, m in (marks or [])]
    placed = []
    for t in sorted(texts, key=lambda t: -t.xy[1]):
        others = [bb for own, bb in obstacles if own is not t]

        def cost(off):
            t.xyann = off
            t.set_ha("right" if off[0] < 0 else "left")
            bb = ext(t).expanded(1.03, 1.15)
            box = t.axes.get_window_extent(r)
            outside = bb.x0 < box.x0 or bb.x1 > box.x1 or bb.y0 < box.y0 or bb.y1 > box.y1
            return 10 * sum(bb.overlaps(q) for q in placed) + sum(bb.overlaps(q) for q in others) + 5 * outside
        costs = []
        for off in OFFSETS:
            costs.append(cost(off))
            if costs[-1] == 0:
                break
        best = OFFSETS[int(np.argmin(costs))]
        cost(best)
        if getattr(t, "arrow_patch", None) is not None:
            t.arrow_patch.set_visible(best != OFFSETS[0])
        placed.append(ext(t))


def place_labels(ax, items, x, gap_frac=0.05):
    """Direct labels at the curves' ends (items: y, text, color), spaced at least gap_frac of the axis apart: labels
    that would overlap are merged into a cluster centered on the mean of their curves' ends."""
    lo, hi = ax.get_ylim()
    gap = gap_frac * (hi - lo)
    items = sorted(items, key=lambda t: t[0])
    y0 = [t[0] for t in items]
    clusters = [[i] for i in range(len(items))]
    pos = list(y0)
    while True:
        for c in clusters:
            first = float(np.mean([y0[i] for i in c])) - gap * (len(c) - 1) / 2.0
            for k, i in enumerate(c):
                pos[i] = first + k * gap
        j = next((j for j in range(1, len(clusters)) if pos[clusters[j][0]] - pos[clusters[j - 1][-1]] < gap), None)
        if j is None:
            break
        clusters[j - 1] += clusters.pop(j)
    shift = max(0.0, pos[-1] - (hi - 0.5 * gap)) if pos else 0.0
    for (y_, text, color), y in zip(items, pos):
        ax.text(x, y - shift, text, color=color, va="center", fontsize=12, clip_on=False)


def median_curve(agg, a, col, scale=1.0):
    cs = agg[a]["curves"]
    grid = sorted({row[0] for c in cs.values() for row in c})
    M = np.full((len(cs), len(grid)), np.nan)
    for i, c in enumerate(cs.values()):
        for row in c:
            if row[col] is not None:
                M[i, grid.index(row[0])] = row[col] * scale
    return np.array(grid), M


def curves_title(agg, arms, n_seeds):
    """A title that states what the curves show, computed from them: when the leading arm's median first reaches
    80 % of the tallest forest, and where the conventional sweep ends."""
    a = arms[0]
    g, M = median_curve(agg, a, 1, 100.0)
    med = np.nanmedian(M, 0)
    hit = np.nonzero(med >= 80.0)[0]
    lead = (f"{LABEL.get(a, a)} reaches 80 % of the tallest forest by run {g[hit[0]]}" if len(hit) else
            f"{LABEL.get(a, a)} ends at {med[np.isfinite(med)][-1]:.0f} % of the tallest forest")
    if "conventional" in agg:
        gc, Mc = median_curve(agg, "conventional", 1, 100.0)
        mc = np.nanmedian(Mc, 0)
        lead += f"; the conventional sweep ends at {mc[np.isfinite(mc)][-1]:.0f} %"
    return f"Median of {n_seeds} seeds: {lead}"


def figure_curves(agg, path, arms, lab="virtual"):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 13, "font.family": "DejaVu Sans"})
    fig, axes = plt.subplots(1, 2, figsize=(18, 7.75), dpi=200, gridspec_kw=dict(wspace=0.62))
    gray, emph, dark = "#9a9a9a", "#0072B2", "#333333"
    arms = [a for a in arms if a in agg]
    for ax, col, yl, scale in ((axes[0], 1, "True height of the recommended recipe (% of the tallest)", 100.0),
                               (axes[1], 3, "Model error on held-out recipes (RMSE of ln height)", 1.0)):
        ends, xmax = [], 0
        for a in arms:
            grid, M = median_curve(agg, a, col, scale)
            med = np.nanmedian(M, 0)
            c = emph if a == arms[0] else (dark if a == "conventional" else gray)
            if a == arms[0]:
                ax.fill_between(grid, *np.nanpercentile(M, [25, 75], 0), color=emph, alpha=0.15, lw=0)
            ax.plot(grid, med, color=c, lw=2.5 if c != gray else 1.8)
            ok = np.isfinite(med)
            ends.append((med[ok][-1], SHORT.get(a, LABEL.get(a, a)), c))
            xmax = max(xmax, grid[np.nonzero(ok)[0][-1]])
        place_labels(ax, ends, xmax + 3)
        ax.set_xlabel("Runs (one coupon each)")
        ax.set_ylabel(yl)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.set_xlim(0, None)
    n_seeds = min(len(agg[a]["seeds"]) for a in arms)
    fig.suptitle(curves_title(agg, arms, n_seeds), fontsize=17, x=0.02, ha="left", y=0.99)
    fig.text(0.02, 0.01, f"SIMULATED, PRELIMINARY: {LAB_NOTE.get(lab, lab)}; the shaded band is the quartiles of "
                         f"{LABEL.get(arms[0], arms[0])}", color="#888888", fontsize=11)
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)


def figure_tradeoff(agg, path, n_runs, lab="virtual"):
    """Each arm's median true height of its recommendation against its dataset's held-out model error, with the
    quartiles as whiskers: which arms both find the tallest forest and model the whole recipe space."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 13, "font.family": "DejaVu Sans"})
    gray, emph, dark = "#9a9a9a", "#0072B2", "#333333"
    arms = list(agg)
    rec = {a: _final(agg, a, "rec_frac") * 100 for a in arms}
    err = {a: _final(agg, a, "rmse") for a in arms}
    mr = {a: float(np.nanmedian(rec[a])) for a in arms}
    me = {a: float(np.nanmedian(err[a])) for a in arms}
    front = [a for a in arms if not any(mr[b] >= mr[a] and me[b] <= me[a] and (mr[b] > mr[a] or me[b] < me[a])
                                        for b in arms)]
    best_r, best_e = max(mr.values()), min(me.values())
    span_r = max(best_r - min(mr.values()), 1e-9)
    span_e = max(max(me.values()) - best_e, 1e-9)
    pick = min(front, key=lambda a: max((best_r - mr[a]) / span_r, (me[a] - best_e) / span_e))
    fig, ax = plt.subplots(figsize=(12, 8.5), dpi=200)
    color = {a: emph if a == pick else (dark if a == "conventional" else gray) for a in arms}
    q_err = {a: np.nanpercentile(err[a], [25, 75]) for a in arms}
    own = {}
    for a in arms:
        c = color[a]
        lines = ax.plot(q_err[a], [mr[a]] * 2, color=c, lw=1.2, alpha=0.8)
        lines += ax.plot([me[a]] * 2, np.nanpercentile(rec[a], [25, 75]), color=c, lw=1.2, alpha=0.8)
        own[a] = lines + ax.plot(me[a], mr[a], "o", color=c, ms=8 if c != gray else 6)
    ax.set_xlabel("Model error on 512 held-out recipes (RMSE of ln height; lower is better)")
    ax.set_ylabel("True height of the recommended recipe (% of the tallest)")
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.set_ylim(0, 100)
    # gray arms whose dots sit within 30 px of each other share one stacked label, right of their whiskers
    fig.canvas.draw()
    disp = {a: ax.transData.transform((me[a], mr[a])) for a in arms}
    groups = []                       # single linkage: a gray dot joins (and merges) every gray group within 30 px
    for a in sorted(arms, key=lambda a: -mr[a]):
        near = [g for g in groups if color[a] == gray and all(color[b] == gray for b in g)
                and any(np.hypot(*(disp[a] - disp[b])) < 30 for b in g)]
        merged = [b for g in near for b in g] + [a]
        groups = [g for g in groups if g not in near] + [sorted(merged, key=lambda b: -mr[b])]
    texts, marks = [], []
    for g in groups:
        if len(g) > 1:
            x_px = max(ax.transData.transform((q_err[b][1], mr[b]))[0] for b in g) + 6 * fig.dpi / 72
            x = ax.transData.inverted().transform((x_px, 0))[0]
            t = ax.text(x, float(np.mean([mr[b] for b in g])), "\n".join(SHORT.get(b, LABEL.get(b, b)) for b in g),
                        color=gray, fontsize=10.5, va="center", ha="left")
            marks += [(None, t)] + [(None, m) for b in g for m in own[b]]
            continue
        a = g[0]
        t = ax.annotate(SHORT.get(a, LABEL.get(a, a)), (me[a], mr[a]), xytext=(6, 5), textcoords="offset points",
                        color=color[a], fontsize=11.5 if color[a] != gray else 10.5,
                        arrowprops=dict(arrowstyle="-", color=color[a], lw=0.6, alpha=0.7, shrinkA=1, shrinkB=4))
        texts.append(t)
        marks += [(t, m) for m in own[a]]
    declutter(fig, texts, marks=marks)
    n_seeds = min(len(agg[a]["seeds"]) for a in arms)
    fig.suptitle(f"After {n_runs} runs, {LABEL.get(pick, pick)} comes closest to both bests: {mr[pick]:.0f} % of the "
                 f"tallest forest (best {best_r:.0f} %),\nmodel error {me[pick]:.2f} (best {best_e:.2f})",
                 fontsize=16, x=0.02, ha="left", y=1.0)
    fig.text(0.02, -0.01, f"SIMULATED, PRELIMINARY: {LAB_NOTE.get(lab, lab)}; {n_seeds} seeds per arm; dots are "
                          f"medians, whiskers the quartiles", color="#888888", fontsize=11)
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return pick, front


def runs_to_within(agg, a, pcts=(5, 10, 20)):
    """For each p, the median over seeds of the first checkpoint (runs) at which the recommended recipe's true
    height is within p % of the true maximum, and how many seeds got there; a seed that never got there counts as
    beyond the horizon (censored, as child 6's Kaplan-Meier medians), so the median reads ">horizon" when half the
    seeds or more never did."""
    out = {}
    for p in pcts:
        hits = []
        for c in agg[a]["curves"].values():
            n = next((row[0] for row in c if row[1] is not None and row[1] >= 1.0 - p / 100.0), None)
            hits.append(np.inf if n is None else n)
        hits = np.sort(np.array(hits, float))
        med = float(np.median(hits))
        horizon = max(row[0] for c in agg[a]["curves"].values() for row in c)
        out[f"{p}pct"] = dict(median_runs=None if not np.isfinite(med) else med, censored_at=horizon,
                              seeds_reached=int(np.isfinite(hits).sum()), seeds=len(hits),
                              text=(f"{med:.0f}" if np.isfinite(med) else f">{horizon}"))
    return out


def main(d, out=None):
    global OUT
    OUT = Path(out) if out else OUT
    rows = load(d)
    agg = aggregate(rows)
    n_runs = max(r["n_runs"] for r in rows)
    labs = sorted({r.get("lab", "virtual") for r in rows})
    assert len(labs) == 1, f"one lab per folder, found {labs}"
    lab = labs[0]
    OUT.mkdir(parents=True, exist_ok=True)
    tag = f"{lab}_{n_runs}"
    with open(OUT / f"rows_{tag}.jsonl", "w") as fh:      # every campaign as it was written, one per line
        for r in sorted(rows, key=lambda r: (r["policy"], r["seed"])):
            fh.write(json.dumps(r, default=str, sort_keys=True) + "\n")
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
    best, m_best, m_conv = figure_dots(agg, OUT / f"prelim_{tag}_dots.png", n_runs, lab)
    pick, front = figure_tradeoff(agg, OUT / f"prelim_{tag}_tradeoff.png", n_runs, lab)
    print("front:", front, "| closest to both bests:", pick)
    figure_curves(agg, OUT / f"prelim_{tag}_curves.png",
                  list(dict.fromkeys([best, "conventional", "qnipv", "nipv_then_lognei", "sobol", "random"])), lab)
    summ = {a: dict(runs_to_within=runs_to_within(agg, a),
                    rec_frac_median=float(np.nanmedian(_final(agg, a, "rec_frac"))),
                    rec_frac_q25_q75=[float(q) for q in np.nanpercentile(_final(agg, a, "rec_frac"), [25, 75])],
                    rmse_median=float(np.nanmedian(_final(agg, a, "rmse"))),
                    cover90_median=float(np.nanmedian(_final(agg, a, "cover90"))),
                    n_seeds=len(agg[a]["seeds"]), median_s=float(np.median(agg[a]["timing_s"])))
            for a in agg}
    (OUT / f"prelim_{tag}_summary.json").write_text(json.dumps(summ, indent=1))
    for a, v in sorted(summ.items(), key=lambda kv: -kv[1]["rec_frac_median"]):
        print(f"{a:22s} rec {100 * v['rec_frac_median']:5.1f} % [{100 * v['rec_frac_q25_q75'][0]:4.1f}, "
              f"{100 * v['rec_frac_q25_q75'][1]:4.1f}]  rmse {v['rmse_median']:.3f}  cover {v['cover90_median']:.2f} "
              f"n={v['n_seeds']} {v['median_s']:.0f}s  within5% {v['runs_to_within']['5pct']['seeds_reached']}"
              f"/{v['runs_to_within']['5pct']['seeds']} seeds (median {v['runs_to_within']['5pct']['text']})")
    return summ


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/tmp/policy_runs", sys.argv[2] if len(sys.argv) > 2 else None)
