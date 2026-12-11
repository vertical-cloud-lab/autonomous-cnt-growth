# Output manifest (run 6, forest mechanics)

Every file here is generated; rerun with the command in the second column from
`simulation/forest-mechanics` with `PYTHONPATH=.` (versions in the folder README). All numbers are
simulation outputs.

| Files | Command | Inputs |
|---|---|---|
| `validation/validation.json`, `v1_v2_punch_convergence.csv`, `v5_layer_punch_vs_pasternak.csv` | `python validation/run_validation.py` | closed forms in `forestfe/analytic.py`; CalculiX 2.21 |
| `validation/chain_checks.json`, `c2_chain_vs_2d.csv` | `python validation/chain_checks.py` | `out/calibration/S.json`, `M.json` |
| `calibration/{S,L,M,D}.json`, `*_curve.csv`, `*_snaps.npz`, `summary.json` | `python cases/calibrate.py [S L M D]` | published points in `cases/calibrate.py` (from `literature/calibration-data.csv`) |
| `indentation/lu2012.json`, `lu2012_curves.csv` | `python cases/indent_lu2012.py` | `out/calibration/L.json` |
| `sizing/sizing.json`, `sizing/tables.md` | `python cases/sizing.py` | `out/calibration/*`, `out/validation/v5_layer_punch_vs_pasternak.csv` |
| `bending/bending.json`, `bending.csv` | `python cases/bending.py` | CalculiX 2.21 |
| `poelma2014/check.json` | `python cases/poelma2014_check.py` | `simulation/validation-data/forest-mechanics/poelma2014_fig2b_pillar_force_displacement.csv` (Run 10) |
| `cyclic/pathak2013.json`, `pathak2013_S9c_model.csv`, `figures/cyclic_pathak2013.png` | `python cases/cyclic_pathak2013.py` | `simulation/validation-data/forest-mechanics/pathak2013si_figS9_micropillar_cycles.csv` (Run 10) |
| `build/animation/forest_mechanics.mp4` (not committed; YouTube LBn3Eg3URN0, unlisted) and `figures/*.png` | `python cases/plot_calibration.py && python cases/visuals.py` | the files above |
