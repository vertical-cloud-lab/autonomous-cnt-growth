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
    "Ea_c2h2_cc_fe100": ("C2H2* -> 2 CH* barrier, Fe(100) (constrained C-C drag, highest point, 0.02 A steps at the top)", "eV", 1.25, 0.10, 0.15, "REF-E6b-c", True),
    "dE_c2h2_cc_fe100": ("C2H2* -> 2 CH* reaction energy, Fe(100) (PW91 + ZPE)", "eV", -0.64, 0.15, 0.20, "REF-E6b", True),
    "Ea_c2h2_ch_fe100": ("C2H2* -> C2H* + H* barrier, Fe(100) (studies disagree)", "eV", 0.67, 0.29, 0.30, "REF-E5b-c", False),
    "Ea_c2h4_ch_fe100": ("C2H4* -> C2H3* + H* barrier, Fe(100) (one study)", "eV", 0.38, 0.15, 0.20, "REF-E5a", False),
    "dE_diamond_graphene": ("diamond - graphene", "eV/atom", 0.128, 0.01, 0.03, "REF-G2g", True),
    "dE_C60_graphene": ("C60 - graphene", "eV/atom", 0.40, 0.03, 0.05, "REF-G3c-d", True),
    "cnt_strain_C_eVA2": ("CNT curvature energy, E = C/d^2", "eV A2/atom", 8.4, 0.4, 0.8, "REF-G1a-b", True),
    "edge_zigzag_eV_per_A": ("graphene zigzag edge (unpassivated)", "eV/A", float("nan"), float("nan"), 0.1, "not in table", False),
    "edge_armchair_eV_per_A": ("graphene armchair edge (unpassivated)", "eV/A", float("nan"), float("nan"), 0.1, "not in table", False),
    "dataset_f_rmse": ("force RMSE on the DeepCNT-22 DFT test subset (optB86b-vdW), structures every model has", "eV/A", float("nan"), float("nan"), 0.5, "Hedman 2024 data", False),
    "dataset_e_rmse": ("energy RMSE on the DeepCNT-22 test subset, same-composition configurations (means removed), structures every model has", "meV/atom", float("nan"), float("nan"), 30, "Hedman 2024 data", False),
}
FE3C_PBE_ABC = (5.036, 6.721, 4.479)  # REF-B2e (verified)

# What each quantity is for: the pick is made per group, because each MD job needs a different group.
GROUPS = {
    "Fe-C bulk": ["fe_bcc_a", "fe_bcc_B_GPa", "dE_f_fe3c_per_fu", "fe3c_vol_err_pct", "E_sol_C_oct_bcc", "E_tet_minus_oct_bcc"],
    "Fe surfaces and C on Fe": ["gamma_fe110_Jm2", "gamma_fe100_Jm2", "E_ads_C_fe110_vs_graphene",
                                "E_ads_C_fe100_hollow_vs_graphene", "dE_C_subsurface_minus_surface_fe100"],
    "H and hydrocarbons": ["E_ads_H_fe110_vs_halfH2", "E_sol_H_tet_bcc_vs_halfH2", "E_ads_c2h2_fe100", "E_ads_c2h4_fe100",
                           "Ea_c2h2_cc_fe100", "dE_c2h2_cc_fe100"],
    "carbon nanostructures": ["dE_diamond_graphene", "dE_C60_graphene", "cnt_strain_C_eVA2"],
}

# Published ReaxFF Fe/C/H (Zou, van Duin and Sorescu, Top. Catal. 55, 391 (2012), doi:10.1007/s11244-012-9796-0),
# as transcribed by run 10 in simulation/validation-data/md-mesoscale/zou2012_reaxff_fech_*.csv (kcal/mol converted
# at 0.043364 eV). Only rows that map onto a quantity here; not computed by run 11. Run 8 owns the ReaxFF choice.
REAXFF_ZOU2012 = {
    "fe_bcc_a": 2.84,
    "dE_fcc_bcc": 3.17 * 0.043364,
    "dE_f_fe3c_per_fu": 5.94 * 0.043364,
    "E_ads_H_fe110_vs_halfH2": -0.466,  # Fig. 4b, 3-fold site at 25 % (QM in the same figure: -0.709)
}

