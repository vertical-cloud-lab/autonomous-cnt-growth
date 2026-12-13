# Sources of the truth's outputs

Every file here is **Simulation** (the twin's truth model), some plotted against **Real** published data. None is a
measurement on this instrument. Made by the scripts named below; `MANIFEST.json` records the commit, the command,
the package versions and each file's sha256.

| File | Tag | What it shows | Made by |
|---|---|---|---|
| `fig_truth_meshot2009.png` | Simulation vs Real | initial growth rate and terminal height against preheat temperature at five substrate temperatures, the calibrated truth against Meshot 2009 | `twin/truth_figures.py` |
| `fig_truth_kinetics.png` | Simulation vs Real | in-situ height against time: Li 2016 at four water levels and Meshot 2008 at four preheats | `twin/truth_figures.py` |
| `fig_truth_density_alignment.png` | Simulation vs Real | mean density against time (Li 2016) and the Hermans parameter against depth (Bedewy 2009, Meshot 2008) | `twin/truth_figures.py` |
| `fig_truth_mechanics.png` | Simulation vs Real | axial modulus against density (8 published points) and recovery, measured against the truth's | `twin/truth_figures.py` |
| `fig_truth_noise.png` | Simulation | 1 sigma of one height reading (camera, optical) and of the modulus against forest height | `twin/truth_figures.py` |
| `fig_truth_cell_slices.png` | Simulation | the truth in the cell: height along each input through seed 0's optimum, seeds 1 to 15 in gray | `twin/truth_figures.py` |
| `oracle.json`, `oracle_run.log` | Simulation | true optima for 16 truth seeds, reference recipes and the screen check | `twin/oracle.py` |
| `calibration.md` | Simulation vs Real | all 92 Run 10 datasets: used, read or not applicable, fit quality, known misfits | `twin/calibration_report.py` |
| `curve_fits.csv`, `calibration_per_dataset.csv`, `calibration_mech_points.csv` | Simulation vs Real | stage A curve fits, stage B residual statistics per dataset, the property fit's points | `twin/calibrate_truth.py` |

The published data are copies of Run 10's files in `twin/data/literature/` (sha256 in its `MANIFEST.json`); the
papers are cited in each file's header and in `twin/out/truth/calibration.md`.
