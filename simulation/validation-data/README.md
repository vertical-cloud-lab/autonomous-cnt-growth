# Validation data from the literature (Run 10)

Published measurements that the simulation wave's models (Runs 1 to 9, and Run 11's machine-learned
potentials) can be checked against, each as a CSV with units, its source (DOI, figure or table, page)
and how the numbers were extracted. Part of the simulation and analysis wave on PR 42
([`../WAVE.md`](../WAVE.md)). **Status: in progress (2026-12-11).** Batches land in this order:
forest mechanics and growth curves, then pyrolysis species, then thermal properties and part ratings,
then infiltration, ReaxFF and mesocnt benchmarks.

Every number here is a literature value or a maker's rating. None was measured on this instrument,
which does not exist yet.

## How to use it

```python
import pandas as pd
df = pd.read_csv("simulation/validation-data/forest-mechanics/<dataset>.csv", comment="#")
```

The `#` header block of each file gives the source, figure and page, conditions (temperature,
pressure, gas, catalyst, density, height), the extraction method and its reading uncertainty, and
what was checked against the full text. The format is in [`SCHEMA.md`](SCHEMA.md);
`python simulation/validation-data/check_datasets.py` checks every file against it (exit 1 on any
error) and `--index` rewrites the table below and [`INDEX.csv`](INDEX.csv).

Extraction words: `table-transcribed` and `text-transcribed` (typed from the paper),
`vector-extracted` (read from the PDF's vector paths, exact to the drawing), `digitized-raster`
(picked from a raster image, with the stated reading uncertainty), `computed` (from a correlation the
source gives). Access words: `oa` (an open copy was read), `byu-network` (publisher full text read
through the lab Pi's browser), `vendor-page`, `abstract-only` (not validation-grade; say so if used).

## Which run uses what

| Run | Folder here | What to validate against |
|---|---|---|
| 1 Thermal FEA | [`thermal/`](thermal/) | temperature-dependent properties of the cell materials; makers' temperature and ramp limits for the viewport, copper gaskets, FKM O-rings, feedthroughs and heater |
| 2 Reactor CFD | [`thermal/`](thermal/), [`gas-chemistry/`](gas-chemistry/), [`growth/`](growth/) | furnace heated length and limits; residence-time conditions of the thermal-treatment studies; preheat effect on growth |
| 3 Gas chemistry | [`gas-chemistry/`](gas-chemistry/) | ethylene pyrolysis species against residence time and temperature (mechanism validation); species after thermal treatment in CNT studies |
| 4 Structural FEA | [`thermal/`](thermal/) | aluminum and steel elastic properties (the frame's section properties come from the extrusion maker, outside this folder) |
| 5 Power and utilities | [`thermal/`](thermal/) | heater and furnace ratings; water properties for the cooling loop |
| 6 Forest mechanics | [`forest-mechanics/`](forest-mechanics/) | compression and indentation curves, moduli, plateau stresses and recovery against density and height; density gradients; anisotropy; temperature dependence |
| 7 Infiltration | [`infiltration/`](infiltration/), [`growth/`](growth/) | pyrolytic carbon deposition rates; mass gain and fill of infiltrated forests; forest porosity and spacing |
| 8 ReaxFF | [`md-mesoscale/`](md-mesoscale/) | published Fe/C/H force-field test cases; carbon diffusion and solubility in iron |
| 9 Mesoscale | [`growth/`](growth/), [`forest-mechanics/`](forest-mechanics/), [`md-mesoscale/`](md-mesoscale/) | height curves with termination, density and alignment evolution; forest compression; the mesoscopic model's published reference runs |

Already in the repo and not repeated here: 25 in-situ height curves of Einarsson et al. (2008), read
exactly from the vector figure of arXiv:0708.1682v2, in
[`../growth-kinetics/data/einarsson2008_fig3.csv`](../growth-kinetics/data/einarsson2008_fig3.csv).

## Datasets

<!-- index:start -->
| Dataset | What | Serves | Rows | Extraction | Access |
|---|---|---|---|---|---|
<!-- index:end -->

## Sources and method

- Edison could not run: the API refused the key (403), see [`edison/README.md`](edison/README.md),
  which keeps the queries for a follow-up run.
- Manual searches: OpenAlex, Semantic Scholar, Crossref, arXiv, Europe PMC, OSTI, institutional
  repositories (theses), general web search, and publisher and vendor pages through the lab Pi's
  browser (headed Chrome on a virtual display, driven by plain `xdotool` input; no automation
  framework attached). Each topic folder's `sources.md` logs the queries; its `references.md` gives
  every source with its DOI, how it was read and which numbers came from where.
- No PDF and no image of a published figure is committed. Re-plots of our own digitized points are
  in each folder's `out/`.
