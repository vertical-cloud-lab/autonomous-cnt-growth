"""Cross-check of Run 1's material properties (simulation/thermal-fea) against this folder's thermal tables.

Run 1 interpolated its literature values to 300, 800 and 1200 K (`literature/properties.yaml`,
`solids.summary_interpolated`), and its cell model (`cell/run.py`, `MAT` and `EPS_CLEAN`) uses a subset.
Run 10 transcribed many of the same sources separately, and others for the same materials.

This script evaluates our tables at the same temperatures and compares the two sides:
- Our values are linear in T between our points. There is no extrapolation, except that a single
  room-temperature row (20-25 C) stands for 300 K.
- **Same source:** the two sides must agree within 1 % (2 % where the two evaluations sit a few kelvin
  apart). This is a transcription check of both sides.
- **Different source:** the gap is reported as the spread between sources, not as an error.
- **Values run.py actually uses:** each is compared with our value for the material, and a difference
  of more than 2 % from the source its comment names is flagged.

Run from the repository root:
    python simulation/validation-data/verification/cross_check_run1_properties.py
It writes verification/cross_check_run1_properties.md next to this script.
"""
import ast
import io
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

HERE = Path(__file__).resolve().parent
VD = HERE.parent
REPO = VD.parent.parent
RUN1 = REPO / "simulation" / "thermal-fea"
TK = (300.0, 800.0, 1200.0)
RT_TOL_K = 10.0   # a single row at 20-25 C stands for 300 K


def load(name):
    text = "".join(l for l in open(VD / "thermal" / name, encoding="utf-8") if not l.startswith("#"))
    return pd.read_csv(io.StringIO(text))


def at(points, tk):
    """Linear interpolation of [(T_K, value)] at tk; None outside the data (a lone RT point covers 300 K)."""
    pts = sorted((float(t), float(v)) for t, v in points if pd.notna(t) and pd.notna(v))
    if not pts:
        return None
    if len(pts) == 1:
        return pts[0][1] if abs(pts[0][0] - tk) <= RT_TOL_K else None
    ts, vs = zip(*pts)
    if tk < ts[0] - RT_TOL_K or tk > ts[-1]:
        return None
    return float(np.interp(tk, ts, vs))


def wide(df, col, scale=1.0, tcol="T_K", **eq):
    m = pd.Series(True, index=df.index)
    for k, v in eq.items():
        m &= df[k].astype(str).str.contains(v, regex=False)
    sub = df[m & df[col].notna()]
    t = sub[tcol] + (273.15 if tcol == "T_C" else 0.0)
    return list(zip(t, sub[col] * scale))


def longf(df, grade, prop, scale=1.0, source=None):
    m = (df["grade"] == grade) & (df["property"] == prop)
    if source:
        m &= df["source_key"] == source
    sub = df[m]
    pts = []
    for _, r in sub.iterrows():
        t = r["temp_c"] if pd.notna(r["temp_c"]) else (20.0 if pd.isna(r["temp_low_c"]) else None)
        if t is None:   # mean CTE over an interval: keyed by its upper temperature
            t = r["temp_high_c"]
        pts.append((t + 273.15, r["value"] * scale))
    return pts


def cte_interval(df, grade, low_c, high_c, source=None):
    m = (df["grade"] == grade) & (df["property"] == "cte_mean")
    m &= (df["temp_low_c"] == low_c) & (df["temp_high_c"] == high_c)
    if source:
        m &= df["source_key"] == source
    v = df[m]["value"]
    return [(293.15, float(v.iloc[0]))] if len(v) else []


ss, cu, al = load("materials_ss304_316.csv"), load("materials_copper_ofhc.csv"), load("materials_al6061t6.csv")
alu, fq, kod, pol = (load("materials_alumina.csv"), load("materials_fused_quartz.csv"),
                     load("materials_kodial_glass.csv"), load("materials_polymers.csv"))
emis = load("materials_emissivity.csv")
BTU = 1.730735   # W/(m K) per Btu/(h ft F)

