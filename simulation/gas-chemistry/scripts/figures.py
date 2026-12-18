"""Figures for the gas-chemistry results (all labeled "simulation"; the numbers behind each are the CSV/JSON
files in out/). Reads only committed outputs, so it reruns in seconds.

    python simulation/gas-chemistry/scripts/figures.py
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import geometry as G
import style

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUTD = ROOT / "out"
REPO = ROOT.parent.parent
FIG = OUTD / "figures"
VD = ROOT / "literature" / "validation_data"


def _save(fig, name):
    FIG.mkdir(parents=True, exist_ok=True)
    style.stamp(fig)
    fig.savefig(FIG / name, dpi=150)
    plt.close(fig)
    print("wrote", FIG / name)


# ------------------------------------------------------------------------------------------- 1 parity
def fig_validation():
    sets = [("V1b", "profile, tau 0.5 s in zone", "Norinaga 2008, pure C2H4, 8 kPa"),
            ("V2", "ramp 15 mm, wall +0 C", "Plata 2009, C2H4/H2, 4 mm preheater"),
            ("V3", None, "Nessim 2009, C2H4/H2/Ar, 710-770 C"),
            ("V4", None, "Nakashio 1972, C2H4 in H2, 900-1100 C")]
    data = {k: json.loads((OUTD / "validation" / f"{k}.json").read_text()) for k, _, _ in sets}
    mechs = ["creck", "aramco3", "abf", "gri30", "norinaga"]
    fig, axs = plt.subplots(1, 5, figsize=(18.5, 4.4), sharex=True, sharey=True)
    fig.subplots_adjust(left=0.05, right=0.99, top=0.80, bottom=0.14, wspace=0.08)
    for ax, mech in zip(axs, mechs):
        lim = (1e-7, 1.0)
        xx = np.array(lim)
        ax.fill_between(xx, xx / 10, xx * 10, color=style.GRID, lw=0, zorder=0)
        ax.fill_between(xx, xx / 2, xx * 2, color="#d6d6d6", lw=0, zorder=0)
        ax.plot(xx, xx, color=style.AXIS, lw=1)
        meds = []
        for i, (k, var, lab) in enumerate(sets):
            pts = [p for p in data[k]["points"] if p["mech"] == mech and p["log10_ratio"] is not None
                   and (var is None or p["variant"] == var)
                   and (k != "V4" or ("L 60 cm" in p["variant"] and "Run 31 scaled" not in p["variant"]))]
            if not pts:
                continue
            x = [p["measured"] for p in pts]
            y = [p["model"] for p in pts]
            ax.scatter(x, y, s=22, color=style.C[i], edgecolor="white", linewidth=0.6, zorder=3,
                       label=lab if mech == "creck" else None)
            # the README table's score: per species the median |log10|, then the median over species
            sm = data[k]["summary"][mech]
            if k == "V2":
                meds.append("V2 not scored (see README)")
            elif k == "V3":
                meds.append(f"V3 {sm['zones 15 cm']['_all']['median_abs_log10']:.2f} / "
                            f"{sm['zones 30 cm']['_all']['median_abs_log10']:.2f} (15 / 30 cm)")
            elif k == "V4":
                v4 = [x["_all"]["median_abs_log10"] for v, x in sm.items() if "L 60 cm" in v]
                meds.append(f"V4 {min(v4):.2f} to {max(v4):.2f}")
            else:
                meds.append(f"{k} {sm[var]['_all']['median_abs_log10']:.2f}")
        ax.set_xscale("log"); ax.set_yscale("log")
        ax.set_xlim(*lim); ax.set_ylim(*lim)
        ax.set_title(style.MECH_NAME[mech], loc="left")
        ax.text(0.03, 0.97, "median over species of each species'\nmedian |log10(model/measured)|\n" + "\n".join(meds),
                transform=ax.transAxes,
                va="top", fontsize=8.5, color=style.INK2)
        ax.set_xlabel("measured mole fraction")
    axs[0].set_ylabel("model mole fraction")
    axs[0].text(2e-7, 1.2e-6 * 2, "x2", color=style.INK2, fontsize=8)
    fig.legend(loc="upper left", bbox_to_anchor=(0.05, 0.93), ncol=4, fontsize=9)
    fig.suptitle("Ethylene pyrolysis mechanisms against published product measurements (bands: x2 and x10)",
                 x=0.05, ha="left", y=0.995, fontsize=12)
    _save(fig, "validation_parity.png")


# ------------------------------------------------------------------------------------------- 2 dose
def fig_dose():
    res = json.loads((OUTD / "dose" / "dose_sweep.json").read_text())["results"]
    tg = {}
    with open(VD / "plata2009_thesis_effluent.csv") as f:
        for r in csv.DictReader(ln for ln in f if not ln.startswith("#")):
            if r["condition_id"] in ("F3_1.75A", "F3_2.00A"):
                tg.setdefault(r["species"], []).append(float(r["value_atm"]))
    names = {"CH4": "methane", "C4H4": "1-buten-3-yne", "C6H6": "benzene", "propyne": "propyne",
             "C4H6": "1,3-butadiene", "C2H2": None}
    sp = ["CH4", "C2H2", "propyne", "C4H4", "C4H6", "C6H6"]
    fig, axs = plt.subplots(2, 3, figsize=(14, 7.6), sharex=True)
    fig.subplots_adjust(left=0.06, right=0.98, top=0.83, bottom=0.08, wspace=0.22, hspace=0.22)
    series = [("creck", "BYU feed 1200 sccm", "-"), ("creck", "BYU feed 200 sccm", "--"),
              ("aramco3", "BYU feed 1200 sccm", "-"), ("aramco3", "BYU feed 200 sccm", "--")]
    for ax, k in zip(axs.flat, sp):
        band = tg.get(names[k]) if names[k] else None
        if band:
            ax.axhspan(min(band), max(band), color=style.GRID, lw=0, zorder=0)
            ax.text(602, math.sqrt(min(band) * max(band)), "Plata's preheater output,\n860 to 1040 C", fontsize=8,
                    va="center", color=style.INK2)
        for mech, cond, ls in series:
            rr = sorted([r for r in res if r["case"]["mech"] == mech and r["case"]["condition"] == cond
                         and r["case"]["t_pre"] is not None and "error" not in r], key=lambda r: r["case"]["t_pre"])
            x = [r["case"]["t_pre"] for r in rr]
            y = [max(r["X_exit"][k], 1e-12) for r in rr]
            ax.plot(x, y, color=style.MECH_COLOR[mech], ls=ls, lw=2)
        ax.set_yscale("log")
        ax.set_ylim(1e-7, 1)
        ax.set_title(style.LABEL[k] + ("" if band else " (not measured by Plata)"), loc="left")
    for ax in axs[1]:
        ax.set_xlabel("preheat setting (C)")
    for ax in axs[:, 0]:
        ax.set_ylabel("mole fraction leaving the tube")
    # legend as direct text at the right
    hand = [plt.Line2D([], [], color=style.MECH_COLOR[m], ls=ls, lw=2) for m, _, ls in series]
    labs = [f"{style.MECH_NAME[m]}, BYU feed at {c.replace('BYU feed ', '')}" for m, c, _ in series]
    fig.legend(hand, labs, loc="upper left", bbox_to_anchor=(0.055, 0.915), ncol=4, fontsize=9)
    fig.suptitle("The published thermal-treatment range lies in a 50-80 C window of this preheater's setting",
                 x=0.06, ha="left", y=0.985, fontsize=12)
    fig.text(0.06, 0.935, "Gray: species measured after Plata's 4 mm, 75 mm preheater at 860-1040 C (thesis 2009, Ch. 4 Fig. 3), where "
             "forest growth rate rose from 1.7 to 9.1 um/s. Lines: this instrument's MTI preheater, 1 atm.", fontsize=9, color=style.INK2)
    _save(fig, "dose_vs_preheat.png")


# ------------------------------------------------------------------------------------------- 3 axial
def fig_axial():
    d = np.load(OUTD / "tracks" / "tracks_creck_1200.npz")
    da = np.load(OUTD / "tracks" / "tracks_aramco3_1200.npz")
    s, sp = d["s_mm"], list(d["species"])
    show = ["C2H6", "CH4", "C2H2", "C4H6", "C4H4", "C6H6"]
    fig, axs = plt.subplots(2, 2, figsize=(14, 7.4), sharex=True, gridspec_kw={"height_ratios": [1, 1.5]})
    fig.subplots_adjust(left=0.06, right=0.88, top=0.87, bottom=0.08, wspace=0.18, hspace=0.08)
    for j, tp in enumerate((750.0, 900.0)):
        i = int(np.argmin(np.abs(d["tpre"] - tp)))
        ia = int(np.argmin(np.abs(da["tpre"] - tp)))
        a1, a2 = axs[0, j], axs[1, j]
        for ax in (a1, a2):
            ax.axvspan(G.S_CAP_IN, G.S_CAP_OUT, color=style.GRID, lw=0, zorder=0)
            ax.axvspan(G.S_HEAT0, G.S_HEAT1, color="#dbe9fb", lw=0, zorder=0)
            ax.axvline(G.S_SEAL, color=style.AXIS, lw=1, ls=":")
        a1.plot(s, d["Tw_K"][i] - 273.15, color=style.INK2, lw=1.5, ls="--")
        a1.plot(s, d["T_K"][i] - 273.15, color=style.C[0], lw=2)
        a1.set_ylim(0, 1000)
        a1.set_title(f"preheat setting {tp:.0f} C", loc="left")
        a1.text(G.S_HEAT0 + 5, 60, "heated zone", fontsize=9, color=style.INK2)
        a1.text(G.S_SEAL + 5, 60, "seal", fontsize=9, color=style.INK2)
        for n, k in enumerate(show):
            a2.plot(s, np.clip(d["X"][i][:, sp.index(k)], 1e-12, None), color=style.C[n], lw=2)
            a2.plot(s, np.clip(da["X"][ia][:, sp.index(k)], 1e-12, None), color=style.C[n], lw=1.2, ls=(0, (2, 2)))
            yend = max(d["X"][i][-1, sp.index(k)], 1.5e-7)
            if j == 1:
                a2.text(G.S_OUT + 8, yend, style.LABEL[k], fontsize=9, va="center", color=style.INK, clip_on=False)
        a2.set_yscale("log"); a2.set_ylim(1e-7, 1); a2.set_xlim(0, G.S_OUT)
        a2.set_xlabel("distance along the gas path from the tube inlet (mm)")
    axs[0, 0].set_ylabel("temperature (C)")
    axs[1, 0].set_ylabel("mole fraction")
    axs[0, 1].text(G.S_OUT + 8, 850, "gas (solid)\nwall (dashed)", fontsize=9, color=style.INK2, clip_on=False, va="top")
    axs[1, 1].text(G.S_OUT + 8, 0.6, "solid: CRECK\ndotted: AramcoMech", fontsize=9, color=style.INK2, clip_on=False, va="top")
    fig.suptitle("Where the chemistry happens: BYU feed at 1200 sccm through the preheater and on to the cell",
                 x=0.06, ha="left", y=0.985, fontsize=12)
    fig.text(0.06, 0.93, "Plug flow with wall heat transfer (Nu 3.66), MTI chart wall profile (nominal bracket), 1 atm. "
             "The gas cools before the O-ring seal, so the composition freezes there.", fontsize=9, color=style.INK2)
    _save(fig, "axial_profiles.png")


# ------------------------------------------------------------------------------------------- 4 CFD
def fig_cfd():
    rows = list(csv.DictReader(open(OUTD / "cfd_rerun" / "cfd_rerun.csv")))
    rows = [r for r in rows if r["case"].startswith("byuA-") and r["t_set_C"] not in ("error",)]
    readings = [("creck", "D own nominal", "this folder's wall profile (MTI chart)"),
                ("creck", "C wall", "run 2 wall profile, own heat transfer"),
                ("creck", "A bulk", "run 2 bulk gas temperature"),
                ("creck", "B centerline", "run 2 centerline (fastest gas)"),
                ("aramco3", "A bulk", "run 2 bulk, AramcoMech 3.0")]
    fig, axs = plt.subplots(1, 3, figsize=(15, 4.8), sharex=True)
    fig.subplots_adjust(left=0.06, right=0.80, top=0.80, bottom=0.13, wspace=0.25)
    for ax, k in zip(axs, ("CH4", "C2H2", "C6H6")):
        for n, (mech, rd, lab) in enumerate(readings):
            rr = sorted([r for r in rows if r["mech"] == mech and r["reading"] == rd and float(r["t_set_C"]) == 750.0],
                        key=lambda r: float(r["q_sccm"]))
            if not rr:
                continue
            x = [float(r["q_sccm"]) for r in rr]
            y = [float(r[f"{k}_ppm_cat"]) * 1e-6 for r in rr]
            ax.plot(x, y, color=style.C[n], lw=2, marker="o", ms=5, label=lab if k == "CH4" else None)
        ax.set_yscale("log")
        ax.set_title(f"{style.LABEL[k]} at the substrate", loc="left")
        ax.set_xlabel("total flow (sccm at 0 C)")
    axs[0].set_ylabel("mole fraction")
    fig.legend(loc="center left", bbox_to_anchor=(0.805, 0.5), fontsize=9)
    fig.suptitle("Preheat 750 C, BYU feed: how much the answer depends on the temperature field and the mechanism",
                 x=0.06, ha="left", y=0.985, fontsize=12)
    ver = open(REPO / "simulation" / "cfd" / "out" / "profiles.csv").readline().split("VERSION")[1].split("(")[0].strip()
    fig.text(0.06, 0.90, f"Run 2's field is its version {ver} (conjugate OpenFOAM tube, MTI wall-profile shape). "
             "Substrate zone 0.2 s at 750 C after the tube in every case.",
             fontsize=9, color=style.INK2)
    _save(fig, "cfd_readings.png")


# ------------------------------------------------------------------------------------------- 5 uncertainty
def uncertainty_table():
    """Factor on each species at the nominal case (BYU 1200 sccm, preheat 750 C, substrate 750 C, 0.2 s)."""
    def load(name):
        return json.loads((OUTD / "sweeps" / f"{name}.json").read_text())["results"]
    keys = ["CH4", "C2H2", "C2H6", "C4H4", "C4H6", "C6H6"]
    s1 = load("S1_mech") + load("S1_bracket")
    def pick(rs, **kw):
        for r in rs:
            c = r["case"]
            if all(c.get(k) == v for k, v in kw.items()) and "error" not in r:
                return r["X_cat"]
        raise KeyError(kw)
    base = pick(s1, mech="creck", t_pre=750.0, bracket="nominal", nu=3.66)
    rows = [("mechanism: AramcoMech 3.0", pick(s1, mech="aramco3", t_pre=750.0)),
            ("mechanism: ABF", pick(s1, mech="abf", t_pre=750.0)),
            ("mechanism: Norinaga 2005", pick(s1, mech="norinaga", t_pre=750.0)),
            ("wall profile: cold bracket", pick(s1, mech="creck", t_pre=750.0, bracket="cold")),
            ("wall profile: hot bracket", pick(s1, mech="creck", t_pre=750.0, bracket="hot")),
            ("heat transfer: Nu 8", pick(s1, mech="creck", t_pre=750.0, bracket="nominal", nu=8.0)),
            ("MFC standard 25 C (not 0 C)", pick(load("S6_tstd"), t_pre=750.0, t_std=298.15)),
            ("substrate zone 0.05 s (assumed)", pick(load("S5_sub"), t_pre=750.0, t_sub=750.0, tau_sub=0.05)),
            ("substrate zone 2 s (assumed)", pick(load("S5_sub"), t_pre=750.0, t_sub=750.0, tau_sub=2.0))]
    cfd = json.loads((OUTD / "cfd_rerun" / "cfd_rerun.json").read_text())["results"]
    def cfdpick(rd):
        return [r for r in cfd if r["case"] == "byuA-1200sccm-750C" and r["mech"] == "creck" and r["reading"] == rd][0]["X_cat"]
    own = cfdpick("D own nominal")
    ver = open(REPO / "simulation" / "cfd" / "out" / "profiles.csv").readline().split("VERSION")[1].split("(")[0].strip()
    rows += [(f"run 2 field v{ver}, bulk", {k: cfdpick("A bulk")[k] * base[k] / own[k] for k in keys})]
    # radial spread with diffusion: run 2's parcel times, segregated cup mix at the substrate (tube_rtd.py, w10)
    rtd = json.loads((OUTD / "cfd_rerun" / "tube_rtd.json").read_text())["summary"]["creck"]["byuA-1200sccm-750C"]["w10"]
    rows += [("radial spread, run 2 parcels (max)", {k: base[k] * rtd[k]["cat_cup_over_plug"] for k in keys})]
    cell = [r for r in json.loads((OUTD / "cell" / "cell_exposure.json").read_text())["results"]
            if r["mech"] == "creck" and r["t_pre"] == 750.0][0]
    rows += [("cell, run 2 3-D field: bands low", cell["cell_base_low"]),
             ("cell, run 2 3-D field: bands high", cell["cell_base_high"])]
    # run 2's own tube sensitivity runs (cfd_variants.py): the pure factor against each run's reference
    tv = json.loads((OUTD / "cfd_rerun" / "tube_variants.json").read_text())["summary_log10_factor"]["creck"]
    rows += [(lbl, {k: base[k] * 10 ** tv[v][k] for k in keys})
             for lbl, v in (("run 2 wall: 60 mm zone, Gaussian", "medium-gauss085"),
                            ("run 2 wall: 0.7 of rise at cap", "medium-gcap07"),
                            ("run 2 3-D: gravity on vs off", "3d-g1"))]
    out = [{"source": n, **{k: math.log10(x[k] / base[k]) for k in keys}} for n, x in rows]
    with open(OUTD / "uncertainty_750C_1200sccm.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["source", "nominal (CRECK) ppm ->"] + [f"{k} ({base[k] * 1e6:.4g} ppm)" for k in keys])
        for r in out:
            w.writerow([r["source"], "log10 factor"] + [f"{(r[k] if abs(r[k]) >= 0.005 else 0.0):+.2f}" for k in keys])
    return out, keys, base


def fig_uncertainty():
    out, keys, base = uncertainty_table()
    fig, axs = plt.subplots(1, len(keys), figsize=(15, 5.3), sharey=True)
    fig.subplots_adjust(left=0.19, right=0.99, top=0.82, bottom=0.11, wspace=0.08)
    y = np.arange(len(out))[::-1]
    for ax, k in zip(axs, keys):
        v = [r[k] for r in out]
        ax.axvline(0, color=style.AXIS, lw=1)
        for yi, vi, r in zip(y, v, out):
            col = style.C[1] if r["source"].startswith("mechanism") else style.C[0]
            ax.plot([0, vi], [yi, yi], color=col, lw=2, solid_capstyle="round")
            ax.plot([vi], [yi], "o", color=col, ms=6, markeredgecolor="white")
        ax.set_xlim(-3.8, 1.5)
        ax.set_title(f"{style.LABEL[k]}\n{base[k] * 1e6:,.0f} ppm" if base[k] * 1e6 >= 1 else f"{style.LABEL[k]}\n{base[k] * 1e6:.2f} ppm",
                     loc="left", fontsize=10)
        ax.set_xlabel("log10 factor")
    axs[0].set_yticks(y)
    axs[0].set_yticklabels([r["source"] for r in out])
    fig.suptitle("What moves the prediction at the substrate (BYU feed, 1200 sccm, preheat 750 C; CRECK nominal = 0)",
                 x=0.01, ha="left", y=0.985, fontsize=12)
    fig.text(0.01, 0.915, "Orange: the kinetic mechanism. Blue: inputs of this instrument's model. -1 = ten times lower.",
             fontsize=9, color=style.INK2)
    _save(fig, "uncertainty_750C.png")


# ------------------------------------------------------------------------------------------- 6 oxygen
def fig_oxygen():
    res = json.loads((OUTD / "sweeps" / "S4_o2.json").read_text())["results"]
    fig, axs = plt.subplots(1, 3, figsize=(15, 4.4), sharey=True)
    fig.subplots_adjust(left=0.06, right=0.86, top=0.80, bottom=0.13, wspace=0.08)
    parts = [("H2O", 1.0), ("CO", 1.0), ("O2", 2.0), ("CH2O", 1.0)]
    for ax, o2 in zip(axs, (25.0, 250.0, 1000.0)):
        for mech, ls, mk in (("creck", "-", None), ("aramco3", "none", "o")):
            rr = [r for r in res if r["case"]["mech"] == mech and r["case"]["o2_ppm"] == o2 and "error" not in r]
            rr.sort(key=lambda r: -1 if r["case"]["t_pre"] is None else r["case"]["t_pre"])
            x = [400.0 if r["case"]["t_pre"] is None else r["case"]["t_pre"] for r in rr]
            for n, (k, nO) in enumerate(parts):
                y = [r["X_cat"][k] * nO / (2 * o2 * 1e-6) for r in rr]
                ax.plot(x, y, color=style.C[n], ls=ls, marker=mk, ms=6, lw=2,
                        markeredgecolor="white", label=(style.LABEL[k] if mech == "creck" and o2 == 25.0 else None))
        ax.set_title(f"{o2:g} ppm O2 dosed (as 1 % O2 in Ar)", loc="left")
        ax.set_xticks([400, 500, 600, 700, 800, 900])
        ax.set_xticklabels(["off", "500", "600", "700", "800", "900"])
        ax.set_xlabel("preheat setting (C)")
        ax.set_ylim(0, 1.05)
    axs[0].set_ylabel("share of the dosed oxygen atoms")
    hand, lab = axs[0].get_legend_handles_labels()
    hand += [plt.Line2D([], [], color=style.INK2, lw=2), plt.Line2D([], [], color=style.INK2, ls="none", marker="o")]
    lab += ["CRECK (lines)", "AramcoMech 3.0 (dots; cases that ran)"]
    fig.legend(hand, lab, loc="center left", bbox_to_anchor=(0.865, 0.5), fontsize=9)
    fig.suptitle("Dosed O2 with the BYU feed: above about 750 C most of it reaches the substrate as CO, not water",
                 x=0.06, ha="left", y=0.985, fontsize=12)
    fig.text(0.06, 0.905, "At the substrate after the 0.2 s substrate zone at 750 C; 1200 sccm; the remainder is in other oxygenates.",
             fontsize=9, color=style.INK2)
    _save(fig, "oxygen_fate.png")


# ------------------------------------------------------------------------------------------- 7 the cell
def fig_cell():
    """Methane and benzene at the catalyst: tube exit, the cell with run 2's graded exposure, and the flat zone."""
    res = [r for r in json.loads((OUTD / "cell" / "cell_exposure.json").read_text())["results"]
           if r["mech"] == "creck" and r["t_pre"] is not None]
    res.sort(key=lambda r: r["t_pre"])
    x = [r["t_pre"] for r in res]
    fig, axs = plt.subplots(1, 2, figsize=(12.5, 4.6), sharex=True)
    fig.subplots_adjust(left=0.07, right=0.76, top=0.80, bottom=0.13, wspace=0.22)
    for ax, k in zip(axs, ("CH4", "C6H6")):
        lo = [r["cell_base_low"][k] for r in res]
        hi = [r["cell_base_high"][k] for r in res]
        ax.fill_between(x, lo, hi, color=style.C[0], alpha=0.25, lw=0, label="cell, run 2's 3-D field (band edges)")
        ax.plot(x, [r["cell_base_nominal"][k] for r in res], color=style.C[0], lw=2, marker="o", ms=5,
                label="cell, run 2's 3-D field (band midpoints)")
        ax.plot(x, [r["X_exit"][k] for r in res], color=style.INK2, lw=1.5, ls="--", label="tube exit (no cell chemistry)")
        ax.plot(x, [r["flat_0.2s_750C"][k] for r in res], color=style.C[1], lw=2, marker="s", ms=5,
                label="flat 0.2 s at 750 C (sweeps' nominal)")
        ax.set_yscale("log")
        ax.set_title(f"{style.LABEL[k]} at the catalyst", loc="left")
        ax.set_xlabel("preheat setting (C)")
    axs[0].set_ylabel("mole fraction")
    hand, lab = axs[0].get_legend_handles_labels()
    fig.legend(hand, lab, loc="center left", bbox_to_anchor=(0.765, 0.5), fontsize=9)
    fig.suptitle("The cell barely treats the gas: the preheater sets what reaches the catalyst",
                 x=0.07, ha="left", y=0.985, fontsize=12)
    fig.text(0.07, 0.905, "CRECK, BYU feed 1200 sccm, coupon 750 C. Cell: mean time per parcel in each temperature band "
             "(run 2, cell3d summary_base-m4).", fontsize=9, color=style.INK2)
    _save(fig, "cell_exposure.png")


if __name__ == "__main__":
    style.apply()
    for f in (fig_validation, fig_dose, fig_axial, fig_cfd, fig_uncertainty, fig_oxygen, fig_cell):
        try:
            f()
        except Exception as e:  # report and continue with the others
            import traceback
            traceback.print_exc()
            print("FAILED", f.__name__, e)
