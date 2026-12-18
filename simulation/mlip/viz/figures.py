"""Figures for run 11's report: key benchmark quantities against their references, the DeepCNT-22
test-set errors, and the MD results (carbon partition under carbon supply; gas census; melting).

    ~/mlenv/mace/bin/python -I figures.py      (reads ../bench/out, ../md/out; writes ../results/*.png)
"""
import glob
import json
import sys
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
B = HERE.parent / "bench"
MD = HERE.parent / "md" / "out"
RES = HERE.parent / "results"
RES.mkdir(exist_ok=True)
sys.path.insert(0, str(B))
from compare import TARGETS, load, rel_energy_rmse  # noqa: E402
from calculators import MODELS  # noqa: E402

# Palette: the dataviz skill's validated categorical order (blue, orange, aqua, yellow, magenta; checked with
# validate_palette.js, light mode: all checks pass, contrast WARN, so lines carry direct labels and the README
# carries the numbers as tables), its text inks, hairline grid and status colors (pass/fail also by marker shape).
INK, MUTED, GRID, BASE, BAND = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#efefef"
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"]
GOOD, BAD = "#0aac23", "#dc3c3d"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": BASE, "axes.labelcolor": MUTED, "xtick.color": MUTED,
                     "ytick.color": MUTED, "text.color": INK, "axes.titlecolor": INK, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
                     "axes.axisbelow": True, "lines.linewidth": 2.0})


def key_quantities():
    keys = ["E_tet_minus_oct_bcc", "E_sol_C_oct_bcc", "E_ads_C_fe100_hollow_vs_graphene", "E_ads_H_fe110_vs_halfH2",
            "E_sol_H_tet_bcc_vs_halfH2", "Ea_c2h2_cc_fe100", "dE_f_fe3c_per_fu", "cnt_strain_C_eVA2"]
    short = {"E_tet_minus_oct_bcc": "C migration barrier in bcc Fe", "E_sol_C_oct_bcc": "C solution energy in bcc Fe (vs graphite)",
             "E_ads_C_fe100_hollow_vs_graphene": "C on Fe(100) hollow (vs graphite)", "E_ads_H_fe110_vs_halfH2": "H on Fe(110) (vs ½ H2)",
             "E_sol_H_tet_bcc_vs_halfH2": "H solution energy in bcc Fe (vs ½ H2)",
             "Ea_c2h2_cc_fe100": "C2H2* → 2 CH* barrier, Fe(100) (C-C drag)", "dE_f_fe3c_per_fu": "Fe3C formation energy",
             "cnt_strain_C_eVA2": "CNT curvature energy C (E = C/d²)"}
    vals = {m: load(m) for m in MODELS}
    models = [m for m in MODELS if any(k in vals[m] for k in keys)]
    fig, axs = plt.subplots(2, 4, figsize=(13, 6.6))
    for ax, k in zip(axs.flat, keys):
        lab, unit, tgt, unc, tol, refs, scored = TARGETS[k]
        xs, ys = [], []
        for i, m in enumerate(models):
            v = vals[m].get(k)
            if v is not None and not (isinstance(v, float) and np.isnan(v)):
                xs.append(i); ys.append(v)
        ax.axhspan(tgt - max(tol, unc), tgt + max(tol, unc), color=BAND, lw=0)
        ax.axhline(tgt, color=MUTED, lw=1)
        ok = np.array([abs(y - tgt) <= max(tol, unc) for y in ys], bool)
        xs, ys = np.array(xs), np.array(ys)
        ax.scatter(xs[ok], ys[ok], marker="o", s=36, color=GOOD, edgecolor="white", linewidth=1, zorder=3, label="within tolerance")
        ax.scatter(xs[~ok], ys[~ok], marker="X", s=44, color=BAD, edgecolor="white", linewidth=1, zorder=3, label="outside")
        ax.set_xticks(range(len(models)), models, rotation=75, fontsize=6.5, ha="right", rotation_mode="anchor")
        ax.set_title(f"{short.get(k, lab)}\n[{unit}], ref. {tgt:g} ± {max(tol, unc):g}", fontsize=8)
    fig.suptitle("Run 11: key quantities for each potential (gray band: reference ± tolerance; ● within, ✕ outside)", fontsize=10)
    fig.tight_layout()
    fig.savefig(RES / "key_quantities.png", dpi=150)
    plt.close(fig)