K304 = dict(source_key="Kim1975", grade="304")
NIST_AL = "NIST evaluated (Munro 1997)"
HSQ = "electrically fused (HSQ 300)"
CFQ_ALL = "electrically fused, flame fused and synthetic (same value)"

# (run1 material, run1 key, our label, our points, same source?, tolerance %, note)
PAIRS = [
    ("ss304", "k_kim1975", "Kim1975 304", wide(ss, "k_W_mK", **K304), True, 1, ""),
    ("ss304", "cp_kim1975", "Kim1975 304", wide(ss, "cp_J_kgK", **K304), True, 1, ""),
    ("ss304", "density_kim1975", "Kim1975 304", wide(ss, "density_kg_m3", **K304), True, 1, ""),
    ("ss304", "cte_mean_kim1975", "Kim1975 304 (from 25 C)", wide(ss, "CTE_mean_um_mK", **K304), True, 1, ""),
    ("ss304", "k_hust1984_srm", "Kim1975 304", wide(ss, "k_W_mK", **K304), False, None,
     "run.py uses Hust 1984"),
    ("ss304", "k_en1993_sci2017", "Outokumpu 2013, 4301", wide(ss, "k_W_mK", source_key="Outokumpu2013", grade="4301"),
     False, None, ""),
    ("ss304", "E_clf2021", "Outokumpu 2013, 4301", wide(ss, "E_GPa", source_key="Outokumpu2013", grade="4301"),
     False, None, ""),
    ("kodial_glass", "cte_mean_schott8250", "SCHOTT 8250 (20-300 C)", cte_interval(kod, "SCHOTT 8250", 20, 300),
     True, 1, ""),
    ("kodial_glass", "cte_mean_corning7056", "Corning 7056 (0-300 C)", cte_interval(kod, "Corning 7056", 0, 300),
     True, 1, ""),
    ("kodial_glass", "cte_mean_to_setpoint_corning7056", "Corning 7056 (25-477 C)",
     cte_interval(kod, "Corning 7056", 25, 477), True, 1, ""),
    ("kodial_glass", "density", "SCHOTT 8250", longf(kod, "SCHOTT 8250", "density", 1000), True, 1, ""),
    ("kodial_glass", "youngs_modulus", "SCHOTT 8250", longf(kod, "SCHOTT 8250", "youngs_modulus"), True, 1, ""),
    ("kodial_glass", "shear_modulus", "Corning 7056", longf(kod, "Corning 7056", "shear_modulus"), True, 1, ""),
    ("kodial_glass", "poisson_ratio", "SCHOTT 8250", longf(kod, "SCHOTT 8250", "poisson_ratio"), True, 1, ""),
    ("alumina_96", "thermal_conductivity_RT", "CoorsTek AD-96", longf(alu, "CoorsTek AD-96", "thermal_conductivity"),
     True, 1, ""),
    ("alumina_96", "youngs_modulus", "CoorsTek AD-96", longf(alu, "CoorsTek AD-96", "youngs_modulus"), True, 1, ""),
    ("alumina_96", "poissons_ratio", "CoorsTek AD-96", longf(alu, "CoorsTek AD-96", "poisson_ratio"), True, 1, ""),
    ("alumina_96", "density", "CoorsTek AD-96", longf(alu, "CoorsTek AD-96", "density"), True, 1, ""),
    ("alumina_995", "thermal_conductivity", "NIST (Munro 1997)", longf(alu, NIST_AL, "thermal_conductivity"),
     True, 1, ""),
    ("alumina_995", "specific_heat", "NIST (Munro 1997)", longf(alu, NIST_AL, "specific_heat"), True, 1, ""),
    ("alumina_995", "youngs_modulus", "NIST (Munro 1997)", longf(alu, NIST_AL, "youngs_modulus"), True, 1, ""),
    ("alumina_995", "poissons_ratio", "NIST (Munro 1997)", longf(alu, NIST_AL, "poisson_ratio"), True, 1, ""),
    ("alumina_995", "density", "NIST (Munro 1997)", longf(alu, NIST_AL, "density"), True, 1, ""),
    ("alumina_995", "tensile_strength", "NIST (Munro 1997)", longf(alu, NIST_AL, "tensile_strength"), True, 1, ""),
    ("alumina_995", "thermal_diffusivity", "NIST (Munro 1997)", longf(alu, NIST_AL, "thermal_diffusivity"),
     True, 1, ""),
    ("alumina_995", "thermal_conductivity", "CoorsTek AD-995", longf(alu, "CoorsTek AD-995", "thermal_conductivity"),
     False, None, "maker grade against NIST's evaluated 99.5 %"),
    ("alumina_995", "youngs_modulus", "CoorsTek AD-995", longf(alu, "CoorsTek AD-995", "youngs_modulus"),
     False, None, ""),
    ("alumina_995", "density", "CoorsTek AD-995", longf(alu, "CoorsTek AD-995", "density"), False, None, ""),
    ("fused_quartz", "thermal_conductivity_clear", "Heraeus HSQ 300", longf(fq, HSQ, "thermal_conductivity"),
     True, 1, ""),
    ("fused_quartz", "specific_heat_clear", "Heraeus HSQ 300", longf(fq, HSQ, "specific_heat"), True, 1, ""),
    ("fused_quartz", "youngs_modulus", "Heraeus web", longf(fq, CFQ_ALL, "youngs_modulus"), True, 1, ""),
    ("fused_quartz", "poissons_ratio", "Heraeus web", longf(fq, CFQ_ALL, "poisson_ratio"), True, 1, ""),
    ("fused_quartz", "density", "Heraeus web", longf(fq, "electrically fused", "density"), True, 1, ""),
    ("fused_quartz", "thermal_conductivity_clear", "Corning HPFS 7980",
     longf(fq, "Corning HPFS 7980", "thermal_conductivity"), False, None, ""),
    ("copper_pure", "thermal_conductivity", "Ho1972", wide(cu, "k_W_mK", source_key="Ho1972"), True, 1, ""),
    ("copper_pure", "specific_heat", "JANAF Cu", wide(cu, "cp_J_kgK", source_key="JANAF_Cu"), True, 1, ""),
    ("ofhc_copper", "k_cda", "CDA C10100", wide(cu, "k_W_mK", source_key="CDA_C10100"), True, 1, ""),
    ("ofhc_copper", "cp_cda", "CDA C10100", wide(cu, "cp_J_kgK", source_key="CDA_C10100"), True, 1, ""),
    ("ofhc_copper", "E_cda", "CDA C10100", wide(cu, "E_GPa", source_key="CDA_C10100"), True, 1, ""),
    ("ofhc_copper", "density_cda", "CDA C10100", wide(cu, "density_kg_m3", source_key="CDA_C10100"), True, 1, ""),
    ("ofhc_copper", "E_cda", "Ledbetter 1974 (polycrystal)", wide(cu, "E_GPa", source_key="Ledbetter1974"),
     False, None, ""),
    ("ofhc_copper", "cte_inst_nist_cryo_300K", "NIST SRM 736", wide(cu, "CTE_instant_um_mK", source_key="NIST_SRM736"),
     False, None, ""),
    ("al6061_t6", "k_nist_cryo_300K", "NIST cryogenic fit (293 K)", wide(al, "k_W_mK", tcol="T_C",
     source_key="NIST_Cryo6061"), True, 2, "our row is at 293 K, Run 1's at 300 K"),
    ("al6061_t6", "cp_nist_cryo_300K", "NIST cryogenic fit (293 K)", wide(al, "cp_J_kgK", tcol="T_C",
     source_key="NIST_Cryo6061"), True, 2, "our row is at 293 K, Run 1's at 300 K"),
    ("al6061_t6", "E_nist_cryo_293K", "NIST cryogenic fit (293 K)", wide(al, "E_GPa", tcol="T_C",
     source_key="NIST_Cryo6061"), True, 1, ""),
    ("al6061_t6", "k_protolabs", "MIL-HDBK-5J Fig. 3.6.2.0", wide(al, "k_W_mK", tcol="T_C", source_key="MILHDBK5J"),
     False, None, "run.py uses 167 at all temperatures"),
    ("al6061_t6", "E_protolabs", "MIL-HDBK-5J (design value)", [(293.15, 68.3)], False, None, ""),
    ("al6061_t6", "density_protolabs", "MIL-HDBK-5J", [(293.15, 2713.0)], False, None, ""),
]