# Numerical uncertainty from out/convergence (cell size, slab thickness, force tolerance): the largest change seen
# in any model that ran convergence.py, per quantity.
CONV_KEYS = {
    "E_sol_C_oct_bcc": ("n3_fmax0.02", "n4_fmax0.02", "n3_fmax0.005", 0),
    "E_tet_minus_oct_bcc": ("n3_fmax0.02", "n4_fmax0.02", "n3_fmax0.005", 1),
}


def convergence_unc():
    unc, models = {}, []
    for p in sorted((OUT / "convergence").glob("*.json")):
        d = json.loads(p.read_text())
        if "n4_fmax0.02" not in d:
            continue
        models.append(d["model"])
        for k, (base, big, tight, i) in CONV_KEYS.items():
            dv = max(abs(d[big][i] - d[base][i]), abs(d[tight][i] - d[base][i]))
            unc[k] = max(unc.get(k, 0.0), dv)
        if "c100_6layers" in d:
            dv = abs(d["c100_6layers"] - d["c100_4layers"])
            for k in ("E_ads_C_fe100_hollow_vs_graphene", "E_ads_C_fe110_vs_graphene", "dE_C_subsurface_minus_surface_fe100"):
                unc[k] = max(unc.get(k, 0.0), dv)
    return unc, models


def score(v, keys, rng=None, n_boot=0):
    """RMS of error / max(tol, unc) over the keys a model has; with n_boot, also the bootstrap SD over quantities."""
    z = []
    for k in keys:
        lab, unit, tgt, unc, tol, refs, scored = TARGETS[k]
        if not scored or math.isnan(tgt) or v.get(k) is None or (isinstance(v.get(k), float) and math.isnan(v[k])):
            continue
        z.append((v[k] - tgt) / max(tol, unc))
    z = np.array(z)
    if len(z) == 0:
        return float("nan"), float("nan"), 0
    sc = float(np.sqrt(np.mean(z ** 2)))
    sd = float("nan")
    if n_boot and len(z) > 2:
        b = [np.sqrt(np.mean(rng.choice(z, len(z)) ** 2)) for _ in range(n_boot)]
        sd = float(np.std(b))
    return sc, sd, len(z)


def rel_energy_rmse(records):
    """Energy RMSE (meV/atom) over configurations that share a composition (same Fe and C counts), after
    removing each composition's mean from both the DFT and the potential energies. This drops every
    composition-dependent offset, including the optB86b-vdW vs PBE difference in Fe-C mixing energy that a
    per-element offset fit cannot absorb (the fit leaves +0.24 eV/atom on pure Fe clusters for MatterSim-1M)."""
    from collections import defaultdict
    groups = defaultdict(list)
    for r in records:
        groups[(r["nFe"], r["nC"])].append(r)
    d = []
    for g in groups.values():
        if len(g) < 2:
            continue
        n = g[0]["n"]
        er = np.array([x["e_ref"] for x in g]) / n; em = np.array([x["e"] for x in g]) / n
        d += list((er - er.mean()) - (em - em.mean()))
    return float(np.sqrt(np.mean(np.square(d))) * 1000) if d else float("nan")


COMMON_IDS = None  # the DeepCNT-22 test structures every model with a dataset result has (set in main)


def common_ids():
    sets = [set(r["id"] for r in json.loads(p.read_text())["records"]) for p in sorted((OUT / "dataset").glob("*.json"))]
    return set.intersection(*sets) if sets else None


def f_rmse(recs):
    n = sum(r["n"] for r in recs)
    return float(np.sqrt(sum(r["f_sq_Fe"] + r["f_sq_C"] for r in recs) / (3 * n))) if n else float("nan")


