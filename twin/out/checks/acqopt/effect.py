"""What the two BO fixes did in the clockless policy loop, paired by seed (issue 72, 2026-12-25).

    python twin/out/checks/acqopt/effect.py ROWS_DIR OUT_DIR [--boot 4000]

ROWS_DIR holds ``twin/policy_loop.py`` campaigns (``<arm>_s<seed>_<lab>_<runs>.json``, one lab per folder), with
each Bayesian-optimization arm run twice on the same seeds: untagged (both fixes) and ``<arm>~old`` (the code as on
main at ade0b72). In this loop every batch lands before the next decision, so the pending-run fix changes nothing
(``variants.py`` checks it bit for bit); the difference between the two is the acquisition search alone.

Writes OUT_DIR/effect_<lab>.json and effect_<lab>.md:

- per BO arm, the paired change at the last checkpoint (new minus old, seed by seed) in the true height of the
  recommended recipe (% of the true maximum), the held-out model error (RMSE of ln H) and the 90 % coverage: the
  median and mean change, a bootstrap 95 % interval of the mean change (seeds resampled), the Wilcoxon signed-rank
  p-value and how many seeds improved;
- the ranking of every arm (non-BO arms appear in both rankings with the same rows) by median height and by median
  model error, with the old code and with the new, and how often each ranking's leader, and the "closest to both
  bests" arm of ``twin/figures/policies_regret.py``'s trade-off figure, come out on top when the seeds are
  resampled (paired: one resample of seed indices for every arm, since seed s is landscape s on child 2's truth).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))

METRICS = (("rec_frac", 100.0, "height", "higher"), ("rmse", 1.0, "error", "lower"),
           ("cover90", 1.0, "coverage", "closer to 0.90"))


def load(d):
    rows = {}
    for p in sorted(Path(d).glob("*.json")):
        try:
            r = json.loads(p.read_text())
        except Exception:
            continue
        rows.setdefault(r["policy"], {})[int(r["seed"])] = r
    return rows


def final(r, key):
    v = r["curve"][-1].get(key)
    return np.nan if v is None else float(v)


def auc(r):
    """Mean over checkpoints of the recommended recipe's true height (% of the maximum): how fast it got there."""
    return 100.0 * float(np.mean([c["rec_frac"] for c in r["curve"]]))


def wilcoxon_p(d):
    from scipy.stats import wilcoxon
    d = np.asarray(d, float)
    d = d[np.isfinite(d)]
    if len(d) < 5 or np.all(d == 0):
        return None
    try:
        return float(wilcoxon(d, zero_method="wilcox", alternative="two-sided").pvalue)
    except ValueError:
        return None


def boot_ci(d, rng, n_boot):
    d = np.asarray(d, float)
    d = d[np.isfinite(d)]
    if not len(d):
        return [None, None]
    idx = rng.integers(len(d), size=(n_boot, len(d)))
    m = d[idx].mean(1)
    return [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))]