NOTES = [
    "- **Stainless 304, cp at 300 K:** `run.py` uses 477 J/(kg K), and its comment names Kim 1975, which gives 510. "
    "477 lies within the spread of the sources Run 1 lists (457 from EN 1993 and 469 from the NIST cryogenic fit, up to "
    "510 from Kim), and only the warm-up transient depends on it. Fix the comment, or use 510.",
    "- **PEEK, k:** `run.py` uses 0.25 W/(m K), and its comment names Victrex 450G. The current 450G datasheet in "
    "`thermal/materials_polymers.csv` gives 0.29 (average) and 0.32 (along flow), by ISO 22007-4. The 0.25 may come "
    "from another edition or test method. The connector's heat leak scales with k, so it rises 16 % with 0.29.",
    "- **Alumina grade:** `run.py` treats the heater stem, button and element as 99.5 % alumina (NIST values, which "
    "agree exactly with ours). HeatWave's drawing says only \"all-alumina construction\", and the fish-spine beads "
    "are 95 %. If the heater ceramic is 94-96 % alumina, k is about 25 % lower at every temperature: 24.7 W/(m K) at "
    "20 C for CoorsTek AD-96, and 8.33 at 800 K in Run 1's own `alumina_96` estimate. A sensitivity run with "
    "`alumina_96` would bound it.",
    "- **Stainless 304, k:** Hust 1984 (`run.py`) and Kim 1975 differ by -9 % at 300 K and +7 % at 1200 K. This is "
    "the usual spread of 304 data and is worth one sensitivity run, because the steel carries heat from the cell "
    "to the viewport and the water coil.",
    "- **Aluminum 6061, k:** the constant 167 W/(m K) matches MIL-HDBK-5J at about 125 C (165) and is within 9 % "
    "of it from 20 C to 540 C. The 800 K cp gap (1000 against 1126) does not matter, because the aluminum parts stay "
    "far below that.",
    "- **Emissivity:** the clean 304 value 0.25 sits inside Paloposki 2005's 0.23-0.32 at 200-650 C (heated in air). "
    "Shurtz 2018 measured 304 at room temperature after heat treatments: 0.21-0.32 after 17 min ramps to 900-1000 C, "
    "0.53-0.63 after 30 min to 675 C or 2 h at 950 C, 0.52 after cycles above 800 C with moderate soot, and 0.68-0.71 "
    "well oxidized. The cell's reducing gas deposits carbon rather than oxide, which `run.py`'s sooted case covers "
    "with 0.85. For alumina, "
    "`run.py` uses 0.45. The only alumina data here are for a flame-sprayed coating (Wade 1959): 0.57 at 750 C, by "
    "interpolation between 0.69 at 427 C and 0.44 at 1093 C. Dense sintered alumina can differ, so 0.45-0.6 is a "
    "reasonable sensitivity range.",
]