def dataset_bars():
    """Same structures and bootstrap as the table (compare.py): the test structures every model was run on."""
    import compare
    ids = compare.common_ids()
    rows = []
    for f in sorted((B / "out" / "dataset").glob("*.json")):
        d = json.loads(f.read_text())
        recs = [r for r in d["records"] if ids is None or r["id"] in ids]
        rows.append((d["summary"]["model"], compare.f_rmse(recs), compare.boot(recs, compare.f_rmse),
                     rel_energy_rmse(recs), compare.boot(recs, rel_energy_rmse), len(recs)))
    if not rows:
        return
    rows.sort(key=lambda r: r[1])
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2))
    y = np.arange(len(rows))
    axs[0].barh(y, [r[1] for r in rows], xerr=[2 * r[2] for r in rows], color=[SERIES[1] if r[0] == "deepcnt-22" else SERIES[0] for r in rows], height=0.7, ecolor=MUTED)
    axs[0].set_yticks(y, [r[0] for r in rows]); axs[0].invert_yaxis()
    axs[0].set_xlabel("force RMSE [eV/Å] (±2 bootstrap SD over structures)")
    axs[1].barh(y, [r[3] for r in rows], xerr=[2 * r[4] for r in rows], color=[SERIES[1] if r[0] == "deepcnt-22" else SERIES[0] for r in rows], height=0.7, ecolor=MUTED)
    axs[1].set_yticks(y, [r[0] for r in rows]); axs[1].invert_yaxis()
    axs[1].set_xlabel("energy RMSE [meV/atom], same-composition configurations\n(±2 bootstrap SD over structures)")
    fig.suptitle(f"Errors on the {rows[0][5]} DFT-labeled Fe-C configurations from CNT growth that every model was run on "
                 "(DeepCNT-22 test set, optB86b-vdW)\n"
                 "DeepCNT-22 (orange) was trained on this distribution; the others were not", fontsize=10)
    fig.tight_layout()
    fig.savefig(RES / "deepcnt22_testset_errors.png", dpi=150)
    plt.close(fig)


def nhc_runs():
    """The carbon-supply grid of the resume run: DeepCNT-22, Nose-Hoover chain (the first run's Langevin runs are
    left out: a different thermostat)."""
    out = []
    for f in sorted(MD.glob("csupply_deepcnt-22_T*_k*_s*.json")):
        d = json.loads(f.read_text())
        if d.get("thermostat") == "nhc" and len(d.get("state", [])) > 1:
            out.append((f, d))
    return out


