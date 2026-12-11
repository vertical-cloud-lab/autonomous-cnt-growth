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
from compare import TARGETS, load  # noqa: E402
from calculators import MODELS  # noqa: E402

INK, MUTED, GRID = "#202124", "#5f6368", "#dadce0"
ACCENT = ["#1a73e8", "#e8710a", "#188038", "#a142f4", "#d93025", "#12b5cb", "#f9ab00", "#9aa0a6"]
plt.rcParams.update({"font.size": 9, "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED,
                     "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False})


def key_quantities():
    keys = ["E_tet_minus_oct_bcc", "E_sol_C_oct_bcc", "E_ads_C_fe100_hollow_vs_graphene", "E_ads_H_fe110_vs_halfH2",
            "E_sol_H_tet_bcc_vs_halfH2", "Ea_c2h2_cc_fe100", "dE_f_fe3c_per_fu", "cnt_strain_C_eVA2"]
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
        ax.axhspan(tgt - max(tol, unc), tgt + max(tol, unc), color=GRID, alpha=0.7, lw=0)
        ax.axhline(tgt, color=INK, lw=1)
        ok = [abs(y - tgt) <= max(tol, unc) for y in ys]
        ax.scatter(xs, ys, c=[ACCENT[2] if o else ACCENT[4] for o in ok], s=28, zorder=3)
        ax.set_xticks(range(len(models)), models, rotation=75, fontsize=6.5)
        ax.set_title(f"{lab}\n[{unit}], ref. {tgt:g} ± {max(tol, unc):g}", fontsize=8)
    fig.suptitle("Run 11: key quantities for each potential (gray band = reference ± tolerance; green inside, red outside)", fontsize=10)
    fig.tight_layout()
    fig.savefig(RES / "key_quantities.png", dpi=150)
    plt.close(fig)


def dataset_bars():
    rows = []
    for f in sorted((B / "out" / "dataset").glob("*.json")):
        s = json.loads(f.read_text())["summary"]
        rows.append((s["model"], s["f_rmse_eV_A"], s["f_rmse_bs_sd"], s["e_rmse_meV_atom"], s["e_rmse_meV_atom_bs_sd"]))
    if not rows:
        return
    rows.sort(key=lambda r: r[1])
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2))
    y = np.arange(len(rows))
    axs[0].barh(y, [r[1] for r in rows], xerr=[2 * r[2] for r in rows], color=[ACCENT[1] if r[0] == "deepcnt-22" else ACCENT[0] for r in rows])
    axs[0].set_yticks(y, [r[0] for r in rows]); axs[0].invert_yaxis()
    axs[0].set_xlabel("force RMSE [eV/Å] (±2 bootstrap SD)")
    axs[1].barh(y, [r[3] for r in rows], xerr=[2 * r[4] for r in rows], color=[ACCENT[1] if r[0] == "deepcnt-22" else ACCENT[0] for r in rows])
    axs[1].set_yticks(y, [r[0] for r in rows]); axs[1].invert_yaxis()
    axs[1].set_xlabel("energy RMSE [meV/atom], after fitting Fe and C reference energies")
    fig.suptitle("Errors on 300 DFT-labeled Fe-C configurations from CNT growth (DeepCNT-22 test set, optB86b-vdW)\n"
                 "DeepCNT-22 (orange) was trained on this distribution; the others were not", fontsize=10)
    fig.tight_layout()
    fig.savefig(RES / "deepcnt22_testset_errors.png", dpi=150)
    plt.close(fig)


def csupply():
    files = sorted(MD.glob("csupply_*.json"))
    if not files:
        return
    fig, axs = plt.subplots(1, len(files), figsize=(5.2 * len(files), 4.0), squeeze=False)
    for ax, f in zip(axs[0], files):
        d = json.loads(f.read_text())
        t = np.array(d["t_ps"])
        S = d["state"]
        get = lambda k: np.array([s.get(k, 0) for s in S])  # noqa: E731
        nC = get("nC"); dis = get("dissolved"); mono = get("surface_mono"); cc = get("in_CC_bonds"); net = get("networked_ge5")
        other = nC - dis - mono - cc
        ax.stackplot(t, dis, mono, cc - net, net, other, colors=[ACCENT[1], ACCENT[0], ACCENT[3], INK, GRID],
                     labels=["dissolved (≥4 Fe, no C)", "surface monomer", "C-C bonded, small", "network ≥5 C", "other"])
        ax2 = ax.twinx()
        ax2.plot(t, get("fe_surface_coverage_by_network"), color=ACCENT[4], lw=1.5, label="Fe surface covered by networks")
        ax2.set_ylim(0, 1); ax2.set_ylabel("fraction of Fe surface atoms", color=ACCENT[4])
        ax.set_xlabel("time [ps]"); ax.set_ylabel("carbon atoms")
        ax.set_title(f"{d['model']}, {d['T_K']:.0f} K, feed {d['k_per_ps']:g} C/ps", fontsize=9)
        ax.legend(loc="upper left", fontsize=7, frameon=False)
    fig.suptitle("Carbon fed to Fe55: where it goes (runner MD; rates 10^5 to 10^7 times experiment, so read the trend)", fontsize=10)
    fig.tight_layout()
    fig.savefig(RES / "csupply_partition.png", dpi=150)
    plt.close(fig)


def gas():
    files = sorted(MD.glob("gas_*.json"))
    if not files:
        return
    keys = ["C2H4_intact_gas", "CH_bonds", "C_on_Fe", "C_bare", "C_dissolved", "H2_left", "H_on_Fe", "CC_bonds"]
    fig, axs = plt.subplots(2, 4, figsize=(13, 5.6))
    for i, f in enumerate(files):
        d = json.loads(f.read_text())
        t = np.array(d["t_ps"])
        for ax, k in zip(axs.flat, keys):
            ax.plot(t, [c[k] for c in d["census"]], color=ACCENT[i % len(ACCENT)], lw=1.3, label=f"{d['model']} {d['T_K']:.0f} K")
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
        axs[0].plot(d["T"], d["lindemann_Fe"], "o-", ms=3, color=ACCENT[i % len(ACCENT)], label=lab)
        pe = np.array(d["pe_per_atom"])
        axs[1].plot(d["T"], pe - pe[0], "o-", ms=3, color=ACCENT[i % len(ACCENT)], label=lab)
    axs[0].axhline(0.1, color=MUTED, lw=0.8, ls="--")
    axs[0].set_xlabel("T [K]"); axs[0].set_ylabel("Lindemann index (Fe)")
    axs[1].set_xlabel("T [K]"); axs[1].set_ylabel("mean potential energy per atom, from the first T [eV]")
    axs[0].axvspan(973, 1173, color=GRID, alpha=0.6, lw=0); axs[1].axvspan(973, 1173, color=GRID, alpha=0.6, lw=0)
    axs[0].legend(fontsize=7, frameon=False)
    fig.suptitle("Heating Fe55 with and without carbon (gray band: the 700 to 900 °C growth window)", fontsize=10)
    fig.tight_layout()
    fig.savefig(RES / "melting.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    for fn in (key_quantities, dataset_bars, csupply, gas, melt):
        try:
            fn()
            print("ok", fn.__name__)
        except Exception as ex:
            print("failed", fn.__name__, type(ex).__name__, ex)
