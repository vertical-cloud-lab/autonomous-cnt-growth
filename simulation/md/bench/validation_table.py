#!/usr/bin/env python3
"""Collect run 8's force-field tests into one table (markdown and CSV): each quantity, the reference
(DFT or experiment, with its source in ../literature/reference_values.csv), and the values for the
screened sets. Writes out/validation_table.md and out/validation_table.csv.

    python validation_table.py
"""
import csv
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent / "out"
KCAL = 23.0605478


def j(name):
    p = OUT / name
    return json.loads(p.read_text()) if p.exists() else {}


def main():
    sets = {"Islam 2016 (C/H/Fe)": "islam2016", "Shin 2015 (C/H/O/Fe/S/Cr)": "shin2015",
            "Aryanpour 2010 (LAMMPS Fe_O_C_H)": "aryanpour2010_lammps"}
    base = {k: j(f"{v}.json").get("results", {}) for k, v in sets.items()}
    extra = {k: j(f"{v}_extra.json").get("results", {}) for k, v in sets.items()}
    zou = j("islam2016_zou2012_tests.json")
    neb = j("islam2016_neb_not_converged.json")
    drag = j("islam2016_drag.json")
    mig = j("islam2016_migration.json")
    hs = j("islam2016_h_sites.json")

    def g(d, k, f=1.0):
        v = d.get(k)
        return None if v is None or isinstance(v, (dict, list, str)) else v * f

    rows = [
        # quantity, unit, reference value, reference source, getter
        ("bcc Fe lattice constant", "Å", "2.855 (expt, 0 K); 2.83-2.85 (DFT)", "Dragoni 2018; Xu 2017",
         lambda k: g(base[k], "bcc_a0_A")),
        ("bcc Fe cohesive energy", "eV/atom", "4.28 (expt)", "Kittel via Lee 2014", lambda k: g(base[k], "bcc_Ecoh_eV")),
        ("bcc Fe bulk modulus", "GPa", "170 (expt); 182-200 (DFT)", "Dragoni 2018", lambda k: g(base[k], "bcc_B_GPa")),
        ("fcc minus bcc energy", "eV/atom", "0.158 (DFT, Zou 2012 training)", "Zou 2012 p. 393",
         lambda k: g(base[k], "fcc_minus_bcc_eV")),
        ("Fe vacancy formation", "eV", "2.0-2.2 (DFT); 1.6-2.2 (expt)", "Dragoni 2018",
         lambda k: g(base[k], "vacancy_formation_eV")),
        ("Fe(100) surface energy", "J/m²", "2.54 (DFT PBE)", "Dragoni 2018", lambda k: g(base[k], "Fe100_surface_energy_J_m2")),
        ("Fe(110) surface energy", "J/m²", "2.50 (DFT PBE)", "Dragoni 2018", lambda k: g(base[k], "Fe110_surface_energy_J_m2")),
        ("graphite cohesive energy", "eV/atom", "7.37 (expt)", "Brewer via Shin 2014", lambda k: g(base[k], "graphite_cohesive_eV")),
        ("diamond minus graphite", "eV/atom", "0.02 (expt)", "Hepburn 2013", lambda k: g(base[k], "diamond_minus_graphite_eV")),
        ("C2H4 + H2 -> C2H6", "eV", "-1.41 (expt, 298 K enthalpies)", "NIST WebBook", lambda k: g(base[k], "rxn_C2H4_H2_to_C2H6_eV")),
        ("C2H4 -> C2H2 + H2", "eV", "+1.81 (expt, 298 K enthalpies)", "NIST WebBook", lambda k: g(base[k], "rxn_C2H4_to_C2H2_H2_eV")),
        ("2 CH4 -> C2H4 + 2 H2", "eV", "+2.10 (expt, 298 K enthalpies)", "NIST WebBook", lambda k: g(base[k], "rxn_2CH4_to_C2H4_2H2_eV")),
        ("C in bcc Fe, solution energy vs graphite (relaxed site)", "eV", "0.58-0.74 (DFT); 0.60-0.78 (expt)",
         "Hepburn 2013; Jiang & Carter 2003; Domain 2004", lambda k: g(base[k], "C_oct_Esol_vs_graphite_eV")),
        ("C in bcc Fe, migration barrier", "eV", "0.86 (DFT); 0.87 (expt)", "Jiang & Carter 2003; Wert 1950",
         lambda k: (neb.get("barrier_eV") if k.startswith("Islam") and neb.get("converged") else
                    g(base[k], "C_bcc_migration_T_minus_O_eV"))),
        ("Fe3C formation vs bcc Fe + graphite", "eV/atom", "+0.01 (DFT); +0.05 (expt)", "Lee 2014 (quoted)",
         lambda k: g(base[k], "Fe3C_dHf_eV_per_atom")),
        ("H in bcc Fe, tetrahedral, vs ½ H2", "eV", "0.22-0.24 (DFT, no ZPE)", "Kholtobina 2020; Hayward 2019",
         lambda k: g(base[k], "H_tet_Esol_vs_halfH2_eV")),
        ("C on Fe(110) vs C atom", "eV", "-7.60 (PW91); -6.99 (RPBE)", "Xu 2017 Table 1",
         lambda k: g(base[k], "C_ads_Fe110_hollow_vs_atom_eV")),
        ("C on Fe(100) hollow vs C atom", "eV", "-7.1 (RPBE)", "Chaudhary 2023", lambda k: g(base[k], "C_ads_Fe100_hollow_vs_atom_eV")),
        ("H on Fe(110) vs H atom", "eV", "-3.02 (PW91); -2.88 (expt)", "Xu 2017; Kurz & Hudson (quoted)",
         lambda k: (g(base[k], "H_ads_Fe110_vs_halfH2_eV") - 4.7146 / 2) if g(base[k], "H_ads_Fe110_vs_halfH2_eV") is not None else None),
        ("C2H4 on Fe55 (flat, best site)", "eV", "-1.72 (C09-vdW-DF)", "Orbán & Höltzl 2024",
         lambda k: (extra[k].get("C2H4_Fe55_best") or {}).get("E_ads_eV")),
        ("C2H2 on Fe55 (flat, best site)", "eV", "-3.58 (C09-vdW-DF)", "Orbán & Höltzl 2024",
         lambda k: (extra[k].get("C2H2_Fe55_best") or {}).get("E_ads_eV")),
    ]
    with open(OUT / "validation_table.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["quantity", "unit", "reference", "reference_source"] + list(sets))
        for q, u, r, s, fn in rows:
            w.writerow([q, u, r, s] + [("" if fn(k) is None else round(fn(k), 3)) for k in sets])
    lines = ["| Quantity | Unit | Reference | " + " | ".join(sets) + " |", "|---|---|---|" + "---|" * len(sets)]
    for q, u, r, s, fn in rows:
        vals = []
        for k in sets:
            v = fn(k)
            vals.append("n/a" if v is None else f"{v:.3g}" if abs(v) < 100 else f"{v:.0f}")
        lines.append(f"| {q} | {u} | {r} | " + " | ".join(vals) + " |")
    # Reproduction check: a third party ran the same Islam et al. parameters in LAMMPS (Mun et al. 2021,
    # arXiv:2109.01712, Tables 4, 8 and 10, "ReaxFF" column). Agreement says the file fetched by
    # ../ffields/fetch_ffields.sh is the published set and that the property scripts here are set up right.
    isl = base["Islam 2016 (C/H/Fe)"]
    mun = [("bcc Fe lattice constant (Å)", 2.85, g(isl, "bcc_a0_A")),
           ("bcc Fe cohesive energy (eV/atom)", 4.345, g(isl, "bcc_Ecoh_eV")),
           ("bcc Fe bulk modulus (GPa)", 156.3, g(isl, "bcc_B_GPa")),
           ("Fe vacancy formation (eV)", 2.52, g(isl, "vacancy_formation_eV")),
           ("H in bcc Fe, dilute heat of solution (eV)", 0.44, g(isl, "H_tet_Esol_vs_halfH2_eV"))]
    lines += ["", "Reproduction check: the same Islam 2016 parameters run in LAMMPS by a third party "
              "(Mun et al. 2021, arXiv:2109.01712, Tables 4, 8 and 10):", "",
              "| Quantity | Mun et al. 2021, ReaxFF column | This run | Difference |", "|---|---|---|---|"]
    for q, ref, v in mun:
        lines.append(f"| {q} | {ref} | " + ("n/a | n/a |" if v is None else f"{v:.3g} | {100 * (v - ref) / ref:+.1f} % |"))
    lines.append("\nThe bulk modulus here is from an energy-volume fit; Mun et al. used elastic constants. Their "
                 "Table 8 also lists the C dilute heat of solution (ReaxFF 1.05 eV against their reference 1.1 eV) "
                 "with a reference state the table does not state, so it is not compared here.")
    if zou:
        lines += ["", "Zou et al. 2012 test cases with Islam 2016 (published values: Zou 2012 ReaxFF; DFT or expt):", "",
                  "| Quantity | Zou 2012 ReaxFF | DFT or expt | Islam 2016 |", "|---|---|---|---|",
                  f"| fcc minus bcc (kcal/mol) | 3.17 | 3.64 | {zou.get('fcc_minus_bcc_kcal_per_mol', float('nan')):.2f} |",
                  f"| Surface energy ratio (100)/(110), per surface atom | {14.5 / 9.96:.3f} | {14.38 / 9.78:.3f} | "
                  f"{zou.get('surface_ratio_100_over_110_per_atom', float('nan')):.3f} |",
                  f"| Fe3C heat of formation (kcal/mol per Fe3C) | +5.94 | +4.14 (QM), +4.37 (expt) | "
                  f"{zou.get('Fe3C_dHf_relaxed_kcal_per_mol_fu', float('nan')):+.2f} (relaxed cell), "
                  f"{zou.get('Fe3C_dHf_measured_cell_kcal_per_mol_fu', float('nan')):+.2f} (measured cell) |"]
        if "H2_Fe100_reaction_energy_kcal" in zou:
            sc = zou["H2_Fe100_scan"]
            ev = [x["E_vs_slab_plus_gas_H2_kcal"] for x in sc]
            # a point more than 3 kcal/mol above both neighbors is a trapped relaxation or a bond-order
            # cutoff jump, not the path; report the barrier with and without such points
            bad = [i for i in range(1, len(ev) - 1) if ev[i] - max(ev[i - 1], ev[i + 1]) > 3.0]
            good = [i for i in range(len(ev)) if i not in bad]
            i2 = max(good, key=lambda i: ev[i])
            lines.append(f"| H2 dissociation on Fe(100), reaction energy (kcal/mol) | -16.99 | about -15 | "
                         f"{zou['H2_Fe100_reaction_energy_kcal']:.2f} |")
            note = (f"; with the point at {sc[bad[0]]['d_HH_A']:.2f} Å, which sits "
                    f"{ev[bad[0]] - max(ev[bad[0] - 1], ev[bad[0] + 1]):.1f} kcal/mol above both neighbors: "
                    f"{zou['H2_Fe100_barrier_vs_first_point_kcal']:.2f}") if bad else ""
            lines.append(f"| H2 dissociation on Fe(100), barrier along the restrained path, from the first point "
                         f"(kcal/mol) | 4.06 | 3.87 | {ev[i2] - ev[0]:.2f} at H-H {sc[i2]['d_HH_A']:.2f} Å{note}; "
                         f"the highest point is {ev[i2]:.2f} kcal/mol relative to gas H2 |")
    if hs.get("rows"):
        lines += ["", "H binding by site and coverage (Zou 2012, Fig. 4; vs ½ H2, eV):", "",
                  "| Surface | Site | Coverage | QM | Zou 2012 ReaxFF | Islam 2016 |", "|---|---|---|---|---|---|"]
        for r in hs["rows"]:
            lines.append(f"| ({r['face']}) | {r['site']} | {r['coverage']} | {r['zou2012_qm_eV']} | "
                         f"{r['zou2012_reaxff_eV']} | {r['E_bind_eV']:.3f} |")
        lines.append(f"\nMean absolute difference from QM: {hs['mae_vs_qm_eV']:.2f} eV "
                     f"({hs['mae_vs_qm_without_top_eV']:.2f} eV without top sites); from Zou 2012 ReaxFF: "
                     f"{hs['mae_vs_zou_reaxff_eV']:.2f} eV.")
    if mig.get("cells") or drag:
        c4 = mig.get("cells", {}).get("4x4x4", {})
        c5 = mig.get("cells", {}).get("5x5x5", {})
        isl = base["Islam 2016 (C/H/Fe)"]
        emin = isl.get("C_oct_Esol_vs_graphite_eV")  # the relaxed (off-center) site
        lines += ["", "C hop in bcc Fe (Islam 2016). The symmetric octahedral site is not a minimum: C relaxes "
                  "0.29 Å off center."]
        if c4 and emin is not None:
            p0 = c4["path"][0]["E_vs_graphite_eV"]
            pT = c4["path"][-1]["E_vs_graphite_eV"]
            pmax = max(x["E_vs_graphite_eV"] for x in c4["path"])
            lines.append(f"- Relative to the off-center minimum (4x4x4 cell): symmetric octahedral site "
                         f"{p0 - emin:+.2f} eV, relaxed tetrahedral site (the saddle in DFT) {pT - emin:+.2f} eV, "
                         f"highest point of the pinned octahedral-tetrahedral line {pmax - emin:+.2f} eV. "
                         f"The 5x5x5 cell moves the line's points by at most "
                         f"{max(abs(x['dE_eV'] - y['dE_eV']) for x, y in zip(c4['path'], c5.get('path', c4['path']))):.2f} eV.")
        if drag:
            lines.append(f"- Straight-line drag between two neighboring off-center minima ({drag['cell']} cell, "
                         f"{len(drag['profile'])} points, hop {drag['hop_length_A']:.2f} Å): highest point "
                         f"{drag['barrier_upper_bound_eV']:.2f} eV (upper bound on the hop barrier).")
        if neb:
            lines.append("- An ASE climbing-image NEB through LAMMPSlib (neb_c_bcc.py) did not converge: its images left "
                         "the path, so it gives no barrier (out/islam2016_neb_not_converged.json).")
    (OUT / "validation_table.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