def fmt(v):
    if v is None:
        return "-"
    return f"{v:.4g}"


def compare():
    y = yaml.safe_load(open(RUN1 / "literature" / "properties.yaml", encoding="utf-8"))
    si = y["solids"]["summary_interpolated"]
    rows, flags = [], []
    for mat, key, ours_label, pts, same, tol, note in PAIRS:
        entry = si[mat][key]
        r1 = entry["at_300_800_1200K"]
        for tk, v1 in zip(TK, r1):
            v2 = at(pts, tk)
            if v1 is None or v2 is None:
                continue
            d = 100.0 * (v2 - v1) / v1
            verdict = ("agree" if abs(d) <= tol else "DIFFER") if same else "different source"
            rows.append(dict(material=mat, run1=f"{key} [{entry['source']}]", ours=ours_label, T_K=int(tk),
                             run1_value=v1, our_value=v2, diff_pct=d, verdict=verdict, note=note))
            if same and abs(d) > tol:
                flags.append(rows[-1])
    return pd.DataFrame(rows), flags


def run_py_mat():
    """MAT and EPS_CLEAN from cell/run.py, read with ast (the module is not imported)."""
    tree = ast.parse(open(RUN1 / "cell" / "run.py", encoding="utf-8").read())

    def ev(node):
        if isinstance(node, ast.Constant):
            return node.value
        if isinstance(node, ast.Tuple):
            return tuple(ev(e) for e in node.elts)
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mult):
            return ev(node.left) * ev(node.right)
        raise ValueError(ast.dump(node))

    out = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
            if name == "MAT":
                out[name] = {ev(k): {kw.arg: ev(kw.value) for kw in v.keywords}
                             for k, v in zip(node.value.keys, node.value.values)}
            elif name == "EPS_CLEAN":
                out[name] = {ev(k): ev(v) for k, v in zip(node.value.keys, node.value.values)}
    return out


