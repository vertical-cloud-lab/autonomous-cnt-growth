#!/usr/bin/env python3
"""Carbon dissolution from the particle surface (run 8, set D on the runner, P4 on ORC).

20 bare C adatoms start 1 A outside an Fe65 particle (no gas): the state after full
dehydrogenation, which the C2H4 runs (set A) do not reach in 100 ps. For each temperature, the
fraction of the 20 C that is dissolved (inside the Fe convex hull by more than 0.5 A, with no C or H
neighbor; analyze.py) and the fraction in surface C chains of three or more (the start of graphitic
carbon) are averaged over seeds. Rates:
  f_diss_end    dissolved fraction over the last 5 ps of the common window (mean of 21 frames)
  k_diss        first-order rate constant from a fit of f(t) = f_inf (1 - exp(-k t)) (1/ps)
  t_first       time of the first dissolved C
The Arrhenius slope of k_diss over temperature uses a bootstrap over seeds. Bulk C diffusion in this
force field is too fast (README, section 1), so the slope is an upper bound on how easily carbon
enters a real Fe particle, not an estimate of it.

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
        runs.append({"c": c, "t": t, "f_diss": g("C_dissolved") / n_c, "f_chain": g("C_in_clusters_ge3") / n_c,
                     "f_bound": g("C_bound") / n_c, "n_c": n_c})
    return runs


def fit_k(t, f):
    """Least-squares f_inf (1 - exp(-k t)) on a grid of k (robust, no derivatives)."""
    best = (np.inf, 0.0, 0.0)
    for k in np.geomspace(1e-4, 10, 400):
        x = 1 - np.exp(-k * t)
        finf = float(np.clip((x @ f) / max(x @ x, 1e-12), 0, 1))
        r = float(np.sum((f - finf * x) ** 2))
        if r < best[0]:
            best = (r, k, finf)
    return best[1], best[2]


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
    rows = []
    for r in runs:
        m = r["t"] <= a.twin + 1e-6
        t, f = r["t"][m], r["f_diss"][m]
        k, finf = fit_k(t, f)
        end = (t >= a.twin - 5 - 1e-6)
        first = t[np.argmax(f > 0)] if (f > 0).any() else None
        r.update(k=k, finf=finf, f_end=float(f[end].mean()), chain_end=float(r["f_chain"][m][end].mean()),
                 bound_end=float(r["f_bound"][m][end].mean()), t_first=first)
        rows.append({"tag": r["c"]["tag"], "T_K": r["c"]["T"], "seed": r["c"]["seed"], "n_C": int(r["n_c"]),
                     "f_diss_end": round(r["f_end"], 4), "f_chain_ge3_end": round(r["chain_end"], 4),
                     "f_bound_end": round(r["bound_end"], 4), "k_diss_per_ps": round(k, 5), "f_inf_fit": round(finf, 3),
                     "t_first_dissolved_ps": first})
    with open(out / "dissolution_runs.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    Ts = sorted({r["c"]["T"] for r in runs})
    summ = {}
    for T in Ts:
        rs = [r for r in runs if r["c"]["T"] == T]
        v = lambda key: np.array([r[key] for r in rs], float)  # noqa: E731
        summ[int(T)] = {"n_seeds": len(rs)}
        for key in ("f_end", "chain_end", "k", "finf"):
            x = v(key)
            summ[int(T)][key + "_mean"] = round(float(x.mean()), 4)
            summ[int(T)][key + "_sd"] = round(float(x.std(ddof=1)), 4) if len(x) > 1 else None
    # Arrhenius slope of k with a bootstrap over seeds within each temperature
    arr = None
    pos = {T: [r["k"] for r in runs if r["c"]["T"] == T and r["k"] > 1.5e-4] for T in Ts}
    pos = {T: v for T, v in pos.items() if v}
    if len(pos) >= 2:
        x = np.concatenate([[1 / (KB * T)] * len(pos[T]) for T in pos])
        y = np.log(np.concatenate([pos[T] for T in pos]))
        slope = np.polyfit(x, y, 1)[0]
        rng = np.random.default_rng(0)
        bs = []
        for _ in range(4000):
            xx, yy = [], []
            for T, vals in pos.items():
                s = rng.choice(vals, size=len(vals), replace=True)
                xx += [1 / (KB * T)] * len(s)
                yy += list(np.log(s))
            bs.append(-np.polyfit(xx, yy, 1)[0])
        arr = {"Ea_eV": float(-slope), "Ea_p16_eV": float(np.percentile(bs, 16)), "Ea_p84_eV": float(np.percentile(bs, 84)),
               "Ea_p2.5_eV": float(np.percentile(bs, 2.5)), "Ea_p97.5_eV": float(np.percentile(bs, 97.5)),
               "n_per_T": {int(T): len(v) for T, v in pos.items()},
               "note": "k from f(t) = f_inf (1 - exp(-k t)); runs with k at the grid floor are dropped"}
    res = {"window_ps": a.twin, "by_T": summ, "arrhenius_k_diss": arr}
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
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.8), sharex=True)
    for ax, key, lab in ((axs[0], "f_diss", "fraction of the 20 C dissolved in the particle"),
                         (axs[1], "f_chain", "fraction in surface C chains of 3 or more")):
        for T in Ts:
            rs = [r for r in runs if r["c"]["T"] == T]
            ys = np.array([np.interp(tg, r["t"], r[key]) for r in rs])
            m = ys.mean(axis=0)
            s = ys.std(axis=0, ddof=1) if len(ys) > 1 else np.zeros_like(m)
            col = tcolor(T, Ts)
            ax.fill_between(tg, m - s, m + s, color=col, alpha=0.18, linewidth=0)
            ax.plot(tg, m, color=col, lw=2, label=f"{T} K, n = {len(rs)}")
            ax.annotate(f"{T} K", (tg[-1], m[-1]), xytext=(4, 0), textcoords="offset points", va="center",
                        fontsize=9, color="#191919")
        ax.set_title(lab, loc="left", fontsize=10, color="#191919")
        ax.set_xlabel("time (ps)")
        ax.margins(x=0.1)
    axs[0].legend(frameon=False, fontsize=9, loc="upper left")
    fig.suptitle("ReaxFF (Islam 2016): 20 bare C adatoms on Fe65, mean ± 1 SD over seeds. Bulk C diffusion is too "
                 "fast in this force field, so these are upper bounds.", fontsize=9.5, x=0.01, ha="left", color="#191919")
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(out / "fig_dissolution_T.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
