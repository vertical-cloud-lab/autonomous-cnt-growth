#!/usr/bin/env python3
"""Analyze the forest compression sweep (sweep.py) and map it onto measured forests.

    python analyze_forest.py --out ../out/forest

Reads ../out/forest/*.json (forest.py) and ../data/forest_modulus_literature.csv. Writes, in --out:
- summary.csv and summary.json: one row per forest; the modulus against areal density (power-law fit,
  with a bootstrap over forests); checks (rate, temperature, size, seed, NVE drift); comparison with
  two non-interacting references (Castigliano compliance of each curved tube, and Tong's wave-guided
  formula E = 2 pi^2 n_A EI <1/lambda^2>);
- literature_mapping.csv: each measured forest reduced to the same dimensionless form, the bending
  span l_eff = (n_A EI / E)^(1/2) against the tube spacing s = n_A^(-1/2) (EI from the outer diameter
  and wall count with E_wall = 1 TPa; n_A from the mass density when not reported);
- punch_forces.csv: forces on the REQ-504 flat punches for the measured range of forest moduli and
  plateau stresses, against REQ-501 (0.1 mN to 1 N, 0.05 mN resolution);
- forest_curves.png and forest_scaling.png (labeled "simulation").
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import re
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mesolib as ml  # noqa: E402

HERE = Path(__file__).resolve().parent
LIT = HERE.parent / "data" / "forest_modulus_literature.csv"
EV_A_TO_N_M = 1.602176634e-19 * 1e-10  # eV*A -> J*m (N m^2)
EI_SIM = ml.EI * EV_A_TO_N_M  # N m^2, (10,10) in angle_style mesocnt
E_WALL = 1.0e12  # Pa, wall modulus for literature EI (agent-proposed; CVD tubes may be 0.1 to 1 TPa)
T_WALL = 0.34e-9  # m, wall spacing
GRAPHENE_KG_M2 = 7.6e-7  # kg/m2, areal mass of one graphene wall
COL = {100.0: "#257de0", 150.0: "#00b894", 200.0: "#f47230", 300.0: "#6a4ce2"}
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e6e6e6"


def style(ax):
    ax.grid(True, color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(colors=MUTED, labelcolor=INK, labelsize=8)


def num(x):
    """First number of a field such as '3-7', '20-30', '~1e10', '1-4 (mostly 2)'; midpoint for a range."""
    if x is None:
        return None
    s = str(x).replace("~", "").replace("−", "-").strip()
    m = re.match(r"^\s*([0-9.]+(?:e-?[0-9]+)?)\s*(?:-|to)\s*([0-9.]+(?:e-?[0-9]+)?)", s)
    if m:
        return 0.5 * (float(m.group(1)) + float(m.group(2)))
    m = re.match(r"^\s*([0-9.]+(?:e-?[0-9]+)?)", s)
    return float(m.group(1)) if m else None


def load_runs(d: Path):
    runs = {}
    for p in sorted(d.glob("*.json")):
        if p.name.startswith("summary"):
            continue
        r = json.loads(p.read_text())
        if "load" in r:
            runs[p.stem] = r
    return runs


def tong(r):
    a = r["inputs"]
    inv_l2 = 1.0 / (a["wl_min"] * a["wl_max"])  # <1/lambda^2> for lambda uniform in [wl_min, wl_max]
    nA = r["n_tubes"] / r["area_A2"]
    return 2 * math.pi ** 2 * nA * ml.EI * inv_l2 * ml.EV_A3_TO_MPA


def euler(r):
    """Stress at which every tube reaches its clamped-free Euler load (no neighbors)."""
    a = r["inputs"]
    P = math.pi ** 2 * ml.EI / (4 * a["height"] ** 2)
    return P * r["n_tubes"] / r["area_A2"] * ml.EV_A3_TO_MPA


def lspan(E_MPa, nA_per_m2, EI):
    return math.sqrt(nA_per_m2 * EI / (E_MPa * 1e6))


def literature():
    rows = []
    for x in csv.DictReader(open(LIT)):
        E = num(x["modulus_MPa"])
        D = num(x["cnt_outer_diameter_nm"])
        if not E or not D:
            continue
        walls = num(x["n_walls"])
        Do = D * 1e-9
        assumed = []
        if walls is None:
            di = 0.5 * Do
            walls = max(1, round((Do - di) / (2 * T_WALL)))
            assumed.append("inner diameter D/2")
        di = max(Do - 2 * T_WALL * walls, 0.0)
        EI = E_WALL * math.pi * (Do ** 4 - di ** 4) / 64
        lam = sum(2 * math.pi * max(Do / 2 - T_WALL / 2 - j * T_WALL, 0) * GRAPHENE_KG_M2 for j in range(int(walls)))
        nA = num(x["areal_density_per_cm2"])
        if nA:
            nA_m2 = nA * 1e4
            src = "reported"
        elif num(x["mass_density_g_cm3"]):
            nA_m2 = num(x["mass_density_g_cm3"]) * 1e3 / lam
            src = "from mass density"
        else:
            continue
        le = lspan(E, nA_m2, EI)
        s = nA_m2 ** -0.5
        rows.append({"source_key": x["source_key"], "doi": x["doi"], "test_method": x["test_method"][:60],
                     "E_MPa": E, "D_nm": D, "walls": walls, "EI_N_m2": EI, "nA_per_cm2": nA_m2 * 1e-4,
                     "nA_source": src, "spacing_nm": s * 1e9, "l_eff_nm": le * 1e9, "l_eff_over_spacing": le / s,
                     "height_um": x["height_um"], "assumed": "; ".join(assumed) or "none"})
    return rows


def punch_table():
    """Force on each REQ-504 flat punch, for the measured modulus and plateau-stress range (literature CSV)."""
    # CVD forests at least 20 um tall (the instrument grows 0.1 to 3 mm): drops the 0.2 to 1.3 um SiC-decomposition
    # brushes and single-bundle tests, which are not forests this instrument will test
    lit = [x for x in csv.DictReader(open(LIT)) if (num(x["height_um"]) or 0) >= 20]
    Es = [num(x["modulus_MPa"]) for x in lit if num(x["modulus_MPa"])]
    Ss = [num(x["buckling_or_plateau_stress_MPa"]) for x in lit if num(x["buckling_or_plateau_stress_MPa"])]
    out = []
    for d_mm in (0.1, 0.25, 0.5, 1.0, 2.0):
        A = math.pi / 4 * (d_mm * 1e-3) ** 2
        for lab, E in (("E min", min(Es)), ("E median", float(np.median(Es))), ("E max", max(Es))):
            F = E * 1e6 * 0.01 * A  # force at 1 % strain
            out.append({"punch_mm": d_mm, "case": f"{lab} = {E:.3g} MPa, force at 1 % strain", "force_N": F,
                        "within_REQ501": 1e-4 <= F <= 1.0, "resolution_steps": F / 5e-5})
        for lab, S in (("plateau min", min(Ss)), ("plateau max", max(Ss))):
            F = S * 1e6 * A
            out.append({"punch_mm": d_mm, "case": f"{lab} = {S:.3g} MPa, plateau force", "force_N": F,
                        "within_REQ501": 1e-4 <= F <= 1.0, "resolution_steps": F / 5e-5})
    return out, (min(Es), float(np.median(Es)), max(Es)), (min(Ss), max(Ss))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=str(HERE.parent / "out" / "forest"))
    a = ap.parse_args()
    out = Path(a.out)
    runs = load_runs(out)
    rows = []
    for nm, r in runs.items():
        i = r["inputs"]
        nA_m2 = r["n_tubes"] / r["area_A2"] * 1e20
        E = r["E_max_tangent_MPa"]
        rows.append({
            "name": nm, "nx": i["nx"], "pitch_A": i["pitch"], "amp_A": i["amp"], "seed": i["seed"], "T_K": i["T"],
            "rate_factor": i.get("rate_factor", 1.0), "height_A": i["height"], "H0_relaxed_A": r["H0_A"],
            "areal_density_per_cm2": r["areal_density_per_cm2"], "mass_density_g_cm3": r["mass_density_g_cm3"],
            "strain_rate_per_s": r["strain_rate_per_s"], "contact_strain": r["contact_strain"],
            "E_max_tangent_MPa": E, "E_unload_MPa": r["E_unload_MPa"], "peak_stress_MPa": r["peak_stress_MPa"],
            "stress_5pct_MPa": r["stress_at_5pct_MPa"], "stress_10pct_MPa": r["stress_at_10pct_MPa"],
            "recovery_fraction": r["recovery_fraction"], "loss_coefficient": r["loss_coefficient"],
            "E_castigliano_MPa": r["E_noninteracting_castigliano_MPa"], "E_tong_MPa": tong(r),
            "euler_stress_MPa": euler(r), "l_eff_nm": lspan(E, nA_m2, EI_SIM) * 1e9 if E and E > 0 else None,
            "spacing_nm": nA_m2 ** -0.5 * 1e9, "tortuosity": r["build"]["tortuosity_mean"],
            "nve_drift_rel_ke_per_ns": (r.get("nve_check") or {}).get("drift_rel_ke_per_ns"),
            "wall_s": r["wall_s"], "node_steps_per_s": r["node_steps_per_s"],
        })
    for x in rows:
        x["l_eff_over_spacing"] = x["l_eff_nm"] / x["spacing_nm"] if x["l_eff_nm"] else None
        x["E_over_castigliano"] = x["E_max_tangent_MPa"] / x["E_castigliano_MPa"]
    keys = list(rows[0].keys()) if rows else []
    with open(out / "summary.csv", "w", newline="") as f:
        w = csv.DictWriter(f, keys)
        w.writeheader()
        for x in rows:
            w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in x.items()})
    by = {x["name"]: x for x in rows}
    summ = {"n_forests": len(rows), "forests": rows}
    # power law E ~ n_A^b over the production-like set (6x6, 10 K, rate 1), per waviness
    rng = np.random.default_rng(9)
    for amp in sorted({x["amp_A"] for x in rows}):
        S = [x for x in rows if x["amp_A"] == amp and x["nx"] == 6 and x["T_K"] < 50 and x["rate_factor"] == 1.0]
        if len({x["pitch_A"] for x in S}) >= 2:
            X = np.log([x["areal_density_per_cm2"] for x in S])
            Y = np.log([x["E_max_tangent_MPa"] for x in S])
            b = float(np.polyfit(X, Y, 1)[0])
            bs = []
            for _ in range(2000):
                k = rng.integers(0, len(S), len(S))
                if len(set(X[k])) >= 2:
                    bs.append(np.polyfit(X[k], Y[k], 1)[0])
            summ[f"exponent_E_vs_nA_amp{amp:g}"] = {"b": b, "p16": float(np.percentile(bs, 16)),
                                                     "p84": float(np.percentile(bs, 84)), "n": len(S)}
    # checks against the reference forest p200_a40_s1
    ref = by.get("p200_a40_s1")
    chk = {}
    if ref:
        for nm, lab in (("p200_a40_s1_rate0.5", "half rate"), ("p200_a40_s1_rate2", "double rate"),
                        ("p200_a40_s1_T300", "300 K"), ("p200_a40_s1_10x10", "10 x 10 tubes"),
                        ("p200_a40_s2", "second seed")):
            if nm in by:
                chk[lab] = {q: by[nm][q] / ref[q] - 1 for q in ("E_max_tangent_MPa", "stress_10pct_MPa", "peak_stress_MPa",
                                                              "E_unload_MPa") if ref[q]}
        if ref["nve_drift_rel_ke_per_ns"] is not None:
            chk["NVE drift, fraction of kinetic energy per ns"] = ref["nve_drift_rel_ke_per_ns"]
    summ["checks_relative_to_p200_a40_s1"] = chk
    lit = literature()
    with open(out / "literature_mapping.csv", "w", newline="") as f:
        if lit:
            w = csv.DictWriter(f, list(lit[0].keys()))
            w.writeheader()
            for x in lit:
                w.writerow({k: (f"{v:.4g}" if isinstance(v, float) else v) for k, v in x.items()})
    summ["literature_l_eff_over_spacing"] = {"n": len(lit), "median": float(np.median([x["l_eff_over_spacing"] for x in lit])) if lit else None,
                                             "min": min((x["l_eff_over_spacing"] for x in lit), default=None),
                                             "max": max((x["l_eff_over_spacing"] for x in lit), default=None)}
    pt, Er, Sr = punch_table()
    with open(out / "punch_forces.csv", "w", newline="") as f:
        w = csv.DictWriter(f, list(pt[0].keys()))
        w.writeheader()
        for x in pt:
            w.writerow({k: (f"{v:.4g}" if isinstance(v, float) else v) for k, v in x.items()})
    summ["punch"] = {"basis": "literature rows with height >= 20 um", "E_range_MPa": Er, "plateau_range_MPa": Sr,
                     "outside_REQ501": [f"{x['punch_mm']} mm, {x['case']}: {x['force_N']:.3g} N" for x in pt if not x["within_REQ501"]]}
    (out / "summary.json").write_text(json.dumps(summ, indent=1, default=float))
    if rows:
        figures(runs, rows, lit, out)
    print(json.dumps({k: v for k, v in summ.items() if k not in ("forests",)}, indent=1, default=float)[:4000])


def figures(runs, rows, lit, out):
    by = {x["name"]: x for x in rows}
    fig, axs = plt.subplots(1, 3, figsize=(15, 4.6))
    # a: pitch series, waviness 40 (seed 1 solid, seed 2 dashed), load and unload
    ax = axs[0]
    for nm, r in runs.items():
        i = r["inputs"]
        if i["amp"] != 40 or i["T"] > 50 or i.get("rate_factor", 1.0) != 1.0 or i["nx"] != 6:
            continue
        c = COL.get(float(i["pitch"]), MUTED)
        ls = "-" if i["seed"] == 1 else "--"
        ax.plot(r["load"]["strain"], r["load"]["stress_MPa"], color=c, ls=ls, lw=1.6,
                label=f"pitch {i['pitch']:g} Å" + (" (seed 2 dashed)" if i["seed"] == 1 else None) if i["seed"] == 1 else None)
        ax.plot(r["unload"]["strain"], r["unload"]["stress_MPa"], color=c, ls=ls, lw=0.9, alpha=0.7)
    ax.set_yscale("log")
    ax.set_ylim(bottom=1e-3)
    ax.set_title("Load (thick) and unload (thin), waviness 40 Å", fontsize=9.5, loc="left")
    ax.set_xlabel("engineering strain", fontsize=8.5)
    ax.set_ylabel("punch stress (MPa)", fontsize=8.5)
    style(ax)
    ax.legend(fontsize=7.5, frameon=False, loc="lower right")
    # b: checks on p200_a40_s1
    ax = axs[1]
    lab = {"p200_a40_s1": "reference (6 × 6, 10 K)", "p200_a40_s1_rate0.5": "half rate", "p200_a40_s1_rate2": "double rate",
           "p200_a40_s1_T300": "300 K", "p200_a40_s1_10x10": "10 × 10 tubes", "p200_a40_s2": "second seed",
           "p200_a10_s1": "waviness 10 Å"}
    cols = ["#1f1f1f", "#257de0", "#f47230", "#ec4647", "#00b894", "#6a4ce2", "#f2a600"]
    for (nm, l), c in zip(lab.items(), cols):
        if nm in runs:
            r = runs[nm]
            ax.plot(r["load"]["strain"], r["load"]["stress_MPa"], color=c, lw=1.5, label=l)
    ax.set_title("Checks at pitch 200 Å (loading)", fontsize=9.5, loc="left")
    ax.set_xlabel("engineering strain", fontsize=8.5)
    ax.set_ylabel("punch stress (MPa)", fontsize=8.5)
    style(ax)
    ax.legend(fontsize=7.5, frameon=False, loc="upper left")
    # c: kinked angle sites per tube against strain
    ax = axs[2]
    for nm, r in runs.items():
        i = r["inputs"]
        if i["T"] > 50 or i.get("rate_factor", 1.0) != 1.0 or i["nx"] != 6 or i["seed"] != 1:
            continue
        c = COL.get(float(i["pitch"]), MUTED)
        ax.plot(r["load"]["strain"], np.array(r["load"]["kinked"]) / r["n_tubes"], color=c,
                ls="-" if i["amp"] == 40 else ":", lw=1.5, label=f"p {i['pitch']:g} Å, a {i['amp']:g} Å")
    ax.set_title("Kinked sites per tube during loading", fontsize=9.5, loc="left")
    ax.set_xlabel("engineering strain", fontsize=8.5)
    ax.set_ylabel("kinked angle sites per tube", fontsize=8.5)
    style(ax)
    ax.legend(fontsize=7.5, frameon=False, loc="upper left")
    fig.suptitle("Mesoscale (10,10) CNT forests, 200 nm tall, flat-punch load-unload in LAMMPS mesocnt (simulation)",
                 fontsize=10.5, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(out / "forest_curves.png", dpi=150)
    plt.close(fig)

    fig, axs = plt.subplots(1, 2, figsize=(12.5, 4.8))
    ax = axs[0]
    base = [x for x in rows if x["nx"] == 6 and x["T_K"] < 50 and x["rate_factor"] == 1.0]
    for amp, mk in ((40.0, "o"), (10.0, "s")):
        S = sorted([x for x in base if x["amp_A"] == amp], key=lambda x: x["areal_density_per_cm2"])
        if not S:
            continue
        n = [x["areal_density_per_cm2"] for x in S]
        ax.plot(n, [x["E_max_tangent_MPa"] for x in S], mk, ms=7, mfc="#257de0" if amp == 40 else "white",
                mec="#257de0", label=f"simulation, waviness {amp:g} Å (max tangent)")
        ax.plot(n, [x["E_castigliano_MPa"] for x in S], mk + "--", ms=5, color="#f47230", mfc="none",
                label=f"non-interacting tubes (Castigliano), {amp:g} Å")
    nn = np.logspace(np.log10(min(x["areal_density_per_cm2"] for x in rows) * 0.8),
                     np.log10(max(x["areal_density_per_cm2"] for x in rows) * 1.25), 50)
    r0 = next(iter(runs.values()))
    t_per_n = tong(r0) / r0["areal_density_per_cm2"]
    e_per_n = euler(r0) / r0["areal_density_per_cm2"]
    ax.plot(nn, t_per_n * nn, color="#6a4ce2", lw=1.4, label="Tong: 2π² n EI ⟨1/λ²⟩")
    ax.plot(nn, e_per_n * nn, color=MUTED, lw=1.2, ls=":", label="Euler load of free tubes (stress)")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("areal density of tubes (cm⁻²)", fontsize=8.5)
    ax.set_ylabel("modulus or stress (MPa)", fontsize=8.5)
    ax.set_title("Modulus against areal density", fontsize=9.5, loc="left")
    style(ax)
    ax.legend(fontsize=7, frameon=False, loc="upper left")
    ax = axs[1]
    if lit:
        xs = [x["spacing_nm"] for x in lit]
        ys = [x["l_eff_over_spacing"] for x in lit]
        ax.plot(xs, ys, "D", ms=6, mfc="white", mec=INK, label="measured forests (literature CSV)")
        for x in lit:
            if x["source_key"].startswith(("cebeci", "tong2005", "li2015", "poelma", "gheitaghy2020_pristine_D80")):
                ax.annotate(x["source_key"].split("_")[0], (x["spacing_nm"], x["l_eff_over_spacing"]), fontsize=6.5,
                            color=MUTED, xytext=(4, 2), textcoords="offset points")
    S = [x for x in rows if x["l_eff_over_spacing"]]
    ax.plot([x["spacing_nm"] for x in S], [x["l_eff_over_spacing"] for x in S], "o", ms=7, mfc="#257de0", mec="#257de0",
            label="simulation (this run)")
    ax.axhline(1, color=MUTED, lw=1, ls=":")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("tube spacing s = n⁻¹ᐟ² (nm)", fontsize=8.5)
    ax.set_ylabel("bending span ℓ = (n EI / E)¹ᐟ² over s", fontsize=8.5)
    ax.set_title("Dimensionless comparison: bending span per tube spacing", fontsize=9.5, loc="left")
    style(ax)
    ax.legend(fontsize=7.5, frameon=False, loc="upper right")
    fig.suptitle("Forest modulus: simulation against non-interacting references and measured forests "
                 "(EI from diameter and wall count, 1 TPa walls)", fontsize=10.5, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(out / "forest_scaling.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
