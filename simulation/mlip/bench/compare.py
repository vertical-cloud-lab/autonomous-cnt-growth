"""Error table: every potential's benchmark values against DFT (PBE unless noted) and experiment.

    python3 compare.py      (plain Python 3 with numpy and matplotlib; reads out/static, out/neb,
                             out/dataset, out/smoke; writes ../results/benchmark_table.{csv,md},
                             ../results/benchmark_heatmap.png)

TARGETS lists each quantity's reference value, the reference uncertainty (the spread between DFT
studies, or the one study's stated error), the tolerance used to call a potential "good enough" for
that quantity, and the ids in ../literature/reference_values.csv it rests on. Tolerances are set by
what matters for growth: 0.1 eV on an energy that enters an Arrhenius rate is a factor of 3 at 800 C.
A potential's score is the RMS over quantities of error / max(tolerance, reference uncertainty), so
1 means "on average at the edge of tolerance". Missing values are left out of a score and counted.
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
RES = HERE.parent / "results"

# key: (label, unit, target, ref_unc, tolerance, refs, scored)
TARGETS = {
    "fe_bcc_a": ("bcc Fe lattice constant", "A", 2.832, 0.005, 0.015, "REF-H1a-e", True),
    "fe_bcc_B_GPa": ("bcc Fe bulk modulus", "GPa", 198.0, 15.0, 20.0, "REF-H3a-b", True),
    "dE_fcc_bcc": ("fcc - bcc Fe (magnetism-dependent)", "eV/atom", 0.10, 0.05, 0.05, "REF-H4a-c", False),
    "dE_f_fe3c_per_fu": ("Fe3C formation energy vs bcc Fe + graphite", "eV/f.u.", 0.20, 0.04, 0.10, "REF-B1a,g", True),
    "fe3c_vol_err_pct": ("Fe3C cell volume error vs PBE", "%", 0.0, 0.5, 2.0, "REF-B2a-e", True),
    "E_sol_C_oct_bcc": ("C solution energy, octahedral site of bcc Fe, vs graphite", "eV", 0.74, 0.10, 0.10, "REF-A1a-b", True),
    "E_tet_minus_oct_bcc": ("C migration barrier in bcc Fe (tetrahedral saddle)", "eV", 0.86, 0.05, 0.10, "REF-A3a-d, A4a", True),
    "E_sol_C_oct_fcc": ("C solution energy in fcc Fe (magnetism-dependent)", "eV", 0.20, 0.35, 0.35, "REF-A5a-d", False),
    "E_vac_C_fe3c": ("C vacancy in Fe3C (vs graphene)", "eV", float("nan"), float("nan"), 0.2, "none found", False),
    "gamma_fe110_Jm2": ("Fe(110) surface energy", "J/m2", 2.45, 0.05, 0.15, "REF-C4a-e", True),
    "gamma_fe100_Jm2": ("Fe(100) surface energy", "J/m2", 2.50, 0.05, 0.15, "REF-C5a-e", True),
    "E_ads_C_fe110_vs_graphene": ("C on Fe(110), vs graphite (0.11 ML)", "eV", -0.065, 0.10, 0.15, "REF-C8a", True),
    "E_ads_C_fe100_hollow_vs_graphene": ("C on Fe(100) hollow, vs graphite (0.11 ML)", "eV", -0.49, 0.10, 0.15, "REF-C8a", True),
    "dE_C_subsurface_minus_surface_fe100": ("C subsurface minus surface, Fe(100)", "eV", 1.18, 0.10, 0.15, "REF-C6a", True),
    "E_ads_H_fe110_vs_halfH2": ("H on Fe(110), vs 1/2 H2", "eV", -0.72, 0.05, 0.10, "REF-D1a,d,f", True),
    "E_sol_H_tet_bcc_vs_halfH2": ("H solution energy, tetrahedral site of bcc Fe, vs 1/2 H2", "eV", 0.20, 0.03, 0.10, "REF-D2a-h", True),
    "E_ads_c2h2_fe100": ("C2H2 adsorption on Fe(100) (PW91 + ZPE)", "eV", -2.83, 0.30, 0.30, "REF-E4a", True),
    "E_ads_c2h4_fe100": ("C2H4 adsorption on Fe(100) (PW91 + ZPE)", "eV", -0.83, 0.30, 0.30, "REF-E4b", True),
    "Ea_c2h2_cc_fe100": ("C2H2* -> 2 CH* barrier, Fe(100)", "eV", 1.25, 0.10, 0.15, "REF-E6b-c", True),
    "Ea_c2h2_ch_fe100": ("C2H2* -> C2H* + H* barrier, Fe(100) (studies disagree)", "eV", 0.67, 0.29, 0.30, "REF-E5b-c", False),
    "Ea_c2h4_ch_fe100": ("C2H4* -> C2H3* + H* barrier, Fe(100) (one study)", "eV", 0.38, 0.15, 0.20, "REF-E5a", False),
    "dE_diamond_graphene": ("diamond - graphene", "eV/atom", 0.128, 0.01, 0.03, "REF-G2g", True),
    "dE_C60_graphene": ("C60 - graphene", "eV/atom", 0.40, 0.03, 0.05, "REF-G3c-d", True),
    "cnt_strain_C_eVA2": ("CNT curvature energy, E = C/d^2", "eV A2/atom", 8.4, 0.4, 0.8, "REF-G1a-b", True),
    "edge_zigzag_eV_per_A": ("graphene zigzag edge (unpassivated)", "eV/A", float("nan"), float("nan"), 0.1, "not in table", False),
    "edge_armchair_eV_per_A": ("graphene armchair edge (unpassivated)", "eV/A", float("nan"), float("nan"), 0.1, "not in table", False),
    "dataset_f_rmse": ("force RMSE on the DeepCNT-22 DFT test subset (optB86b-vdW)", "eV/A", float("nan"), float("nan"), 0.5, "Hedman 2024 data", False),
    "dataset_e_rmse": ("energy RMSE on the DeepCNT-22 test subset (per-element offsets fitted)", "meV/atom", float("nan"), float("nan"), 30, "Hedman 2024 data", False),
}
FE3C_PBE_ABC = (5.036, 6.721, 4.479)  # REF-B2e (verified)


def load(model):
    v = {}
    p = OUT / "static" / f"{model}.json"
    if p.exists():
        d = json.loads(p.read_text())
        v.update({k: d[k] for k in d if not isinstance(d[k], (dict, list)) or k in ("fe3c_abc",)})
        if "fe3c_abc" in d:
            a, b, c = d["fe3c_abc"]
            v["fe3c_vol_err_pct"] = 100 * (a * b * c / np.prod(FE3C_PBE_ABC) - 1)
        if "E_C_fe100_subsurface_vs_graphene" in d and "E_ads_C_fe100_hollow_vs_graphene" in d:
            v["dE_C_subsurface_minus_surface_fe100"] = d["E_C_fe100_subsurface_vs_graphene"] - d["E_ads_C_fe100_hollow_vs_graphene"]
        v["_errors"] = d.get("errors", {})
    p = OUT / "neb" / f"{model}.json"
    if p.exists():
        d = json.loads(p.read_text())["reactions"]
        for rx, key in (("c2h2_cc", "c2h2_cc"), ("c2h2_ch", "c2h2_ch"), ("c2h4_ch", "c2h4_ch")):
            r = d.get(rx, {})
            if "Ea" in r:
                v[f"Ea_{key}_fe100"] = r["Ea"]
                v[f"_conv_{key}"] = r.get("converged")
            if "E_ads_initial" in r:
                v["E_ads_c2h2_fe100" if rx.startswith("c2h2") else "E_ads_c2h4_fe100"] = r["E_ads_initial"]
    p = OUT / "dataset" / f"{model}.json"
    if p.exists():
        s = json.loads(p.read_text())["summary"]
        v["dataset_f_rmse"] = s["f_rmse_eV_A"]; v["dataset_e_rmse"] = s["e_rmse_meV_atom"]
    p = OUT / "smoke" / f"{model}.json"
    if p.exists():
        s = json.loads(p.read_text())
        v["_s_per_step_fe54"] = s.get("fe54_step_s")
        v["_desc"] = s.get("desc")
    return v


def main():
    import sys
    sys.path.insert(0, str(HERE))
    from calculators import MODELS
    RES.mkdir(exist_ok=True)
    rows = []
    for m in MODELS:
        v = load(m)
        if not any(k in v for k in TARGETS):
            continue
        z, n_ok, n_tot, missing = [], 0, 0, 0
        for k, (lab, unit, tgt, unc, tol, refs, scored) in TARGETS.items():
            if not scored or math.isnan(tgt):
                continue
            if k not in v or v[k] is None:
                missing += 1
                continue
            e = v[k] - tgt
            sc = max(tol, unc)
            z.append(e / sc)
            n_tot += 1; n_ok += abs(e) <= sc
        rows.append({"model": m, "desc": MODELS[m][2], "score_rms": float(np.sqrt(np.mean(np.square(z)))) if z else float("nan"),
                     "within_tol": f"{n_ok}/{n_tot}", "missing": missing, "s_per_step_fe54": v.get("_s_per_step_fe54"), **{k: v.get(k) for k in TARGETS}})
    rows.sort(key=lambda r: (math.isnan(r["score_rms"]), r["score_rms"]))
    with open(RES / "benchmark_table.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{x:.4g}" if isinstance(x, float) else x) for k, x in r.items()})
    # markdown: one row per quantity, one column per model (top models first)
    models = [r["model"] for r in rows]
    lines = ["| Quantity | Unit | Reference (unc.) | Tol. | " + " | ".join(models) + " |",
             "|---|---|---|---|" + "---|" * len(models)]
    for k, (lab, unit, tgt, unc, tol, refs, scored) in TARGETS.items():
        ref = "n/a" if math.isnan(tgt) else f"{tgt:g} ({unc:g})"
        cells = []
        for r in rows:
            x = r.get(k)
            if x is None or (isinstance(x, float) and math.isnan(x)):
                cells.append("")
            else:
                mark = ""
                if scored and not math.isnan(tgt):
                    mark = "" if abs(x - tgt) <= max(tol, unc) else " ✗"
                cells.append(f"{x:.3g}{mark}")
        lines.append(f"| {lab}{'' if scored else ' (not scored)'} | {unit} | {ref} | {tol:g} | " + " | ".join(cells) + " |")
    lines.append("| **score (RMS of error/tol.)** | | | | " + " | ".join(f"**{r['score_rms']:.2f}**" for r in rows) + " |")
    lines.append("| within tolerance | | | | " + " | ".join(r["within_tol"] for r in rows) + " |")
    lines.append("| CPU s per force call, 54-atom Fe | s | | | " + " | ".join(f"{r['s_per_step_fe54']:.2f}" if r["s_per_step_fe54"] else "" for r in rows) + " |")
    (RES / "benchmark_table.md").write_text("\n".join(lines) + "\n")
    # heatmap of signed error / tolerance
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        keys = [k for k, t in TARGETS.items() if t[6] and not math.isnan(t[2])]
        M = np.full((len(rows), len(keys)), np.nan)
        for i, r in enumerate(rows):
            for j, k in enumerate(keys):
                x = r.get(k)
                if x is not None and not (isinstance(x, float) and math.isnan(x)):
                    t = TARGETS[k]
                    M[i, j] = (x - t[2]) / max(t[4], t[3])
        fig, ax = plt.subplots(figsize=(1.0 + 0.42 * len(keys), 1.2 + 0.34 * len(rows)))
        im = ax.imshow(np.clip(M, -4, 4), cmap="RdBu_r", vmin=-4, vmax=4, aspect="auto")
        ax.set_xticks(range(len(keys)), [TARGETS[k][0] for k in keys], rotation=60, ha="right", fontsize=7)
        ax.set_yticks(range(len(rows)), [f"{r['model']} ({r['score_rms']:.2f})" for r in rows], fontsize=8)
        for i in range(len(rows)):
            for j in range(len(keys)):
                if not np.isnan(M[i, j]):
                    ax.text(j, i, f"{M[i, j]:.1f}", ha="center", va="center", fontsize=6,
                            color="white" if abs(M[i, j]) > 2.5 else "black")
                else:
                    ax.text(j, i, "·", ha="center", va="center", fontsize=6, color="gray")
        cb = fig.colorbar(im, ax=ax, shrink=0.6)
        cb.set_label("(potential - reference) / tolerance, clipped at ±4")
        ax.set_title("Run 11: candidate potentials against DFT (PBE) and experiment\n(score = RMS of the scaled errors; lower is better)", fontsize=9)
        fig.tight_layout()
        fig.savefig(RES / "benchmark_heatmap.png", dpi=150)
    except Exception as ex:  # plotting is optional
        print("plot skipped:", ex)
    for r in rows:
        print(f"{r['model']:20s} score {r['score_rms']:.2f}  within {r['within_tol']}  missing {r['missing']}")


if __name__ == "__main__":
    main()
