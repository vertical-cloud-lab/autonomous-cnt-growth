"""Which of Run 10's 92 literature datasets the truth uses, how, and how well it fits each.

    python -m twin.calibration_report        # -> twin/out/truth/calibration.md

Reads Run 10's index (``twin/data/literature/run10_INDEX.csv``, copied from ``simulation/validation-data/INDEX.csv``
on ``claude/simulation-wave`` at f041611) and the calibration outputs that ``twin/calibrate_truth.py`` writes.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
LIT = HERE / "data" / "literature"
OUT = HERE / "out" / "truth"

FIT, PRIOR, READ, NA = "fitted", "used (prior or noise)", "read, not fitted", "not applicable"

# dataset -> (status, how it is used, or why not)
STATUS = {
    # growth truth, stage B (the joint least-squares fit)
    "Meshot2009_growth_vs_preheat": (FIT, "initial rate, terminal height (lower bounds where flagged) and lifetime against substrate and preheat temperature; SabreTube offsets"),
    "meshot2008_fig2_insitu_height": (FIT, "four in-situ curves (10 points each) at four preheats; also stage A"),
    "bedewy2009_fig2b_insitu_height": (FIT, "the self-terminated curve; also stage A"),
    "gravimetric_bedewy2011_fig6_areal_mass_kinetics": (FIT, "areal mass at 100 to 400 s (X-ray mapped)"),
    "li2016_fig8": (FIT, "height and mean density at four water levels; also stage A (4 curves)"),
    "li2016_fig8c": (FIT, "initial rate against water"),
    "bedewy2009_fig3_mass_density_kinetics": (FIT, "height and areal mass against time (panel A)"),
    "run_to_run_variation": (FIT, "Oliver 2013's mean height and density; its 15 % height and 23 % density CVs size the run-to-run scatter (calibrate_noise)"),
    "plata2009_preheat_summary": (FIT, "terminal thickness, average rate and growth time against preheat; Plata offsets"),
    "byu_baseline_growth": (FIT, "31 BYU heights (Moulton 2010, Song 2011, Robison 2015, Kane 2018 and others), no offset: the absolute anchor"),
    "byu_forest_density": (FIT, "tube diameters (Roberts 2023, Kane 2018), number density (Kane 2018) and Jensen 2012's typical density (weighted low)"),
    "growth_kinetics_vs_T_compiled": (FIT, "Hart 2006's 8 nm and Bedewy 2009's 11 nm diameters; its growth activation energies (1.4, 1.5 and 2.0 eV) bracket the fitted E_v of 1.44 eV"),
    "bedewy2009_fig2c_hermans_vs_depth": (FIT, "Hermans profile of the self-terminated forest"),
    "meshot2008_fig5_hermans_vs_height": (FIT, "Hermans profile of the 1010 °C preheat forest"),
    "bedewy2009_fig4_hermans_vs_depth_time": (FIT, "Hermans maps of forests grown 2.5 to 30 min"),
    "Norinaga2008_c2h4_pyrolysis_8kPa_major": (FIT, "C2H4 left after 0.5 s against temperature: the preheat rate constant and its activation energy"),
    "Norinaga2007_c2h4_pyrolysis_1173K_vs_time_pressure": (FIT, "C2H4 left against time and pressure: the pressure order"),
    # growth truth, stage A only (per-curve fits that set the shape k against temperature)
    "hart2006_insitu_kinetics": (FIT, "stage A: 20 in-situ curves; their shapes set k against temperature"),
    "li2016_fig3a": (FIT, "stage A: the main curve"),
    "plata2009_preheat_kinetics": (FIT, "stage A: 5 curves"),
    "meshot2020_fig6b": (FIT, "stage A: 2 curves; also the seasoning effect's form (mass rate held while the height rate rose)"),
    "Nessim2009thesis_height_vs_time": (FIT, "stage A: one curve to 45 min"),
    # property truth
    "brieland2014_ald_modulus_strength_vs_density": (FIT, "property fit: the as-grown modulus point"),
    "cebeci2014_modulus_vs_volume_fraction": (FIT, "property fit: modulus at 1, 10 and 20 vol. %"),
    "forest_waviness_vs_volume_fraction": (FIT, "property fit: modulus at 1 vol. % with its measured waviness"),
    "yaglioglu2012_fixed_vs_floating_catalyst": (FIT, "property fit: three moduli with diameters 8 to 90 nm"),
    "forest_mechanics_compiled": (FIT, "property fit: run 6's classes S, L, M and D (recovery, loss, buckling stress) and Abadi 2012's recovery"),
    # priors and noise
    "gravimetric_balance_noise_compiled": (PRIOR, "noise: balance 1 sigma 0.02 mg for the density from weighing"),
    "meshot2020_fig2_serial_wafer_runs": (PRIOR, "noise: the 7 to 12 % across-wafer spread sized the 5 to 6 % stripe-to-stripe scatter; the run-to-run rise informed the seasoning hidden effect"),
    "forest_mechanics_anisotropy": (PRIOR, "prior: the transverse and shear modulus fractions r_t and r_g"),
    "pathak2013si_figS9_micropillar_cycles": (PRIOR, "prior: the order of the cyclic peak decay and the later cycles' loss (assumed forms)"),
    # read, not fitted
    "Nessim2009thesis_height_vs_preheat": (READ, "a 475 °C growth zone on Ta/Cu, below the box and on another stack; the preheat response is fitted on Meshot 2009 and Plata 2009"),
    "forest_mechanics_density_gradient": (READ, "a number-density proxy along a pillar; the truth's density profile comes from the live fraction instead"),
    "fagergren2018_diameter_vs_density": (READ, "infiltrated column diameters; the twin does not infiltrate"),
    "wittmaack2018phd_vacnt_mesoscopic_compression_summary": (READ, "mesoscale simulations, not measurements; left out of the property fit"),
    "Nessim2011_pah_vs_preheat": (READ, "PAHs against preheat; the tar term (a_pah, n_pah) is fitted on growth data, and these partial pressures would need a species model"),
    "Nessim2011_effluent_vs_preheat": (READ, "effluent composition against preheat; same reason"),
    "Norinaga2006_c2h4_pyrolysis_1173K_carbon_yields": (READ, "carbon yields beyond C2H4 conversion; the preheat model tracks conversion only"),
    "Viteri2025_c2h4_pyrolysis_1atm_light_gases": (READ, "3 rows at 1275 to 1475 K, above the preheater's 1273 K limit"),
    "gravimetric_insitu_growth_rates_compiled": (READ, "mass rates in other reactors and gases; mass kinetics are fitted on Bedewy 2009 and 2011"),
    "gravimetric_martinezhansen2021_figII13_thermobalance_run": (READ, "a thermobalance run in another system"),
    "gravimetric_martinezhansen2021_figIV26_flow_effect": (READ, "flow effect in a thermobalance; the truth's flow effect enters through residence and preheat"),
    "gravimetric_zas2025_fig8_methane_femo_thermobalance": (READ, "methane on FeMo, outside the C2H4 box"),
    "meshot2020_fig6b_inset": (READ, "rate against time for the curves fitted from Fig. 6b"),
    "forest_mechanics_temperature": (READ, "properties against test temperature; the twin tests at room temperature"),
    "pathak2012si_figS1_viscoelastic": (READ, "viscoelastic response; the twin reports the quasi-static modulus"),
    "poelma2014_fig2b_pillar_force_displacement": (READ, "one pillar's force-displacement curve; class values come from forest_mechanics_compiled"),
    # not applicable
    "li2016_fig3b": (NA, "heat-up of a boat in a hot-wall furnace; the cell's heat-up is in the facility's cycle model"),
    "Norinaga2008_reactor_temperature_profiles": (NA, "the pyrolysis reactor's own temperature profile"),
}
FOLDER_NA = {
    "thermal": "material and part properties for the heat-flow and design models, not a growth or property response",
    "furnace": "hot-wall furnace profiles and setpoint offsets; the cell's coupon map comes from ping J's heat-flow model",
    "vibration": "floor vibration criteria for the instrument",
    "infiltration": "carbon infiltration after growth; the twin's truth does not infiltrate (twin/PORTING.md)",
    "md-mesoscale": "ReaxFF and mesoscale-model parameters, below the truth's level of description",
}


def status_table(index: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for r in index.itertuples():
        folder = r.file.split("/")[0]
        st, how = STATUS.get(r.dataset, (NA, FOLDER_NA.get(folder, "not used")))
        rows.append(dict(folder=folder, dataset=r.dataset, rows=r.rows, status=st, how=how))
    return pd.DataFrame(rows)


def fit_table() -> pd.DataFrame:
    d = pd.read_csv(OUT / "calibration_per_dataset.csv")
    return d


def stage_a_table() -> pd.DataFrame:
    c = pd.read_csv(OUT / "curve_fits.csv")
    return c.groupby("dataset").agg(curves=("r2", "size"), r2_median=("r2", "median"), r2_min=("r2", "min"),
                                    k_median=("k", "median")).reset_index()


def main():
    index = pd.read_csv(LIT / "run10_INDEX.csv")
    st = status_table(index)
    gp = json.loads((HERE / "data" / "truth_growth_params.json").read_text())
    mp = json.loads((HERE / "data" / "truth_mech_params.json").read_text())
    nz = json.loads((HERE / "data" / "truth_noise_params.json").read_text())
    counts = st.status.value_counts()
    L = ["# Calibration of the twin's truth against Run 10's literature datasets", "",
         "Written by `python -m twin.calibration_report` from `twin/out/truth/*.csv` and the calibrated parameter files. "
         f"Run 10's index lists {len(st)} datasets (`simulation/validation-data/INDEX.csv` on `claude/simulation-wave` at "
         "f041611; copied to `twin/data/literature/run10_INDEX.csv`, and the 34 files the truth reads are copied next to it "
         "with their sha256 in `MANIFEST.json`). The Einarsson 2008 curves come from `simulation/growth-kinetics/data/`.", "",
         "| Status | Datasets |", "|---|---|"]
    for k in (FIT, PRIOR, READ, NA):
        L.append(f"| {k} | {int(counts.get(k, 0))} |")
    L += ["", "## Fit quality", "",
          f"**Growth truth** (stage B, a joint least-squares fit of {len(gp['fitted'])} constants, 3 reactor-family offsets "
          f"on rate and lifetime, and a hot-wall residence nuisance): reduced chi-square {gp['chi2_reduced']:.2f} over "
          f"{gp['n_residuals']} residuals. Errors are in log units (0.10 is about 10 %) except the Hermans parameter "
          "(absolute). `within 2 sigma` is the share of points within twice their assigned uncertainty.", "",
          "| Dataset | Observable | n | RMSE | bias | within 2 sigma |", "|---|---|---|---|---|---|"]
    for r in fit_table().itertuples():
        L.append(f"| {r.dataset} | {r.observable} | {r.n} | {r.rmse:.3f} | {r.bias:+.3f} | "
                 f"{'' if pd.isna(r.within_2sigma) else f'{r.within_2sigma:.0%}'} |")
    L += ["", "**Stage A** (each in-situ curve fitted on its own with the stretched-exponential law and a collective stop):",
          "", "| Dataset | Curves | R² median | R² min | shape k median |", "|---|---|---|---|---|"]
    for r in stage_a_table().itertuples():
        L.append(f"| {r.dataset} | {r.curves} | {r.r2_median:.4f} | {r.r2_min:.3f} | {r.k_median:.2f} |")
    mpts = pd.read_csv(OUT / "calibration_mech_points.csv")
    L += ["", f"**Property truth** ({len(mp['fitted'])} constants; points at their own density, alignment, diameter and "
          "strain):", "", "| Dataset | Observable | measured | truth |", "|---|---|---|---|"]
    for r in mpts.itertuples():
        L.append(f"| {r.dataset} | {r.observable} | {r.value:g} | {r.model:.3g} |")
    a = nz["achieved"]
    L += ["", f"**Noise**: the run-to-run log scatter (rate {nz['noise']['run_lv']:.3f}, lifetime {nz['noise']['run_lt']:.3f}, "
          f"tube density {nz['noise']['run_ln']:.3f}) reproduces Oliver 2013's CVs at its standard recipe: height "
          f"{a['cv_H']:.1%} (target {nz['target']['cv_H']:.0%}), density {a['cv_rho']:.1%} (target {nz['target']['cv_rho']:.0%}).",
          "", "## Known misfits", "",
          "- Terminal heights in Meshot 2009 and Plata 2009 scatter about 2x around the truth (log RMSE 0.77 and 0.75); "
          "the tallest SabreTube forests (3.3 to 3.7 mm) are under-predicted up to 2x.",
          "- Mean density falls 1.7x from 3 to 20 min in the truth, against 2.9x to 5.1x in Li 2016; the early forest "
          "(60 to 70 mg/cm³ at 3 min) is under-predicted.",
          "- Oliver 2013's density is over-predicted 1.9x and the tube number density 2.2x (Bedewy 2009, Kane 2018); "
          "Jensen 2012's cited typical density (0.009 g/cm³, weighted low) is 9.7x below the truth at its recipe.",
          "- Plata 2009 needs a rate offset of +2.7 in log units (its platform temperature is not given; 775 °C assumed).",
          "- Long BYU growths are under-predicted (Kane 2018: 1300 µm at 50 min against 540 µm).",
          "- Two constants sit at their bounds: the Langmuir saturation pressure p_sat (300) and the carbon-cliff pressure "
          "p_c (600), so the over-supply cliff is effectively off in the box.",
          "- The fitted Fe optimum for rate is 1.24 nm, against Moulton 2010's 3 nm at BYU (the BYU rows carry little "
          "weight against the SabreTube and hot-wall series).",
          "- Cyclic forms are assumed (run 6 calls cyclic recovery and damping unvalidated).",
          "- The cell itself has no data yet: its absolute rate, cooling and preheat residence carry over from BYU's "
          "hot-wall furnace and the literature reactors.",
          "", "## All datasets", "", "| Folder | Dataset | Rows | Status | How it is used, or why not |", "|---|---|---|---|---|"]
    order = {FIT: 0, PRIOR: 1, READ: 2, NA: 3}
    st = st.assign(o=st.status.map(order)).sort_values(["o", "folder", "dataset"])
    for r in st.itertuples():
        L.append(f"| {r.folder} | {r.dataset} | {r.rows} | {r.status} | {r.how} |")
    L += ["", "## Assumptions stated in the fit", ""]
    from twin.calibrate_truth import build_datasets
    for d in build_datasets():
        L.append(f"- **{d['name']}{' [' + d['curve'] + ']' if 'curve' in d else ''}**: {d.get('notes', '')}")
    seen = set()
    L2 = []
    for line in L:
        if line.startswith("- **meshot2008_fig2_insitu_height ["):
            if "m8" in seen:
                continue
            seen.add("m8")
            line = line.replace(line[line.index("["):line.index("]") + 1], "[four preheats]")
        L2.append(line)
    (OUT / "calibration.md").write_text("\n".join(L2) + "\n")
    return OUT / "calibration.md", counts


if __name__ == "__main__":
    p, c = main()
    print(p, dict(c))
