#!/usr/bin/env python3
"""Summarize the runner-scale ReaxFF runs (run 8): replica means and spreads, Arrhenius slopes with
bootstrap intervals over seeds, and figures. Reads out/<tag>/{done.json,metrics.json,timeseries.csv}.

Every run is compared on the same window, 0 to TWIN = 60 ps after the gas is released (the first wave
ran 100 ps, the rest 60 ps). Counts "at 60 ps" are means over 55 to 60 ps (21 frames), which smooths
single-frame noise. Rates per run:
  uptake_10ps   carbon atoms bound to the particle at 9 to 11 ps, divided by 10 ps (adsorption of C2H4)
  ch_scission   C-H bonds broken by 55 to 60 ps (initial minus window mean), divided by 57.5 ps
  dissolution   carbon atoms dissolved in the particle at 55 to 60 ps, divided by 57.5 ps
  h2_release    H2 molecules formed by 55 to 60 ps (window mean minus initial), divided by 57.5 ps
Intensive measures for the particle-size comparison (both sizes have about 15 to 16 A^2 of particle
surface per C2H4 molecule, so fractions are comparable): fraction of the carbon bound, fraction of the
C-H bonds broken, fraction of the bound carbon with no H or C neighbor, and uptake per nm^2.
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
TWIN, AVG = 60.0, 5.0  # ps: common window end and averaging width
BASE_SETS = ("A", "P1")  # temperature series: runner set A, ORC set P1


def tcolor(T, Ts):
    """Validated categorical slots for the runner's three temperatures; a one-hue ramp otherwise."""
    if set(Ts) <= set(COL):
        return COL[T]
    import matplotlib.cm as cm
    Ts = sorted(Ts)
    return cm.Blues(0.4 + 0.55 * Ts.index(T) / max(len(Ts) - 1, 1))
WKEYS = ["C_bound", "C_dissolved", "C_in_clusters_ge3", "C_bound_bare", "n_CH_bonds", "H2_molecules", "H_on_Fe",
         "C_gas", "sp_C2H4", "Rg_Fe_A"]


def around(t, y, t0, t1):
    m = (t >= t0 - 1e-6) & (t <= t1 + 1e-6)
    return float(np.mean(y[m])) if m.any() else float("nan")


def load():
    runs = []
    for d in sorted(OUT.iterdir()):
        if not (d / "done.json").exists() or not (d / "metrics.json").exists():
            continue
        c = json.loads((d / "done.json").read_text())
        if c.get("placeholder") or c.get("set") in ("D", "P4"):  # D and P4: summarize_dissolution.py
            continue
        m = json.loads((d / "metrics.json").read_text())
        ts = list(csv.DictReader(open(d / "timeseries.csv")))
        t = np.array([float(r["t_ps"]) for r in ts])
        get = lambda k: np.array([float(r.get(k, 0) or 0) for r in ts])  # noqa: E731
        if t[-1] < TWIN - 0.01:
            print(f"{c['tag']}: ends at {t[-1]} ps, before the {TWIN} ps window; left out")
            continue
        tm = TWIN - AVG / 2
        w = {k: around(t, get(k), TWIN - AVG, TWIN) for k in WKEYS}
        n_c, ch0, h20 = m["n_C_total"], get("n_CH_bonds")[0], get("H2_molecules")[0]
        area_nm2 = 4 * np.pi * (c["radius"] / 10.0) ** 2
        rates = {"uptake_10ps": around(t, get("C_bound"), 9.0, 11.0) / 10.0,
                 "ch_scission": (ch0 - w["n_CH_bonds"]) / tm,
                 "full_dehydrogenation": w["C_bound_bare"] / tm,
                 "dissolution": w["C_dissolved"] / tm,
                 "h2_release": (w["H2_molecules"] - h20) / tm}
        frac = {"f_C_bound": w["C_bound"] / n_c, "f_CH_broken": (ch0 - w["n_CH_bonds"]) / ch0,
                "f_bound_C_bare": w["C_bound_bare"] / max(w["C_bound"], 1e-9),
                "f_C_dissolved": w["C_dissolved"] / n_c,
                "uptake_per_nm2_ps": rates["uptake_10ps"] / area_nm2}
        variant = "base" if c["set"] in BASE_SETS else c["tag"].split("_T")[0].split("_", 1)[1]
        runs.append({"c": c, "m": m, "t": t, "ts": {k: get(k) for k in ts[0].keys()}, "rates": rates, "w": w,
                     "frac": frac, "variant": variant})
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


