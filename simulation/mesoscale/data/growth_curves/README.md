# Published forest growth curves, digitized (run 9, mesoscale termination models)

Time-resolved forest height H(t) from the literature, recovered from the published figures so that
run 9 can fit the termination models in
[`../../literature/termination-models.md`](../../literature/termination-models.md) with parameter
uncertainty. One CSV per figure panel (or per pair of panels from the same growths), one script per
source. Every CSV starts with `#` comment lines giving the source, DOI, figure, method and
uncertainty; the column names carry the units. No PDF or figure image is committed: each script
reads the PDF from a path (or downloads the open-access copy) and **refuses a file whose SHA-256
differs** from the one it was written for, then prints its calibration residuals.

Digitized 2026-12-11 with `pymupdf` 2.2, `numpy`, `scipy` (`/home/runner/venv9`, Python 3.12).

## Datasets

| File | Source (DOI) | Figure | Points | Same forests: height and mass/density? | Method | Uncertainty (digitization) |
|---|---|---|---|---|---|---|
| `puretzky2005_fig12a.csv` | Puretzky et al., Appl. Phys. A 81, 223 (2005), [10.1007/s00339-005-3256-7](https://doi.org/10.1007/s00339-005-3256-7) | 12a (p. 231): 575 and 600 C | 4 + 28 | height only (in-situ reflectivity fringes) | marker shapes in a 3044 x 2395 gray raster | +/- 0.8 s, +/- 0.02 um (2 px); fringe calibration +/- 10 % |
| `puretzky2005_fig12b.csv` | same | 12b: 775, 800, 850 C | 23 + 8 + 6 | height only | same | +/- 0.2 s, +/- 0.02 um; +/- 10 % |
| `puretzky2008_fig3a.csv` | Puretzky et al., Nanotechnology 19, 055605 (2008), [10.1088/0957-4484/19/05/055605](https://doi.org/10.1088/0957-4484/19/05/055605) | 3a (p. 3): one forest, 730 C, 2.4 sccm C2H2; linear growth, stop at 28 min, slight retraction to 41 min, regrowth | 58 (one per minute, 2-59 min) | height only (video of the forest edge) | distance-transform peaks of filled markers in a 1071 x 492 raster | +/- 0.15 min, +/- 2.2 um (1 px); source imaging resolution about 5 um |
| `puretzky2008_fig3b.csv` | same | 3b (p. 3): three repeat runs at the Fig. 3a conditions; run 1 stops at 835 um near 55 min, runs 2 and 3 pause and regrow | run 1: 185 trace samples (0.5 min grid); run 2: 22 markers; run 3: 17 markers | height only | gray-level separation; markers by distance-transform peaks, run 1 by column-median trace | markers +/- 0.25 min, +/- 2.7 um; run 1 trace +/- 11 um; run 3 markers near 0, 15.5, 23.5, 79.5 min hidden |
| `puretzky2008_fig4b.csv` | same | 4b (p. 4): one cross-section, 730 C, 1.2 sccm C2H2, to 180 min; diffusion-limited growth, stop near 1.65 mm at about 155 min, then retraction to 1.42 mm | 88 (about one per 2 min, 5.7-180 min) | height only | local gray minima of the dots, separated from the gray fit line by darkness, 1392 x 345 raster | +/- 0.7 min, +/- 7 um (1 px); dots sit on the drawn eq. (1) line (mean offset 1 um) |
| `futaba2005_fig1.csv` | Futaba et al., PRL 95, 056104 (2005), [10.1103/PhysRevLett.95.056104](https://doi.org/10.1103/PhysRevLett.95.056104) | 1 (p. 056104-2) | 10 | right axis is mass (yield) but only as a fixed rescaling of height (0.038 g/cm3), not independent | open circles in a 618 x 471 raster | +/- 0.33 min, +/- 6 um (2 px) |
| `meshot2020_fig6b.csv` | Meshot et al., Carbon 159, 236 (2020), [10.1016/j.carbon.2019.12.023](https://doi.org/10.1016/j.carbon.2019.12.023) (OSTI 1642502) | 6b (manuscript p. 22): Fe and Fe/Mo to full termination | 124 + 123 (2 min grid) | height only for these runs (mass rates for other runs in Fig. 6c) | color trace of the plotted lines (raster + soft mask) | +/- 1.4 min, +/- 11 um (2 px); line drawn through witness marks every ~10 min |
| `li2016_fig8bd.csv` | Li et al., J. Phys. Chem. C 120, 11277 (2016), [10.1021/acs.jpcc.6b02878](https://doi.org/10.1021/acs.jpcc.6b02878) (MIT DSpace) | 8b height, 8d average density; 4 moisture levels | 21 + 22 | **yes**: height and average density of the same growths (areal mass = H x density) | color segmentation of a 1381 x 1048 raster | +/- 0.16 min, +/- 8 um (height), +/- 0.36 ug/mm3 (density); overlapping symbols may be off by half a symbol (about 5 px) |
| `li2016_fig3a.csv` | same | 3a and inset (p. D of the DSpace file): decoupled recipe, 1-30 min (stop at 20-30 min) and 10-60 s | 6 + 6 | height only for this series (separate growths, SEM) | black squares by 4 x 4 opening, 1385 x 1055 raster | +/- 0.06 min, +/- 6.3 um (main); +/- 0.25 s, +/- 0.21 um (inset); 30 min point 1934 um vs 1.93 mm in the text |
| `xiang2007_figS1a.csv` | Xiang et al., arXiv:0708.0661 = J. Phys. Chem. C 112, 4892 (2008), [10.1021/jp710730x](https://doi.org/10.1021/jp710730x) | S1a: ACCVD SWNT, in-situ absorbance trace | 147 | height only | vector path vertices | < 0.01 axis units (exact vector) |
| `xiang2007_figS1b.csv` | same | S1b: floating-catalyst MWNT, separate growths | 8 | height only | vector rectangles | exact vector |
| `vinten2010_fig3a.csv` | Vinten et al., Nanotechnology 21, 035603 (2010), [10.1088/0957-4484/21/3/035603](https://doi.org/10.1088/0957-4484/21/3/035603) | 3a (p. 4): 900 C, in-situ video every 10 s, abrupt stop | 41 | height only | vector filled circles | < 0.5 s, < 0.3 um (vector) |
| `vinten2010_fig3b_uniform.csv` | same | 3b: uniform-termination growths, 720-900 C | 41 polyline fragments, 514 vertices | height only | vector polylines of the black curves | < 1 s, < 1 um (vector); a growth may span several fragments; temperatures not per curve |
| `vinten2010_fig4.csv` | same | 4 (p. 5): per-growth H_t, H_f = beta*tau, beta, tau_t, tau vs 1/kT, with termination morphology | 53 H_t, 37 H_f, 52 beta, 60 tau_t, 39 tau (241 rows) | height-derived only (no mass) | vector marker centers on log axes | calibration < 1e-4 decades; 0.5 % of value (circles, squares), about 3 % (triangles: anchor ambiguity); rows not linked across panels |

Already in the repo, not duplicated here: Einarsson et al., Carbon 46, 923 (2008),
[10.1016/j.carbon.2008.02.021](https://doi.org/10.1016/j.carbon.2008.02.021), Fig. 3 (25 in-situ
absorbance curves, 750-825 C, one point every 15 s), in
[`../../../growth-kinetics/data/einarsson2008_fig3.csv`](../../../growth-kinetics/data/einarsson2008_fig3.csv).
Run 10 (`simulation/validation-data/`) had landed nothing on `origin/claude/simulation-wave` when
checked (2026-12-11, about 05:35 UTC).

## Calibration residuals (printed by the scripts)

| Script | x axis | y axis |
|---|---|---|
| `digitize_puretzky2005.py` | (a) 6 ticks + frame, rms 0.30 s (0.41 s/px); (b) 7 ticks, rms 0.044 s (0.10 s/px) | (a) 6 ticks, rms 0.004 um; (b) 6 ticks, rms 0.005 um (0.010 um/px) |
| `digitize_puretzky2008.py` | 5 inward ticks + frame, rms 0.020 min (0.149 min/px); kept peaks sit 0.009 +/- 0.047 min from whole minutes | 7 ticks + frame, rms 0.51 um (2.21 um/px) |
| `digitize_puretzky2008_fig3b.py` | 4 inward ticks + frame, rms 0.065 min (0.246 min/px) | 4 ticks + frame, rms 0.39 um (2.75 um/px) |
| `digitize_puretzky2008_fig4b.py` | 3 inward ticks + frame, rms 0.098 min (0.695 min/px) | 3 ticks + frame, rms 1.0 um (7.26 um/px); the drawn fit line lies 15 um (2 px, median) above eq. (1) evaluated with the caption's rounded A, B, t0 |
| `digitize_futaba2005.py` | 8 ticks, rms 0.094 min (0.163 min/px) | 6 ticks, rms 1.2 um (2.96 um/px) |
| `digitize_meshot2020.py` | frame + 4 inward ticks, rms 0.16 min (0.68 min/px) | frame + 7 ticks, rms 1.6 um (5.42 um/px) |
| `digitize_li2016.py` | (8b) 9 major ticks, rms 0.018 min; (8d) rms 0.025 min | (8b) 8 ticks, rms 1.0 um; (8d) 8 ticks, rms 0.06 ug/mm3 |
| `digitize_li2016_fig3a.py` | main 7 ticks, rms 0.016 min (0.064 min/px); inset 6 ticks, rms 0.043 s (0.25 s/px) | main 5 ticks, rms 1.3 um (6.3 um/px); inset 7 ticks, rms 0.08 um (0.21 um/px) |
| `digitize_xiang2007.py` | tick labels matched to tick segments, rms < 0.001 axis units | rms < 0.006 axis units |
| `digitize_vinten2010.py` | (a) 8 major ticks, rms 0.13 s; (b) 10 ticks, rms 0.32 s | (a) 10 ticks, rms 0.09 um; (b) 14 ticks, rms 0.01 um |
| `digitize_vinten2010_fig4.py` | 3 major ticks (10, 11, 12 eV^-1), rms 3e-15 eV^-1 (0.023 eV^-1/pt); temperatures land within 0.8 C of the 10 C set points | 3 decade ticks per panel, rms < 5e-5 decades (0.020 to 0.021 decades/pt) |

**Cross-checks on `vinten2010_fig4.csv`.** For the cracked forests the paper computes H_t = beta*tau_t
(p. 4); the digitized panels reproduce that product within -0.6 to +0.5 % for all four (printed by the
script). Ordinary least squares of ln Y on 1/kT over all digitized points gives characteristic energies
(E = -slope) of -0.61 +/- 0.07 eV for H_t (n = 53), -1.07 +/- 0.24 eV for H_f (n = 37) and
-0.10 +/- 0.09 eV for beta (n = 52). The lines drawn in Fig. 4 have slopes of exactly -1.0, -2.0 and
-0.2 eV, the values in the caption (-1.0 +/- 0.5, -2.0 +/- 0.5, -0.2 +/- 0.2 eV). The paper does not
state its fit method; the drawn H_t and H_f slopes lie between the ordinary and the inverse regression
(H_t -0.61 to -1.07 eV, H_f -1.07 to -2.99 eV), so the scatter, not the digitization, limits these
energies. Run 9 should fit with a stated method rather than adopt -2.0 eV for H_f.

The digitization uncertainty in each CSV is 2 px of the raster (or the vector precision); it does
not include the measurement error of the original experiment, which the sources give only partly
(Puretzky: fringe increment 300 +/- 30 nm, first fringe 150 +/- 20 nm; Meshot: witness-mark spacing;
Li: each point is one growth, run-to-run scatter shown in their Fig. 5 and 7).

## What was not recovered, and why

- **Puretzky 2005**: the steep 650-750 C curves of Fig. 12a,b (still growing, no termination in the
  window; markers overlap). Missed markers: one 600 C circle near 170 s, one 575 C circle near 20 s,
  the 800 C square at 106 s is cut by a leader line (recovered at 105.3 s with a partial interior),
  the earliest markers of each curve near the origin. The caption's terminal lengths (575 C: 1.6 um
  after 518 s; 600 C: 9.0 um after 518 s; 850 C: 2.6 um after 400 s; text: 800 C max 5.0 um) are
  quoted in the models file, not in the CSVs.
- **Futaba 2005**: the t = 0 point (hidden in the axis corner); Fig. 2a and 3a (ethylene and water
  series, 7 curves each with 4 to 5 overlapping points) were not digitized.
- **Li 2016**: symbols hidden under another series: 40 ppm at 10 min (8b), 120 ppm at 3 and 5 min
  (8b), 120 ppm at 5 and 20 min (8d).
- **Meshot 2020**: Fig. 6b inset (rate) not traced; differentiate the height trace instead.
- **Vinten 2010**: the dashed and dotted (delaminated, cracked) curves of Fig. 3b.
- **Puretzky 2008**: the Fig. 3b inset (run 1 to 170 min: flat at about 840 um, a step near 100 min)
  and the Fig. 4b inset (first 35 min at higher magnification); the first Fig. 4b points (t < 5.5
  min) sit in the axis corner.
- **Bedewy 2009/2011/2013, Meshot & Hart 2008, Stadermann 2009**: see
  `../../literature/sources-termination.md` (publisher pages blocked or raster-only).

## Reproduce

```bash
# open-access sources download themselves; the others need the PDF path (university network)
python digitize_xiang2007.py --out-dir .                       # arXiv:0708.0661
python digitize_meshot2020.py --out meshot2020_fig6b.csv       # OSTI 1642502
python digitize_li2016.py --out-dir .                          # MIT DSpace 1721.1/119379
python digitize_li2016_fig3a.py --out li2016_fig3a.csv         # same file
python digitize_puretzky2005.py --pdf PURETZKY2005.pdf --out-dir .
python digitize_futaba2005.py --pdf FUTABA2005.pdf --out futaba2005_fig1.csv
python digitize_puretzky2008.py --pdf PURETZKY2008.pdf --out puretzky2008_fig3a.csv
python digitize_puretzky2008_fig3b.py --pdf PURETZKY2008.pdf --out puretzky2008_fig3b.csv
python digitize_puretzky2008_fig4b.py --pdf PURETZKY2008.pdf --out puretzky2008_fig4b.csv
python digitize_vinten2010.py --pdf VINTEN2010.pdf --out-dir .
python digitize_vinten2010_fig4.py --pdf VINTEN2010.pdf --out vinten2010_fig4.csv
```
