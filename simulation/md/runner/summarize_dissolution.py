#!/usr/bin/env python3
"""Carbon dissolution from the particle surface (run 8, set D on the runner, P4 on ORC).

20 bare C adatoms start 0.5 to 1.8 A outside an Fe65 particle (no gas): the state after full
dehydrogenation, which the C2H4 runs (set A) do not reach in 100 ps. Per run, over the last 10 ps of
the common window (41 frames), from analyze.py:
  f_in05     fraction of the C inside the Fe convex hull by more than 0.5 A (no C or H neighbor)
  f_sub      the same, deeper than 1.0 A (one Fe interlayer is about 1.4 A): subsurface or bulk
  f_cn6      fraction with 6 or more Fe within 2.3 A (the octahedral site has 6)
  depth      mean depth of the bound C below the hull (negative = inside), A
  f_chain    fraction in C chains of 3 or more (the start of graphitic carbon)
Per temperature: mean and SD over seeds. Trend: least-squares slope against temperature (per 100 K)
with a bootstrap over seeds within each temperature (4000 resamples). The force field's bulk C hop
barrier is about half of DFT's (README, section 1), which speeds C once it is inside; and it puts
surface C 0.8 to 1.1 eV below bulk C (README, section 3), which holds C at the surface. Read these as
trends, not as rates.

    python summarize_dissolution.py [--out out] [--twin 40]
"""
import argparse
import csv
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
KB = 8.617333e-5
COL = {973: "#257de0", 1073: "#f47230", 1173: "#00b894"}  # validated categorical slots 1-3 (dataviz)
SETS = ("D", "P4")


def load(out):
    runs = []
    for d in sorted(Path(out).iterdir()):
        if not d.is_dir() or not (d / "done.json").exists() or not (d / "timeseries.csv").exists():
            continue
        c = json.loads((d / "done.json").read_text())
        if c.get("set") not in SETS:
            continue
        ts = list(csv.DictReader(open(d / "timeseries.csv")))
        t = np.array([float(r["t_ps"]) for r in ts])
        g = lambda k: np.array([float(r.get(k, 0) or 0) for r in ts])  # noqa: E731
        n_c = g("C_gas")[0] + g("C_bound")[0]
        runs.append({"c": c, "t": t, "f_in05": g("C_dissolved") / n_c, "f_chain": g("C_in_clusters_ge3") / n_c,
                     "f_bound": g("C_bound") / n_c, "f_sub": g("C_subsurface") / n_c, "f_cn6": g("C_FeCN_ge6") / n_c,
                     "depth": g("C_bound_mean_depth_A"), "n_c": n_c})
    return runs


