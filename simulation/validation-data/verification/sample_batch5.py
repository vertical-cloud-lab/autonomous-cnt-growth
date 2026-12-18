"""Blind sample for the batch 5 independent re-check.

Picks a fixed random sample of data rows from each dataset in batch 5's scope and prints only the
columns that identify a row (source, location, curve or series, the independent variable, sample
labels), with every value column masked, so the checker can read the source before seeing the CSV
value. With --reveal PATH it writes the same rows with all columns to PATH (open it only after the
reading is written down).

Usage (from the repository root or anywhere):
    python simulation/validation-data/verification/sample_batch5.py
    python simulation/validation-data/verification/sample_batch5.py --reveal /tmp/batch5_reveal.csv
    python simulation/validation-data/verification/sample_batch5.py --only gravimetric_zas --reveal /tmp/z.csv

The seed is fixed (numpy default_rng(20261211)); datasets are sampled in the order listed, so the
sample is reproducible as long as the files' data rows do not change.
"""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 20261211
ROOT = Path(__file__).resolve().parents[1]

# (dataset path, identifying columns, number of rows, eligible-row filter or None)
SCOPE = [
    ("growth/gravimetric_bedewy2011_fig6_areal_mass_kinetics.csv",
     ["curve", "time_s"], 5, None),
    ("growth/gravimetric_martinezhansen2021_figII13_thermobalance_run.csv",
     ["curve", "time_min"], 5, None),
    ("growth/gravimetric_martinezhansen2021_figIV26_flow_effect.csv",
     ["flow_case", "quantity", "time_min"], 5, None),
    ("growth/gravimetric_zas2025_fig8_methane_femo_thermobalance.csv",
     ["catalyst", "time_min"], 5, None),
    ("growth/gravimetric_balance_noise_compiled.csv",
     ["source_key", "location", "instrument", "quantity"], 6,
     lambda d: d["source_key"] != "MettlerTGADSC3"),
    ("growth/gravimetric_insitu_growth_rates_compiled.csv",
     ["source_key", "location", "quantity"], 6,
     lambda d: d["source_key"] != "Bedewy2011"),
    ("forest-mechanics/brieland2014_ald_modulus_strength_vs_density.csv",
     ["point", "coated"], 4, None),
    ("forest-mechanics/yaglioglu2012_fixed_vs_floating_catalyst.csv",
     ["recipe"], 3, None),
    ("growth/meshot2020_fig2_serial_wafer_runs.csv",
     ["run"], 3, None),
    ("infiltration/faraji2015phd_cnt_diameter_density_vs_cvi_time.csv",
     ["series", "sample_form", "state", "time", "location"], 4, None),
    ("infiltration/faraji2015phd_cyclic_cvi_density_diameter.csv",
     ["method", "quantity", "cycles", "cvi_time", "graphitization_h"], 4, None),
    ("infiltration/faraji2015phd_foam_properties.csv",
     ["sample", "cvi_time", "direction", "state", "compression_cycle", "quantity", "location"], 5, None),
    ("infiltration/faraji2015phd_compression_cycles.csv",
     ["sample", "cvi_time", "direction", "compression_cycle"], 4, None),
    ("infiltration/li2008_methane_cvi_felt_density_profiles.csv",
     ["time", "layer", "depth"], 4, lambda d: d["time"] == 90),
    ("infiltration/lik2013_methane_cvd_on_mwcnt_sheets.csv",
     ["time"], 3, None),
    ("infiltration/zheng2013_propane_pyc_on_cnt_vs_temperature.csv",
     ["h2_flow", "temperature"], 4, None),
    ("infiltration/li2007_methane_h2_cvi_felt_density_profiles.csv",
     ["curve", "h2_added", "distance_from_center"], 4, None),
    ("infiltration/li2008_methane_cvi_felt_density_vs_time.csv",
     ["curve", "time"], 4, None),
    ("infiltration/pyc_deposition_rate_ethylene_compiled.csv",
     ["source_key", "location", "precursor", "quantity", "T_C", "p_total_kPa", "residence_time_s"], 5, None),
]


def draw():
    rng = np.random.default_rng(SEED)
    out = []
    for rel, ids, n, keep in SCOPE:
        d = pd.read_csv(ROOT / rel, comment="#")
        eligible = d.index[keep(d)] if keep is not None else d.index
        pick = np.sort(rng.choice(np.asarray(eligible), size=min(n, len(eligible)), replace=False))
        out.append((rel, ids, d, pick))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--reveal", metavar="PATH", help="write the sampled rows with all columns to PATH")
    ap.add_argument("--only", metavar="TEXT", action="append",
                    help="limit output to datasets whose path contains TEXT (repeatable)")
    args = ap.parse_args()
    sample = draw()
    if args.only:
        sample = [s for s in sample if any(t in s[0] for t in args.only)]
    if args.reveal:
        with open(args.reveal, "w") as fh:
            for rel, ids, d, pick in sample:
                fh.write(f"### {rel}\n")
                rows = d.loc[pick].copy()
                rows.insert(0, "data_row", pick)
                rows.to_csv(fh, index=False)
                fh.write("\n")
        print(f"wrote {sum(len(p) for *_, p in sample)} rows to {args.reveal}")
        return
    print(f"seed {SEED}")
    for rel, ids, d, pick in sample:
        masked = [c for c in d.columns if c not in ids]
        print(f"\n### {rel}  ({len(pick)} rows; masked: {', '.join(masked)})")
        rows = d.loc[pick, ids].copy()
        rows.insert(0, "data_row", pick)
        print(rows.to_string(index=False))


if __name__ == "__main__":
    main()