def arrhenius_diff(runs, k1, k2, nboot=4000, seed=0):
    """Ea(k1) - Ea(k2) with the same seeds resampled for both rates (they come from the same runs)."""
    by_t = {}
    for r in runs:
        if r["rates"][k1] > 0 and r["rates"][k2] > 0:
            by_t.setdefault(r["c"]["T"], []).append((r["rates"][k1], r["rates"][k2]))
    Ts = sorted(by_t)
    if len(Ts) < 2:
        return None
    def fit(pairs_by_t):
        x = np.concatenate([[1 / (KB * T)] * len(v) for T, v in pairs_by_t])
        y = np.log(np.concatenate([v for _, v in pairs_by_t]))
        return -np.polyfit(x, y[:, 0], 1)[0] + np.polyfit(x, y[:, 1], 1)[0]
    d0 = fit([(T, np.array(by_t[T])) for T in Ts])
    rng = np.random.default_rng(seed)
    bs = []
    for _ in range(nboot):
        res = []
        for T in Ts:
            v = np.array(by_t[T])
            res.append((T, v[rng.integers(0, len(v), len(v))]))
        bs.append(fit(res))
    bs = np.array(bs)
    return {"rates": [k1, k2], "dEa_eV": float(d0), "p2.5_eV": float(np.percentile(bs, 2.5)),
            "p97.5_eV": float(np.percentile(bs, 97.5)), "n_per_T": {int(T): len(by_t[T]) for T in Ts}}


def mean_band(runs, key, tgrid):
    ys = np.array([np.interp(tgrid, r["t"], r["ts"][key]) for r in runs])
    return ys.mean(axis=0), ys.std(axis=0, ddof=1) if len(ys) > 1 else np.zeros_like(tgrid), len(ys)