def tradeoff_pick(med_rec, med_err):
    """The arm policies_regret.figure_tradeoff names "closest to both bests": on the Pareto front of (median height,
    median error), the smallest worst-case shortfall, each axis scaled by its range over the arms."""
    arms = list(med_rec)
    front = [a for a in arms if not any(med_rec[b] >= med_rec[a] and med_err[b] <= med_err[a] and
                                        (med_rec[b] > med_rec[a] or med_err[b] < med_err[a]) for b in arms)]
    br, be = max(med_rec.values()), min(med_err.values())
    sr = max(br - min(med_rec.values()), 1e-9)
    se = max(max(med_err.values()) - be, 1e-9)
    return min(front, key=lambda a: max((br - med_rec[a]) / sr, (med_err[a] - be) / se))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("rows")
    ap.add_argument("out")
    ap.add_argument("--boot", type=int, default=4000)
    ap.add_argument("--title", default=None, help="the figure's claim, a full sentence (Doumont)")
    a = ap.parse_args(argv)
    rows = load(a.rows)
    labs = {r["lab"] for g in rows.values() for r in g.values()}
    assert len(labs) == 1, labs
    lab = labs.pop()
    n_runs = max(r["n_runs"] for g in rows.values() for r in g.values())
    bo = sorted(x for x in rows if not x.endswith("~old") and f"{x}~old" in rows)
    base = sorted(x for x in rows if "~" not in x and x not in bo)
    seeds_all = sorted(set.intersection(*[set(rows[x]) for x in rows]))
    rng = np.random.default_rng(72)
    out = dict(lab=lab, n_runs=n_runs, seeds=seeds_all, bo_arms=bo, other_arms=base, paired={}, rankings={})
    # ---- paired change per BO arm
    for x in bo:
        S_ = sorted(set(rows[x]) & set(rows[f"{x}~old"]))
        res = dict(seeds=S_)
        for key, sc, name, _ in METRICS + (("auc", 1.0, "speed", "higher"),):
            if key == "auc":
                new = np.array([auc(rows[x][s]) for s in S_])
                old = np.array([auc(rows[f"{x}~old"][s]) for s in S_])
            else:
                new = np.array([final(rows[x][s], key) for s in S_]) * sc
                old = np.array([final(rows[f"{x}~old"][s], key) for s in S_]) * sc
            d = new - old
            better = (d > 0) if key in ("rec_frac", "auc") else (d < 0) if key == "rmse" else \
                (np.abs(new - 0.9) < np.abs(old - 0.9))
            res[name] = dict(old_median=float(np.nanmedian(old)), new_median=float(np.nanmedian(new)),
                             old_q=[float(q) for q in np.nanpercentile(old, [25, 75])],
                             new_q=[float(q) for q in np.nanpercentile(new, [25, 75])],
                             delta_median=float(np.nanmedian(d)), delta_mean=float(np.nanmean(d)),
                             delta_mean_ci95=boot_ci(d, rng, a.boot), wilcoxon_p=wilcoxon_p(d),
                             seeds_better=int(np.sum(better)), n=len(S_), old=old.tolist(), new=new.tolist())
        res["policy_s"] = dict(old=float(np.median([rows[f"{x}~old"][s]["timing"]["policy_s"] for s in S_])),
                               new=float(np.median([rows[x][s]["timing"]["policy_s"] for s in S_])))
        out["paired"][x] = res
    # ---- rankings with the old code and with the new, and how stable their leaders are
    S_ = seeds_all
    world = {"old": {**{x: rows[f"{x}~old"] for x in bo}, **{x: rows[x] for x in base}},
             "new": {**{x: rows[x] for x in bo}, **{x: rows[x] for x in base}}}
    arms = bo + base
    M = {w: {k: np.array([[final(world[w][x][s], k) for s in S_] for x in arms]) for k in ("rec_frac", "rmse")}
         for w in world}
    for w in world:
        med_r = {x: float(np.nanmedian(M[w]["rec_frac"][i])) * 100 for i, x in enumerate(arms)}
        med_e = {x: float(np.nanmedian(M[w]["rmse"][i])) for i, x in enumerate(arms)}
        out["rankings"][w] = dict(by_height=sorted(arms, key=lambda x: -med_r[x]),
                                  by_error=sorted(arms, key=lambda x: med_e[x]),
                                  median_height=med_r, median_error=med_e, closest_to_both=tradeoff_pick(med_r, med_e))
    # bootstrap: one resample of seed indices for all arms (paired across arms and across the two codes)
    B = a.boot
    lead_h = {w: {} for w in world}
    lead_e = {w: {} for w in world}
    pick = {w: {} for w in world}
    same_order_h = 0
    for _ in range(B):
        j = rng.integers(len(S_), size=len(S_))
        order = {}
        for w in world:
            mr = {x: float(np.nanmedian(M[w]["rec_frac"][i][j])) for i, x in enumerate(arms)}
            me = {x: float(np.nanmedian(M[w]["rmse"][i][j])) for i, x in enumerate(arms)}
            h = max(mr, key=mr.get)
            e = min(me, key=me.get)
            p = tradeoff_pick(mr, me)
            lead_h[w][h] = lead_h[w].get(h, 0) + 1
            lead_e[w][e] = lead_e[w].get(e, 0) + 1
            pick[w][p] = pick[w].get(p, 0) + 1
            order[w] = tuple(sorted(arms, key=lambda x: -mr[x]))
        same_order_h += order["old"] == order["new"]
    frac = lambda d: {k: round(v / B, 3) for k, v in sorted(d.items(), key=lambda kv: -kv[1])}  # noqa: E731
    from scipy.stats import kendalltau
    ro, rn = out["rankings"]["old"]["by_height"], out["rankings"]["new"]["by_height"]
    eo, en = out["rankings"]["old"]["by_error"], out["rankings"]["new"]["by_error"]
    out["bootstrap"] = dict(
        n=B, leader_by_height={w: frac(lead_h[w]) for w in world}, leader_by_error={w: frac(lead_e[w]) for w in world},
        closest_to_both={w: frac(pick[w]) for w in world}, same_height_order=round(same_order_h / B, 3),
        kendall_tau_height=float(kendalltau([ro.index(x) for x in arms], [rn.index(x) for x in arms]).statistic),
        kendall_tau_error=float(kendalltau([eo.index(x) for x in arms], [en.index(x) for x in arms]).statistic))
    Path(a.out).mkdir(parents=True, exist_ok=True)
    (Path(a.out) / f"effect_{lab}.json").write_text(json.dumps(out, indent=1))
    (Path(a.out) / f"effect_{lab}.md").write_text(markdown(out))
    print(markdown(out))
    if a.title:
        figure(out, Path(a.out) / f"effect_{lab}.png", a.title)
    return out


