#!/usr/bin/env python3
"""Summarize the runner-scale ReaxFF runs (run 8): replica means and spreads, Arrhenius slopes with
bootstrap intervals over seeds, and figures. Reads out/<tag>/{done.json,metrics.json,timeseries.csv}.

Rates (per run, all net counts over the production time t_end):
  uptake_10ps   carbon atoms bound to the particle after 10 ps, per ps (adsorption of C2H4)
  ch_scission   C-H bonds broken (initial minus final C-H bond count), per ps
  dissolution   carbon atoms dissolved in the particle at t_end, per ps
  h2_release    H2 molecules formed (final minus initial), per ps
The gas is about 100 bar of C2H4 (build_system.py), so only the temperature dependence (the slope),
not the absolute rate, can be compared with experiment (literature/survey.md, section 4).

    python summarize.py
"""
import csv
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
KB = 8.617333e-5  # eV/K
COL = {973: "#257de0", 1073: "#f47230", 1173: "#00b894"}  # validated categorical slots 1-3 (dataviz)
VCOL = ["#257de0", "#f47230", "#00b894", "#f2a600"]


def load():
    runs = []
    for d in sorted(OUT.iterdir()):
        if not (d / "done.json").exists() or not (d / "metrics.json").exists():
            continue
        c = json.loads((d / "done.json").read_text())
        m = json.loads((d / "metrics.json").read_text())
        ts = list(csv.DictReader(open(d / "timeseries.csv")))
        t = np.array([float(r["t_ps"]) for r in ts])
        get = lambda k: np.array([float(r.get(k, 0) or 0) for r in ts])  # noqa: E731
        tend = m["t_end_ps"]
        i10 = int(np.argmin(abs(t - 10.0)))
        rates = {"uptake_10ps": get("C_bound")[i10] / t[i10],
                 "ch_scission": (m["CH_bonds_t0"] - m["CH_bonds_end"]) / tend,
                 "dissolution": m["C_dissolved_end"] / tend,
                 "h2_release": (m["H2_end"] - m["H2_t0"]) / tend}
        variant = c["tag"].split("_T")[0] if c["set"] != "A" else "base"
        if c["set"] == "A":
            variant = "base"
        runs.append({"c": c, "m": m, "t": t, "ts": {k: get(k) for k in ts[0].keys()}, "rates": rates,
                     "variant": variant.replace("B_", "").replace("C_", "")})
    return runs


def arrhenius(runs, key, nboot=4000, seed=0):
    by_t = {}
    for r in runs:
        v = r["rates"][key]
        if v > 0:
            by_t.setdefault(r["c"]["T"], []).append(v)
    Ts = sorted(by_t)
    if len(Ts) < 2:
        return None
    x = np.concatenate([[1 / (KB * T)] * len(by_t[T]) for T in Ts])
    y = np.log(np.concatenate([by_t[T] for T in Ts]))
    slope = np.polyfit(x, y, 1)[0]
    rng = np.random.default_rng(seed)
    bs = []
    for _ in range(nboot):
        xx, yy = [], []
        for T in Ts:
            v = np.array(by_t[T])
            s = rng.choice(v, size=len(v), replace=True)
            xx += [1 / (KB * T)] * len(s)
            yy += list(np.log(s))
        if len(set(xx)) > 1:
            bs.append(np.polyfit(xx, yy, 1)[0])
    bs = -np.array(bs)
    return {"Ea_eV": float(-slope), "Ea_p16_eV": float(np.percentile(bs, 16)), "Ea_p84_eV": float(np.percentile(bs, 84)),
            "Ea_p2.5_eV": float(np.percentile(bs, 2.5)), "Ea_p97.5_eV": float(np.percentile(bs, 97.5)),
            "n_per_T": {int(T): len(by_t[T]) for T in Ts}, "n_zero_rate_runs_dropped":
            sum(1 for r in runs if r["rates"][key] <= 0)}


def mean_band(runs, key, tgrid):
    ys = np.array([np.interp(tgrid, r["t"], r["ts"][key]) for r in runs])
    return ys.mean(axis=0), ys.std(axis=0, ddof=1) if len(ys) > 1 else np.zeros_like(tgrid), len(ys)


