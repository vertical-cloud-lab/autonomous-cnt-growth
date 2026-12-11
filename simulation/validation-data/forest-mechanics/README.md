# Forest mechanics validation data

For Run 6 (homogenized, anisotropic, density-graded foam model of a CNT forest: flat-punch and shaped
indentation, cyclic loading, bending on foil, load-cell and stage sizing) and Run 9 (LAMMPS mesocnt
forest compression: modulus against density and waviness). Compiled 2026-12-11 by the Run 10
forest-mechanics helper from open full texts only (publisher sites were blocked this run). Read each
CSV with `pd.read_csv(path, comment="#")`; the header block of each file says where every number came
from. References: [`references.md`](references.md); query log: [`sources.md`](sources.md); what is
still missing: [`needs-full-text.md`](needs-full-text.md).

| File | What | Serves | Rows | Extraction | Access |
|---|---|---|---|---|---|
| `forest_mechanics_compiled.csv` | one row per forest/test: growth, height, density, CNT diameter, test type, punch size, rate, modulus (with definition), plateau or peak stress, recovery, dissipation | Run 6, Run 9 | see file | table/text-transcribed, a few digitized | oa |
| `pathak2013si_figS9_micropillar_cycles.csv` | stress-strain of three micropillars with unloading: edge pillar (hardening plateau), interior pillar cycled 5 times to increasing strain, interior circular pillar | Run 6 (cyclic, hysteresis), Run 9 | 3290 | vector-extracted | oa (SI) |
| `poelma2014_fig2b_pillar_force_displacement.csv` | force-displacement of six as-grown CNT pillars (100 um tall, 60-150 um diameter) under a 150 um flat punch, to collapse and unloading | Run 6 (load-depth, collapse load, load-cell sizing) | 684 | vector-extracted | oa (accepted manuscript) |
| `forest_mechanics_density_gradient.csv` | tube-count density proxy along the height (two SEM sessions) and across the width of one micropillar | Run 6 (density grading), Run 9 | 31 | vector-extracted | oa (SI) |
| `forest_waviness_vs_volume_fraction.csv` | CNT waviness ratio against volume fraction (1-20 vol.%), fit, tortuosity, best-fit CNT shear modulus | Run 9 (waviness), Run 6 | 14 | text-transcribed, computed | oa (CC BY) |
| `forest_mechanics_anisotropy.csv` | in-plane vs crust moduli of aligned SWCNT films; axial bending moduli of BYU pillars | Run 6 | see file | text/table-transcribed | oa |
| `forest_mechanics_temperature.csv` | modulus and stress of interconnected CNT micropillars from 25 to 750 C | Run 6 (in situ hot indentation) | see file | text-transcribed | oa |

Scripts (rerunnable; PDFs stay in /tmp): `vector_digitize.py` (generic vector extraction of markers
from a PDF figure panel with tick calibration), `digitize_pathak2013si.py`, `digitize_poelma2014.py`,
`plot_digitized.py` (re-plots in `out/`, our digitized points only).

## Disagreements and limits

(Filled in below after the sub-helpers' rows are merged.)