def boot(recs, fn, n_boot=200):
    """Bootstrap SD over structures (fixed seed)."""
    if len(recs) < 3:
        return float("nan")
    rng = np.random.default_rng(1)
    vals = [fn([recs[i] for i in rng.integers(0, len(recs), len(recs))]) for _ in range(n_boot)]
    vals = [x for x in vals if not math.isnan(x)]
    return float(np.std(vals)) if vals else float("nan")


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
        # c2h2_cc (a plain NEB from a guessed final state) is not used: the CH fragment drifted 5.5 A and the
        # profile had no clean maximum; c2h2_ccd (the constrained drag, Lee et al. 2002's method) replaces it
        for rx, key in (("c2h2_ads", None), ("c2h4_ads", None), ("c2h2_ccd", "c2h2_cc"), ("c2h2_ch", "c2h2_ch"), ("c2h4_ch", "c2h4_ch")):
            r = d.get(rx, {})
            if rx == "c2h2_ccd" and "Ea_coarse" not in r:
                r = {k2: x for k2, x in r.items() if k2 not in ("Ea", "dE_end_released")}  # coarse-only pass, superseded
            if "Ea" in r and key:
                v[f"Ea_{key}_fe100"] = r["Ea"]
                v[f"_conv_{key}"] = r.get("converged", r.get("points_converged") == r.get("points"))
            if rx == "c2h2_ccd" and "dE_end_released" in r:
                v["dE_c2h2_cc_fe100"] = r["dE_end_released"]
            if "E_ads_initial" in r:
                v["E_ads_c2h2_fe100" if rx.startswith("c2h2") else "E_ads_c2h4_fe100"] = r["E_ads_initial"]
    p = OUT / "dataset" / f"{model}.json"
    if p.exists():
        d = json.loads(p.read_text())
        recs = [r for r in d["records"] if COMMON_IDS is None or r["id"] in COMMON_IDS]
        v["dataset_f_rmse"] = f_rmse(recs)
        v["dataset_e_rmse"] = rel_energy_rmse(recs)
        v["_dataset_f_rmse_sd"] = boot(recs, f_rmse)
        v["_dataset_e_rmse_sd"] = boot(recs, rel_energy_rmse)
        v["_dataset_n"] = len(recs)
        v["_dataset_f_rmse_own"] = d["summary"]["f_rmse_eV_A"]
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
    global COMMON_IDS
    COMMON_IDS = common_ids()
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
        rng = np.random.default_rng(0)
        all_keys = [k for k in TARGETS]
        sc, sd, _ = score(v, all_keys, rng, 1000)
        grp = {}
        for g, keys in GROUPS.items():
            gs, gsd, gn = score(v, keys, rng, 1000)
            grp[f"score_{g}"] = gs; grp[f"score_sd_{g}"] = gsd; grp[f"n_{g}"] = gn
        rows.append({"model": m, "desc": MODELS[m][2], "score_rms": sc, "score_sd": sd,
                     "within_tol": f"{n_ok}/{n_tot}", "missing": missing, "s_per_step_fe54": v.get("_s_per_step_fe54"),
                     "dataset_n": v.get("_dataset_n"), "dataset_f_rmse_sd": v.get("_dataset_f_rmse_sd"),
                     "dataset_e_rmse_sd": v.get("_dataset_e_rmse_sd"),
                     **grp, **{k: v.get(k) for k in TARGETS}})
    rows.sort(key=lambda r: (math.isnan(r["score_rms"]), r["score_rms"]))
    with open(RES / "benchmark_table.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{x:.4g}" if isinstance(x, float) else x) for k, x in r.items()})
    # markdown: one row per quantity, one column per model (top models first)
    conv, conv_models = convergence_unc()
    write_md(rows, conv, conv_models, RES / "benchmark_table.md")
    # the README's short table: the best-scoring potential of each family, plus DeepCNT-22
    best = {}
    for r in rows:  # rows are sorted by score
        fam = MODELS[r["model"]][0]
        if fam not in best and not math.isnan(r["score_rms"]):
            best[fam] = r["model"]
    short = [r for r in rows if r["model"] in set(best.values()) | {"deepcnt-22"}]
    write_md(short, conv, conv_models, RES / "benchmark_table_short.md", reaxff=True)
    plot(rows)
    for r in rows:
        print(f"{r['model']:20s} score {r['score_rms']:.2f} +/- {r['score_sd']:.2f}  within {r['within_tol']}  missing {r['missing']}  "
              + "  ".join(f"{g.split()[0]} {r['score_' + g]:.2f}" for g in GROUPS))




