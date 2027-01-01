# Published spreads, what "reproducible" could mean, and cross-sectional SEM for pore size

**Status (2026-12-31, issue 122): literature survey, agent-compiled.** Part of the pore-structure study
([`../README.md`](../README.md)). Nothing here is a requirement yet; the reasoning sections are marked as
the agent's. Queries and how each source was read: [`sources-spreads-sem.md`](sources-spreads-sem.md);
BibTeX: [`spreads-and-sem.bib`](spreads-and-sem.bib).

**Tags.** `verified-full-text`: read in the full text (section, page or table given). `web-page`: read on
a web page that is not the paper. `abstract-only`: only the abstract was read. `repo`: read in full text
by an earlier run of this project; the file named holds the transcription. "Our arithmetic" marks numbers
computed here from published values. PDF page numbers ("PDF p.") count from the PDF's first page;
"p." alone is the printed page.

**Within a sample, between samples of one run, or between runs.** Most published "±" values in this
group's work are spreads over tubes, beams or images of one sample, not between growth runs. The
tables say which, where the source says. A between-run spread is marked **run-to-run**.

## Part A. What to measure, and published spreads

### A.1 Collimators (optical, VUV and x-ray parallel-hole collimators)

| Quantity | Value used | Reported spread | n | Source | Tag |
|---|---|---|---|---|---|
| Opening (pore) | square pores of 25, 50, 100 and 200 um | none reported (set by lithography) | 4 pore sizes | Westover et al. 2022, doi:10.1364/OE.458656, sec. 2 and 3 | verified-full-text |
| Opening | hexagons 100 um across | none | 1 mask | Kemper 2025 (BYU senior thesis), sec. 2.1, PDF p. 9 | verified-full-text |
| Opening, height | channels 25 um (heights 750 and 500 um) and 50 um (760 um); aspect ratios about 14.3 to 33.3 | none | 3 collimators | Olsen 2024 (BYU dissertation), sec. 3.2 and Table 3.1, PDF p. 41 to 49; Olsen et al. 2024, doi:10.1116/6.0003675 | verified-full-text (dissertation); abstract-only (paper) |
| Wall width | 4 um "hedge width" on the mask | none | 1 mask | Kemper 2025, PDF p. 9 | verified-full-text |
| Wall width | 5 um sidewalls assumed in the model; walls measured by SEM on "a few collimators" (no number printed) | none | not stated | Westover et al. 2023, doi:10.1117/1.APN.2.6.066003, Fig. 2a; Westover 2022, sec. 2 | verified-full-text |
| Height | 100 to 880 um (2 to 15 min growth) | height read by optical focus: "approximate error of 10-20 um" against SEM; within one sample, "a variance in height across the sample that can be as much as 10-15% of the height" | not stated | Westover 2022, sec. 2 and 3 | verified-full-text |
| Height | 400 um (6 min) chosen for the spectrometer | none | 1 | Westover 2023, sec. 2 | verified-full-text |
| Density, infiltration | 4 nm Fe; growth 750 C (H2 311, C2H4 338 sccm); infiltration 900 C, 10 min | none | | Westover 2022, sec. 2 | verified-full-text |
| Density | as grown 48.33 ± 11.94 kg/m3; after 10 min infiltration 500.99 ± 16.05 kg/m3 (± is the standard error) | standard error 25 % (as grown) and 3 % (infiltrated) of the mean; between-sample or between-run is not stated | not stated | Kemper 2025, sec. 2.1, PDF p. 10; Fig. 3.4 | verified-full-text |
| Reproducibility, qualitative | "Growths in the our group change with simple variation of placement in furnace, age of gases and equipment changes," so infiltration time alone "isn't a reliable measure" | none | | Kemper 2025, sec. 3.2, PDF p. 16 | verified-full-text |
| Pore size between tubes | not measured; cleaved wall cross-sections at 0, 5, 10 and 20 min infiltration shown qualitatively | none | | Kemper 2025, Fig. 3.5 | verified-full-text |
| Figure of merit: cut-off angle | arctan(pore / height); measured cut-off follows the geometric model for aspect ratios 1.25 to 32; a 250 um model fits worse than 275 um, "within the height measurement uncertainty" | none between collimators | not stated | Westover 2022, sec. 3, Fig. 3 | verified-full-text |
| Figure of merit: side lobes | infiltrated walls reflect: double-wall peaks at ±14 deg (about twice the cut-off) for a 1:8.8 collimator; pristine (uninfiltrated) walls on fused silica gave no side lobes | none | 1 to 4 collimators | Westover 2022, sec. 3; Kemper 2025, ch. 3 and 6 | verified-full-text |
| Figure of merit: resolution, throughput | 100 um pores, 400 um tall, cut-off 14.3 deg; going from 400 to 600 um gives "a minimal gain in resolution but significant reduction in light throughput"; FWHM 13 nm at 1300 nm | none | 1 device | Westover 2023, sec. 3 | verified-full-text |
| Figure of merit: VUV transmission and wall reflection | peak transmission 18 to 37 % of the open beam; sidewall reflection R = 0.21 ± 0.08 (58.4 nm, angles of 15.6 deg and below); best-fit R per run 0.10 to 0.35 | R varies run to run of the **measurement** (same collimator remounted and rerun), not between fabrications | 3 collimators, 2 to 4 runs each | Olsen 2024 dissertation, Table 3.1, PDF p. 49; Olsen et al. 2024 abstract | verified-full-text; abstract-only |
| Throughput between collimators | not compared: "Between runs there are slight differences in how collimators are attatched [...] and how the laser is aligned" | none | | Kemper 2025, ch. 5, PDF p. 26 | verified-full-text |

**No published spread of collimator geometry or performance between fabrication runs was found.** The
only numbers are within one sample (height, 10 to 15 %) and between measurement runs on one collimator.

### A.2 Ultra-black absorbers