# what run.py uses -> our nearest table; (material, property, our label, our points, named source matches ours?)
USED = [
    ("ss304", "k", "Kim1975 304", wide(ss, "k_W_mK", **K304), False),
    ("ss304", "cp", "Kim1975 304 (run.py comment names kim1975)", wide(ss, "cp_J_kgK", **K304), True),
    ("kodial", "k", "SCHOTT 8250 (90 C)", [(300.0, 1.2)], True),
    ("al6061", "k", "MIL-HDBK-5J", wide(al, "k_W_mK", tcol="T_C", source_key="MILHDBK5J"), False),
    ("al6061", "cp", "MIL-HDBK-5J", wide(al, "cp_J_kgK", tcol="T_C", source_key="MILHDBK5J"), False),
    ("alumina", "k", "NIST (Munro 1997)", longf(alu, NIST_AL, "thermal_conductivity"), True),
    ("alumina", "cp", "NIST (Munro 1997)", longf(alu, NIST_AL, "specific_heat"), True),
    ("alumina", "k", "CoorsTek AD-96 (if the heater ceramic is 96 %)", longf(alu, "CoorsTek AD-96",
     "thermal_conductivity"), False),
    ("quartz", "k", "Heraeus HSQ 300", longf(fq, HSQ, "thermal_conductivity"), True),
    ("quartz", "cp", "Heraeus HSQ 300", longf(fq, HSQ, "specific_heat"), True),
    ("peek", "k", "Victrex 450G, average (run.py comment names Victrex 450G)",
     [(296.15, float(pol[(pol.material == "PEEK") & (pol.property == "thermal_conductivity")]["value"].iloc[0]))],
     True),
]


def used_values(mat):
    rows, flags = [], []
    for m, prop, label, pts, named in USED:
        vals = mat["MAT"][m][prop]
        for tk, v1 in zip(TK, vals):
            v2 = at(pts, tk)
            if v2 is None:
                continue
            d = 100.0 * (v2 - v1) / v1
            verdict = ("agree" if abs(d) <= 2 else "DIFFER") if named else "different source"
            rows.append(dict(material=m, property=prop, ours=label, T_K=int(tk), run_py=v1, our_value=v2,
                             diff_pct=d, verdict=verdict))
            if named and abs(d) > 2:
                flags.append(rows[-1])
    return pd.DataFrame(rows), flags


def emissivity(mat):
    """run.py's clean-surface emissivities against our measured ranges near the cell's temperatures."""
    out = []
    e = emis
    ss_hemi = e[(e.material == "stainless steel 304") & (e.quantity == "hemispherical total")
                & e.temp_low_c.notna()]
    out.append(("ss304", mat["EPS_CLEAN"]["ss304"],
                f"{ss_hemi.emissivity.min():.3f}-{ss_hemi.emissivity.max():.3f}",
                "Paloposki 2005, 304 (2B and lightly brushed), hemispherical total, 200-650 C"))
    shurtz = e[(e.source_key == "Shurtz2018") & e.material.str.contains("304")]
    out.append(("ss304 (after use)", mat["EPS_CLEAN"]["ss304"],
                f"{shurtz.emissivity.min():.3f}-{shurtz.emissivity.max():.3f}",
                "Shurtz 2018, 304 measured at 25 C, from polished to well oxidized (treatments in the file)"))
    al = e[e.material.str.contains("alumina")].sort_values("temp_c")
    v750 = float(np.interp(750.0, al.temp_c, al.emissivity))
    out.append(("alumina", mat["EPS_CLEAN"]["alumina"], f"{v750:.2f} at 750 C (0.69 at 427 C, 0.44 at 1093 C)",
                "Wade 1959, flame-sprayed alumina, normal total (a coating, not dense ceramic)"))
    return out