def fmt(x):
    return "" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{x:.3g}"


def write_md(rows, conv, conv_models, path, reaxff=False):
    models = [r["model"] for r in rows]
    extra = ["ReaxFF (Zou 2012, published)"] if reaxff else []
    lines = ["| Quantity | Unit | Reference (unc.) | Tol. | Num. unc. | " + " | ".join(models + extra) + " |",
             "|---|---|---|---|---|" + "---|" * (len(models) + len(extra))]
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
                sd = r.get(k + "_sd")
                cells.append(f"{x:.3g} ± {sd:.2g}{mark}" if sd is not None and not math.isnan(sd) else f"{x:.3g}{mark}")
        if reaxff:
            x = REAXFF_ZOU2012.get(k)
            mark = "" if x is None or not scored or math.isnan(tgt) else ("" if abs(x - tgt) <= max(tol, unc) else " ✗")
            cells.append("" if x is None else f"{x:.3g}{mark}")
        nu = fmt(conv.get(k))
        lines.append(f"| {lab}{'' if scored else ' (not scored)'} | {unit} | {ref} | {tol:g} | {nu} | " + " | ".join(cells) + " |")
    pad = " |" * len(extra)
    lines.append("| **score (RMS of error/tol.) ± bootstrap SD** | | | | | " + " | ".join(f"**{r['score_rms']:.2f}** ± {r['score_sd']:.2f}" for r in rows) + pad)
    for g in GROUPS:
        lines.append(f"| score, {g} | | | | | " + " | ".join(f"{r['score_' + g]:.2f} ({r['n_' + g]})" if r["n_" + g] else "" for r in rows) + pad)
    lines.append("| within tolerance | | | | | " + " | ".join(r["within_tol"] for r in rows) + pad)
    lines.append("| CPU s per force call, 54-atom Fe | s | | | | " + " | ".join(f"{r['s_per_step_fe54']:.2f}" if r["s_per_step_fe54"] else "" for r in rows) + pad)
    note = (f"\nNum. unc.: the largest change in any of {', '.join(conv_models) or 'no model'} on going from 54 to 128 Fe "
            "atoms, tightening fmax from 0.02 to 0.005 eV/A, or going from a 4- to a 6-layer slab (`bench/convergence.py`). "
            "Group scores give the number of quantities in parentheses. Bootstrap SD: 1,000 resamples of the quantities.\n")
    path.write_text("\n".join(lines) + "\n" + note)


def plot(rows):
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
        from matplotlib.colors import LinearSegmentedColormap
        # diverging blue <-> red with a neutral gray midpoint (dataviz skill's diverging pair)
        cmap = LinearSegmentedColormap.from_list("div", ["#0e3d7e", "#519ced", "#efefef", "#f08283", "#a3191a"])
        cmap.set_bad("white")
        im = ax.imshow(np.clip(M, -4, 4), cmap=cmap, vmin=-4, vmax=4, aspect="auto")
        ax.set_xticks(range(len(keys)), [TARGETS[k][0] for k in keys], rotation=60, ha="right", fontsize=7)
        ax.set_yticks(range(len(rows)), [f"{r['model']} ({r['score_rms']:.2f})" for r in rows], fontsize=8)
        for i in range(len(rows)):
            for j in range(len(keys)):
                if not np.isnan(M[i, j]):
                    ax.text(j, i, f"{M[i, j]:.1f}", ha="center", va="center", fontsize=6,
                            color="white" if abs(M[i, j]) > 2.5 else "#191919")
                else:
                    ax.text(j, i, "·", ha="center", va="center", fontsize=6, color="#666666")
        cb = fig.colorbar(im, ax=ax, shrink=0.6)
        cb.set_label("(potential - reference) / tolerance\n(clipped at ±4)", fontsize=8)
        ax.set_title("Run 11: candidate potentials against DFT (PBE) and experiment\n(score = RMS of the scaled errors; lower is better)", fontsize=9)
        fig.tight_layout()
        fig.savefig(RES / "benchmark_heatmap.png", dpi=150)
    except Exception as ex:  # plotting is optional
        print("plot skipped:", ex)


if __name__ == "__main__":
    main()