def main():
    global OUT, TWIN
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(OUT), help="folder with one subfolder per run (default: out/ here)")
    ap.add_argument("--twin", type=float, default=TWIN, help="end of the common window, ps (60 on the runner, "
                    "1000 for the ORC runs)")
    args = ap.parse_args()
    OUT = Path(args.out)
    TWIN = args.twin
    runs = load()
    if not runs:
        print("no finished runs")
        return
    # per-run table (window values are means over the last AVG ps of the window, 55 to 60 ps by default)
    wl = f"{TWIN - AVG:g}_{TWIN:g}ps"
    keys_m = ["T_Fe_mean_K", "T_gas_mean_K", "lindemann_50_60ps", "lindemann_last10ps", "t_first_dissolved_ps", "t_end_ps"]
    with open(OUT / "summary_runs.csv", "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["tag", "set", "variant", "T_K", "seed", "radius_A", "production_ps", "wall_min"] + keys_m
                    + [f"{k}_{wl}" for k in WKEYS] + list(runs[0]["rates"]) + list(runs[0]["frac"]))
        for r in runs:
            m = r["m"]
            wr.writerow([r["c"]["tag"], r["c"]["set"], r["variant"], r["c"]["T"], r["c"]["seed"], r["c"]["radius"],
                         r["c"]["ps"], round(r["c"]["wall_s"] / 60, 1)]
                        + [round(m[k], 4) if isinstance(m.get(k), float) else m.get(k) for k in keys_m]
                        + [round(r["w"][k], 3) for k in WKEYS] + [round(v, 5) for v in r["rates"].values()]
                        + [round(v, 4) for v in r["frac"].values()])
    # by condition: mean, SD and standard error over seeds
    groups = {}
    for r in runs:
        groups.setdefault((r["c"]["set"], r["variant"], r["c"]["T"]), []).append(r)
    summ = []
    for (st, var, T), rs in sorted(groups.items()):
        row = {"set": st, "variant": var, "T_K": T, "n_seeds": len(rs)}
        vals = {**{f"{k}_{wl}": [r["w"][k] for r in rs] for k in WKEYS},
                **{k: [r["rates"][k] for r in rs] for k in rs[0]["rates"]},
                **{k: [r["frac"][k] for r in rs] for k in rs[0]["frac"]},
                "lindemann_50_60ps": [r["m"].get("lindemann_50_60ps") or np.nan for r in rs],
                "T_Fe_mean_K": [r["m"]["T_Fe_mean_K"] for r in rs]}
        for k, v in vals.items():
            v = np.array(v, float)
            row[f"{k}_mean"] = round(float(np.nanmean(v)), 4)
            row[f"{k}_sd"] = round(float(np.nanstd(v, ddof=1)), 4) if len(v) > 1 else None
            row[f"{k}_sem"] = round(float(np.nanstd(v, ddof=1) / np.sqrt(len(v))), 4) if len(v) > 1 else None
        summ.append(row)
    with open(OUT / "summary_conditions.csv", "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(summ[0].keys()))
        wr.writeheader()
        wr.writerows(summ)
    base = [r for r in runs if r["c"]["set"] in BASE_SETS]
    arr = {k: arrhenius(base, k) for k in base[0]["rates"]} if base else {}
    if base:
        dd = arrhenius_diff(base, "full_dehydrogenation", "ch_scission")
        (OUT / "arrhenius_diff.json").write_text(json.dumps(dd, indent=1) + "\n")
    (OUT / "arrhenius.json").write_text(json.dumps(arr, indent=1) + "\n")
    print(json.dumps(arr, indent=1))
    for row in summ:
        print({k: v for k, v in row.items() if k.endswith("_mean") or k in ("set", "variant", "T_K", "n_seeds")})
    plot(runs, base, arr)


def plot(runs, base, arr):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MaxNLocator
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.edgecolor": "#666666", "axes.labelcolor": "#191919", "xtick.color": "#666666",
                         "ytick.color": "#666666", "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.6})
    tmax = TWIN
    tg = np.linspace(0, tmax, 241)
    panels = [("C_bound", "C atoms bound to the particle (of 56)"), ("n_CH_bonds", "C-H bonds remaining (of 112)"),
              ("C_bound_bare", "Bound C atoms with no H left"), ("H_on_Fe", "H atoms on the Fe (not bonded to C or H)")]
    fig, axs = plt.subplots(2, 2, figsize=(10, 7), sharex=True)
    for ax, (k, lab) in zip(axs.flat, panels):
        Ts = sorted({r["c"]["T"] for r in base})
        ends = []
        for T in Ts:
            rs = [r for r in base if r["c"]["T"] == T]
            m, s, n = mean_band(rs, k, tg)
            ax.fill_between(tg, m - s, m + s, color=tcolor(T, Ts), alpha=0.18, linewidth=0)
            ax.plot(tg, m, color=tcolor(T, Ts), lw=2, label=f"{T} K ({T - 273} °C), n = {n}")
            ends.append([float(np.mean(m[-5:])), T])
        # direct labels at the line ends, nudged apart so they do not overlap
        lo, hi = ax.get_ylim()
        gap = 0.07 * (hi - lo)
        ends.sort()
        for i in range(1, len(ends)):
            ends[i][0] = max(ends[i][0], ends[i - 1][0] + gap)
        for y, T in ends:
            ax.annotate(f"{T} K", (tg[-1], y), xytext=(4, 0), textcoords="offset points", va="center",
                        color="#191919", fontsize=9, annotation_clip=False)
        ax.set_title(lab, loc="left", fontsize=10, color="#191919")
        ax.yaxis.set_major_locator(MaxNLocator(integer=True))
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
    # rates with runs left out (zero or negative) are biased, so they stay in the table only
    keys = [k for k in ("uptake_10ps", "ch_scission", "full_dehydrogenation", "dissolution")
            if arr.get(k) and not arr[k].get("n_zero_rate_runs_dropped")]
    if keys:
        fig, axs = plt.subplots(1, len(keys), figsize=(3.3 * len(keys), 3.4))
        axs = np.atleast_1d(axs)
        names = {"ch_scission": "C-H bonds broken per ps", "dissolution": "C dissolved per ps",
                 "h2_release": "H2 formed per ps", "uptake_10ps": "C bound per ps (first 10 ps)",
                 "full_dehydrogenation": "Bound C with no H left, per ps"}
        for ax, k in zip(axs, keys):
            for r in base:
                v = r["rates"][k]
                if v > 0:
                    ax.plot(1000 / r["c"]["T"], v, "o", ms=6, color=tcolor(r["c"]["T"], sorted({q["c"]["T"] for q in base})),
                            mec="white", mew=1)
            a = arr[k]
            Tb = [r["c"]["T"] for r in base]
            xs = np.linspace(1000 / max(Tb), 1000 / min(Tb), 20)
            Ts = 1000 / xs
            vals = [r["rates"][k] for r in base if r["rates"][k] > 0]
            x0 = np.mean([1 / (KB * r["c"]["T"]) for r in base if r["rates"][k] > 0])
            y0 = np.mean(np.log(vals))
            ax.plot(xs, np.exp(y0 - a["Ea_eV"] * (1 / (KB * Ts) - x0)), color="#666666", lw=1.5)
            ax.set_yscale("log")
            from matplotlib.ticker import FixedLocator, FormatStrFormatter, MaxNLocator, NullLocator
            lo, hi = ax.get_ylim()
            ticks = [t for t in MaxNLocator(nbins=5).tick_values(lo, hi) if lo <= t <= hi and t > 0]
            ax.yaxis.set_major_locator(FixedLocator(ticks))
            ax.yaxis.set_minor_locator(NullLocator())
            ax.yaxis.set_major_formatter(FormatStrFormatter("%g"))
            ax.set_ylabel("per ps (log scale)", fontsize=9)
            ax.set_title(f"{names[k]}\nEa = {a['Ea_eV']:.2f} eV (68 %: {a['Ea_p16_eV']:.2f} to {a['Ea_p84_eV']:.2f})",
                         loc="left", fontsize=9, color="#191919", pad=16)
            ax.set_xlabel("1000 / T (1/K)")
            ax.margins(x=0.08)
            top = ax.secondary_xaxis("top", functions=(lambda x: 1000 / np.maximum(x, 1e-9),
                                                       lambda t: 1000 / np.maximum(t, 1e-9)))
            top.set_xticks(sorted(set(Tb)))
            top.set_xticklabels([f"{t} K" for t in sorted(set(Tb))], fontsize=8, color="#666666")
            top.tick_params(length=2)
        fig.tight_layout()
        fig.savefig(OUT / "fig_arrhenius.png", dpi=150)
        plt.close(fig)
    # conditions at the variants' temperature (1073 K on the runner, 1023 K on ORC): intensive measures
    others = [r for r in runs if r["variant"] != "base"]
    Tv = max({r["c"]["T"] for r in others}, key=lambda T: sum(r["c"]["T"] == T for r in others)) if others else None
    var_runs = [r for r in runs if r["c"]["T"] == Tv]
    order = ["base", "noH2", "H2x0", "H2x3", "C2H4x0.5", "C2H4x2", "R7.5", "R9.5"]
    variants = [v for v in order if any(r["variant"] == v for r in var_runs)]
    variants += sorted({r["variant"] for r in var_runs} - set(variants))
    if len(variants) > 1:
        mets = [("uptake_per_nm2_ps", "C bound per nm² per ps\n(first 10 ps)"),
                ("f_C_bound", f"Fraction of the carbon bound\n({TWIN - AVG:g} to {TWIN:g} ps)"),
                ("f_CH_broken", f"Fraction of C-H bonds broken\n({TWIN - AVG:g} to {TWIN:g} ps)"),
                ("f_bound_C_bare", f"Fraction of bound C with no H\n({TWIN - AVG:g} to {TWIN:g} ps)")]
        fig, axs = plt.subplots(1, len(mets), figsize=(max(12, 1.6 * len(variants) * len(mets) / 2), 3.6))
        names = {"base": "Fe65\nbase", "noH2": "Fe65\nno H2", "H2x0": "Fe65\nno H2", "H2x3": "Fe65\n3x H2",
                 "C2H4x0.5": "Fe65\n0.5x C2H4", "C2H4x2": "Fe65\n2x C2H4", "R7.5": "Fe169\n(R 7.5 Å)",
                 "R9.5": "Fe331\n(R 9.5 Å)"}
        for ax, (k, lab) in zip(axs, mets):
            for i, v in enumerate(variants):
                vals = [r["frac"][k] for r in var_runs if r["variant"] == v]
                ax.plot([i] * len(vals), vals, "o", ms=7, color=VCOL[0], mec="white", mew=1, zorder=3)
                ax.plot([i - 0.22, i + 0.22], [np.mean(vals)] * 2, color="#191919", lw=2, zorder=2)
                if len(vals) > 1:
                    sd = np.std(vals, ddof=1)
                    ax.plot([i + 0.3] * 2, [np.mean(vals) - sd, np.mean(vals) + sd], color="#666666", lw=1.5)
            ax.set_xticks(range(len(variants)))
            ax.set_xticklabels([names.get(v, v) + f"\nn = {sum(r['variant'] == v for r in var_runs)}" for v in variants],
                               fontsize=8.5)
            ax.set_title(lab, loc="left", fontsize=9.5, color="#191919")
            ax.margins(x=0.15)
        what = "particle size" if all(v.startswith("R") or v == "base" for v in variants) else "gas and particle size"
        fig.suptitle(f"{Tv} K: {what} (dots: seeds; black bars: means; gray lines: ±1 SD). Both sizes have about "
                     "15 to 16 Å² of particle surface per C2H4, so fractions compare directly.",
                     fontsize=9.5, x=0.01, ha="left", color="#191919")
        fig.tight_layout(rect=(0, 0, 1, 0.92))
        fig.savefig(OUT / f"fig_conditions_{Tv}K.png", dpi=150)
        plt.close(fig)


if __name__ == "__main__":
    main()
