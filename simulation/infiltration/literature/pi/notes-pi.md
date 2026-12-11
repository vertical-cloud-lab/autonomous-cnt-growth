# Run 7 literature through the lab Pi browser: notes

Session 2026-12-11, 05:28 to 06:37 UTC. Headed Chrome on a virtual display, sent through the CubXL
Pi's SOCKS tunnel (exit network: Brigham Young University), driven only with xdotool and read from
screenshots. IEEE pages were saved with Chrome's own "Save page as" and parsed offline; PDFs were read
with PyMuPDF, and scanned pages, tables and figures were read from page images. Row ids below refer to
`extract-pi.csv` (404 rows); the page log is in `sources-pi.md`. Values marked "my reading" were read
off a figure; values marked "derived" or "our calculation" are ours, not the authors'.

**Access, in one line:** IEEE Xplore and IOPscience (J. Electrochem. Soc.) gave BYU full text; BYU
ScholarsArchive and the NC State repository refuse the runner but served full text through the Pi
browser; OSTI, KIT, TU Delft, UWSpace, MDPI and Nature served open copies to a plain fetch.
ScienceDirect, Springer Link, Wiley Online Library, ACS Publications, the ASME Digital Collection, AIP
Publishing and Google Scholar each put up a captcha on the first page load; per the wave's rules I
stopped there each time and did not interact. HAL served nothing on either route. So none of the
Elsevier, Springer, Wiley, ACS or AIP papers on the list was read through the publisher. Open
substitutes are named in "Not obtained" at the end.

## The numbers most useful for the Thiele-modulus CVI model

1. **Transport in an aligned forest** (Ofori and Sotirchos 1996, Table I; PI-366 to PI-383). Treat the
   forest as 1-D randomly overlapping fibers. Along the tubes: bulk tortuosity 1, Knudsen tortuosity
   0.541 (= 16/(3 pi^2)), both constant. Across the tubes: percolation threshold 0.33, and
   eta = eta1 [(1 - 0.33)/(eps - 0.33)]^alpha with eta1 = 1.747, alpha = 1.099 (Knudsen) or eta1 = 1,
   alpha = 0.707 (bulk). The effective Knudsen diffusivity uses the mean pore radius 2 eps/S. Gostick
   2006 gives the same bulk constants (PI-096 to PI-101), a useful cross-check.
2. **Single-pore benchmarks** (Gupte and Tsamopoulos 1989, PI-384 to PI-391; Moene et al. 1994,
   PI-121 to PI-145; Dekker et al. 1996, PI-089 to PI-095). Gupte's closed-end pore, with
   phi = A sqrt(2 Da) (A = L/R, Da = kR/D; our mapping): phi about 0.016 to 0.05 leaves 0.1%
   unfilled, 0.09 leaves 0.5%, 0.43 to 0.48 leaves about 10%. Moene: residual porosity under 1% needs
   their generalized modulus under 0.02. Definitions differ by constant factors between papers, so
   compute each benchmark's modulus from its own parameters rather than comparing thresholds.
3. **Carbon deposition rate on CNTs at BYU-type conditions** (ethylene + H2, about 1 atm, 900 C):
   Bowden et al. 2023 gives tube diameters 50, 150, 250, 350 nm after 2, 8, 12, 15.5 min, about
   11 nm/min radial at the top of a short forest, about 2.8e-5 mol C m^-2 s^-1 if the deposit is
   1.8 g/cm3 (PI-392 to PI-396). Stevens et al. 2018 (31% C2H4 in H2, 20 um forests) gives about 1.7
   rising to 6.5 nm/min radial, slower on blanket forests than on ribs and posts (PI-397 to PI-404).
   For comparison: Faraji (800 C, 30 Torr C2H2) 0.30 to 0.43 nm/min; Lai et al. 2012 ethylene
   kinetics (second order, 448 kJ/mol, strong residence-time dependence; PI-103 to PI-120); Devlin,
   Barbero, Currier et al. for methane at 1015 to 1090 C (PI-032 to PI-050).