def main():
    runs = load()
    if not runs:
        print("no finished runs")
        return
    # per-run table
    keys_m = ["T_Fe_mean_K", "T_gas_mean_K", "C_bound_end", "C_dissolved_end", "C_in_clusters_ge3_end", "CH_broken_end",
              "H2_t0", "H2_end", "H_on_Fe_end", "spec_C_on_particle_end", "spec_H_on_particle_end", "lindemann_last10ps",
              "Rg_Fe_t0_A", "Rg_Fe_end_A", "t_first_dissolved_ps", "t_end_ps"]
    with open(OUT / "summary_runs.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["tag", "set", "variant", "T_K", "seed", "wall_min"] + keys_m + list(runs[0]["rates"]))
        for r in runs:
            w.writerow([r["c"]["tag"], r["c"]["set"], r["variant"], r["c"]["T"], r["c"]["seed"],
                        round(r["c"]["wall_s"] / 60, 1)] + [r["m"].get(k) for k in keys_m]
                       + [round(v, 5) for v in r["rates"].values()])
    # by condition
    groups = {}
    for r in runs:
        groups.setdefault((r["c"]["set"], r["variant"], r["c"]["T"]), []).append(r)
    summ = []
    for (st, var, T), rs in sorted(groups.items()):
        row = {"set": st, "variant": var, "T_K": T, "n_seeds": len(rs)}
        for k in ["C_bound_end", "C_dissolved_end", "C_in_clusters_ge3_end", "CH_broken_end", "H_on_Fe_end",
                  "lindemann_last10ps", "T_Fe_mean_K"]:
            v = np.array([r["m"][k] for r in rs], float)
            row[f"{k}_mean"] = round(float(v.mean()), 3)
            row[f"{k}_sd"] = round(float(v.std(ddof=1)), 3) if len(v) > 1 else None
        hc = np.array([(r["m"]["spec_H_on_particle_end"] or 0) / max(r["m"]["spec_C_on_particle_end"] or 1, 1) for r in rs])
        row["H_over_C_on_particle_end_mean"] = round(float(hc.mean()), 3)
        row["H2_formed_mean"] = round(float(np.mean([r["m"]["H2_end"] - r["m"]["H2_t0"] for r in rs])), 3)
        summ.append(row)
    with open(OUT / "summary_conditions.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(summ[0].keys()))
        w.writeheader()
        w.writerows(summ)
    base = [r for r in runs if r["c"]["set"] == "A"]
    arr = {k: arrhenius(base, k) for k in base[0]["rates"]} if base else {}
    (OUT / "arrhenius.json").write_text(json.dumps(arr, indent=1) + "\n")
    print(json.dumps(arr, indent=1))
    for row in summ:
        print(row)
    plot(runs, base, arr)


def plot(runs, base, arr):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": "#666666", "axes.labelcolor": "#191919", "xtick.color": "#666666",
                         "ytick.color": "#666666", "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.6})
    tmax = min(r["t"][-1] for r in base) if base else 100
    tg = np.linspace(0, tmax, 201)
    panels = [("C_bound", "C atoms bound to the particle"), ("C_dissolved", "C atoms dissolved in the particle"),
              ("n_CH_bonds", "C-H bonds remaining"), ("H2_molecules", "H2 molecules in the gas")]
    fig, axs = plt.subplots(2, 2, figsize=(10, 7), sharex=True)
    for ax, (k, lab) in zip(axs.flat, panels):
        for T in sorted({r["c"]["T"] for r in base}):
            rs = [r for r in base if r["c"]["T"] == T]
            m, s, n = mean_band(rs, k, tg)
            ax.fill_between(tg, m - s, m + s, color=COL[T], alpha=0.18, linewidth=0)
            ax.plot(tg, m, color=COL[T], lw=2, label=f"{T} K ({T - 273} °C), n = {n}")
            ax.annotate(f"{T} K", (tg[-1], m[-1]), xytext=(4, 0), textcoords="offset points", va="center",
                        color="#191919", fontsize=9)
        ax.set_title(lab, loc="left", fontsize=10, color="#191919")
        ax.margins(x=0.08)
    for ax in axs[1]:
        ax.set_xlabel("time after the gas is released (ps)")
    axs[0, 0].legend(frameon=False, fontsize=9, loc="lower right")
    fig.suptitle("ReaxFF (Islam et al. 2016 C/H/Fe): Fe65 particle in 28 C2H4 + 20 H2 (about 100 bar), "
                 "mean ± 1 SD over seeds", fontsize=10, x=0.01, ha="left", color="#191919")
    fig.text(0.01, 0.005, "Simulation only; rates are at about 100 bar, so compare slopes, not absolute rates. "
             "Data: simulation/md/runner/out/", fontsize=8, color="#666666")
    fig.tight_layout(rect=(0, 0.02, 1, 0.96))
    fig.savefig(OUT / "fig_timeseries_T.png", dpi=150)
    plt.close(fig)
    # Arrhenius panels
    keys = [k for k in ("ch_scission", "dissolution", "h2_release", "uptake_10ps") if arr.get(k)]
    if keys:
        fig, axs = plt.subplots(1, len(keys), figsize=(3.3 * len(keys), 3.4))
        axs = np.atleast_1d(axs)
        names = {"ch_scission": "C-H bonds broken per ps", "dissolution": "C dissolved per ps",
                 "h2_release": "H2 formed per ps", "uptake_10ps": "C bound per ps (first 10 ps)"}
        for ax, k in zip(axs, keys):
            for r in base:
                v = r["rates"][k]
                if v > 0:
                    ax.plot(1000 / r["c"]["T"], v, "o", ms=6, color=COL[r["c"]["T"]], mec="white", mew=1)
            a = arr[k]
            xs = np.linspace(1000 / 1173, 1000 / 973, 20)
            Ts = 1000 / xs
            vals = [r["rates"][k] for r in base if r["rates"][k] > 0]
            x0 = np.mean([1 / (KB * r["c"]["T"]) for r in base if r["rates"][k] > 0])
            y0 = np.mean(np.log(vals))
            ax.plot(xs, np.exp(y0 - a["Ea_eV"] * (1 / (KB * Ts) - x0)), color="#666666", lw=1.5)
            ax.set_yscale("log")
            ax.set_title(f"{names[k]}\nEa = {a['Ea_eV']:.2f} eV ({a['Ea_p16_eV']:.2f} to {a['Ea_p84_eV']:.2f})",
                         loc="left", fontsize=9, color="#191919")
            ax.set_xlabel("1000 / T (1/K)")
        fig.tight_layout()
        fig.savefig(OUT / "fig_arrhenius.png", dpi=150)
        plt.close(fig)
    # conditions at 1073 K
    var_runs = [r for r in runs if r["c"]["T"] == 1073]
    variants = [v for v in ("base", "noH2", "H2x3", "R7.5") if any(r["variant"] == v for r in var_runs)]
    if len(variants) > 1:
        fig, axs = plt.subplots(1, 3, figsize=(10, 3.4))
        mets = [("C_bound_end", "C bound at 100 ps"), ("C_dissolved_end", "C dissolved at 100 ps"),
                ("CH_broken_end", "C-H bonds broken by 100 ps")]
        for ax, (k, lab) in zip(axs, mets):
            for i, v in enumerate(variants):
                vals = [r["m"][k] for r in var_runs if r["variant"] == v]
                ax.plot([i] * len(vals), vals, "o", ms=7, color=VCOL[i], mec="white", mew=1)
                ax.plot([i - 0.2, i + 0.2], [np.mean(vals)] * 2, color="#191919", lw=2)
            ax.set_xticks(range(len(variants)))
            ax.set_xticklabels({"base": "base", "noH2": "no H2", "H2x3": "3x H2", "R7.5": "Fe137\n(R 7.5 Å)"}.get(v, v)
                               for v in variants)
            ax.set_title(lab, loc="left", fontsize=10, color="#191919")
        fig.suptitle("1073 K: hydrogen and particle size (dots: seeds; bars: means)", fontsize=10, x=0.01, ha="left")
        fig.tight_layout(rect=(0, 0, 1, 0.93))
        fig.savefig(OUT / "fig_conditions_1073K.png", dpi=150)
        plt.close(fig)


if __name__ == "__main__":
    main()