def main():
    df, flags = compare()
    mat = run_py_mat()
    used, used_flags = used_values(mat)
    eps = emissivity(mat)
    same = df[df.verdict != "different source"]
    lines = [
        "# Cross-check: Run 1's material properties against Run 10's thermal tables",
        "",
        "Made by [`cross_check_run1_properties.py`](cross_check_run1_properties.py) from Run 1's "
        "`simulation/thermal-fea/literature/properties.yaml` (`solids.summary_interpolated`, values at 300, 800 "
        "and 1200 K) and `cell/run.py` (`MAT`, `EPS_CLEAN`), and this folder's `thermal/materials_*.csv`. Ours are "
        "linear in T between our points, with no extrapolation; a lone room-temperature row stands for 300 K.",
        "",
        f"- **Same source:** {len(same)} value pairs; {int((same.verdict == 'agree').sum())} agree within "
        f"the tolerance (1 %, or 2 % where the two sides are evaluated 7 K apart); {len(flags)} differ.",
        f"- **Different sources:** {int((df.verdict == 'different source').sum())} pairs, listed as the spread "
        "between sources.",
        f"- **Values `run.py` uses:** {len(used)} compared; {len(used_flags)} differ by more than 2 % from the "
        "source the code's comment names.",
        "",
        "## Same source (a transcription check of both sides)",
        "",
        "| Material | Run 1 key [source] | Ours | T (K) | Run 1 | Ours | Diff (%) | Verdict |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for _, r in same.iterrows():
        lines.append(f"| {r.material} | {r.run1} | {r.ours} | {r.T_K} | {fmt(r.run1_value)} | {fmt(r.our_value)} | "
                     f"{r.diff_pct:+.2f} | {r.verdict} |")
    lines += ["", "## Different sources (the spread between sources)", "",
              "| Material | Run 1 key [source] | Ours | T (K) | Run 1 | Ours | Diff (%) | Note |",
              "|---|---|---|---|---|---|---|---|"]
    for _, r in df[df.verdict == "different source"].iterrows():
        lines.append(f"| {r.material} | {r.run1} | {r.ours} | {r.T_K} | {fmt(r.run1_value)} | {fmt(r.our_value)} | "
                     f"{r.diff_pct:+.1f} | {r.note} |")
    lines += ["", "## Values the cell model uses (`cell/run.py`, `MAT`)", "",
              "| Material | Property | Ours | T (K) | run.py | Ours | Diff (%) | Verdict |",
              "|---|---|---|---|---|---|---|---|"]
    for _, r in used.iterrows():
        lines.append(f"| {r.material} | {r.property} | {r.ours} | {r.T_K} | {fmt(r.run_py)} | {fmt(r.our_value)} | "
                     f"{r.diff_pct:+.1f} | {r.verdict} |")
    lines += ["", "## Emissivities the cell model uses (`EPS_CLEAN`)", "",
              "| Surface | run.py | Ours | Source |", "|---|---|---|---|"]
    for s, v, ours, src in eps:
        lines.append(f"| {s} | {v} | {ours} | {src} |")
    lines += ["", "## What the differences mean for Run 1", "", *NOTES]
    out = HERE / "cross_check_run1_properties.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[6:9]))
    for f in flags + used_flags:
        print("FLAG", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in f.items()})
    print("wrote", out.relative_to(REPO))


if __name__ == "__main__":
    main()