def figure(o, path, title):
    """Each BO arm's change, new minus old on the same seed: gray dots are seeds, the black bar the mean with its
    bootstrap 95 % interval; height on the left, model error on the right (lower is better)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False})
    arms = list(o["paired"])
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 1.1 + 0.75 * len(arms)), sharey=True)
    for ax, key, unit in ((axes[0], "height", "recommended recipe, points of the tallest"),
                          (axes[1], "error", "held-out RMSE of ln H")):
        for i, x in enumerate(arms):
            r = o["paired"][x][key]
            d = np.array(r["new"]) - np.array(r["old"])
            y = len(arms) - 1 - i
            ax.plot(d, y + np.linspace(-0.18, 0.18, len(d)), "o", color="#9a9a9a", ms=4)
            lo, hi = r["delta_mean_ci95"]
            ax.plot([lo, hi], [y, y], color="#111111", lw=2.4)
            ax.plot([r["delta_mean"]], [y], "|", color="#111111", ms=14, mew=2.4)
        ax.axvline(0, color="#555555", lw=0.8)
        ax.set_xlabel(f"new minus old: {unit}")
        ax.tick_params(left=False)
    axes[0].set_yticks(range(len(arms)))
    axes[0].set_yticklabels([LABEL.get(x, x) for x in reversed(arms)])
    axes[1].text(0.98, 0.02, "lower is better", transform=axes[1].transAxes, ha="right", color="#555555", fontsize=9)
    axes[0].text(0.98, 0.02, "higher is better", transform=axes[0].transAxes, ha="right", color="#555555", fontsize=9)
    fig.suptitle(title, fontsize=13)
    fig.text(0.005, 0.005, "SIMULATED", color="#888888", fontsize=9)
    fig.tight_layout(rect=(0, 0.03, 1, 0.93))
    fig.savefig(path, dpi=130)
    plt.close(fig)


LABEL = {"qnipv": "qNIPV", "qlognei": "qLogNEI", "ucb": "UCB", "nipv_then_lognei": "qNIPV, then qLogNEI",
         "pigp_qlognei": "qLogNEI, physics-mean GP", "cost_aware": "EI per minute", "hybrid_ucb": "UCB, kinetic + MLP",
         "mf_qnipv": "multi-fidelity qNIPV", "sparse_qnipv": "qNIPV, sparse GP", "sparse_ei": "EI, sparse GP",
         "random": "random", "sobol": "Sobol design", "conventional": "conventional lab", "grid": "3-level grid",
         "heuristic": "grower's hill-climb", "tiered": "screen, then rule of thumb",
         "tiered_mis": "same, rule of thumb off"}


def _f(v, nd=1):
    return "n/a" if v is None else f"{v:.{nd}f}"


def markdown(o):
    L = [f"### What the acquisition search changed: {o['lab']}, {o['n_runs']} runs, paired by seed", "",
         "New minus old at the last checkpoint, on each arm's seeds (\"Seeds better\" counts them). The interval is a "
         "bootstrap 95 % interval of the mean change over seeds; p is the Wilcoxon signed-rank test. The rankings "
         f"below use the {len(o['seeds'])} seeds every arm has.", "",
         "| Arm | Height, % of the tallest: old → new (median) | Mean change [95 % interval] | Seeds better | p "
         "| Model error: old → new | Mean change [95 % interval] | Seeds better | p | Policy CPU s, old → new |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for x, r in o["paired"].items():
        h, e = r["height"], r["error"]
        L.append(f"| {LABEL.get(x, x)} | {_f(h['old_median'], 0)} → {_f(h['new_median'], 0)} | "
                 f"{h['delta_mean']:+.1f} [{_f(h['delta_mean_ci95'][0])}, {_f(h['delta_mean_ci95'][1])}] | "
                 f"{h['seeds_better']} of {h['n']} | {_f(h['wilcoxon_p'], 3)} | "
                 f"{_f(e['old_median'], 2)} → {_f(e['new_median'], 2)} | {e['delta_mean']:+.2f} "
                 f"[{_f(e['delta_mean_ci95'][0], 2)}, {_f(e['delta_mean_ci95'][1], 2)}] | {e['seeds_better']} of "
                 f"{e['n']} | {_f(e['wilcoxon_p'], 3)} | {r['policy_s']['old']:.0f} → {r['policy_s']['new']:.0f} |")
    R, Bt = o["rankings"], o["bootstrap"]
    L += ["", "**Rankings** (median over seeds; non-BO arms use the same rows in both):", "",
          "| | Old code | New code |", "|---|---|---|",
          "| By height | " + ", ".join(LABEL.get(x, x) for x in R["old"]["by_height"]) + " | " +
          ", ".join(LABEL.get(x, x) for x in R["new"]["by_height"]) + " |",
          "| By model error | " + ", ".join(LABEL.get(x, x) for x in R["old"]["by_error"]) + " | " +
          ", ".join(LABEL.get(x, x) for x in R["new"]["by_error"]) + " |",
          f"| Closest to both bests | {LABEL.get(R['old']['closest_to_both'])} | "
          f"{LABEL.get(R['new']['closest_to_both'])} |", "",
          f"Seeds resampled {Bt['n']} times (one resample for every arm):", "",
          "| | Old code | New code |", "|---|---|---|"]
    for k, name in (("leader_by_height", "Leads on height"), ("leader_by_error", "Leads on model error"),
                    ("closest_to_both", "Closest to both bests")):
        L.append(f"| {name} | " + "; ".join(f"{LABEL.get(x, x)} {v:.0%}" for x, v in list(Bt[k]["old"].items())[:3])
                 + " | " + "; ".join(f"{LABEL.get(x, x)} {v:.0%}" for x, v in list(Bt[k]["new"].items())[:3]) + " |")
    L += ["", f"Kendall's tau between the old and new orders: {Bt['kendall_tau_height']:.2f} by height, "
          f"{Bt['kendall_tau_error']:.2f} by model error; the whole height order is the same in "
          f"{Bt['same_height_order']:.0%} of resamples.", ""]
    return "\n".join(L)


if __name__ == "__main__":
    main()