def tcolor(T, Ts):
    if set(Ts) <= set(COL):
        return COL[T]
    import matplotlib.cm as cm
    Ts = sorted(Ts)
    return cm.Blues(0.4 + 0.55 * Ts.index(T) / max(len(Ts) - 1, 1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(HERE / "out"))
    ap.add_argument("--twin", type=float, default=40.0, help="end of the common window, ps (1000 for P4)")
    a = ap.parse_args()
    out = Path(a.out)
    runs = [r for r in load(out) if r["t"][-1] >= a.twin - 0.01]
    if not runs:
        print("no finished dissolution runs")
        return
    keys = ("f_in05", "f_sub", "f_cn6", "depth", "f_chain")
    rows = []
    for r in runs:
        m = (r["t"] <= a.twin + 1e-6) & (r["t"] >= a.twin - 10 - 1e-6)
        for k in keys:
            r[k + "_w"] = float(r[k][m].mean())
        f = r["f_in05"]
        r["t_first"] = float(r["t"][np.argmax(f > 0)]) if (f > 0).any() else None
        rows.append({"tag": r["c"]["tag"], "T_K": r["c"]["T"], "seed": r["c"]["seed"], "n_C": int(r["n_c"]),
                     **{k: round(r[k + "_w"], 4) for k in keys}, "t_first_in05_ps": r["t_first"]})
    with open(out / "dissolution_runs.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    Ts = sorted({r["c"]["T"] for r in runs})
    summ = {}
    for T in Ts:
        rs = [r for r in runs if r["c"]["T"] == T]
        summ[int(T)] = {"n_seeds": len(rs)}
        for k in keys:
            x = np.array([r[k + "_w"] for r in rs])
            summ[int(T)][k + "_mean"] = round(float(x.mean()), 4)
            summ[int(T)][k + "_sd"] = round(float(x.std(ddof=1)), 4) if len(x) > 1 else None
    trend = {}
    if len(Ts) >= 2:
        rng = np.random.default_rng(0)
        for k in keys:
            by = {T: np.array([r[k + "_w"] for r in runs if r["c"]["T"] == T]) for T in Ts}
            xs = np.concatenate([[T] * len(by[T]) for T in Ts])
            ys = np.concatenate([by[T] for T in Ts])
            slope = np.polyfit(xs, ys, 1)[0] * 100
            bs = []
            for _ in range(4000):
                yy = np.concatenate([rng.choice(by[T], len(by[T])) for T in Ts])
                bs.append(np.polyfit(xs, yy, 1)[0] * 100)
            trend[k] = {"slope_per_100K": round(float(slope), 4), "p2.5": round(float(np.percentile(bs, 2.5)), 4),
                        "p97.5": round(float(np.percentile(bs, 97.5)), 4)}
    res = {"window_ps": [a.twin - 10, a.twin], "by_T": summ, "trend_vs_T": trend}
    (out / "dissolution_summary.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))
    # figure
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": "#666666", "axes.labelcolor": "#191919", "xtick.color": "#666666",
                         "ytick.color": "#666666", "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.6})
    tg = np.linspace(0, a.twin, 161)
    fig, axs = plt.subplots(1, 3, figsize=(13, 3.8), sharex=True)
    for ax, key, lab in ((axs[0], "f_in05", "Fraction of the 20 C inside the Fe\n(more than 0.5 Å below the surface hull)"),
                         (axs[1], "f_cn6", "Fraction with 6 or more Fe neighbors\n(octahedral-like sites)"),
                         (axs[2], "depth", "Mean depth of the C below the hull (Å)\n(negative = inside)")):
        ends = []
        for T in Ts:
            rs = [r for r in runs if r["c"]["T"] == T]
            ys = np.array([np.interp(tg, r["t"], r[key]) for r in rs])
            # 2 ps running mean: single frames flicker as C crosses the hull in hollow sites
            kern = np.ones(9) / 9
            ys = np.array([np.convolve(y, kern, mode="same") for y in ys])
            m = ys.mean(axis=0)
            s = ys.std(axis=0, ddof=1) if len(ys) > 1 else np.zeros_like(m)
            col = tcolor(T, Ts)
            ax.fill_between(tg[4:-4], (m - s)[4:-4], (m + s)[4:-4], color=col, alpha=0.18, linewidth=0)
            ax.plot(tg[4:-4], m[4:-4], color=col, lw=2, label=f"{T} K, n = {len(rs)}")
            ends.append([float(m[-5]), T])
        # direct labels at the line ends, nudged apart so they do not overlap
        lo, hi = ax.get_ylim()
        ends.sort()
        for i in range(1, len(ends)):
            ends[i][0] = max(ends[i][0], ends[i - 1][0] + 0.08 * (hi - lo))
        for y, T in ends:
            ax.annotate(f"{T} K", (tg[-5], y), xytext=(4, 0), textcoords="offset points", va="center",
                        fontsize=9, color="#191919", annotation_clip=False)
        ax.set_title(lab, loc="left", fontsize=9.5, color="#191919")
        ax.set_xlabel("time (ps)")
        ax.margins(x=0.12)
    h, lb = axs[0].get_legend_handles_labels()
    fig.legend(h, lb, frameon=False, fontsize=9, loc="upper left", ncol=len(lb), bbox_to_anchor=(0.01, 0.95))
    fig.suptitle("ReaxFF (Islam 2016): 20 bare C adatoms on Fe65, mean ± 1 SD over seeds (2 ps running mean). "
                 "Simulation only: trends, not rates (README, section 3).",
                 fontsize=9.5, x=0.01, ha="left", color="#191919")
    fig.tight_layout(rect=(0, 0, 1, 0.89))
    fig.savefig(out / "fig_dissolution_T.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