| Quantity | Value used | Reported spread | n | Source | Tag |
|---|---|---|---|---|---|
| Pattern | unpatterned, and line voids of 1, 3, 4 and 100 um (top-surface area fraction 0.75, 0.55, 0.40, 0.07) | none | 5 patterns | Laughlin 2022 (BYU dissertation), ch. 3, PDF p. 49 to 51 | verified-full-text |
| Height | about 600 um after 10 min at 750 C (1 nm Fe, 7 mm square pieces) | none | | Laughlin 2022, sec. 3.3.1, PDF p. 45 | verified-full-text |
| Tube diameter at the top | 8.2 ± 2, 9.4 ± 3 and 12.5 ± 6 nm for 1, 4 and 7 nm Fe (± is the SD over tubes) | within one sample | 150 to 300 tubes per condition | Laughlin 2022, sec. 3.4, PDF p. 47 | verified-full-text |
| Tube density at the top (visible within an assumed 1 um depth of field) | 110 ± 12, 83 ± 9 and 70 ± 8 tubes per um3 for 1, 4 and 7 nm Fe (± is the SD) | 9 to 11 % SD, within one sample (images) | not stated | Laughlin 2022, sec. 3.4, PDF p. 47 to 48 | verified-full-text |
| Infiltrated carbon (coating) | tube radius 4.1 ± 1.5 nm as grown, 21.5 ± 3 nm after 5 min at 900 C (± is the SD over tubes) | within one sample | 150 to 200 tubes per time | Laughlin 2022, sec. 2.2.3 and 2.3, PDF p. 27 and 34 | verified-full-text |
| Reflectance against infiltration | 0.06 ± 0.01 % as grown; 3.3 ± 0.3 % after 5 min infiltration; an O2 plasma etch lowers it about 50x | SD "of the measured samples" | not stated | Laughlin 2022, sec. 2.3, PDF p. 35 | verified-full-text |
| Reflectance, measurement repeatability | 0.0257 % ± 0.0002 % (one sample remounted five times), about 1 % | measurement only | 5 | Laughlin 2022, sec. 3.4, PDF p. 49 to 50 | verified-full-text |
| Reflectance, **sample to sample** | 0.0098, 0.010 and 0.0083 % for "three separately grown samples" (4 um voids, plasma etched): mean 0.0094 %, SD 0.001 % ("\~1/9 of the average") | about 11 % RSD, five times the measurement repeatability | 3 | Laughlin 2022, PDF p. 50 and 52 | verified-full-text |
| Robustness | modulus 60 ± 20 kPa, strength 10 ± 4 kPa as grown, rising about 500x and 50x after 4 min infiltration | SD over samples, "at least seven samples" per point | ≥ 7 | Laughlin 2022, PDF p. 34; Laughlin et al. 2022, doi:10.1021/acsanm.2c00947 | verified-full-text; abstract-only (paper) |

The thesis attributes the 11 % sample-to-sample spread to "commonly observed growth-to-growth sample
variations in nanotube diameter and density" (PDF p. 52). Its separately grown samples may share a run;
the text does not say.

### A.3 Chromatography (microfabricated TLC plates)

