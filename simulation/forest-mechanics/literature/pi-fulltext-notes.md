# Full-text notes read through the lab Pi (Run 6, forest mechanics)

Numbers for calibrating the homogenized continuum model of VACNT forests, taken from paywalled full
text read from BYU's network (Chrome through the lab Pi's tunnel; no sign-ins). Access tags:
`byu-network` (full text through BYU's subscription), `oa` (freely readable), `abstract-only`.
Values marked "read off Fig. N" were digitized by eye from the figure; the uncertainty given is the
reading uncertainty only, not the paper's experimental scatter. Page numbers are the journal's.
Queries and every page visited are in `sources-pi.md`. Written incrementally on 2026-12-11.

## Google Scholar

Not run: the Scholar home page returned Google's "unusual traffic" reCAPTCHA on the first load through
the Pi, so per the run rules Scholar was dropped before any of the three queries (see `sources-pi.md`).

## (e) Lu, Joseph, Zhang, Maschmann, Dai, Baur 2012, Exp. Mech. 52, 1551-1554 (Brief Technical Note)

"Large-Displacement Indentation Testing of Vertically Aligned Carbon Nanotube Arrays."
DOI 10.1007/s11340-012-9609-1. Access: `byu-network` (Springer PDF, 4 pages, read in full).

Forest and test:
- Growth: low-pressure CVD of acetylene on SiO2/Si, catalyst annealed at 750 °C in air 10 min, chamber
  pumped below 1.3 Pa, then 48% Ar / 28% H2 / 24% C2H2 for 10-20 min (p. 1552).
- CNTs: multiwall, 2-3 walls, diameter 10-20 nm; areal density "estimated as 10^10 ~ 10^11 tubes/cm2"
  (p. 1552). Mass density not given.
- Heights: 215 µm and 1,100 µm (text p. 1552; the Fig. 2 legend says 1000 micron).
- Punch: cylindrical flat indenter, 100 µm diameter (a = 50 µm), in-situ nanoindenter inside an SEM
  (FEI Sirion). Specimens taller than one punch diameter were chosen to avoid the substrate (p. 1552).
  Only one punch size was used: the paper does not give force-displacement versus punch size.
- Rate: only "low speed" (p. 1554); no number given.

Analysis (Eqs. 1-2, p. 1552): L_total = L_a + L_f, with L_f = 2 pi a d tau (side-wall friction), so
L_total/(pi a^2) = P_m + (2d/a) tau. Near-zero slope at large depth means tau is negligible.

Numbers:
- Critical indentation pressure (plateau extrapolated to zero depth): P_m = 0.56 MPa (p. 1553).
- Uniaxial compression of the same 215 µm forest, same apparatus (Fig. 3): E = 6.8 MPa "from the
  initial portion of the stress-strain curve"; yield taken as peak stress, sigma_y = 0.48 MPa (p. 1553).
- Constraint factor P_m/sigma_y = 1.15, close to 1, which they attribute to a plastic Poisson ratio
  near zero (little lateral spreading under the punch) (p. 1553).
- Read off Fig. 2 (indentation stress vs normalized depth d/2a, both heights overlap): about 0.05 MPa
  at d/2a = 0.02; roughly linear rise to 0.40 MPa at d/2a = 0.09 (1000 µm) to 0.11 (215 µm); knee at
  0.45-0.50 MPa near d/2a = 0.12-0.13; plateau 0.55 MPa (noise band 0.50-0.60) from d/2a = 0.18-0.20
  (d = 18-20 µm) out to d/2a = 0.46 (215 µm) and 0.35 (1000 µm). Reading uncertainty +/-0.02 MPa,
  +/-0.01 in d/2a. Initial slope 3.5-4.3 MPa per unit d/2a.
  - Derived by me, not in the paper: for a rigid flat punch on an elastic half-space,
    d(sigma)/d(d/2a) = 4E*/pi, so E* = 2.7-3.4 MPa, about half the 6.8 MPa compression modulus.
- Read off Fig. 3 (uniaxial compression, 215 µm, one cycle to strain 0.133): loading starts at about
  0.09 MPa at zero strain (offset), 0.15 MPa at 0.02, 0.30 MPa at 0.05, 0.42 MPa at 0.07, peak 0.48-0.49
  MPa at strain 0.09-0.10, slight softening to 0.45 MPa at the maximum strain 0.133. Unloading drops
  steeply (slope about 13 MPa over 0.133 to 0.115) to 0.10 MPa at strain 0.10, then creeps down to
  0.02-0.03 MPa near strain 0.005. Hysteresis is large: loading work about 0.04 MJ/m^3, unloading work
  about 0.01 MJ/m^3, so roughly 70-80% of the input energy is dissipated (my estimate from the figure,
  +/-10%). Reading uncertainty +/-0.01 MPa, +/-0.003 strain.
- Fig. 5: FE model treating the forest as an open-cell foam (Abaqus PEEQ plot) shows plastic strain
  confined to a thin layer right under the punch face; no material parameters are given.
- Deformation: under the punch, collapse starts right beneath the punch face and propagates downward,
  "in contrast with the 'bottom-to-top' deformation process occurred under axial compression" (p. 1554).

## (h) Hanna, Fazio, Tanner, Lund, Wood, Davis, Vanfleet, Jensen 2014, J. Microelectromech. Syst. 23(6), 1330-1339

"Mechanical Property Measurement of Carbon Infiltrated Carbon Nanotube Structures for Compliant
Micromechanisms." DOI 10.1109/JMEMS.2014.2312847. Access: `byu-network` (IEEE Xplore showed "Access
provided by: Brigham Young University"; 10-page PDF read in full).

Material and specimens (carbon-infiltrated CNT, CI-CNT; these are infiltrated solids, not bare forest):
- Fe catalyst 3-10 nm on alumina, CNT growth at 750 °C in H2 + C2H4 in a 1 in quartz tube (6 min for
  cantilevers, 40 min for 3-point columns); carbon infiltration at 900 °C in Ar + C2H4 for 30 or 120 min
  (p. 1331). Cantilever variants: Fe 4, 7, 10 nm x 30 or 120 min infiltration; 3-point beams: Fe 3 nm,
  30 min.
- Cantilever (Fig. 3, p. 1332): length 2.063 mm, end cross-section labeled 0.2 mm x 0.267 mm, CNTs
  vertical so bending stress is transverse to the CNTs. Loaded by a needle at 0.5 mm/min on an Instron
  (p. 1333). 167 beams, at least 25 per treatment (p. 1334).
- 3-point (parallel to CNTs): columns "roughly 0.9mm tall" (Fig. 4) laid on their sides across a 507 µm
  dicing-saw channel, razor-blade load at 0.5 mm/min, 8 samples (pp. 1333-1335).
- All values were corrected with a nonlinear ANSYS FE beam model because deflections exceeded 10% of
  the length (p. 1333). (Eq. 3 is printed as strain = E/S_UT; the values in Table III are S_UT/E.)

Numbers, transverse to the CNTs (cantilever; mean +/- standard deviation; p. 1334):
- Table I, ultimate strength (MPa), 30 min / 120 min infiltration: Fe 4 nm 140.37 +/- 45.46 /
  123.38 +/- 24.61; Fe 7 nm 108.31 +/- 23.28 / 152.06 +/- 41.03; Fe 10 nm 101.77 +/- 51.60 /
  231.80 +/- 29.03.
- Table II, elastic modulus (GPa): Fe 4 nm 8.66 +/- 3.18 / 7.43 +/- 1.43; Fe 7 nm 5.37 +/- 1.28 /
  9.40 +/- 0.98; Fe 10 nm 4.10 +/- 1.56 / 15.7 +/- 2.26.
- Table III, failure strain (%): Fe 4 nm 1.62 +/- 0.49 / 1.66 +/- 0.54; Fe 7 nm 2.02 +/- 0.99 /
  1.62 +/- 0.50; Fe 10 nm 2.48 +/- 0.51 / 1.48 +/- 0.28.
- Linear to brittle failure; infiltration time significantly affects strength and modulus, not strain
  (p. 1335). Read off Fig. 8 (7 nm, 120 min): linear force-deflection to 0.081 +/- 0.002 N at
  0.155 +/- 0.005 mm, then instant drop to zero.

Numbers, parallel to the CNTs (3-point bending; Table V, p. 1335): ultimate strength
903.23 +/- 252.57 MPa, modulus 11.04 +/- 1.87 GPa, failure strain 8.17 +/- 1.54%. Read off Fig. 10:
eight curves, failure forces 0.6-1.38 N at 0.06-0.10 mm deflection (+/-0.02 N, +/-0.003 mm), with small
force drops before failure (partial fracture).
- Table VI (p. 1336) compares transverse (Fe 4 nm, 30 min) and parallel (Fe 3 nm, 30 min): strength
  140.37 +/- 45.56 vs 903.23 +/- 252.57 MPa, modulus 8.66 +/- 3.18 vs 11.04 +/- 1.87 GPa, strain
  1.62 +/- 0.49 vs 8.17 +/- 1.54%. So CI-CNT is only mildly anisotropic in modulus (about 1.3x) but
  strongly so in strength (6x) and failure strain (5x).

Stress relaxation, transverse (Table IV, p. 1335; cantilevers held at 350 µm deflection, 75% of the
failure deflection, for at least 24 h; 3 beams, 10 tests): first test upright 3.72%, first test inverted
3.00%, successive tests upright 1.23% force relaxation; most relaxation within the first 5-6 h.
Read off Fig. 9: normalized force falls to 0.96 (first test) and 0.95 (first inverted) within about
5-8 h, and to about 0.985-0.99 on the second test (+/-0.003).

Quote (p. 1336): "In the parallel direction the ultimate strength is over 6 times greater, the strain
is higher by a factor of about 4, and the modulus is a little higher as well."

## (a) and (b) Hutchens, Hall, Greer 2010 (Adv. Funct. Mater. 20, 2338) and Hutchens, Needleman, Greer 2011 (J. Mech. Phys. Solids 59, 2227)

DOIs 10.1002/adfm.201000305 and 10.1016/j.jmps.2011.05.002 (erratum: 10.1016/j.jmps.2012.06.002,
JMPS 60, 1753-1756, 2012). Access to the journal versions: none (Wiley and ScienceDirect both showed a
Cloudflare challenge through the Pi; see `sources-pi.md`). Numbers below are from the open-access
Caltech PhD thesis that contains both papers as chapters, access tag `oa`:
S. B. Hutchens, "Deformation Behavior and Mechanical Analysis of Vertically Aligned Carbon Nanotube
(VACNT) Bundles," Caltech 2011, doi 10.7907/BPW6-Z145 (PDF at thesis.caltech.edu/6454). Chapter 4 is
the AFM 2010 paper ("Hutchens et al. [44]") and Chapter 5 is the JMPS 2011 model. Page numbers are the
thesis's printed page numbers. **Caveat:** the JMPS paper has a 2012 erratum that I could not read; the
thesis predates it, so check the erratum before relying on any one parameter below.

Forest and specimens (thesis Ch. 2-4):
- Grown at JPL by CVD from 2.5-3.0 nm Fe (evaporated) on an alumina-coated Si wafer, ethylene in Ar
  (p. 9-10); lithographically patterned 50 µm diameter cylindrical pillars, aspect ratio H/R = 2.4-2.8
  (so H = 60-70 µm) (p. 45).
- CNTs: multiwall, 4-5 walls, outer diameter 15-30 nm, mean 22 nm (TEM, p. 32); SEM log-normal fit mean
  22.3 nm, mode 21.1 nm (p. 37). Inner/outer diameters used for BET estimate about 7 nm / 20 nm (p. 42).
- Mass density: not measured on the tested pillars. A 1 cm x 1 cm x 60 µm film "weighs only 0.66 mg"
  (p. 42), i.e. about 0.11 g/cm^3; "other VACNT samples grown via CVD" are "around 0.1 g/cm3" with a
  tube volume fraction of 0.05 (p. 42).
- Gradient: lower tube density and poorer alignment at the bottom (Ch. 3, p. 30-33, citing Bedewy et al.).
- Punch: diamond flat punch, ion-milled, larger than the 50 µm pillar (p. 12-13); Agilent G200 XP head
  and an in-situ SEM rig (p. 13-29).
- Strain rates: 0.001, 0.01, 0.1 and 0.5 s^-1 (displacement rates about 65 nm/s, 0.65, 6.5 and 32 µm/s)
  (p. 48).

Measured response (AFM 2010 content; Fig. 4.1, p. 49, read off at +/-0.01 MPa and +/-0.01 strain):
- 0.001 s^-1 curve (Fig. 4.1a): elastic rise to an initial buckle peak of 0.20 MPa at nominal strain
  0.02 (initial slope about 10 MPa), a sudden load drop to about 0.03 MPa, then a rising "plateau" with
  periodic humps: 0.11 MPa at 0.05, 0.15 at 0.14, 0.17 at 0.20, 0.20 at 0.31, 0.26 at 0.43, 0.30 at 0.50;
  densification from about 0.55-0.6 (0.41 MPa at 0.60, 0.62 at 0.70), maximum 0.68 MPa at 0.835.
  Unloading reaches zero stress at nominal strain 0.78, so only about 0.05 of the 0.835 strain recovers
  (little recovery; the thesis model assumes irrecoverable deformation, p. 63). A pillar compressed to
  more than 80% strain recovered to more than 30% of its initial height (Fig. 4.2 caption, p. 50).
- Rate (Fig. 4.1b): initial peak 0.20 (0.001 s^-1), 0.15 (0.01), 0.20 (0.1) and 0.28 MPa (0.5 s^-1,
  broad hump to strain 0.1); stress at strain 0.2 about 0.15-0.20 MPa at all rates; maximum at strain
  0.78-0.83: 0.65, 0.71, 0.80 and 0.87 MPa for 0.001, 0.01, 0.1 and 0.5 s^-1. Hump amplitude grows with
  rate (p. 56).
- Buckles: sequential bottom-to-top, nucleating at one side and propagating laterally (p. 48-54); fold
  wavelength "relatively constant value of ~2 µm in all compressed pillars", independent of rate, and
  "each 2 µm fold accommodates around 6 µm of unbuckled material" (p. 51).
- Viscoelastic (Figs. 4.9-4.10, p. 56-58; stiffness converted by "E[kPa] ≈ 20 × k[N/m] (assuming
  ν ≈ 0)"): storage stiffness about 1,300-1,500 N/m at strains 0.01 and 0.39 (E about 26-30 MPa) and
  4,600-5,300 N/m at 0.85, frequency independent over 1-35 Hz; loss stiffness about 70-210 N/m (strains
  0.01, 0.39) and 250-490 N/m (0.85), falling with frequency; storage is about 10x loss (p. 58).
  Continuous stiffness during a 0.001 s^-1 test (Fig. 4.9b): about 3,000 N/m at the initial peak, then
  500-1,000 N/m through the plateau, rising to 3,600 N/m at strain 0.78. Dissipation time constant
  "~ 0.1 s" (p. 59). Reading uncertainty +/-100 N/m.
- Table 4.1 (p. 47) compiles literature moduli: Cao 2005 50 MPa (0.3 g/cm^3, from 87% porosity);
  Mesarovic 2007 about 50 MPa (DMA); Suhr 2007 < 2 MPa (compression); Tong 2008 0.25 MPa (loading,
  10^10 cm^-2); Zbib 2008 15 MPa (Berkovich unloading); Pathak 2009 18,000 MPa (flat punch, 0.95 g/cm^3);
  Xu 2010 about 1 MPa (DMA, 0.009 g/cm^3); Zhang 2010 58 MPa; Qiu 2011 50 +/- 25 MPa.

JMPS 2011 constitutive model (thesis Ch. 5, Section 5.2, p. 62-66; all parameters as printed):
- Isotropic, finite-deformation, compressible viscoplastic solid. Elastic: hypoelastic Jaumann rate of
  Kirchhoff stress with E, nu (Eq. 5.1). Plastic: d_p = (3 epsdot_p / 2 sigma_e) [s + B tr(tau) I]
  (Eq. 5.2), epsdot_p = epsdot_0 (sigma_e/g)^(1/m) (Eq. 5.3), B = (1/3)(1 - 2 nu_p)/(1 + nu_p) (Eq. 5.4).
- Flow strength (Eq. 5.5), piecewise linear in plastic strain: g/sigma_0 = 1 + h1 eps_p for
  eps_p < eps1; 1 + h1 eps1 + h2 (eps_p - eps1) for eps1 < eps_p < eps2; 1 + h1 eps1 + h2 (eps2 - eps1)
  + h3 (eps_p - eps2) for eps_p > eps2.
- Reference values (Fig. 5.2 caption, p. 64, used for Fig. 5.3): eps1 = 0.005, eps2 = 0.1, h1 = 5.0,
  h2 = -5.0, h3 = 1.5 (peak g = 1.025 sigma_0 at eps_p = 0.005, minimum 0.55 sigma_0 at eps_p = 0.1).
- Section 5.2.1 (p. 66): E/sigma_0 = 100, m = 0.02, epsdot_0 = epsdot_ref, nu = 0.25, nu_p = 0.25
  (so B = 0.133), H/R = 3, imposed top velocity v_z = kappa epsdot_ref H with kappa = 0.004, ramp
  t_rise = 5/epsdot_ref; uniform 80 x 240 mesh of crossed-triangle quads (H/240 each); explicit
  Newmark-beta dynamics with density rho = 10^-14 sigma_0 (epsdot_ref/H)^2. Dimensional example:
  sigma_0 = 0.1 MPa, H = 75 µm, epsdot_ref = 25 s^-1 gives E = 10 MPa, rho = 111 kg/m^3,
  v_z = 7.5 µm/s, t_rise = 0.2 s. Base fixed, sides traction free, no contact between folds.
- Gradient: E and sigma_0 multiplied by Q(z). Fig. 5.3 is described as using "a linear gradient, Q(z),
  that gives values of sigma_0 and E at z = H that are of 40% of their values at z = 0" (p. 68), but
  the gradient study (Fig. 5.7, p. 74-77) uses 20% and 200% linear increases and a 10% decrease, and says
  a reverse (top-weaker) gradient reverses the buckling order. These two statements conflict as
  printed; this may be what the 2012 erratum corrects (unverified).
- Predicted vs measured: in both, sigma(eps = 0.2)/sigma(buckling onset) is "around 1.3" (p. 68).
  Read off Fig. 5.3b (p. 67): simulated sigma_n/sigma_0 peaks at 0.92 near eps_t = 0.01, drops to
  0.78, then a sloped plateau with softening events at eps_t = 0.015, 0.03, 0.055, 0.09, 0.13, 0.18,
  0.23, rising to about 1.0 by 0.2 and 1.3 (nominal) by 0.3 (+/-0.03). Fig. 5.3a (experiment, true
  strain): initial peak 0.13 MPa near 0.015, 0.17 MPa at 0.15, 0.21 MPa at 0.3, maximum 0.85 MPa at
  eps_t = 0.63 (+/-0.01 MPa). Fig. 5.3c: simulated buckles roughly every 0.1 H (about 7 µm for
  H = 75 µm), about 3x the measured 2 µm fold wavelength; outward displacement u_r/R up to 0.08.
  Kinetic energy stays below about 2% of the input work (p. 68).
- Parameter study (p. 69-75): buckling only within a limited window of the "well" depth and position;
  with sigma_0 and E gradients, a 10x larger gradient gives about 5x more plateau hardening; gradients
  of about 400% suppress periodic buckling. Wavelength falls when |h2| rises (+7% and -4% for -25% and
  +25% in h2); amplitude rises with the well width Delta_w (-16% and +12% for -25% and +25%), with
  wavelength changes of only -2% and +3%. Strain rate x2 or x0.5 has little effect on stress (m = 0.02).
- Quote (p. 75): "the model captures some of the key qualitative features of VACNT pillar buckling,
  there are also some discrepancies ... One marked difference concerns the number and size of buckles."

## (g) Raney, Misra, Daraio 2011, Carbon 49, 3631-3638

"Tailoring the microstructure and mechanical properties of arrays of aligned multiwall carbon nanotubes
by utilizing different hydrogen concentrations during synthesis." DOI 10.1016/j.carbon.2011.04.066.
Journal version not read (ScienceDirect challenge). Read instead in the open-access Caltech thesis that
reproduces it "with the publisher's permission" as Section 3.1: J. R. Raney, "Hierarchical Structures of
Aligned Carbon Nanotubes as Low-Density Energy-Dissipative Materials," Caltech 2012,
doi 10.7907/25R0-JT92 (PDF at thesis.caltech.edu/7009). Access: `oa`. Thesis page numbers.

Forest and test (p. 55-57):
- Floating-catalyst CVD at atmospheric pressure, 827 °C, 4.1 cm ID quartz tube with a ~15 cm hot zone;
  ferrocene in toluene "0.02 g ml^-1" (the text prints "0.02 ml^-1"), 50 ml injected at ~1 ml/min;
  H2 0-400 sccm in 80 sccm steps (0-50% of the gas), Ar 800 to 400 sccm, total 800 sccm.
- Arrays ~1 mm tall, cut into ~16 mm^2 squares and removed from the substrate; mass by microbalance,
  height by Instron E3000 under a 0.2 N preload (printed as "~0.12 MPa"; 0.2 N over 16 mm^2 is
  0.0125 MPa, so one of these is a typo).
- Quasistatic cyclic compression along the CNT axis to strain 0.8, 0.01 s^-1 loading and unloading,
  Instron E3000 (free-standing samples, flat platens). About 20 samples per H2 concentration (p. 60).
- Bulk density 0.229 g/cm^3 at 0% H2 (p. 56). Read off Fig. 3.2b (p. 59): 0.23, 0.195, 0.15, 0.14,
  0.155, 0.125 g/cm^3 for 0, 10, 20, 30, 40, 50% H2 (+/-0.005 reading; error bars about +/-0.04 from
  position on the substrate, denser near the gas inlet).
- CNT outer diameter ~46 nm (0% H2) to ~19 nm (50%), walls ~56 to ~18 (p. 60); read off Fig. 3.2a:
  45, 31, 26, 29, 28, 18 nm; diameter standard deviation 17 nm (0%) and under 5 nm (50%) (p. 63).
  Core diameter and Raman D/G ratio unchanged with H2.

Numbers (Table 3.1, p. 61; first cycle to strain 0.8; H2 = 0, 10, 20, 30, 40, 50%):
- Average stress at 0.8 strain (MPa): 32.3 +/- 5.9, 19.8 +/- 4.4, 9.9 +/- 3.3, 8.6 +/- 1.8,
  6.5 +/- 1.8, 5.9 +/- 1.8.
- Average energy dissipated (MJ/m^3): 4.73 +/- 1.45, 3.21 +/- 0.83, 1.82 +/- 0.57, 1.51 +/- 0.48,
  1.31 +/- 0.31, 1.08 +/- 0.44.
- Plateau: 0% H2 shows progressive buckling "over a broad stress range between 2 and 10 MPa"; 50% H2 a
  distinct plateau "between 1.3 and 2.5 MPa" (p. 63).
- Recovery: "about 0.1 residual strain after the first compressive cycle to a maximum strain of 0.8"
  at every H2 concentration (p. 63).
- Read off Fig. 3.3a (0% H2, p. 62): toe to strain 0.05, 2.5 MPa at 0.20, 5 MPa at 0.40, 10 MPa at 0.55,
  20 MPa at 0.67, 34 MPa at 0.80; unloading falls to about 5 MPa by 0.72 and 1.5 MPa by 0.60.
  Read off Fig. 3.3b (50% H2): toe to 0.05, 1.2 MPa at 0.15 (initial loading slope about 11 MPa),
  1.3 MPa at 0.20, 1.8 MPa at 0.35-0.40, 2.0 MPa at 0.55, 2.5 MPa at 0.65, 5.3 MPa at 0.80; unloading
  near 0.4 MPa at 0.60 and 0.2 MPa at 0.40. Reading uncertainty +/-0.1 MPa (b), +/-0.5 MPa (a),
  +/-0.01 strain. The hysteresis loops enclose most of the loading work.
- Fig. 3.3d: energy dissipated is linear in bulk density within each H2 level (0%: about 2.7 MJ/m^3 at
  0.17 g/cm^3 to 6.8 MJ/m^3 at 0.29 g/cm^3), with a different line for each H2 level, so density alone
  does not predict the response (p. 64).
- Cycling: steady state by the third cycle; energy and peak stress drop from cycle 1 to 3 (Fig. 3.4,
  p. 65), with a slightly smaller drop at higher H2. Ratio values not read.

Also in the same thesis (Ch. 6, from the caption of Fig. 6.6, list of figures p. xxiii): a 1-D chain of
bistable springs fitted to these floating-catalyst arrays uses k0 = kc = 50.00 x 10^6 Pa,
kb = -22.44 x 10^6 Pa, eps_a = 0.25, eps* = 0.52, delta = 50.00 x 10^2 Pa (Section 6.2,
"Strain-rate-independent dissipative response", rate range 10^-4 to 10^-1 s^-1, Fig. 6.5). Body text of
Ch. 6 not read in this run.

## (d) Cao, Reiner, Chung, Chang, Kao, Kukta, Korach 2011, Carbon 49, 3190-3199

"Buckling initiation and displacement dependence in compression of vertically aligned carbon nanotube
arrays." DOI 10.1016/j.carbon.2011.03.043. Journal version not read (ScienceDirect challenge). Read
instead: Changhong Cao, "Measurement of Vertically Aligned Carbon Nanotube Array Compression Response,"
M.S. thesis, Stony Brook University, 2010 (open access; PDF from the SUNY DSpace record
dspace.sunyconnect.suny.edu/items/464bc0ce-6157-40eb-b1e6-1730172545cc, 94 pages). It covers the same
compression campaign but predates the paper, so the paper's final numbers may differ. Access: `oa`.
Thesis page numbers.

Forest and test (Ch. 2, p. 6-10):
- Fe 2 nm on Al2O3 10 nm on Si with 600 nm SiO2; ethylene at 950 °C for 5-25 min in a three-zone CVD
  furnace; forests 1.2-1.4 mm tall over up to 1 cm^2; tube diameter "~14 nm". Mass density not given.
- Forest glued upside down onto a support wafer, so the former base (catalyst side) faces the
  counterface; contact area nominally 0.5 cm^2, height ~1 mm.
- Not a punch test: flat counterfaces (1.5 cm x 1.5 cm) larger than the sample, either LiNbO3
  (202 GPa, nm roughness) or a 1 MPa polymer gel, on a displacement-controlled Fullam stage under an
  optical microscope. Prescribed displacements 50, 100 and 200 µm (strain about 0.05, 0.1, 0.2),
  compression at 10 µm/s, retraction at 1 mm/s, up to 10 cycles.
- No stress-strain data are given in the thesis text (only displacement and imaging).

Numbers:
- Buckling only at the contacting surface, never in the bulk or at the glued end (p. 10).
- Buckle period "10 - 12 µm" by SEM (p. 11, p. 16).
- Buckled-zone length jumps to ~118 µm (LiNbO3) or 45 µm (gel) after the first cycle, grows until about
  cycle 6, then levels at ~150 µm (LiNbO3) and ~130 µm (gel) (p. 13).
- Total height after 10 cycles: about 0.67 of initial against LiNbO3 (falling ~0.03 per cycle), less
  than 5% loss against the gel (p. 13).
- Displacement dependence: buckled-zone lengths converge to a critical ~70 µm regardless of amplitude
  for small displacements; at 50 µm the buckled zone compacts, above 100 µm it extends without bound
  (p. 15-16). Local strain in the buckled zone settles at about -0.1 for the 100 µm amplitude.
- Spherical nanoindentation (5 µm radius diamond, 0.01 mN/s, Doerner-Nix on the first 500 nm of
  unloading; Ch. 3, p. 30-35): reduced modulus 13.2 +/- 0.3 MPa (uncompressed), 14.4 +/- 2.4 and
  15.4 +/- 1.1 MPa after 10 cycles at 50 and 200 µm, 25.32 +/- 5.74 MPa after cycling against LiNbO3 at
  100 µm, 12.19 +/- 1.16 MPa after cycling against the gel. With nu_s = 0.19: 12.7 +/- 0.3,
  13.9 +/- 2.4, 14.8 +/- 1.0, 19.42 +/- 4.33 and 9.24 +/- 0.87 MPa (p. 35).

## Not read in this run

- **(c) Cao, Dickrell, Sawyer, Ghasemi-Nejhad, Ajayan 2005, Science 310, 1307**, DOI
  10.1126/science.1118957. Access: `abstract-only`. science.org showed a Cloudflare checkbox through
  the Pi, so neither the paper nor its supporting material was read. Abstract (OpenAlex): the films
  "exhibit super-compressible foamlike behavior", forming "zigzag buckles that can fully unfold to their
  original length upon load release." The only number seen secondhand: Hutchens' thesis Table 4.1
  (p. 47) lists Cao 2005 as E = 50 MPa by uniaxial compression at about 0.3 g/cm^3 ("Reported as an
  87% porosity estimate, converted to approximate density using the density of graphite").
- **(f) Maschmann, Ehlert, Tawfick, Hart, Baur 2014, Carbon 66, 377-386**, DOI
  10.1016/j.carbon.2013.09.013. Access: `abstract-only` at best. ScienceDirect showed a challenge; no
  open copy found (OpenAlex: closed; the Illinois Experts page returned 403 to a plain fetch). A
  search-engine summary of its abstract (not verified against the page) says the forest is treated as
  a transversely isotropic continuum, the axial modulus is about two orders of magnitude above the
  transverse modulus, Poisson ratios were measured by in-situ digital image correlation, and a
  Timoshenko beam model with inelastic column buckling predicts the critical stress. No numbers
  extracted; the anisotropic moduli and Poisson ratios are still needed from the paper itself.
- **(i) Suhr, Victor, Ci, Sreekala, Zhang, Nalamasu, Ajayan 2007, Nat. Nanotechnol. 2, 417-421**, DOI
  10.1038/nnano.2007.186. Access: `abstract-only`. nature.com did not recognize BYU's network for this
  title ("Access through your institution", "Buy or subscribe"). Abstract (nature.com page): under
  cyclic compression the arrays show "preconditioning, characteristic viscoelasticity-induced
  hysteresis, nonlinear elasticity and stress relaxation, and large deformations", and "no fatigue
  failure is observed at high strain amplitudes up to half a million cycles." Secondhand: Hutchens'
  thesis Table 4.1 (p. 47) lists Suhr 2007 as E < 2 MPa (uniaxial compression); the thesis text (p. 45)
  says energy dissipation and recovery stay about constant "up to 5 × 10^5 cycles". Stress amplitude,
  loop shape and dissipation per cycle not extracted.

## Gaps to close in a later run

- Journal versions of a, b (and the 2012 erratum), d, f, g: try from a BYU campus machine or library
  proxy (needs a sign-in, so it is Sterling's call), or ask for the authors' accepted manuscripts.
- Paper f (anisotropic moduli, Poisson ratios) is the most important missing input for a transversely
  isotropic forest model; no substitute source was found here.
- The JMPS erratum should be checked against the gradient statement flagged under (a) and (b).
