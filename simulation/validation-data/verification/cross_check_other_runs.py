#!/usr/bin/env python3
"""Compare Run 10's digitizations and transcriptions with other runs' independent readings of the same
sources: Run 9's and Run 3's digitizations, Runs 6 and 7's tables, Run 8's ReaxFF reference values, Run 2's
digitization of the MTI furnace profile, Run 4's vibration criteria and Run 5's heater and furnace ratings.

    python simulation/validation-data/verification/cross_check_other_runs.py [out.md]

Run 9 (simulation/mesoscale/data/growth_curves/) and Run 10 (simulation/validation-data/growth/)
digitized three of the same published figures, separately, with different scripts and methods:

- Li et al. 2016 (J. Phys. Chem. C 120, 11277) Fig. 3a and its inset: height against time;
- Li et al. 2016 Fig. 8b (height) and 8d (average density) at four moisture levels;
- Meshot et al. 2020 (Carbon 159, 236) Fig. 6b: height against time, Fe and Fe/Mo catalysts.

Points are paired by panel or series and nearest time (markers), or Run 9's trace is interpolated
onto Run 10's times (Meshot 2020 lines). Each difference is set against the two files' stated
reading uncertainties added in quadrature. Writes verification/cross_check_other_runs.md.
Agreement here is evidence that neither digitizer made a calibration or identification error; it
cannot catch an error in the source figure itself.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
VD = HERE.parent
R9 = VD.parent / "mesoscale" / "data" / "growth_curves"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "cross_check_other_runs.md"

# Run 8 (simulation/md/literature/reference_values.csv) quotes six Zou et al. 2012 ReaxFF/DFT comparisons
# that md-mesoscale/zou2012_reaxff_fech_scalars.csv also transcribes: (Run 8 quantity prefix, Run 10
# property prefixes, Run 10 columns holding the numbers)
R8_ZOU = [
    ("Fe3C heat of formation from the Zou 2012 ReaxFF set", ["heat of formation"], ["reaxff"], "Fe3C"),
    ("H2 dissociation barrier on Fe(100)", ["H2 dissociation barrier (two-fold start"], ["dft", "reaxff"]),
    ("H2 dissociative chemisorption reaction energy", ["H2 dissociation reaction energy (two adjacent"], ["dft", "reaxff"]),
    ("bcc Fe lattice constant", ["bcc lattice constant"], ["experiment", "dft", "reaxff"]),
    ("bcc Fe surface energy", ["surface energy bcc(100)", "surface energy bcc(110)"], ["dft", "reaxff"]),
    ("fcc - bcc energy difference", ["energy of fcc relative to bcc"], ["dft", "reaxff"]),
]


def run8_zou() -> list[str]:
    import re
    num = lambda t: [round(float(x), 4) for x in re.findall(r"-?\d+(?:\.\d+)?", t)]
    r8 = pd.read_csv(VD.parent / "md" / "literature" / "reference_values.csv")
    r8 = r8[r8.reference_doi == "10.1007/s11244-012-9796-0"]
    zs = read(VD / "md-mesoscale" / "zou2012_reaxff_fech_scalars.csv")
    out = []
    for prefix, props, cols, *system in R8_ZOU:
        row = r8[r8.quantity.str.startswith(prefix)]
        if row.empty:
            out.append(f"- {prefix}: not found in Run 8's file")
            continue
        row = row.iloc[0]
        m = re.search(r"gives\s+([-0-9.\s/]+)", str(row.method))
        theirs = set(num(str(row.value)) + (num(m.group(1)) if m else []))
        sel = zs[zs.property.apply(lambda q: any(str(q).startswith(p) for p in props))]
        if system:
            sel = sel[sel.system.str.contains(system[0], regex=False)]
        ours = {round(float(v), 4) for c in cols for v in sel[c].dropna()}
        same = "same" if theirs == ours else "DIFFERENT"
        out.append(f"- {prefix} (Run 8: {row.unit}): Run 8 {sorted(theirs)}, Run 10 {sorted(ours)}: {same}")
    return out


def run2_mti() -> list[str]:
    """Run 2's digitization of the MTI OTF-1200X-S temperature-distribution chart against Run 10's."""
    r2 = pd.read_csv(VD.parent / "cfd" / "literature" / "mti_profile_digitized.csv")
    r10 = read(VD / "furnace" / "mti_otf1200xs_temperature_profile.csv")
    r2["cm"] = r2.x_mm_from_center / 10.0 + 10.5   # Run 2: x = 0 at the chart's 10.5 cm (its -95 mm is 1 cm)
    out, d = [], []
    for sp, curve in ((600, "setpoint_about_600C"), (450, "setpoint_about_445C")):
        c10 = r10[r10.curve == curve]
        lab = c10[c10.kind == "labeled"].set_index("position_cm").temperature_C
        dig = c10[c10.kind == "digitized"].sort_values("position_cm")
        for _, r in r2[r2.setpoint_C == sp].iterrows():
            if "printed label" in r.note:
                v10, u10, kind = (lab.get(r.cm, np.nan), 0.1, "label")
            else:
                v10, u10, kind = (float(np.interp(r.cm, dig.position_cm, dig.temperature_C)), 1.5, "trace")
            if pd.isna(v10):
                continue
            d.append((f"{sp} C {kind}", r.cm, v10, r.T_C, float(np.hypot(u10, r.uncertainty_C))))
    for kind in ("label", "trace"):
        sub = [x for x in d if x[0].endswith(kind)]
        ln, det = summarize(f"MTI chart, {'printed labels' if kind == 'label' else 'traced curve'} (both set points)",
                            sub, "C", other="Run 2", tname="position", tunit="cm")
        out.append(ln)
        if kind == "trace":
            out += [""] + det
    return out


def run4_vibration() -> list[str]:
    """Run 4's Amick 2005 vibration criteria (structural/literature/criteria_A.json) against Run 10's table."""
    import json
    crit = json.load(open(VD.parent / "structural" / "literature" / "criteria_A.json", encoding="utf-8"))["criteria"]
    r4 = {c["id"]: c for c in crit if c["source_key"] == "amick2005evolving"}
    t = read(VD / "vibration" / "amick2005_vibration_criteria.csv").set_index("criterion")
    rows = []
    for x in "ABCDEFG":
        rows.append((f"VC-{x} velocity, um/s (Table 1)", r4[f"vc_{x}_velocity"]["value"], t.loc[f"VC-{x}", "velocity_table1_um_s"]))
        rows.append((f"VC-{x} velocity, uin/s", r4[f"vc_{x}_velocity_uin"]["value"], t.loc[f"VC-{x}", "velocity_uin_s"]))
    for x in "AB":
        rows.append((f"VC-{x} acceleration 4-8 Hz, micro-g", r4[f"vc_{x}_accel_4_8Hz"]["value"], t.loc[f"VC-{x}", "accel_4_8Hz_ug"]))
    rows.append(("NIST-A displacement 1-20 Hz, nm", r4["nist_A_displacement"]["value"] * 1000, t.loc["NIST-A", "displacement_1_20Hz_nm"]))
    rows.append(("NIST-A velocity 20-100 Hz, um/s", r4["nist_A_velocity"]["value"], t.loc["NIST-A", "velocity_table1_um_s"]))
    n_ok = sum(abs(float(a) - float(b)) <= 1e-9 * max(abs(float(a)), 1) for _, a, b in rows)
    out = [f"{n_ok} of {len(rows)} values identical.", "", "| Criterion | Run 4 | Run 10 |", "|---|---|---|"]
    out += [f"| {k} | {a:g} | {float(b):g} |" for k, a, b in rows]
    return out


def run5_ratings() -> list[str]:
    """Run 5's HeatWave 102746 operating points and MTI furnace rating against Run 10's part ratings."""
    import ast
    src = (VD.parent / "power-utilities" / "model" / "stage_heater.py").read_text(encoding="utf-8")
    vendor = next(ast.literal_eval(n.value) for n in ast.parse(src).body
                  if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "VENDOR")
    pr = read(VD / "thermal" / "part_ratings_compiled.csv")
    g11 = pr[pr.bom_id == "G11"].set_index("property").limit_value
    rows = []
    for tc, v, a, w in vendor:
        for q, val, unit in (("voltage", v, "V"), ("current", a, "A"), ("power", w, "W")):
            rows.append((f"HeatWave 102746 at {tc:.0f} C, {q} ({unit})", val, g11[f"estimated operation at {tc:.0f} C: {q}"]))
    dev = pd.read_csv(VD.parent / "power-utilities" / "data" / "devices.csv")
    furn = dev[dev.dev == "FURN"].iloc[0]
    g1 = pr[pr.bom_id == "G1"].set_index("property").limit_value
    rows.append(("MTI OTF-1200X-S rated power (VA against kW)", float(furn.nameplate_va), g1["rated power"] * 1000))
    n_ok = sum(abs(float(a) - float(b)) <= 1e-9 * max(abs(float(a)), 1) for _, a, b in rows)
    out = [f"{n_ok} of {len(rows)} values identical.", "", "| Quantity | Run 5 | Run 10 |", "|---|---|---|"]
    out += [f"| {k} | {a:g} | {float(b):g} |" for k, a, b in rows]
    return out


def read(p: Path) -> pd.DataFrame:
    return pd.read_csv(p, comment="#")


def pair_nearest(a: pd.DataFrame, b: pd.DataFrame, key: str, tcol_a: str, tcol_b: str, tol: float):
    """For each row of a, the row of b with the same key and the nearest time within tol."""
    rows = []
    for k, ga in a.groupby(key):
        gb = b[b[key] == k]
        if gb.empty:
            continue
        for _, ra in ga.iterrows():
            j = (gb[tcol_b] - ra[tcol_a]).abs().idxmin()
            if abs(gb.loc[j, tcol_b] - ra[tcol_a]) <= tol:
                rows.append((k, ra, gb.loc[j]))
    return rows


def summarize(name: str, d: list[tuple], unit: str, other: str = "Run 9", tname: str | None = "t", tunit: str = "min") -> tuple[str, list[str]]:
    """d: (label, t, v10, v_other, u_comb)."""
    if not d:
        return f"| {name} | 0 | | | | |", []
    df = pd.DataFrame(d, columns=["label", "t", "v10", "v9", "u"])
    df["diff"] = df.v10 - df.v9
    within = (df["diff"].abs() <= df.u).mean() * 100
    within2 = (df["diff"].abs() <= 2 * df.u).mean() * 100
    rel = (df["diff"].abs() / df[["v10", "v9"]].abs().max(axis=1).replace(0, np.nan)).median() * 100
    line = (f"| {name} | {len(df)} | {df['diff'].mean():+.3g} {unit} | {df['diff'].abs().max():.3g} {unit} | "
            f"{rel:.1f} % | {within:.0f} % / {within2:.0f} % |")
    worst = df.loc[df["diff"].abs().sort_values(ascending=False).index[:3]]
    det = [f"- {name}, largest: {r.label}{f' at {tname} = {r.t:g} {tunit}' if tname else ''}: Run 10 {r.v10:.4g}, "
           f"{other} {r.v9:.4g} {unit} (difference {r['diff']:+.3g}, combined uncertainty {r.u:.3g})".replace("  (", " (")
           for _, r in worst.iterrows()]
    return line, det


def main() -> int:
    lines, details = [], []

    # Li 2016 Fig. 3a (main and inset); Run 10: +/-6 um, +/-0.06 min (main), +/-0.2 um (inset)
    a = read(VD / "growth" / "li2016_fig3a.csv")
    b = read(R9 / "li2016_fig3a.csv")
    for panel, u10, tol in [("main", 6.0, 0.5), ("inset", 0.2, 0.1)]:
        pa, pb = a[a.panel == panel], b[b.panel == panel]
        d = [(panel, ra.time_min, ra.height_um, rb.height_um, float(np.hypot(u10, rb.u_height_um)))
             for _, ra, rb in pair_nearest(pa, pb, "panel", "time_min", "time_min", tol)]
        ln, det = summarize(f"Li 2016 Fig. 3a {panel}: height", d, "um")
        lines.append(ln); details += det

    # Li 2016 Fig. 8b (height) and 8d (density); Run 10: +/-4 um and +/-0.2 ug/mm3, up to +/-12 um and
    # +/-0.6 ug/mm3 for overlapping markers (we take the larger value: conservative)
    a = read(VD / "growth" / "li2016_fig8.csv")
    b = read(R9 / "li2016_fig8bd.csv")
    b["moist"] = b.moisture_ppm.astype(str).str.replace("<", "", regex=False).astype(float)
    a["moist"] = a.moisture_ppm.astype(float)
    for quantity, col10, u10, unit in [("height_um", "height_um", 12.0, "um"),
                                       ("avg_density_ug_per_mm3", "density_ug_per_mm3", 0.6, "ug/mm3")]:
        bb = b[b.quantity == quantity]
        d = [(f"{k:g} ppm", ra.time_min, ra[col10], rb.value, float(np.hypot(u10, rb.u_value)))
             for k, ra, rb in pair_nearest(a, bb, "moist", "time_min", "time_min", 0.6)]
        ln, det = summarize(f"Li 2016 Fig. 8{'b' if quantity == 'height_um' else 'd'}: {quantity.split('_')[0] if quantity == 'height_um' else 'density'}", d, unit)
        lines.append(ln); details += det

    # Meshot 2020 Fig. 6b; Run 10 +/-10 um; Run 9 +/-11 um; Run 9's trace interpolated to Run 10's times
    a = read(VD / "growth" / "meshot2020_fig6b.csv")
    b = read(R9 / "meshot2020_fig6b.csv")
    d = []
    for cat, ga in a.groupby("curve"):
        gb = b[b.catalyst == cat].sort_values("time_min")
        if gb.empty:
            continue
        for _, ra in ga.iterrows():
            if gb.time_min.min() <= ra.time_min <= gb.time_min.max():
                v9 = float(np.interp(ra.time_min, gb.time_min, gb.height_um))
                d.append((cat, ra.time_min, ra.height_um, v9, float(np.hypot(10.0, 11.0))))
    ln, det = summarize("Meshot 2020 Fig. 6b: height", d, "um")
    lines.append(ln); details += det

    # Run 3's independent digitizations (simulation/gas-chemistry/literature/validation_data/)
    R3 = VD.parent / "gas-chemistry" / "literature" / "validation_data"
    lines3, details3 = [], []
    a = read(VD / "gas-chemistry" / "Meshot2009_growth_vs_preheat.csv")
    b = read(R3 / "meshot2009-fig8-kinetics-vs-Tp-pi.csv")
    m = a.merge(b, on=["Ts_C", "Tp_C"], how="inner")
    m["rate10"] = m.rate_fig8a_um_s.fillna(m.rate_fig8d_um_s)
    m["u_rate10"] = np.where(m.rate_fig8a_um_s.notna(), 0.08, 0.03 * m.rate_fig8d_um_s)
    for col10, col3, u, unit, nm in [
        ("rate10", "avg_growth_rate_um_per_s", None, "um/s", "Meshot 2009 Fig. 8: growth rate"),
        ("terminal_height_mm_x", "terminal_height_mm_y", 0.03 * np.sqrt(2), "mm", "Meshot 2009 Fig. 8: terminal height"),
        ("catalyst_lifetime_min_x", "catalyst_lifetime_min_y", 0.3 * np.sqrt(2), "min", "Meshot 2009 Fig. 8: lifetime"),
    ]:
        mm = m.dropna(subset=[col10, col3])
        uu = np.hypot(mm.u_rate10, 0.15) if u is None else np.full(len(mm), u)
        d = [(f"Ts/Tp {r.Ts_C:.0f}/{r.Tp_C:.0f} C", r.Tp_C, r[col10], r[col3], float(uc))
             for (_, r), uc in zip(mm.iterrows(), uu)]
        ln, det = summarize(nm, d, unit, other="Run 3", tname=None)
        lines3.append(ln); details3 += det

    a = read(VD / "gas-chemistry" / "Norinaga2008_reactor_temperature_profiles.csv")
    b = read(R3 / "norinaga2008-fig2-temperature-profiles-pi.csv")
    d = []
    for _, ra in a.iterrows():
        col = f"T_{int(ra.T_iso_nominal_K)}_K"
        if col not in b.columns:
            continue
        bb = b.dropna(subset=[col])
        if bb.empty:
            continue
        j = (bb.x_m - ra.z_m).abs().idxmin()
        if abs(bb.loc[j, "x_m"] - ra.z_m) <= 0.004:
            u10 = 20.0 if "visual" in str(ra.how) else 10.0
            d.append((f"{int(ra.T_iso_nominal_K)} K series, z = {ra.z_m:g} m", ra.z_m, ra.T_K, bb.loc[j, col],
                      float(np.hypot(u10, bb.loc[j, "T_unc_K"]))))
    ln, det = summarize("Norinaga 2008 Fig. 2: wall temperature", d, "K", other="Run 3", tname=None)
    lines3.append(ln); details3 += det

    a = read(VD / "gas-chemistry" / "Norinaga2008_c2h4_pyrolysis_8kPa_major.csv")
    b = read(R3 / "norinaga2008-fig5-ethylene-8kPa-pi.csv")
    m = a.merge(b, left_on=["species", "T_nominal_K"], right_on=["species", "T_iso_K"], how="inner")
    d = [(f"{r.species} at {r.T_nominal_K} K", r.T_nominal_K, r.mole_fraction_x, r.mole_fraction_y,
          float(np.hypot(r.reading_uncertainty_rel * r.mole_fraction_x, r.reading_rel_uncertainty * r.mole_fraction_y)))
         for _, r in m.iterrows()]
    ln, det = summarize("Norinaga 2008 Fig. 5: mole fraction", d, "", other="Run 3", tname=None)
    lines3.append(ln); details3 += det

    # Forest mechanics values both runs transcribed from the same papers
    m9 = read(VD.parent / "mesoscale" / "data" / "forest_modulus_literature.csv").set_index("source_key")
    m10 = read(VD / "forest-mechanics" / "forest_mechanics_compiled.csv")
    pairs = [  # (Run 9 key, Run 10 source_key, Run 10 sample prefix)
        ("poelma2014_uncoated", "Poelma2014", "uncoated"),
        ("abadi2012_LPCVD_70um", "Abadi2012", "LPCVD-shortest"),
        ("abadi2013_Al-coated_edge", "Abadi2013", "LPCVD forest coated"),
        ("pathak2013_interior_pillars", "Pathak2013", "micropillars in the substrate interior"),
        ("pathak2013_edge_pillars", "Pathak2013", "square micropillars"),
    ]
    mech = ["| Run 9 row | Modulus, MPa (Run 10 / Run 9) | Stress, MPa (Run 10 / Run 9) | Recovery, % (Run 10 / Run 9) |",
            "|---|---|---|---|"]
    for k9, s10, pre in pairs:
        r9 = m9.loc[k9]
        r10 = m10[(m10.source_key == s10) & m10["sample"].astype(str).str.startswith(pre)].iloc[0]
        def fmt(v):
            return "" if pd.isna(v) else f"{v:g}" if isinstance(v, (int, float, np.floating)) else str(v)
        rec10 = "" if pd.isna(r10.recovery_fraction) else f"{r10.recovery_fraction * 100:g}"
        mech.append(f"| {k9} | {fmt(r10.modulus_MPa)} / {fmt(r9.modulus_MPa)} | {fmt(r10.stress_MPa)} / "
                    f"{fmt(r9.buckling_or_plateau_stress_MPa)} | {rec10} / {fmt(r9.recovery_percent)} |")

    text = [
        "# Cross-check: Runs 10, 9 and 3 digitized the same figures independently",
        "",
        "Written by `cross_check_other_runs.py`. Run 9's files are in `simulation/mesoscale/data/growth_curves/`;",
        "Run 10's are in `simulation/validation-data/growth/`. The two were made separately, with different",
        "scripts and point-finding methods, from the same open copies of the papers.",
        "",
        "| Comparison | Pairs | Mean difference (Run 10 - Run 9) | Largest difference | Median relative difference | Within 1 / 2 combined uncertainties |",
        "|---|---|---|---|---|---|",
        *lines,
        "",
        "Combined uncertainty: the two files' stated reading uncertainties added in quadrature (for Li 2016",
        "Fig. 8, Run 10's larger value for overlapping markers is used throughout).",
        "",
        "Largest differences:",
        "",
        *details,
        "",
        "## Run 3's digitizations of the same gas-chemistry figures",
        "",
        "Run 3 (`simulation/gas-chemistry/literature/validation_data/`, files ending `-pi.csv`) digitized",
        "Meshot 2009 Fig. 8 and Norinaga 2008 Figs. 2 and 5 separately. Same columns as above; for",
        "Meshot 2009, Run 10's panel (a) rate is used where it exists, otherwise its panel (d) rate.",
        "",
        "| Comparison | Pairs | Mean difference (Run 10 - Run 3) | Largest difference | Median relative difference | Within 1 / 2 combined uncertainties |",
        "|---|---|---|---|---|---|",
        *lines3,
        "",
        "Largest differences:",
        "",
        *details3,
        "",
        "## Forest mechanics values both runs transcribed",
        "",
        "Run 9's `simulation/mesoscale/data/forest_modulus_literature.csv` against Run 10's",
        "`forest-mechanics/forest_mechanics_compiled.csv`, for the rows taken from the same papers:",
        "",
        *mech,
        "",
        "Every modulus and stress agrees (Run 9 gives Pathak 2013's plateau stress as the reported range",
        "0.15-0.3 MPa; Run 10 gives its midpoint, 0.225, with the range in the definition). The Pathak 2013",
        "recovery values differ because the source gives two per pillar type (SI Fig. S8b table: 65.6 and",
        "63.4 % after unloading from the plateau, 57.9 and 39.8 % after densification). Run 9 took the",
        "plateau values; Run 10's `recovery_fraction` holds the post-densification values, and its notes",
        "give both. Neither is an error, but a user comparing the two files should know which is which.",
        "Run 6's `simulation/forest-mechanics/literature/calibration-data.csv` (rows Pathak2013density) gives",
        "the same Pathak 2013 numbers: 9.11 MPa (6.4-11.8), 20 rising to 31 MPa, 0.15-0.3 MPa, and recovery",
        "63.4 / 39.8 % (edge) and 65.6 / 57.9 % (interior), before / after densification.",
        "",
        "## Run 7's transcription of the same kinetics table",
        "",
        "Run 7's `simulation/infiltration/literature/data-extract.csv` (source_key Li2008) gives Li et al. 2008",
        "Table 1 as A = 72.4, 13.5 and 4.71e5 m/s, EA = 155.0, 126.0 and 217.0 kJ/mol, k(1368 K) = 8.74e-5,",
        "2.09e-4 and 2.44e-3 m/s and inhibition constants 1.104, 3.269 and 0.5887 for C2H4, C2H2 and C6H6:",
        "identical to `infiltration/pyc_deposition_rate_ethylene_compiled.csv` (Run 7 cites the accepted",
        "manuscript's p. 18, Run 10 the published layout's p. 1099).",
        "",
        "## Run 8's ReaxFF reference values from Zou et al. 2012",
        "",
        "Run 8's `simulation/md/literature/reference_values.csv` quotes six ReaxFF-against-DFT comparisons",
        "from Zou, van Duin and Sorescu 2012 (Top. Catal. 55, 391; doi 10.1007/s11244-012-9796-0), read",
        "separately from Run 10's `md-mesoscale/zou2012_reaxff_fech_scalars.csv`. The numbers in each pair",
        "(DFT or experiment, and the ReaxFF value, as sets):",
        "",
        *run8_zou(),
        "",
        "## Run 2's digitization of the MTI furnace profile",
        "",
        "Run 2 (`simulation/cfd/literature/mti_profile_digitized.csv`) digitized MTI's temperature-distribution",
        "chart for the OTF-1200X-S separately from Run 10's `furnace/mti_otf1200xs_temperature_profile.csv`. Run 2",
        "gives x from the center in mm, which is (chart cm - 10.5) x 10; Run 10's traced curve is interpolated",
        "to Run 2's positions, and the printed labels are compared directly. Run 2 calls the lower curve 450 C,",
        "Run 10 about 445 C (the chart does not state its set points).",
        "",
        "| Comparison | Pairs | Mean difference (Run 10 - Run 2) | Largest difference | Median relative difference | Within 1 / 2 combined uncertainties |",
        "|---|---|---|---|---|---|",
        *run2_mti(),
        "",
        "## Run 4's vibration criteria from Amick et al. 2005",
        "",
        "Run 4's `simulation/structural/literature/criteria_A.json` (entries with source key",
        "`amick2005evolving`) against Run 10's `vibration/amick2005_vibration_criteria.csv`:",
        "",
        *run4_vibration(),
        "",
        "## Run 5's heater and furnace ratings",
        "",
        "Run 5's `simulation/power-utilities/model/stage_heater.py` (`VENDOR`, from HeatWave drawing 102746",
        "rev A1, note 1) and `data/devices.csv` (furnace nameplate) against Run 10's",
        "`thermal/part_ratings_compiled.csv`:",
        "",
        *run5_ratings(),
        "",
    ]
    OUT.write_text("\n".join(text), encoding="utf-8")
    print("\n".join(text))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