| Quantity | Value used | Reported spread | n | Source | Tag |
|---|---|---|---|---|---|
| Wall (hedge) and channel | herringbone, 4 um hedges and 7 um spaces (Si infiltration, 80 min) | none | 1 | Song 2011 (BYU dissertation), Fig. 3.3, PDF p. 50; Song et al. 2011, doi:10.1002/adfm.201001851 | verified-full-text; abstract-only |
| Wall and channel | zig-zag, 100 um flow channels; 3 um hedges with 5.65 um channels, 4 um hedges with 4.95 um channels | none | 2 geometries | Jensen 2012 (BYU dissertation) ch. 5, sec. 5.3.1, PDF p. 119; Jensen et al. 2012, doi:10.1016/j.chroma.2012.07.086 | verified-full-text (dissertation chapter); paper not read |
| Wall and channel | Types I to IV: 3 um hedges with 4.24, 4.95, 5.65 um channels; 4 um hedges with 4.95 um; hedge length 50 um | none | 4 geometries | Jensen 2012 dissertation ch. 6, Table 6.1, PDF p. 155; Jensen et al. 2013, doi:10.1116/1.4801834 | verified-full-text; abstract-only |
| Height | about 50 um (2 min at 750 C); "final TLC layer thickness was ca. 50 um" | none | | Jensen 2012 dissertation, PDF p. 120; Kanyal et al. 2014, doi:10.1556/jpc.27.2014.3.1 | verified-full-text; abstract-only |
| Fe thickness, density | best plates at 6 nm (then 4 nm); 8 and 10 nm gave "unacceptable separations/high retention factor"; 12 to 18 nm plates did not survive hydroxylation | none | one plate per thickness | Kanyal 2014 (BYU dissertation) ch. 2, PDF p. 61 to 62; Kanyal et al. 2013, doi:10.1116/1.4795859 | verified-full-text; abstract-only |
| Density between tubes (computed, not counted) | 2990, 1146, 130 and 60 silica wires per um2 for 4, 6, 8 and 10 nm Fe, from particle size (Dp ≈ 6 tFe) and one tube per particle; retention scales with stationary-phase surface area, so density sets Rf | none | | Kanyal 2014 dissertation, PDF p. 63 to 65 | verified-full-text |
| Spacing between tubes | "The average spacing between CNTs in this process is \~ 100-150 nm, thus limiting Si/CNT diameters to \~ 200 nm" | none | | Song 2011 dissertation, sec. 2.6, PDF p. 41 | verified-full-text |
| Coating thickness (Si, LPCVD) | 14 ± 3, 25 ± 5, 35 ± 5 nm for 40, 60, 80 min | ± not defined (within sample) | not stated | Song 2011 dissertation, sec. 4.2, PDF p. 60 to 61 | verified-full-text |
| Coating thickness (ALD silica) | CNT radius up 8 to 40 nm; coated-tube diameter about 1.5 times the planar witness film; "The scatter in the data prevents stronger conclusions" | 20 SEM measurements on 2 images per condition | 5 conditions | Kanyal 2014 dissertation ch. 3, PDF p. 87; Kanyal et al. 2014 abstract | verified-full-text; abstract-only |
| Efficiency | Hobs 1.6 to 7.7 um (85,000 to 270,000 plates/m) | none | | Jensen 2012 dissertation, PDF p. 141 to 144 | verified-full-text |
| Fabrication yield, **run-to-run** | each of four deposition schemes made "three times, from start to finish, in separate fabrications"; for the best scheme "ca. 2.5 of 3 plates passed" a water-immersion test | pass rate | 3 per scheme | Jensen 2012 dissertation, sec. 5.4.1, PDF p. 132 to 133 | verified-full-text |
| Rf and plate height, **plate to plate** | same dyes, solvent and 30 mm run on plates of the same geometry: Type I Rf 0.89 and 0.90, 0.75 and 0.77; Type II 0.91, 0.93, 0.90 and 0.80, 0.80, 0.80; Type IV 0.93, 0.92 and 0.85, 0.85; Hobs of the slower band 10.5 and 6.9 (I), 8.5, 8.8, 7.2 (II), 6.8 and 7.4 um (IV) | Rf range 0.00 to 0.03 (SD 0.015 for Type II's faster band); Hobs CV 6 to 29 % for the slower band and 29 to 100 % for the faster band (our arithmetic) | 2, 3 and 2 plates | Jensen 2012 dissertation, Table 6.2, PDF p. 166 (published as Jensen et al. 2013) | verified-full-text |
| Development time (solvent front velocity), **plate to plate** | 175 and 181 s (Type I); 138, 146, 140 s (Type II); 165 and 165 s (Type IV) over 30 mm | CV 2.4 to 2.9 % (our arithmetic) | 2, 3, 2 | same | verified-full-text |
| Development time against channel width | 178 s (4.24 um), 141 s (4.95 um), 131 s (5.65 um) for 3 um hedges; 165 s for 4 um hedges at 4.95 um; the authors call the trend linear from "limited statistical data" | none | 1 to 3 plates per width | Jensen 2012 dissertation, sec. 6.4.3 and Fig. 6.4, PDF p. 164 to 167 | verified-full-text |
| Production | "it is relatively difficult for us to microfabricate our TLC plates"; the work needed several instruments at two institutions | | | Jensen 2012 dissertation, PDF p. 164 | verified-full-text |
| Rf within one plate | e.g. RF 0.06 ± 0.001 to 0.90 ± 0.002 (ALD silica plate); 0.85 ± 0.002 and 0.89 ± 0.005 (silicon nitride plate) | the meaning of ± is not stated; the caption adds "RSD of measurements varied from 22-32%" without saying of which quantity | one plate each | Kanyal 2014 dissertation, Tables 3.1 and 5.2, PDF p. 92 and 139; Kanyal et al. 2015, doi:10.1016/j.chroma.2015.05.053 | verified-full-text; paper not read |

### A.4 Forest structure behind all three uses: height, density, spacing, infiltrated carbon

| Quantity | Value | Reported spread | n | Source | Tag |
|---|---|---|---|---|---|
| Height and density, manual tube furnace, **run-to-run** | one standard recipe | CV 31 % (height) and 63 % (density); humidity, barometric pressure and sample position contributed | 280 forests | Oliver et al. 2013 ACS Nano, doi:10.1021/nn400507y | abstract-only (numbers also in the RSI paper below) |
| Same, automated furnace (sealed, robot placement), **run-to-run** | 775 C, C2H4/H2/He | CV 15 % (height, n = 26) and 23 % (density, n = 29) | 26, 29 | Oliver et al. 2013 RSI, doi:10.1063/1.4826275, Fig. 13 inset | repo: `simulation/validation-data/growth/run_to_run_variation.csv` (full text read 2026-12-11) |
| Height, moisture transients controlled, **run-to-run** | decoupled recipe | CV 4.0 % (n = 10) against 20 % for the reference recipe (n = 6) | 10, 6 | Li et al. 2016, doi:10.1021/acs.jpcc.6b02878, PDF p. 7 | repo: `design/substrate/research/literature_raw.md` |
| Height, **run-to-run** over 8 months | LLNL thermal CVD | SD below 8 % | "a large number of runs" | Stadermann et al. 2009, doi:10.1021/nl803277g | repo (abstract-only) |
| Number density, **run-to-run**, five consecutive wafers | SWCNT, cold-wall LPCVD | 1.29 to 1.76 x 10^12 per cm2, CV 12 %; height rate CV 7 to 12 % across each wafer | 5 runs | Meshot et al. 2020, doi:10.1016/j.carbon.2019.12.023, Fig. 2 | repo: `simulation/validation-data/growth/meshot2020_fig2_serial_wafer_runs.csv`; CV our arithmetic |
| Height, BYU manual furnace | CI-CNT beams at nominally identical growth | sample means 224 to 633 um; up to 140 um between beams of one sample | 144-sample study | Fagergren 2018 (BYU thesis), Table 4.1 | repo: `run_to_run_variation.csv` |
| Height, BYU | 1 and 10 min growths | 63 ± 14 um and 389 ± 61 um (16 to 22 %) | not stated | Morco et al. 2022, doi:10.1039/d1ra07243a | repo: `metrology/sem-survey.md` ref. 56 |
| Height, BYU | 21 and 75 s growths | 9 ± 2 um and 27 ± 5 um | not stated | Song 2011 dissertation, PDF p. 60 | verified-full-text |
| Areal tube density and spacing, BYU (cross-sections perpendicular to growth) | 89 to 152 tubes per um2 (4 nm Fe) and 70 to 139 (7 nm Fe); nearest-neighbor spacing 87 to 114 nm and 91 to 128 nm (hexagonal model) | ranges as printed (between images and methods; samples not counted) | not stated | Noyce et al. 2019, doi:10.1039/c8na00101d, Results | verified-full-text (Europe PMC XML) |
| Bulk density of infiltrated cantilevers | agrees "within 15%" with density computed from tube count and coated radius (1 to 6 min); error bars include "sample to sample variation" | Fig. 3c | not stated | Noyce et al. 2019, Fig. 3 caption | verified-full-text |
| Coating radius, BYU | about 10 nm at 1 min to over 20 nm at 6 min (100 tubes per time) | within sample | 100 | Noyce et al. 2019, Results | verified-full-text |
| Coated tube diameter, BYU | 7.5 ± 1.6, 10.2 ± 2.0, 22.6 ± 3.3 nm at 0, 15, 30 s of 900 C infiltration | SD over tubes | 322, 784, 338 tubes | Roberts et al. 2026, doi:10.3389/fnins.2026.1864874, Table 1 | repo: `simulation/validation-data/infiltration/byu_short_infiltration_diameter.csv` |
| Infiltrated density, BYU beams | e.g. 74 ± 5, 202 ± 22 and 395 ± 18 kg/m3 (800 C, 25 to 70 min) | SD over beams of one run (one growth run per condition; the thesis's SD columns may be mis-assigned) | ≥ 20 beams | Sypherd 2019 (BYU thesis), Table 2.1 | repo: `sypherd2019_infiltration_matrix.csv` |
| Infiltrated stiffness, BYU | modulus SD 10 to 38 % of the mean | over cantilevers of one treatment | 25 to 26 | Fazio 2012 (BYU thesis), p. 15 | repo: `fazio2012_infiltration_time_mechanics.csv` |
| Infiltrated stiffness, BYU | 19.6 to 168 MPa for 0 to 30 s infiltration, "34 to 74 % scatter" | | | Roberts et al. 2026 | repo: `requirements/questions.yaml` SQ-07 |
| What in-situ data predicts | gas conditions alone do not capture yield variation (R2 < 0); adding the growth curve gives R2 about 0.4 to 0.5; density and G/D "showed no consistent improvement" | | | Muroga et al. 2026, arXiv:2611.00739 | abstract-only |

**A disagreement on density.** Kanyal's computed 2990 wires per um2 for 4 nm Fe (one tube per
catalyst particle) is 20 to 30 times Noyce's counted 89 to 152 per um2 for the same thickness. The
counts are the measurement; the calculation assumes every particle grows a tube.

### A.5 Tolerances the applications state

| Application | Stated tolerance | Source | Tag |
|---|---|---|---|
| TLC (HPTLC identification methods) | the Rf of 3 markers "should not exceed 0.01 across each plate, 0.02 for repeatability, 0.05 for intermediate precision, and 0.07 for reproducibility"; "Each HPTLC plate must be considered as a new chromatographic system, which requires its own SST" (system suitability test) | Reich, Schibli and DeBatt 2008, J AOAC Int 91, 13 to 20 (PMC2662610), Precision and Robustness sections | verified-full-text |
| TLC (Ph. Eur. 2.8.25, revised; applicable 2027-01-01 per a trade report) | monographs may require an HPTLC system suitability solution across the Rf range; no numeric Rf tolerance found in what was read | ECA Academy news page on Ph. Eur. 13.1 | web-page |
| Collimators | none published as a tolerance. Westover 2023 gives a design rule instead: above about 400 um height for 100 um pores, resolution barely improves while throughput falls | Westover 2023, sec. 3 | verified-full-text |
| Ultra-black | none found as a tolerance; reflectance itself spans about 50x with infiltration and etching (A.2) | Laughlin 2022 | verified-full-text |

### A.6 What "reproducible" could mean (agent's reasoning, not from the sources)

- **Collimators: height and walls.** The cut-off angle is arctan(pore / height). At aspect ratios of 2.5 to
  30, a 10 % taller forest lowers the cut-off by 8 to 9 % (our arithmetic: 14.0 to 12.8 deg at 100 um / 400 um).
  The open area at normal incidence is (pore / (pore + wall))^2: going from 4 to 5 um walls costs 1.9 %
  at 100 um pores and 6.6 % at 25 um pores. So a reproducible collimator could mean **height within ±5 %
  over the sample and between runs** (cut-off within about ±0.6 deg at 14 deg), **wall width within
  ±0.5 um**, and **infiltration held** so the wall reflection (R about 0.1 to 0.35 in the VUV) stays put.
  The best published automated furnace (height CV 15 %, Oliver 2013) and Westover's 10 to 15 %
  within-sample variance are two to three times that. Height, not lithography, sets the spread.
- **Ultra-black: the top micrometer.** In Laughlin's model, reflectance comes from the top surface and from light
  passing the voids; the less aligned top layer is under 0.5 um deep, and infiltration raises reflectance. Laughlin's three samples spread by 11 %. A target
  of **reflectance within ±20 % between runs at one recipe** looks reachable if the top-surface tube
  count and diameter repeat to about 10 %, which is their within-sample SD in Laughlin's images.
- **Chromatography: Rf between plates.** Take the HPTLC repeatability limit, ΔRf ≤ 0.02 between plates.
  If retention k scales with stationary-phase surface area (Kanyal's argument) and Rf ≈ 1/(1 + k), holding
  ΔRf ≤ 0.02 needs the surface area per plate within about ±8 % at Rf = 0.5, ±10 % at 0.3 and ±13 % at
  0.8 (our arithmetic). With a fixed coating, surface area tracks tube number density, so this asks for a
  **number-density CV of about 8 %**. The automated furnace's mass-density CV is 23 % (Oliver 2013) and
  Meshot's number-density CV over five runs is 12 %: tighter than published, or a per-plate system
  suitability test (as HPTLC already requires). The BYU plates of one geometry met ΔRf ≤ 0.03 at Rf 0.75
  to 0.93, where Rf is least sensitive. **Development time** varied with a CV of 2 to 3 % between plates and moved by about
  1 to 3 % per 0.1 um of channel width (from 178 s at 4.24 um to 131 s at 5.65 um), so channel width
  within ±0.1 um keeps it within a few percent; that is set by lithography and by how much the hedges
  grow wider than the catalyst pattern.
- **Spacing between tubes.** Spacing goes as one over the square root of number density, so its relative
  spread is half the density's: 12 % in density gives about 6 % in spacing, 23 % gives about 11 %. After
  infiltration the open gap is spacing minus coated diameter, which grows more sensitive as it closes:
  with 100 nm spacing, ±5 nm of coated diameter is ±10 % of a 50 nm gap and ±25 % of a 20 nm gap. So
  for infiltrated pieces the **infiltrated mass (or coated diameter) is the number to hold**, and it is the
  one with the least published run-to-run data.
- **How many runs show it.** The standard error of a sample CV is about CV / sqrt(2(n - 1)), so 9 runs
  measure a 10 % CV to about ±2.5 % (our arithmetic).

## Part B. Cross-sections and image-based pore size

The plan in [`../README.md`](../README.md) is to check pore sizes by cross-sectional SEM on a few samples
and measure the rest with a droplet instrument. Part B asks how to cut a forest without smearing it,
which view shows the gap between tubes, how to turn images into a pore-size distribution, and what BYU
has for it.

### B.1 Which view shows the gap between tubes (agent's reasoning, from published numbers)

| Quantity | As grown (BYU CNT-M forests) | Infiltrated (illustrative example) |
|---|---|---|
| Tube or coated-tube diameter D | 7.5 nm (Roberts et al. 2026, A.4) | 230 nm (an example value, not a measured BYU pair) |
| Areal density n_A | 89 to 152 per um2 (Noyce et al. 2019, verified-full-text) | 10 per um2 (example) |
| Hexagonal nearest-neighbor distance, (2/(sqrt(3) n_A))^0.5 | 87 to 114 nm (matches Noyce 2019) | about 340 nm |
| Gap between walls (distance minus D) | about 80 to 107 nm | about 110 nm; the coatings touch once D passes about 340 nm |
| Solid area fraction, n_A pi D^2 / 4 | 0.4 to 0.7 % | about 42 % |
| Depth a side view sees into, 1/(n_A D) | 0.9 to 1.5 um | about 0.4 um |

The last row is the problem with side views. A line of sight entering a cleaved face of an as-grown
forest travels about a micrometer before it meets a tube, so a side-view image superimposes tubes from
up to about 1 um of depth: at 100 tubes per um2, a horizontal line across the image crosses about 100
tubes per um, an apparent spacing near 10 nm against a true nearest-neighbor distance near 100 nm.
Hajilounezhad et al. 2021 (doi:10.1038/s41524-021-00603-8, p. 5, verified-full-text) say the same:
"Because of the relatively large SEM depth of field and because adjacent CNTs frequently bundle into
ropes during synthesis, even rudimentary CNT forest measurements (such as diameter distribution and CNT
areal density) are difficult using SEM analysis alone." Stein and Wardle 2013
(doi:10.1039/c3cp43762k, sec. 3.2 and ESI, verified-full-text) got 79.5 ± 7.8 nm at 1 vol % from side
views only by counting "bright in-focus CNTs" under lines on 25 micrographs and applying a projection
correction, and call the method "less rigorous". **Only a section perpendicular to the tubes (plan view),
with the pores filled so nothing shows through from below, or a slice thinner than the spacing (a TEM
lamella), shows the real gap.** Side views are good for height, alignment, waviness, coated diameter and
the infiltration gradient. The pores of an aligned forest are channels along the tubes, so a plan-view
section is close to unbiased for channel width when the tubes are straight; a section tilted by theta
stretches gaps by 1/cos(theta).

### B.2 Method comparison

Time and cost are the agent's rough estimates; BYU rates are from the facility's pricing page
(2026-12-31) and [`../../sem-survey.md`](../../sem-survey.md).

| Method | View; does it show the gap between tubes? | Artifacts | Time and cost (rough) | BYU availability (checked 2026-12-31) | Sources (tag) |
|---|---|---|---|---|---|
| Score and snap the Si under the forest (cleave) | Side view of a fractured edge: height, alignment, waviness, coated diameter, infiltration gradient. Gap: no, a lower bound at best (B.1). | Tubes combed or pulled at the fracture line; splayed edge tubes; projection and depth of field; top crust and base differ from the bulk. | Minutes per piece; 0.5 to 1 h of SEM ($15 to $30 at $30/h). | Yes: Verios G4 UC and Apreo C SEMs. BYU precedent: Noyce 2019 fractured CNT-M beams and measured 100 coated diameters per image "in the focal plane"; Morco 2022 scored and snapped. The cleanroom's dicing saw could cut partial-depth grooves in forest-free lanes before growth so the snap runs where chosen (agent's suggestion, untested). | Noyce 2019, Experimental (verified-full-text); Stein et al. 2013 AIAA, doi:10.2514/6.2013-1583, fracture surfaces of CNT/pyrolytic-carbon composites, sec. II (verified-full-text); Morco et al. 2022, doi:10.1039/d1ra07243a (abstract-only) |
| Razor or blade cut through the forest | Side view. Gap: no. | Blade drags and compresses tubes into the cut face (agent's reasoning; no paper found that measures it). | Seconds. | Trivial. BYU precedent: Kemper 2025 cut pristine and infiltrated collimator walls "with a razorblade" and imaged them on the Verios; the images are qualitative. | Kemper 2025, sec. 3.3, PDF p. 10 (verified-full-text); the Wardle group used a razor only to peel forests off Si, not to section them (Stein and Wardle 2013, sec. 3.1, verified-full-text) |
| Peel from the substrate | Underside (base) view; a free-standing forest for embedding. Gap: no. | Base crust; bending at the release line. | Minutes. | Trivial. | As above |
| Cryo-fracture (liquid N2) | Side view of a polymer-embedded forest. Gap: no (fracture face). | Pull-out of tubes from the matrix, removed with a mild plasma etch. A bare forest has no matrix to fracture, so this adds nothing over snapping (agent's reasoning). | Minutes plus embedding. | Liquid N2 routine; plasma cleaner not checked. | Kim et al. 2014, doi:10.1016/j.memsci.2014.02.016, sec. 3 and Fig. 3c (verified-full-text). No cryo-fracture of a bare forest found. |
| Ultramicrotomy of a resin-embedded forest | Thin sections for TEM; plan view if cut across the tubes. Gap: yes in principle. | Natarajan et al. 2015 did not use it because it "leads to CNT pullout and false alignment"; knife damage with stiff CNTs (Kobler et al. 2014). Not recommended. | Hours. | EM facility: RMC MTX ultramicrotome, glass or diamond knife, semi-thin (about 1 um) or ultra-thin (80 to 100 nm) resin sections; no cryo-sectioning. | Natarajan 2015, doi:10.1021/acsnano.5b01044, p. 6056 (verified-full-text); Kobler 2014, doi:10.1007/s00216-013-7566-x (abstract-only) |
| Ga FIB, single cross-section | Vertical face (side view); a plan view needs the chip mounted on edge so the milled face is perpendicular to the tubes (agent's reasoning). Gap: yes in a plan view of a filled forest; ambiguous in a bare one. | In a bare forest cut ends are hard to tell from other features; Ga+ bends, thins and welds tubes; Ga implantation; Ga and carbon redeposition; deposited carbon hides coated diameters; curtaining. | 1 to 3 h per site (cap, rough and fine mill), faces 10 to 40 um wide; $30 to $90 at $30/h. | FEI Helios NanoLab 600 DualBeam, $30/h for the subsidized colleges. | Noyce 2019: "Due to ambiguity in differentiating the FIB cut CNT ends from other features near the cut surface" they filled beams with epoxy or electroplated Ni first; Ni "imaged well", epoxy charged, and coated diameters "could not be measured directly from FIB milled samples due to additional carbon deposition" (verified-full-text). Brown et al. 2017, doi:10.3791/55149: Ga FIB on CNTs gives "unintended byproducts including gallium and carbon redeposition" (verified-full-text). Raghuveer et al. 2004, doi:10.1063/1.1756191, and Park et al. 2006, doi:10.1002/adma.200501223 (abstract-only). |
| FIB-SEM serial sectioning (slice and view) | 3D volume, typically 5 to 20 um across, 5 to 20 nm slices. Gap: yes in 3D if the pores are filled. | Shine-through of deeper material in unfilled porous samples; curtaining; drift; charging of resin; a small volume may not be representative. | 8 to 24 h of instrument time per volume ($240 to $720) plus days of segmentation. | Helios; slice-and-view software not checked. | Prill and Schladitz 2013, doi:10.1002/sca.21047: FIB-SEM of highly porous media "leads to shine-through artifacts preventing automatic segmentation" (abstract-only). Grathoff et al. 2016, doi:10.5194/se-7-1145-2016, p. 1147, citing Keller et al. 2013: about 40 to 50 % porosity error from one 10^3 um3 FIB volume of clay (verified-full-text). No FIB-SEM tomography of a bare or infiltrated forest found. |
| FIB lift-out lamella, then TEM (2D or tilt-series tomography) | A 100 to 200 nm slice; cut across the tubes it is a nearly projection-free plan view. Gap: yes. | Ga damage at the lamella faces; missing-wedge elongation in tomography; tiny volume. | About a day of FIB plus TEM sessions. | Helios; TF20 TEM listed on the EM facility's pricing page; BYU Physics reported two more TEMs being installed (2025 news item). | Natarajan 2015: 200 nm FIB lamellae of aligned CNT/epoxy, energy-filtered TEM tomography, three random samples per volume fraction, pp. 6051 to 6056 (verified-full-text). Kim 2014: tube density "derived from the plan view TEM images" of CNT/SiNx membranes, p. 11 (verified-full-text). |
| Xe plasma FIB | As Ga FIB, with faces and volumes hundreds of um across. | Less implantation; curtaining remains. No CNT data found. | Fast; cost unknown. | None found at BYU. | Burnett et al. 2016, doi:10.1016/j.ultramic.2015.11.001 (abstract-only) |
| Electron-beam milling in water vapor (ESEM) | Ga-free cuts in a forest, including cross-sections on a 45 degree stub. | Leaves some amorphous carbon; slow. | Hours. | Apreo C runs at low vacuum; whether it can mill in water vapor was not checked. | Brown et al. 2017, 11 Pa water vapor, 30 kV for bulk removal (verified-full-text) |
| Broad Ar ion beam (BIB): cross-section polisher or flat mill | Vertical face about 0.5 to 1 mm wide at a mask edge, or a polished flat; a plan view by mounting the chip on edge, or by polishing parallel to the substrate and then flat milling (agent's reasoning). Gap: yes for a resin- or Ni-filled forest or a nearly dense infiltrated one. | Beam heating of resin (a cooling stage helps); relief from different milling rates of resin and carbon; terraces and curtaining, reduced by rocking; little redeposition. A sparse unfilled forest would erode and show tubes from below (agent's reasoning). | 2 to 8 h per section, largely unattended; $15 per 2 h at BYU. Typical JEOL cross-section polisher figures: 2 to 8 kV, at least 500 um/h at 8 kV, ±30 degree rocking, about 700 x 250 um polished (search excerpts only). | **Yes.** EM facility: "JEOL Broad Beam Ion Mill/Polisher", for "cross-section milling along a vertical edge and final surface polishing of a flat sample"; "Nominal milling length is approximately 1 mm." Model not given. Price list: "Broad Beam (for 2 hours) $15.00". | No BIB section of an as-grown or carbon-infiltrated forest, a C/C composite or pyrolytic carbon found. Closest CNT analogue: the CNT membranes of Holt et al. 2006, doi:10.1126/science.1126298 (a forest with LPCVD silicon nitride filling the gaps), were finished by Ar ion milling, and their tube density came from plan-view TEM (as described by Kim 2014, pp. 7 and 11, verified-full-text; Holt 2006 abstract-only). Other analogues: BIB-SEM of nanometer pores in shales and clays, Desbois et al. 2009, Klaver et al. 2012, Hemes et al. 2015 (abstract-only). Facility page and price list (web-page). |
| Resin embedding by capillary wicking (a step before polishing, BIB or FIB) | Fills the pores so the section shows only the cut plane. Gap: yes in a plan view. | A free-standing forest expands while resin wicks in; voids if the resin is too viscous; weak contrast and charging of epoxy; a solvent-borne resin densifies the forest as the solvent leaves (agent's reasoning, from the capillary-densification papers). | A day including cure; materials cost small. | Resin, vacuum and oven are ordinary lab items (not checked). EM facility: Tousimis 931 critical point dryer, $30 per run, for any wet step. | Natarajan 2015: "the CNT forest expands during impregnation" (nominal 1 % forests measured 0.44 %), p. 6056 (verified-full-text). Boncel et al. 2011, doi:10.3762/bjnano.2.36: wicking into a 0.74 mm forest follows Lucas-Washburn, minutes at 0.026 to 1 Pa s; water does not enter (verified-full-text). Garcia et al. 2007, doi:10.1088/0957-4484/18/16/165602, void-free wetting by thermosets (abstract-only). Futaba et al. 2006, doi:10.1038/nmat1782, and De Volder et al. 2010, doi:10.1002/adma.201001893, liquid-induced densification (abstract-only). |
| Electroplated Ni fill | High-Z contrast for a FIB or BIB plan view. Gap: yes. | Plating must reach the full depth; electrolyte that dries in unfilled regions could densify them (agent's reasoning). | A day. | BYU precedent (Noyce 2019). | Noyce 2019 (verified-full-text) |
| Plan view (a horizontal section at a chosen height) | The only 2D view that shows the gap between tubes directly. | Section tilt stretches gaps; wavy tubes give elongated sections; unfilled pores show tubes below the plane. | As for the cutting method. | Through FIB or BIB above. | Noyce 2019 counted tubes "in a cross-section perpendicular to the growth direction" (verified-full-text) |
| Top view of the as-grown surface | The entangled top crust, not the bulk. Gap: no. | Crust; carbon capping on infiltrated pieces. | Minutes. | Yes. | Stein and Wardle 2013 imaged mid-height to avoid top and base (sec. 3.2); Natarajan 2015 polished off the "unaligned top surface crust" (p. 6056) (both verified-full-text) |
| Non-imaging cross-checks | Mass density (balance and patterned volume), SAXS, impedance porosimetry: population averages. | No local information. | Mass: minutes. | Balance yes; SAXS no. | Noyce 2019: bulk density within 15 % of the density from tube count and radius (verified-full-text). Wang et al. 2007, doi:10.1021/jp068895a; Bedewy et al. 2009, doi:10.1021/jp904152v; Meshot et al. 2017, doi:10.1021/acsnano.6b08042; Mutha et al. 2017, doi:10.1088/1361-6528/aa53aa (all abstract-only) |

**Choice (agent's reasoning).** As grown: snap for side views (alignment and tube diameter only), and
measure gaps only on plan-view sections of a filled forest, cut by BIB (polish plus flat mill, or the
chip mounted on edge) or, for one site, by Ga FIB as Noyce 2019 did. Infiltrated: BIB is the workhorse
(mm-wide faces show porosity against height and distance from the pattern walls), snapped faces give
coated diameters, and coated diameters are never read from FIB faces.

### B.3 From images to a pore-size distribution

| Step or measure | What it gives | Tools | Caveat | Source (tag) |
|---|---|---|---|---|
| Threshold | tube (solid) vs pore | Otsu 1979; Fiji; scikit-image | For 7.5 nm tubes, 1 nm of apparent diameter changes the area fraction by about 27 % but the gap by about 1 % (agent's arithmetic): set the threshold so segmented tubes keep the diameter known from TEM, as Natarajan 2015 did (p. 6053, verified-full-text), and report a ±10 % threshold band | Otsu, doi:10.1109/TSMC.1979.4310076; Schindelin et al. 2012; van der Walt et al. 2014 (abstract-only) |
| Watershed on the distance map | splits touching tubes or coatings | Fiji, scikit-image | Low signal-to-noise defeats plain thresholding and watershed in CNT/epoxy tomograms (Natarajan 2015, pp. 6052 to 6053, verified-full-text); bundles count as one tube | as above |
| Tube centroids | areal density, nearest-neighbor distances, Delaunay coordination | any | Meaningless once coatings merge | Stein and Wardle 2013 coordination model (verified-full-text) |
| Local thickness | pore-size distribution (largest inscribed disk or sphere at each pore pixel) | Fiji Local Thickness, BoneJ; PoreSpy `filters.local_thickness` | Biased for features under about 5 pixels (agent's reasoning) | Hildebrand and Ruegsegger 1997, doi:10.1046/j.1365-2818.1997.1340694.x (abstract-only); PoreSpy source (web-page) |
| Simulated intrusion | bottleneck-limited size distribution, comparable to intrusion or wicking | PoreSpy `filters.porosimetry` | A different number from local thickness: report which | Münch and Holzer 2008, doi:10.1111/j.1551-2916.2008.02736.x (abstract-only) |
| Chord lengths | mean free path through the pores along x and y | PoreSpy `filters.apply_chords`, `metrics.chord_length_distribution` | Direction-dependent; edge chords must be dropped | Torquato and Lu 1993, doi:10.1103/PhysRevE.47.2950 (abstract-only); PoreSpy (web-page) |
| Two-point correlation | a characteristic spacing without segmenting single tubes | PoreSpy `metrics.two_point_correlation` | Interpretation is the agent's | PoreSpy (web-page) |
| Alignment | orientation distribution, Hermans or Chebyshev order | 2D FFT, structure tensor | Side views only | Brandley et al. 2018, doi:10.1016/j.carbon.2018.04.063; Yadav et al. 2024; Kaniyoor et al. 2021 (abstract-only) |
| Representative area | how many fields are enough | PoreSpy `metrics.rev_porosity`; box-size test | One small volume can mislead badly (the 40 to 50 % clay example in B.2) | Kanit et al. 2003, doi:10.1016/S0020-7683(03)00143-4 (abstract-only); Grathoff 2016 (verified-full-text) |

PoreSpy (Gostick et al. 2019, doi:10.21105/joss.01296) was checked in its source on GitHub (dev branch,
2026-12-31) for the function names above. Deep learning on simulated forest images (Hajilounezhad 2021)
and edge-detection density profiles (Pathak et al. 2013, doi:10.1021/nn402710j, abstract-only) exist,
but no BYU pore-size-distribution analysis of a forest was found.

**Known biases.** (1) Projection and depth of field in side views (B.1). (2) Shine-through in unfilled
sections and FIB-SEM stacks (Prill and Schladitz 2013): fill first. (3) Threshold choice, above.
(4) Resolution: touching tubes merge and small gaps vanish. (5) Metric definition: local thickness,
chords, nearest-neighbor gaps and intrusion sizes are different numbers (Münch and Holzer 2008).
(6) Section tilt and waviness stretch gaps; TEM tomography adds missing-wedge elongation (Natarajan 2015).
(7) Objects cut by the field border. (8) Height and position: number density changes during growth
(Bedewy 2009) and infiltration is uneven, with capping near outer surfaces (Sypherd 2019 and Snow 2020,
BYU theses, abstract-only). (9) Preparation: expansion during resin wicking, densification by drying
liquids, Ga and carbon redeposition, tube bending under Ga+.

**Sampling (agent's reasoning).** As grown, 7.5 nm tubes need 3 to 4 pixels across, so 1 to 2 nm pixels
(fields 2 to 4 um wide at 2048 pixels); a 2.5 x 2.5 um field holds about 550 to 950 tubes. Infiltrated,
the smallest pore of interest (about 30 nm) needs 6 to 10 pixels, so 3 to 5 nm pixels (fields 6 to
10 um). With about 500 gaps per field and a gap CV near 0.4 (assumed), the within-field standard error
is about 2 %, so fields, heights and samples dominate. Plan at least 10 fields per height, placed on a
preset grid, not by eye; 3 heights (about 20, 50 and 80 %, avoiding crust and base, as Stein and Wardle
did); 2 to 3 samples per condition; fields near pattern walls kept apart from interior fields. Stop when
the running mean of n_A and of the median gap moves by less than about 3 % over the last 3 fields, and
confirm with a box-size (representative-area) test on a stitched mosaic. These numbers should be reset
by a convergence check on the first samples.

### B.4 Recommended recipe (agent's reasoning, built on the sources above)

**(a) As-grown forests (gaps about 80 to 110 nm, solid under 1 %)**

1. Record recipe, pattern and chip position; low-magnification top and tilted views; height from a
   snapped edge.
2. Mass density from a microbalance and the patterned volume, converted to volume fraction, n_A and the
   hexagonal nearest-neighbor distance, as a prior and a cross-check (Noyce 2019 found 15 % agreement
   between mass- and image-based density). Wavy tubes add length, so the mass-based n_A is an upper
   bound.
3. Snapped side views at bottom, middle and top for alignment (FFT or structure tensor) and tube
   diameter only. No gap sizes from side views, except as a lower bound with an in-focus counting rule.
4. Embed: solvent-free, low-viscosity epoxy wicked in from the edge under vacuum, then cured; photograph
   footprint and height before and after to catch expansion (a substrate-bound pattern is pinned at its
   base, so check 2 to 3 heights). Electroplated Ni gives the best contrast (Noyce 2019). Never let a
   solvent dry inside an unfilled forest; if a wet step is unavoidable, use the critical point dryer.
   Boncel 2011's wicking times suggest a resin of 0.026 to 1 Pa s fills forests of tens to hundreds of
   micrometers within minutes; confirm on a sacrificial piece.
5. Plan-view sections at about 20, 50 and 80 % of the height, by (i) grinding and polishing parallel to
   the substrate to the target height, then a short BIB flat mill to remove smear; (ii) a BIB cross-section
   with the chip on edge so the milled face is perpendicular to the tubes; or (iii) for one site, Ga FIB
   on a filled piece mounted on edge, with a low-current cleaning pass (the Noyce 2019 route).
6. Image on the Verios with in-lens SE at 1 to 2 kV (BSE for Ni), uncoated or with at most 1 to 2 nm of
   Cr if it charges; 1 to 1.5 nm pixels; at least 10 grid-placed fields per height.
7. Analyze: denoise; threshold calibrated to the TEM diameter with a ±10 % band; watershed; centroids for
   n_A, nearest-neighbor distances and coordination; the pore phase for local thickness, chords along x
   and y, two-point correlation and porosity; drop border objects.
8. Convergence and representative-area test (B.3); bootstrap over fields for confidence intervals.
9. Check one condition against a FIB lift-out plan-view lamella (100 to 150 nm, across the tubes) in a TEM.
10. Report n_A, the nearest-neighbor distribution, the gap distribution (median, d10, d90), mean chords,
    porosity (mass- and image-based), height and position, and the measured embedding expansion.

**(b) Carbon-infiltrated forests (coated tubes tens to hundreds of nm, gaps from 0 to a few hundred nm)**

1. Snapped side views at bottom, middle and top and at several distances from pattern walls: coated
   diameters from about 100 tubes per image in the focal plane (Noyce 2019), and the capping or
   infiltration gradient.
2. Fill if coated tubes are still apart (gaps above about 30 nm): low-viscosity epoxy under vacuum, to
   stop shine-through; the infiltrated skeleton is stiff, so expansion should be small, but measure it as
   in (a) 4. If the pores are nearly closed, section without fill.
3. BIB as the workhorse: (i) a vertical face across a whole pattern feature, mapping porosity against
   height and distance from outer walls; (ii) plan views by polish plus flat mill at 2 to 3 heights. Ga FIB
   only for site-specific faces inside 3 to 10 um walls, and never for coated diameters.
4. 3 to 5 nm pixels (6 to 10 um fields), SE at 2 to 3 kV or BSE. Carbon and epoxy are both low Z
   (Natarajan 2015 found CNTs have "poor contrast versus a carbonaceous matrix" in bright-field TEM,
   p. 6052), so contrast may come mostly from topography after BIB; a Ni fill gives Z contrast where the
   pores connect. At least 10 fields per location (interior, near wall) per height, 2 to 3 samples.
5. Analyze the pore phase directly: local thickness, chords, porosity; run PoreSpy `porosimetry` beside
   `local_thickness` to show the bottleneck effect, which is what a droplet or wicking test feels. Compare
   image porosity with mass-based density.
6. Optional, one sample per condition: FIB-SEM serial sectioning of an epoxy-filled piece (about
   5 x 5 x 5 um, 10 nm slices) for a 3D size distribution, connectivity and tortuosity; resin-filled pores
   are open to the outside, unfilled ones closed.

### B.5 BYU facilities (pages read 2026-12-31)

The EM facility and cleanroom sites return 403 to the runner; the pages below were read through the
lab Pi's browser (no sign-in). Contact details on those pages are left out.

| Page | What it says | Tag |
|---|---|---|
| [microscopy.byu.edu/ancillary-equipment](https://microscopy.byu.edu/ancillary-equipment) | "JEOL Broad Beam Ion Mill/Polisher": "Broad Ion Beam for cross-section milling along a vertical edge and final surface polishing of a flat sample." "Nominal milling length is approximately 1 mm." Polishing can be targeted to about a 2 mm area. No model number. Also: Quorum Q150T ES sputter coater (sputtering, carbon evaporation, thickness monitor); Tousimis 931 AutoSamdri critical point dryer; Leica EM AFS2 freeze substitution; RMC MTX ultramicrotome. | web-page |
| [microscopy.byu.edu/services](https://microscopy.byu.edu/services) (pricing) | Under "Sample Processing and Equipment Services": "Broad Beam (for 2 hours) $15.00"; sputter coater $10 per run; critical point drying $30 per run. Helios SEM/FIB, Verios and Apreo $30/h for the subsidized colleges (other BYU users $100 and $80); a TF20 TEM is listed. | web-page |
| [cleanroom.byu.edu/polishing_grinding](https://cleanroom.byu.edu/polishing_grinding) (Integrated Microfabrication Lab) | "A Dicing Saw is used to cut(or dice) or groove semiconductor wafer into small square, or die." Also a chemical mechanical polisher, a grinder, an Ultrapol end and edge polisher and a wafer tape applicator. No model for the saw. | web-page |
| cleanroom.byu.edu/dicing_saw | Not opened; a search-engine excerpt names a Disco DAD 320 automatic dicing saw. | web-page (search excerpt) |
| [cleanroom.byu.edu/meterology](https://cleanroom.byu.edu/meterology) | Profilometers (one 3D), an ellipsometer, film-thickness tools, a prism coupler, a four-point probe, an optical microscope, a probe station and parameter analyzers; no SEM on the cleanroom's metrology page. | web-page |
| cleanroom.byu.edu/equipment_list | Not reachable from the runner or through the Pi. | not read |
| [physics.byu.edu news, 2025](https://physics.byu.edu/department/news/2025-11-new-electron-microscopy-facility-opens) | Article dated 2025-09-09: two transmission electron microscopes being installed in the Eyring Science Center expansion. | web-page (read by the helper agent) |

Not found: a Xe plasma FIB, any other BYU ion mill (for example in Geological Sciences), a plasma
cleaner, or a vacuum embedding setup. Worth confirming before booking: the JEOL polisher's model,
cooling stage, holders and training, whether it can flat-mill a polished plan section, and whether the
dicing saw takes forest-bearing pieces.

## Gaps

1. **No between-run spread of the geometry the applications use.** Collimator wall width, opening and
   height between fabrications; ultra-black reflectance beyond Laughlin's three samples; TLC plate
   surface area; infiltrated carbon mass or coated diameter between growth runs. Published spreads are
   mostly within one sample (A.1 to A.4). Ogilvie et al. 2023 (doi:10.1115/DETC2023-116763; BYU, ±20 %
   gas flow and sample position, 18 batches of 3) stays abstract-only.
2. **Infiltrated carbon.** Spreads exist only over tubes or beams of one run (Laughlin, Roberts, Song,
   Kanyal, Sypherd); Kanyal's computed tube density is 20 to 30 times Noyce's counts for the same
   catalyst, so the two methods disagree.
3. **No broad-ion-beam section of a forest** (as grown or infiltrated), a C/C composite or pyrolytic
   carbon was found; the nearest analogues are Ar ion milling of nitride-filled CNT membranes (Holt
   2006, as described by Kim 2014) and BIB-SEM of shales and clays. No Xe PFIB study and no FIB-SEM
   tomography of a bare or infiltrated forest.
4. **Embedding.** No measured test of whether resin wicking changes the spacing of a substrate-bound
   forest (Natarajan 2015's expansion was for free-standing forests); no cryo-fracture of a bare forest;
   no measurement of razor-cut smearing.
5. **Blocked full texts** (their Part B claims are abstract-only): Münch and Holzer 2008, Klaver 2012,
   Desbois 2009, Brieland-Shoultz 2014, Stein and Wardle 2016, Natarajan 2019, Mutha 2017, Garcia 2007,
   Arai 2016, and the BYU theses of Sypherd (2019) and Snow (2020).
6. **BYU details unconfirmed:** the JEOL polisher's model and accessories, the dicing saw's model and
   piece-size limits, Helios slice-and-view, and any other ion mill on campus.
7. **The sampling numbers in B.3 are reasoning,** not validated on forests; a convergence check on the
   first samples should set them.