4. **Densification data sets for validation.** Snow 2020 and Sypherd 2019: batch densities of
   carbon-infiltrated beams (200, 250, 300 um wide, 300 to 425 um tall, 6 mm long) against
   temperature (850, 900, 950 C), time (10 to 70 min, plus 150 min at 850 C) and H2 flow, with SEM
   evidence of capping at 900 and 950 C (PI-146 to PI-331). Lund 2019: porosity maps across
   cross-sections after 120 and 240 min (PI-332 to PI-356). Hutchison 2010: the 20 um solid skin for
   Si LPCVD (PI-001 to PI-031). Fazio 2012 and Hanna 2014: 900 C, C2H4 in Ar, 30 or 120 min, voids
   uniform through the section (PI-015 to PI-022, PI-357 to PI-364).
5. **Caveats found while extracting.** (a) Sypherd's Table 2.1 and Snow's Table 3.1 hold the same
   density numbers, but 32 of the 34 shared cells match only with temperature and time swapped;
   Sypherd's own text agrees with Snow's labels (PI-331). (b) Lund's Table 5.1 fit labels appear
   swapped relative to his text and Fig. 5.6 (PI-344). (c) The LANL overlap-model rate constants
   absorb unit factors (see that section).

## Hutchison et al. 2010, JMEMS 19:75 (doi:10.1109/JMEMS.2009.2035639), verified full text (IEEE, BYU)

BYU's first CNT-framework paper. The fillers are LPCVD polysilicon and silicon nitride, **not carbon**:
the paper has no carbon-infiltration step (it mentions diamondlike carbon only as another group's
filler, its ref. [10]).

What matters for the CVI model:

- Forest: 4 nm Fe on 20 nm Al2O3, atmospheric-pressure ethylene CVD at 750 C (500 sccm H2, then
  700 sccm C2H4) in a 1-in tube, about 1 um/s initially. Unfilled density about 0.009 g/cm3
  (PI-001 to PI-003).
- Si infiltration: 580 C, 200 mTorr, 20 sccm SiH4, 2 h 50 min, 1.8 nm/min on a planar surface, which
  they equate to the radial rate on a tube (PI-004, PI-005). Total deposited thickness is therefore
  about 306 nm (our arithmetic, PI-031), against their statement that under 300 nm fills the
  interstices (PI-009). Si3N4: 720 C, 200 mTorr, DCS 10 sccm + NH3 14 sccm, 3 h (PI-006).
- Penetration benchmark: without vapor-access holes "only the top 20 um or so" fills solidly
  (PI-007); with 3 um holes, forests up to 200 um fill top to bottom (PI-008), and Fig. 3(a) shows a
  170 um forest in the 3 um square-hole grid, cleaved, with "excellent filling uniformity" (PI-023).
  Holes end up slightly narrower at the top (thicker Si there), a mild top-heavy gradient (PI-014).
  Small features (under a few tens of um wide) fill completely; large features seal a skin a few tens
  of um deep and keep interconnected voids inside (PI-028, PI-029).
- Microstructure after filling: inter-tube spacing about 600 nm, Si about 93 vol% and over 99 wt%,
  voids about 7 vol%, CNT volume fraction taken as 0.01 in their modulus model (PI-010 to PI-013).

Items asked for that the paper does **not** state:

- **Height of the forest in which only the top 20 um filled.** Not given. The 20 um figure is stated
  as a general observation (Sec. III and the Fig. 3(a) caption, "Without the vapor access holes shown,
  only the top 20 um or so fills solidly"), not for a named sample. The only heights given are the
  hole-patterned forests (170 um shown, up to 200 um fillable) and the 580 um hole array of Fig. 1(a,b).
- **Hole pitch.** Not stated. Holes are 3 um squares on a square grid (Fig. 1(b), "3-um square
  holes"; the text calls them "3-um-diameter"). I measured the pitch from the small web image of
  Fig. 1(b): the 10 um scale bar is 29 px and a 2-D FFT of the hole lattice gives a period of 15.2 to
  16.1 px, so **pitch about 5.4 +/- 0.4 um**, leaving CNT walls about 2.4 um wide between holes
  (PI-025; approximate, from a low-resolution image). Pads need 1 to 3 um holes (PI-026); 1 mm tall
  structures need larger holes, size not given (PI-027).
- **CNT diameter, wall count, areal density.** Not stated. Only the inter-tube spacing (about 600 nm,
  measured on a cleaved Si-filled section) and the 0.01 volume fraction used in the Halpin-Tsai
  estimate are given. A square-lattice areal density of 1/(600 nm)^2, about 3e8 cm^-2, would be our
  inference, not the paper's.
- **Whether the 20 um depth was measured at the end of the 2 h 50 min run.** Not stated. Sec. II-B
  gives only one Si recipe, so it is presumably that run, but the paper does not tie the 20 um
  observation to a run or a time.
- **Carbon infiltration step.** None in this paper.

For the model: the 20 um solid-skin depth with 1.8 nm/min SiH4 LPCVD at 200 mTorr, against full
filling of 170 to 200 um tall walls about 2.4 um thick between 3 um holes, is a usable two-point check
of the Thiele-modulus transport model (diffusion into the wall from the hole is about 1.2 um, so the
holes turn a 200 um diffusion path into a 1 to 2 um one plus an open 3 um channel).

## Hanna et al. 2014, JMEMS 23:1330 (doi:10.1109/JMEMS.2014.2312847), verified full text (IEEE, BYU)

The BYU carbon-infiltrated CNT (CI-CNT) mechanics paper; process follows Fazio et al. 2011.

- Growth at 750 C in H2 + C2H4 (1-in quartz tube), 6 min (cantilevers) or 40 min (3-point-bend
  columns); Fe 3 to 10 nm (PI-017, PI-018).
- **Carbon infiltration: 900 C, C2H4 added to Ar, 30 or 120 min** (PI-015, PI-016). Flows, pressure
  (atmospheric is implied by the same tube furnace but not stated) and deposited thickness are not
  given.
- The interior fracture surface (7 nm Fe, 120 min) shows a uniform coating, "typical of all samples
  imaged" (PI-019).
- Indirect infiltration-time benchmark: for 4 nm Fe forests, strength and modulus barely change
  between 30 and 120 min, read by the authors as complete infiltration within 30 min; 10 nm Fe forests
  (larger diameter, wider spacing, lower density) stiffen from 30 to 120 min, read as incomplete at
  30 min and complete by 120 min (PI-020, PI-021, PI-022). This is an inference from mechanics, not a
  measured density profile.
- Not in the paper: CNT diameter, forest density, mass gain or density after infiltration, sample
  heights for the cantilevers.

## Fazio 2012, BYU MS thesis (scholarsarchive.byu.edu/etd/3224), verified full text (Pi browser)

Stand-in for Fazio et al. 2011 (ASME, captcha); same group and process (PI-357 to PI-364).

- Catalyst 4, 7 or 10 nm Fe on 30 nm Al2O3. Growth 750 C, H2 214 sccm + C2H4 146 sccm, 6 min, 1-in
  quartz tube. H2 and C2H4 off and Ar 230 sccm during the ramp; **infiltration at 900 C with 214 sccm
  C2H4 added, for 30 or 120 min.** Ar presumably keeps flowing (C2H4 fraction about 0.48), and no H2
  is mentioned during infiltration; neither point is stated outright.
- SEM of fracture surfaces: not completely filled, but voids fairly uniform through the beams.
- Not in the section read: cantilever forest height (measured per sample by SEM, not tabulated
  there), density after infiltration, CNT diameter.

## Snow 2020 (etd/9216) and Sypherd 2019, BYU MS theses, verified full text (Pi browser)

One shared full-factorial data set (PI-146 to PI-331), the closest published match to the
instrument's process: Fe 4 nm on 40 nm Al2O3; growth at 750 C, H2 311 sccm + C2H4 338 sccm, 5.5 min,
24 mm ID quartz tube, target height 300 to 425 um; ramp in Ar; **infiltration with C2H4 338 sccm plus
H2 311, 396.5 or 492.4 sccm (C2H4 fraction 0.52, 0.46, 0.41, our calculation) at 800, 850, 900 or
950 C for 10, 25, 45 or 70 min.** Pressure is not stated (atmospheric tube furnace implied). Beams are
6 mm long and 200, 250, 300 um wide, on Si; the substrate seals the bottom face, so carbon enters from
the top and the two sides.

- **Densities** (batch of 12 beams weighed together; includes the CNTs): Snow's Tables 3.1 to 3.3,
  one row per cell (PI-165 to PI-260). For 200 um beams at 311 sccm H2: 850 C 0.30, 0.47, 0.98,
  1.20 g/cm3 at 10, 25, 45, 70 min; 900 C 0.64, 1.16, 1.12, 1.22; 950 C 0.82, 0.66, 0.71 (70 min
  missing). So 850 C keeps densifying (1.28 g/cm3 after 150 min, PI-328), 900 C levels off near
  1.1 to 1.3 after about 25 min, and 950 C stays lower, about 0.7 to 1.1, from 10 min on. More H2
  lowers density at 850 C. Snow converts density to porosity with phi = 1 - d/(1.8 g/cm3) (PI-163).
- **Capping evidence** (Sypherd Sec. 2.3.2): after 45 min with 311 sccm H2, the 950 C beam carries a
  visible carbon cap and its interior tubes near the base average about 68 nm thick, against about
  121 nm in the uncapped 850 C beam (PI-267, PI-268). Strength at 900 C plateaus at 100 to 140 MPa
  (PI-270); at 850 C, 150 min gave the best beams, "completely infiltrated" by SEM (PI-273, PI-274).
- **800 C**: too little infiltration to release or test the beams (PI-158, PI-264).
- **Snow's C-section model**: he fits a side (flange) thickness T1 with a top (web) thickness
  T2 = 2 T1, the ratio taken from SEM and Lund's measurements (PI-162); the fitted T1 values in his
  tables depend on the assumed carbon density and modulus, so they are not extracted as data.
- **Label problem.** Sypherd's Table 2.1 (PI-276 to PI-330) repeats Snow's 200 um densities, but
  32 of 34 shared cells match only with temperature and time swapped (two near-misses at 311 sccm).
  Sypherd's text (800 C never reaching 1 GPa, 850 C rising steadily, 900 C plateauing) fits Snow's
  labels, so **use Snow's labels**. Sypherd's per-condition SEM tube diameters (one beam each) are
  recorded as printed with that caveat. Sypherd also states infiltration times of "10, 25, 45, and
  75 mins" in Sec. 2.1.3, against 70 min everywhere else (PI-263).
- Two of Snow's rows print a porosity that does not match his own density; both are flagged in the
  conditions column.
- Not stated: individual beam heights (measured, not tabulated), CNT diameter and areal density of
  the as-grown forests, pressure, deposit thickness profiles.

## Lund 2019, BYU PhD dissertation, Chapter 5 (etd/7769), verified full text (Pi browser)

Porosity mapping of commercially made CI-CNT (TAG Heuer Institute; PI-332 to PI-356). **Gas flows,
ratios and temperatures are not disclosed**: ethylene with H2 at a higher infiltration temperature,
atmospheric CVD (CVD Equipment Carbon 150+), 10 nm Fe on 30 nm Al2O3.

- Geometry: widths 20 to 400 um, heights 100 to 340 um (growth 10, 29, 60 min), infiltration 10 to
  360 min; reference beam 200 um tall, 62.5 um wide, 240 min.
- **Profiles** (binarized SEM of polished sections): porosity rises nearly linearly from top to
  bottom and is nearly constant across the width; baseline beam (240 min, 208.5 um tall, 61.7 um
  wide) about 0.06 at the top to 0.20 at the base (my reading of Fig. 5.8). Same shape at 120 min and
  in the tallest (331.8 um) and widest (372.3 um) beams. Lund expected side access to dominate and
  calls the result surprising; his explanation (a cooler forest tip) is untested. An alternative he
  does not discuss (our note): as-grown forests are often less dense near the base, which by itself
  raises the final porosity there.
- **Totals**: 240 min porosity 0.15 by image analysis; weighed density 1.60(5) g/cm3; above 210 min
  porosity 0.12 to 0.18. The image method under-reads porosity at short times (0.4 measured for a
  nearly bare forest). Porosity vs time is sigmoid; fit phi(t) = c1 arctan(c2 (t - c3)) + c4 with
  t in min (Table 5.1; the row labeled Fit1 starts at 0.95 and the row labeled Fit2 at 0.40, the
  reverse of the text, so the labels appear swapped).
- Beams infiltrated for less than 90 to 110 min could not be released intact.
- For the model: a shape check (top-to-bottom gradient, flat across the width, after long
  infiltration), not a quantitative case, because the recipe is unknown.

## Bowden et al. 2023, Sci. Rep. 13 (doi:10.1038/s41598-023-46748-y) and Stevens et al. 2018, APL 112:211602 (doi:10.1063/1.5034471)

Both BYU, both verified full text (Bowden open access; Stevens accepted manuscript via the Pi).

- Bowden: 6 nm Fe on 200 nm Al2O3 on Ti6Al4V; growth 750 C, H2 331 + C2H4 338 sccm, 1 min (a short
  forest); infiltration at 900 C in H2 + C2H4 (flows not given). Final tube diameter set by time:
  50, 150, 250, 350 nm at 2, 8, 12, 15.5 min. Least squares gives 22 nm/min in diameter, so
  **about 11 nm/min radial at the top of a short forest** (derived, PI-394). The paper also quotes
  about 1% CNT and 99% deposited carbon by volume in CI-CNT (citing earlier BYU work).
- Stevens: 7 nm Fe, growth 750 C, H2 373.6 + C2H4 204.0 sccm, 15 s, about 20 um tall; infiltration
  900 C, H2 444.88 + C2H4 204.0 sccm, 0 to 15 min (delamination beyond). Tube diameter from top-view
  SEM (my reading of Fig. 2): blanket forest about 25, 43, 60, 125 nm at 0, 5, 10, 15 min; ribs
  (8 um wide, 40 um spacing) about 29, 65, 150, 166 nm; posts (7 um, 16 um pitch) about 38, 97, 124,
  207 nm. **Deposition is slowest on the blanket forest**, which the authors put down to carbon
  supply or gas obstruction; for the model it looks like a loading (external depletion) effect, since
  the blanket forest has the most surface per unit substrate area.
- Rate comparison (our arithmetic): Lai et al.'s ethylene law, extrapolated from 1033 K to 1173 K with
  448 kJ/mol, would predict several hundred times the 11 nm/min seen at BYU, so it cannot be used
  outside its own residence-time and temperature window; at BYU conditions the short hot-zone
  residence time and the H2 dilution evidently keep rates far lower.

## Ofori and Sotirchos 1996, J. Electrochem. Soc. 143:1962 (doi:10.1149/1.1836933), verified full text (IOP, BYU)

Stand-in for Tomadakis and Sotirchos 1991 and 1993 (Wiley and AIP, captcha): it tabulates their
Monte Carlo transport constants for both the Knudsen and the bulk regime (PI-366 to PI-383).

Model in our notation: dusty-gas fluxes (viscous plus diffusive). Effective binary diffusivity
D_ij,e = (eps/eta_b) D_ij; effective Knudsen diffusivity D_K,e = (eps/eta_K) D_K(rbar) with mean pore
radius rbar = 2 eps/S; permeability B = eps rbar^2 / (8 eta_p) with eta_p = eta_b. Tortuosity of
randomly overlapping fibers: eta = eta(eps_m) [(eps_m - eps_p)/(eps - eps_p)]^alpha, eps_m = 1.

| Structure, direction | eps_p | Knudsen eta(1), alpha | Bulk alpha (eta(1) = 1) |
|---|---|---|---|
| 1-D, along fibers | - | eta_K = 0.541, constant | eta_b = 1, constant |
| 1-D, across fibers | 0.33 | 1.747, 1.099 | 0.707 |
| 2-D, in plane | 0.11 | 1.149, 0.954 | 0.521 (eps > 0.4); 0.872 (eps < 0.4, eps_m = 0.4) |
| 2-D, through plane | 0.11 | 1.780, 1.005 | 0.785 |
| 3-D | 0.037 | 1.444, 0.921 | 0.661 (eps > 0.4); 0.965 (eps < 0.4, eps_m = 0.4) |

Also: eps_p is roughly (1/3)^d for d-directional structures; inaccessible porosity forms only just
above eps_p, so accessible porosity can be taken as eps above eps_p and zero below. Their capillary
model uses tortuosity 3 throughout. For a CNT forest at 1 atm and 900 C the C2H4 mean free path is
about 0.2 um (our estimate), comparable to inter-tube gaps of 0.1 to 0.6 um, so the transition regime
applies and both columns matter. Not in the paper: constants for partially overlapping or bimodal
fiber sets beyond qualitative remarks.

## Gupte and Tsamopoulos 1989, J. Electrochem. Soc. 136:555 (doi:10.1149/1.2096681), verified full text (IOP, BYU)

Single-pore SiC CVI (MTS, Fitzer kinetics: k0 262 cm/s, 120 kJ/mol), pore radius 1 to 10 um,
aspect ratio A = L/R of 100 to 1000, 5 to 200 Torr, 800 to 1200 C (PI-384 to PI-391). The pore
Damkohler number Da = kR/D is the only kinetic group; for a closed-end pore of length L the classical
Thiele modulus is phi = L sqrt(2k/(RD)) = A sqrt(2 Da) (our mapping). Their results then form a clean
benchmark set: A = 100 at 800 C (Da 1.2e-8, phi 0.016) fills 99.9% in 4780 h; at 1200 C (Da 4.1e-7,
phi 0.09) 99.5% in 160 h; at 1000 C and 200 Torr (Da about 1.15e-7) A = 100 (phi 0.048) fills 99.9%
and A = 1000 (phi 0.48) 90.9% after 16.6 h; with faster kinetics (Da 0.93e-5, phi 0.43) 10.4% stays
unfilled. A 5% temperature rise toward the closed end raises filling from 91.4% to 97.8%. The Knudsen
diffusivity of MTS in a 1 um pore at 1000 C is 2.83 cm2/s, matching D_K = 97 r (T/M)^0.5. Two quotes
were read on the page image (the OCR layer prints "densities" for "densifies").

## Moene et al. 1994, J. Electrochem. Soc. 141:282 (doi:10.1149/1.2054700), verified full text (IOP, BYU)

Single-pore ICVI of SiC from SiCl4 at 1273 K with first-order (wa) and two Langmuir-Hinshelwood (sa,
sd) rate forms; pore open at both ends, stopped at 0.3 nm outlet diameter (PI-121 to PI-145).
Criterion: residual porosity under 1% when their generalized Thiele modulus is under 0.02; they cite
Fitzer's older phi < 0.4 rule. Table III gives residual porosity for 21 cases (r0 0.5 or 50 um, L/r0
20 to 20000, pressure 1e3 to 1e6 Pa, tortuosity 1 or 4), e.g. r0 0.5 um, L 0.1 mm, 1 atm: 0.0093
(wa); r0 50 um, L 10 mm: 0.123 (wa). Residual porosity is presumably final over initial pore volume;
the table does not define it.

## Dekker, Moene and Schoonman 1996, J. Mater. Sci. (TU Delft copy), verified full text (scan)

Same single-pore model, here for TiN (PI-089 to PI-095). In our notation, with C the reactant
concentration, r(x, t) the pore radius, nu the moles of gas per mole of deposit and R(C) the deposition
rate per area: D_e d2C/dx2 = (2 nu / r) R(C); dr/dt = -(M_s/rho_s) R(C); dC/dx = 0 at the pore center,
C = C0 at the mouth; 1/D_e = F (1/D_ij + 1/D_K) with D_K = 97 r (T/M)^0.5 (SI units, M in g/mol).
Generalized modulus phi = lambda R(C0) [4 r D_e integral_0^C0 R(c) dc]^(-1/2), with lambda the volume
over the flux-normal surface. For TiN they need phi below 1e-4 for under 1% residual porosity, and
note that a single modulus cannot follow the changing geometry. Their summary of Middleman 1989
(kinetics matter; a slow homogeneous step can help) is secondary; Middleman itself was not read.

## Devlin, Barbero, Currier et al., LANL report LA-UR-90-1500 (OSTI 6690994), verified full text (scan)

Stand-in for Currier 1990 (Wiley, captcha); same group and same random-overlap model (PI-032 to
PI-050). Bundle of about 9000 carbon fibers (7.49 +/- 0.49 um), CH4 at 300 Torr (250 sccm CH4 + 50
sccm Ar), 1015 to 1090 C, 24 h, microbalance. Model in our notation: with deposit thickness
h = k C t / rho, weight gain w(t) = rho (V_T - V_f) {1 - exp[-h S_f/(V_T - V_f) - (pi L_f / V_T) h^2]},
so ln(1 - f) is quadratic in t, with f = w / [rho (V_T - V_f)]. First order in methane; Ea 87 kcal/mol
(364 kJ/mol); the printed pre-exponential 4.75e-14 must be 4.8e14 (our refit of their Table I gives
4.79e14 cm/s). As printed, k is in cm/s with C in mol/cm3 and rho in mg/cm3, which does not give a
length; reproducing their 24 h porosities needs k about k_s/12000, i.e. 2.2e-6 to 1.6e-5
mol C m^-2 s^-1 or 0.055 to 0.39 um/h (derived, PI-048). No spatial density variation was seen
(reaction-limited); residual porosity came from poorly packed regions; the model over-predicts final
density and ignores in-bundle diffusion.

## Lai et al. 2012, J. Electrochem. Soc. 159:D367 (doi:10.1149/2.083206jes), verified full text (IOP, BYU)

Stand-in for the ethylene part of Becker and Huttinger II (PI-103 to PI-120). Hot-wall quartz tube,
25 mm ID, 60 mm deposition zone, silica plates; reference 80% C2H4 in N2, 40 sccm, 1033 K, 60 kPa
(8.6 nm/min). Fitted rate laws (nm/min): r = 16.7 (x - 0.063)^2.07 in mole fraction x;
r = 2.69 [exp(0.44 tau) - exp(0.44 x 0.68)] in residence time tau (s); Arrhenius 448 kJ/mol over
1013 to 1053 K; pressure threshold 12 kPa; apparent order 2 in C2H4. No film forms below 6.3% C2H4
or 12 kPa, and the residence-time term shows that deposition needs gas-phase maturation first, the
A/V and residence-time picture of Becker and Huttinger. Derived flux at the reference about 2.2e-5
mol C m^-2 s^-1 (density 1.8 g/cm3 assumed). Not available here: A/V variation, the H2 effect, rates
on high-surface substrates.

## Faraji 2015 and Stano 2015, NC State PhD dissertations, verified full text (Pi browser)

Faraji Ch. 4 is Faraji et al. 2014 and Ch. 5 is Faraji et al. 2017; Stano Ch. 4 is Stano et al. 2014
(ACS AMI). Dissertation versions, so journal-only material (supporting information) is missing.

- Faraji (PI-067 to PI-088): drawn sheets from 2 mm arrays (29 +/- 8 nm tubes), about 20 um thick and
  0.002 g/cm3, chosen so diffusion length does not matter; pyrolytic carbon from C2H2 600 sccm at
  800 C and 30 Torr. Tube diameter 29, 35, 37, 44, 50, 97 nm after 0, 10, 20, 30, 40, 80 min, i.e. a
  coating of 3 nm at 10 min to 34 nm at 80 min, 0.30 to 0.43 nm/min radial (derived). Thick (3 mm)
  stacks: 0.002, 0.004, 0.007 g/cm3 at 0, 30, 80 min, mass linear in time. Ch. 5: 20 min cycles,
  about 18 nm after 2 and 33 nm after 4 cycles.
- Stano (PI-054 to PI-066): 1.5 mm arrays of 43 nm tubes, about 100 nm spacing, pore aspect ratio
  about 15,000, BET 40 m2/g; carbon pretreatment at 800 C, C2H2 600 sccm, 30 Torr, 5 min; then
  Al2O3 ALD. On the substrate the deposit is top-heavy (Al up to 34.4 at% at the top); freed arrays
  turned parallel to the flow fill uniformly; arrays open at both faces show a two-sided profile. The
  Knudsen-number analysis of the journal's supporting information is not in the dissertation.

## Smaller items

- **Langhoff and Schnack 2008** (KIT open copy; PI-051 to PI-053): lumped methane scheme at 1373.15 K
  and 10 kPa: CH4 -> C1 -> C2 -> C6+ with 0.715, 276, 3.65 s^-1; deposition from C1, C2, C6+ with
  k* = 0.408, 0.591, 0.299 s^-1 times V/A (d_p/4 in a pore); Bosanquet pore diffusion with
  D_K = (d_p/3) sqrt(8RT/(pi M)).
- **Gostick et al. 2006** (UWSpace accepted manuscript; PI-096 to PI-101): Tomadakis-Sotirchos
  permeability, K = eps (eps - eps_p)^(alpha+2) d_f^2 / {8 (ln eps)^2 (1 - eps_p)^alpha
  [(alpha+1) eps - eps_p]^2}, with the bulk-regime constants (the same as Ofori's bulk column).
- **Mokashi et al. 2023** (KIT open copy; PI-102): methane pyrolysis; states that H2 inhibits both
  gas-phase reactions and surface deposition, citing Becker, Hu and Huttinger 2000. Qualitative only.
- **Barua and Povitsky 2023** (MDPI, CC BY; PI-365): DSMC of CVD around nano-fibers; raising the
  sticking coefficient from 20% to 80% doubles deposition. Generic species, no carbon kinetics.

## Not obtained (and what stands in)

| Paper | Why | Stand-in read here |
|---|---|---|
| Becker and Huttinger 1998, Carbon 36, Parts II to V (rates vs T and partial pressure for ethylene, acetylene, butadiene; A/V; residence time; orders; Ea; H2) | ScienceDirect captcha | Lai et al. 2012 (ethylene kinetics); Mokashi 2023 (H2, secondary); Langhoff 2008 (methane) |
| Norinaga and Huttinger 2003 (surface rate constants, sticking coefficients) | Same site; not attempted after the captcha | None with numbers; Barua and Povitsky 2023 shows sensitivity only |
| Becker, Hu and Huttinger 2000 (hydrogen inhibition model) | Same site | Mokashi 2023 (qualitative); a 2015 open HAL paper on H2 inhibition was blocked |
| Middleman 1989, J. Mater. Res. (equations, Thiele benchmark) | Springer captcha | Gupte 1989, Moene 1994, Dekker 1996 |
| Currier 1990, J. Am. Ceram. Soc. (overlap model, pore closure) | Wiley captcha | LANL report LA-UR-90-1500 (same model and group) |
| Tomadakis and Sotirchos 1991 and 1993 (Knudsen and transition diffusivities, percolation, alpha) | AIP captcha; Wiley not attempted | Ofori and Sotirchos 1996 Table I (Knudsen and bulk); Gostick 2006 (bulk) |
| Faraji 2014 and 2017 journal versions | Same publishers as above | Faraji 2015 dissertation Ch. 4 and 5 |
| Stano et al. 2014, ACS AMI, and its supporting information | ACS captcha | Stano 2015 dissertation Ch. 4 (no Knudsen analysis) |
| Fazio et al. 2011, ASME IMECE | ASME captcha | Fazio 2012 thesis |
| Li, Norinaga, Zhang and Deutschmann 2008 (pyrocarbon CVD/CVI modeling) | HAL blocked on both routes | None |