def csupply_grid():
    """Dissolved and networked fractions against carbon added, one panel column per temperature, one line per feed
    rate (color = rate, fixed order), seeds as separate thin lines; plus the end-state table as markdown."""
    runs = nhc_runs()
    if not runs:
        return
    temps = sorted({d["T_K"] for _, d in runs})
    rates = sorted({d["k_per_ps"] for _, d in runs}, reverse=True)
    col = {k: SERIES[i % len(SERIES)] for i, k in enumerate(rates)}
    fig, axs = plt.subplots(2, len(temps), figsize=(4.4 * len(temps), 5.6), squeeze=False, sharex=True, sharey="row")
    rows_md = []
    for j, T in enumerate(temps):
        labels = []  # end labels of the seed-11 lines, spread below so they don't overlap
        for f, d in runs:
            if d["T_K"] != T:
                continue
            S = d["state"]
            nC = np.array([s["nC"] for s in S], float)
            ok = nC > 0
            dis = np.array([s["dissolved"] for s in S], float)[ok] / nC[ok]
            net = np.array([s["networked_ge5"] for s in S], float)[ok] / nC[ok]
            ls = "-" if d["seed"] == 11 else "--"
            for ax, y in ((axs[0, j], dis), (axs[1, j], net)):
                ax.plot(nC[ok], y, color=col[d["k_per_ps"]], lw=2, ls=ls)
            if d["seed"] == 11:
                labels.append([dis[-1], f"{d['k_per_ps']:g}/ps", nC[ok][-1]])
            last = S[-1]
            mid = min(S, key=lambda s: abs(s["nC"] - 30))
            onset = next((s["nC"] for s in S if s["networked_ge5"] > 0), None)
            rows_md.append((T, d["k_per_ps"], d["seed"], mid, last, onset))
        labels.sort(key=lambda lab: lab[0])
        for i in range(1, len(labels)):
            labels[i][0] = max(labels[i][0], labels[i - 1][0] + 0.06)
        for y, txt, x in labels:
            axs[0, j].annotate(txt, (x, y), xytext=(4, 0), textcoords="offset points", fontsize=7, color=INK, va="center")
        axs[0, j].set_title(f"{T:.0f} K", fontsize=9)
        axs[1, j].set_xlabel("carbon atoms added to Fe55")
    axs[0, 0].set_ylabel("fraction dissolved\n(≥4 Fe neighbors, no C)")
    axs[1, 0].set_ylabel("fraction in C networks\n(≥5 bonded C)")
    for ax in axs.flat:
        ax.set_ylim(0, 1)
    handles = [plt.Line2D([], [], color=col[k], lw=2, label=f"feed {k:g} C/ps") for k in rates]
    handles += [plt.Line2D([], [], color=MUTED, lw=2, ls="-", label="seed 11"), plt.Line2D([], [], color=MUTED, lw=2, ls="--", label="seed 12")]
    axs[0, -1].legend(handles=handles, loc="upper right", fontsize=7, frameon=False)
    fig.suptitle("DeepCNT-22, carbon fed to Fe55 (runner MD, Nose-Hoover chain): where the carbon goes as it arrives faster",
                 fontsize=9)
    fig.tight_layout()
    fig.savefig(RES / "csupply_grid.png", dpi=150)
    plt.close(fig)
    lines = ["| T (K) | feed (C/ps) | seed | C added | dissolved | surface monomer | C-C bonded | in networks ≥5 C | largest C cluster | Fe surface under networks | first network (≥5 C) at | at 30 C: dissolved / networks |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for T, k, seed, mid, last, onset in sorted(rows_md, key=lambda r: (r[0], -r[1], r[2])):
        on = f"{onset} C" if onset is not None else f"none by {last['nC']} C"
        lines.append(f"| {T:.0f} | {k:g} | {seed} | {last['nC']} | {last['dissolved']} | {last['surface_mono']} | {last['in_CC_bonds']} | "
                     f"{last['networked_ge5']} | {last['largest_C_cluster']} | {last['fe_surface_coverage_by_network']:.2f} | {on} | "
                     f"{mid['dissolved']} / {mid['networked_ge5']} of {mid['nC']} |")
    (RES / "csupply_grid.md").write_text("\n".join(lines) + "\n")


def csupply():
    files = [f for f, d in nhc_runs() if d["k_per_ps"] == 1 and d["seed"] == 11]
    if not files:
        return
    fig, axs = plt.subplots(2, len(files), figsize=(4.6 * len(files), 6.0), squeeze=False,
                            gridspec_kw={"height_ratios": [3, 1.2]}, sharex="col")
    for j, f in enumerate(files):
        ax, axc = axs[0, j], axs[1, j]
        d = json.loads(f.read_text())
        t = np.array(d["t_ps"])
        S = d["state"]
        get = lambda k: np.array([s.get(k, 0) for s in S])  # noqa: E731
        nC = get("nC"); dis = get("dissolved"); mono = get("surface_mono"); cc = get("in_CC_bonds"); net = get("networked_ge5")
        other = nC - dis - mono - cc
        ax.stackplot(t, dis, mono, cc - net, net, other, colors=[SERIES[0], SERIES[1], SERIES[2], SERIES[3], GRID],
                     labels=["dissolved (≥4 Fe neighbors, no C)", "surface monomer", "C-C bonded, small", "network ≥5 C", "other"],
                     edgecolor="white", linewidth=0.6)
        ax.set_ylabel("carbon atoms")
        ax.set_title(f"{d['model']}, {d['T_K']:.0f} K, feed {d['k_per_ps']:g} C/ps", fontsize=9)
        if j == 0:
            ax.legend(loc="upper left", fontsize=7, frameon=False)
        axc.plot(t, get("fe_surface_coverage_by_network"), color=SERIES[0], lw=2)
        axc.set_ylim(0, 1); axc.set_ylabel("Fe surface\ncovered by networks", fontsize=8)
        axc.set_xlabel("time [ps]")
    fig.suptitle("Carbon fed to Fe55: where it goes (runner MD; rates 10^5 to 10^7 times experiment, so read the trend)", fontsize=10)
    fig.align_ylabels(axs[:, 0])
    fig.tight_layout()
    fig.savefig(RES / "csupply_partition.png", dpi=150)
    plt.close(fig)


def gas():
    files = sorted(MD.glob("gas_*.json"))
    if not files:
        return
    keys = ["C2H4_intact_gas", "CH_bonds", "C_on_Fe", "C_bare", "C_dissolved", "H2_left", "H_on_Fe", "CC_bonds"]
    fig, axs = plt.subplots(2, 4, figsize=(13, 5.6), sharex=True)
    for i, f in enumerate(files):
        d = json.loads(f.read_text())
        t = np.array(d["t_ps"])
        for ax, k in zip(axs.flat, keys):
            ax.plot(t, [c[k] for c in d["census"]], color=SERIES[i % len(SERIES)], lw=2, label=f"{d['model']} {d['T_K']:.0f} K")
            ax.set_title(k.replace("_", " "), fontsize=8); ax.set_xlabel("ps")
    axs.flat[0].legend(fontsize=7, frameon=False)
    fig.suptitle("Fe particle in C2H4 + H2 (runner MD, about 500 bar so collisions happen in picoseconds)", fontsize=10)
    fig.tight_layout()
    fig.savefig(RES / "gas_census.png", dpi=150)
    plt.close(fig)


def melt():
    files = sorted(MD.glob("melt_*.json"))
    if not files:
        return
    fig, axs = plt.subplots(1, 2, figsize=(10, 4))
    for i, f in enumerate(files):
        d = json.loads(f.read_text())
        lab = f"{d['model']}, Fe55C{d['nC']}"
        axs[0].plot(d["T"], d["lindemann_Fe"], "o-", ms=5, color=SERIES[i % len(SERIES)], label=lab)
        pe = np.array(d["pe_per_atom"])
        axs[1].plot(d["T"], pe - pe[0], "o-", ms=5, color=SERIES[i % len(SERIES)], label=lab)
    axs[0].axhline(0.1, color=MUTED, lw=0.8)
    axs[0].annotate("0.1: usual melting criterion", (axs[0].get_xlim()[0], 0.1), xytext=(4, 3), textcoords="offset points",
                    fontsize=7, color=MUTED)
    axs[0].set_xlabel("T [K]"); axs[0].set_ylabel("Lindemann index (Fe)")
    axs[1].set_xlabel("T [K]"); axs[1].set_ylabel("mean potential energy per atom, from the first T [eV]")
    axs[0].axvspan(973, 1173, color=BAND, lw=0, zorder=0); axs[1].axvspan(973, 1173, color=BAND, lw=0, zorder=0)
    axs[0].legend(fontsize=7, frameon=False)
    fig.suptitle("Heating Fe55 with and without carbon (gray band: the 700 to 900 °C growth window)", fontsize=10)
    fig.tight_layout()
    fig.savefig(RES / "melting.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    for fn in (key_quantities, dataset_bars, csupply, csupply_grid, gas, melt):
        try:
            fn()
            print("ok", fn.__name__)
        except Exception as ex:
            print("failed", fn.__name__, type(ex).__name__, ex)
