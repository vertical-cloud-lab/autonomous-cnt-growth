# Forest mechanics FEA (Run 6): calibration and validation literature

Prepared 2026-12-11 for the homogenized, anisotropic, density-graded continuum model of as-grown VACNT forests (HSH
solid after Hutchens, Needleman and Greer). Manual search; Edison returned 403. Every number below is a row in
[`calibration-data.csv`](calibration-data.csv) with its location in the source and any figure-reading uncertainty;
queries and access routes are in [`sources.md`](sources.md); keys are in [`references.bib`](references.bib) (DOI on
every entry; DOI-less theses and datasheets are linked in `sources.md`). Tags: **verified-full-text** (open copy; "Pi"
means read through BYU's network by the lab-Pi helper, see [`pi-fulltext-notes.md`](pi-fulltext-notes.md)) and
**abstract-only**. "Our arithmetic" marks numbers derived here.

## 1. Uniaxial compression of as-grown forests (calibration targets)

- **Greer-group 50 um pillars (fixed catalyst, about 60-70 um tall, 22 nm tubes with 4-5 walls, about 0.11 g/cm3):**
  short elastic part, initial collapse peak about 0.2 MPa at strain about 0.02 (loading modulus about 10 MPa, our
  arithmetic), a drop to about 0.1 MPa, then a sloped plateau rising to about 0.27 MPa at 0.45 and 0.4 MPa at 0.6,
  densification from about 0.6-0.65, and about 5% recovery [Hutchens2011thesis, verified-full-text; read off Fig. 4.1].
  Folds are about 2 um, rate independent, each consuming about 6 um of height; buckles nucleate at the surface and
  propagate laterally, strictly bottom to top; hump amplitude grows with rate (0.001 to 0.5 /s) [Hutchens2011thesis,
  verified-full-text]. Plateau slope about 0.6 MPa [Pathak2013density SI, verified-full-text].
- **Same group, Pathak2013density pillars 36-40 um tall (Bedewy and Hart co-authors):** unloading modulus 9.11 +/- 2.7
  MPa (interior pillars) and 20 rising to 31 MPa (edge pillars); plateau 0.15-0.3 MPa, nearly flat (slope about 0.02
  MPa) in the interior and 0.65 MPa beyond 30% strain at the edge; recovery 58-66% (interior) and 40-63% (edge)
  [Pathak2013density SI; Mohan2014thesis, both verified-full-text].
- **APCVD 30 um pillars (8.8 nm tubes, about 80 mg/cm3):** buckling 2.69 +/- 0.1 MPa at about 0.04 strain, plateau 2.8
  rising to 4.8 MPa at 0.6, modulus 177 +/- 11 MPa, recovery 95.7 +/- 2.8%, loss coefficient 0.05 +/- 0.01 at 1000 nm/s
  [Pathak2013jmr, verified-full-text]. About 100% recovery at 0.04 /s, less at 4e-4 /s [Pathak2012, abstract-only]; tan
  delta 0.02-0.12 rising with frequency, E' and E'' 2-3x higher after densification [Pathak2012 SI, verified-full-text].
- **mm-tall films:** a 0.847 mm floating-catalyst array (18 nm tubes, 50% H2) reaches 1.9 MPa at 0.4 and 4.8 MPa at 0.8
  strain at 0.03 /s, with a serrated plateau of 1.3-1.8 MPa and 0.17 permanent strain after the first cycle to 0.4
  [Blesgen2013, verified-full-text; read off Fig. 1]. Floating-catalyst arrays about 1 mm tall (0.23 g/cm3 at 0% H2 down
  to 0.125 g/cm3 at 50% H2) reach 32.3 down to 5.9 MPa at 0.8 strain (0.01 /s), with progressive buckling over 2-10 MPa
  (0% H2) or a distinct 1.3-2.5 MPa plateau (50% H2), and 0.1 residual strain after the first cycle at every H2 level
  [Raney2012thesis, reproducing Raney2011, verified-full-text, Pi]. Cao's 860 um film: about 12, 18 and 25 MPa at 20, 75
  and 85% strain, initial slope about 50 MPa, near-full recovery [Cao2005 via Pathak2013density SI Fig. S1a,
  verified-full-text]. A 1.2-1.4 mm forest (14 nm tubes) cycled to 5-20% strain buckles only at the compressed
  former-base surface with a 10-12 um period; indentation modulus 12.7 +/- 0.3 MPa [Cao2010thesis, verified-full-text].
- **Other anchors:** a 215 um LPCVD forest has E = 6.8 MPa and peak stress 0.48 MPa [Lu2012, verified-full-text, Pi];
  height-independent modulus about 0.25 MPa for 15-500 um arrays [Tong2008, abstract-only]; ALD coating spans 14 MPa to
  20 GPa with E ~ rho^2.8 [BrielandShoultz2014, abstract-only]. Published moduli compiled by Hutchens run from under 2
  to 58 MPa [Hutchens2011thesis Table 4.1, verified-full-text; originals not read].

**Spread to expect:** as-grown moduli span 0.25 MPa to about 180 MPa and plateau stresses 0.1 to about 18 MPa across
growth routes, so the model needs per-forest calibration, not one set.

## 2. Constitutive model (HSH, plastically compressible, graded)

- **Parameters in the thesis version of Hutchens2011:** E/sigma0 = 100, nu = 0.25, nu_p = 0.25, m = 0.02, epsdot_0 = 25
  /s, sigma0 = 0.1 MPa, E = 10 MPa, H = 75 um, H/R = 3; g(eps_p) with eps1 = 0.005, eps2 = 0.1, h1 = 5, h2 = -5, h3 =
  1.5 (all normalized by sigma0); mass density 111 kg/m3 for the explicit dynamic solve [Hutchens2011thesis,
  verified-full-text]. That code put buckles every 0.1 H (about 7 um), 3x the measured 2 um [Hutchens2011thesis Fig.
  5.3c, Pi].
- **Correction:** the flow rule actually implemented was not the one printed; it was non-normal, and sequential buckling
  in compression needs plastic non-normality plus HSH [Needleman2012, abstract-only; Hutchens2012aplErratum,
  verified-full-text]. The implemented form: d_p = (3 epsdot_p / 2 sigma_e) p with p = tau - beta_p tr(tau) I and
  sigma_e^2 = (3/2) tau:q with q = tau - alpha_p tr(tau) I; **alpha_p = 0.2, beta_p = 0.28** (normality only if equal;
  1/3 is Mises), H0/R0 = 3, 30 x 90 mesh, and h2 = -1.5 (not -5) for the Pathak2013density comparison [Mohan2014thesis,
  verified-full-text].
- **Gradient:** a strength multiplier SM(z) scales E and sigma0, taken linear in local relative density; plateau slope
  is linear in Delta SM (normalized slopes 0.037 with no gradient, 0.86 for +/-20%, 0.025 then 3.6 for a mid-height
  step) and insensitive to its sign in compression; buckle wavelength lambda/R about 0.09 (0.043 with the step), about
  2.3 um if R = 25 um (our arithmetic) [Mohan2014thesis, verified-full-text]. In the older code a 10x larger gradient
  gave about 5x plateau hardening, about 400% suppressed periodic buckling and a 10% reverse gradient reversed the
  sequence [Hutchens2011thesis, verified-full-text]. The density scaling of Hutchens2012apl (E, sigma0 ~ phi^2) lost its
  amplitude trend and reversed its wavelength trend with corrected code [Hutchens2012aplErratum, verified-full-text].

## 3. Density profile along the height

- Only absolute profile found: synchrotron X-ray attenuation on floating-catalyst forests gives 0.085 g/cm3 at the base
  rising almost linearly to 0.37 g/cm3 at the top of a 1 mm forest (max/min about 4.4, mean 0.23), and 0.13 to 0.235
  g/cm3 over 0.45 mm with a plateau in the top third (max/min about 1.8, mean 0.19); minimum at the base in both
  [Thevamaran2015 SI, verified-full-text; read off Fig. S2].
- Relative (SEM edge-detection) profiles of 36-40 um pillars: a step (dense top 10 um, sparse below about 23 um) at the
  substrate edge, and densest bottom 10 um with a minimum at about 16 um in the interior; buckling starts at the density
  minimum, not always at the substrate [Mohan2014thesis; Pathak2013density SI, both verified-full-text].
- Number density is constant in steady growth, then decays, and alignment is lost at the base before termination
  [Bedewy2009, abstract-only; its SAXS magnitudes were not reached].

## 4. Cyclic hysteresis, recovery and rate

- First cycle differs from later ones (Mullins-like): large dissipation and permanent set in cycle 1, smaller loops
  after, steady by cycle 3 [Blesgen2013; Pathak2013jmr, verified-full-text; Raney2012thesis, Pi]. Loss coefficient 0.05
  in pillar compression vs 0.003-0.006 in film indentation [Pathak2013jmr, verified-full-text]; tan delta about 0.1
  (storage about 10x loss stiffness) with a dissipation time constant about 0.1 s [Hutchens2011thesis,
  verified-full-text]. First-cycle dissipation to 0.8 strain falls from 4.73 to 1.08 MJ/m3 as H2 rises, linear in
  density within each H2 level [Raney2012thesis, Pi]; about 70-80% of the work is dissipated in one cycle to 0.133
  [Lu2012, Pi estimate from Fig. 3]. No fatigue failure in 500,000 cycles [Suhr2007, abstract-only].
- Recovery ranges from about 5% (Greer 50 um pillars) to over 95% (APCVD pillars, 1000 nm/s), and depends on rate with
  opposite signs in different forests: dense tortuous film A recovers about 80% and least at 10 nm/s; aligned film B
  22-40%, least at 1000 nm/s [Pathak2013morph, verified-full-text].

## 5. Anisotropic elastic constants

No open full text gave a complete transversely isotropic set. A Maschmann-group thesis summarizes Maschmann2014 as axial
modulus 10-100x the transverse modulus, with axial exceeding transverse and out-of-plane shear moduli by nearly two
orders of magnitude, Poisson ratios from DIC, five constants [Davis2018thesis, verified-full-text; Maschmann2014 itself
not read]. In-plane (transverse) moduli of aligned films span 2-300 MPa; a three-layer fit gives a 600 MPa crust over a
10 MPa aligned middle (ratio 30-60), moduli scale as f^1.5-2.0, and nu = 0 is assumed [Won2013, verified-full-text]. The
Greer model is isotropic; Hutchens notes nu is unknown and probably near 0 [Hutchens2011thesis, verified-full-text].

## 6. Indentation of continuous forests and punch-size effects

- A 120 um flat punch on a 142 um APCVD film fails by vertical shear along the punch rim at 1.49-1.75 MPa (rising with
  rate), 40% below the pillar buckling stress, with a burst of about 20 um, an unperturbed block under the punch, a flat
  2.0-2.1 MPa plateau, unloading modulus 120-175 MPa and under 10% recovery [Pathak2013jmr, verified-full-text]. If that
  shear acts over perimeter x film thickness, tau = sigma d / 4h = 0.37 MPa (our arithmetic).
- Floating-catalyst films: instability 0.44 MPa (480 um, 0.13 g/cm3), 0.9 MPa (160 um, 0.06 g/cm3) [Pathak2013morph,
  verified-full-text].
- 60 x 80 um punch: vertical shear offsets at punch edges by 0.10-0.15 strain; first buckle at the base (70, 190 um
  forests), 100 um up (280 um) or in the top half (APCVD); buckles 1-4 um spreading 2-4x the punch width; 1.3 MPa (bulk)
  vs 1.0 MPa (edge) [Abadi2012, verified-full-text].
- Model: flat-punch hardness of the plastically compressible HSH solid is H/sigma0 about 0.8-1.0, about 2 only with
  normality and incompressibility, i.e. little constraint factor [Mohan2014thesis, verified-full-text].
- **Punch size:** the only published size-dependent form found is L/(pi a^2) = P_m + (2d/a) tau (area term plus
  side-wall friction over penetration depth d), fitted with one 100 um punch on 215 and 1100 um forests: P_m = 0.56 MPa,
  tau negligible, P_m/sigma_y = 1.15 (little constraint), collapse starting under the punch face and running downward
  [Lu2012, verified-full-text, Pi]. No multi-radius data set was found, so F = sigma_c A + tau_s P h_s (rim shear over
  the film thickness, as Pathak saw) is a hypothesis to test, not a law. Qiu2011, Mesarovic2007 and Needleman2015 were
  not reached.

## 7. Carbon-infiltrated CNT (BYU) and foils

As-grown BYU micropillars bend with an axial modulus of 19.6 +/- 14.5 MPa (7.5 nm tubes), 67.7 MPa after 15 s and 168
MPa after 30 s of infiltration (range 3.9 MPa to 1.7 GPa) [Roberts2026, verified-full-text]. Infiltrated CI-CNT (900 C,
30 min) is only mildly anisotropic in modulus, 8.66 +/- 3.18 GPa transverse to the tubes (Fe 4 nm; 4.1-15.7 GPa over six
treatments) vs 11.04 +/- 1.87 GPa parallel (Fe 3 nm), but strongly so in strength (140 vs 903 MPa) and failure strain
(1.62 vs 8.17%) [Hanna2014, verified-full-text, Pi]. Long infiltrations reach 20.4 GPa and 290 MPa strength (150 min,
850 C) [Sypherd2019, abstract-only]; carbon capping makes apparent modulus depend on beam width [Snow2020,
abstract-only]. No CI-CNT CTE, foil curvature or delamination number was reached.

## 8. AISI 304 foil

E = 193 GPa [CLF304] to 200 GPa [Upmet304]; mean CTE 16.9 (0-100 C), 18.4 (0-538 C), 18.7 (0-649 C) [CLF304] and 19.8
um/(m K) for 20-870 C [Upmet304]; annealed yield 241 MPa at RT falling to 97 MPa at 538 C and 76 MPa at 760 C [CLF304];
minimum yield 207 MPa annealed (AMS 5513) vs 965 MPa spring temper (AMS 5913), and strip under 0.010 in. held to +/-10%
of thickness [Gibbs304strip] (all verified-full-text, maker datasheets).

## 9. Disagreements to carry into the model

1. Buckle-start location: base [Hutchens2011thesis; Cao2010thesis; Maschmann2011sem, abstract-only], mid-height at a
   density minimum [Mohan2014thesis], 100 um up or the top half [Abadi2012], 32 um below the top [Pathak2013morph], or
   right under a punch [Lu2012]. The density profile and the loading, not the substrate alone, decide.
2. Density-modulus: dense, tortuous film A (0.13 g/cm3) is 10x more compliant than aligned film B (0.06 g/cm3)
   [Pathak2013morph]; scaling laws use E ~ phi^2 [Hutchens2012apl], E ~ rho [Mohan2014thesis], E ~ rho^2.8
   [BrielandShoultz2014] or f^1.5-2.0 [Won2013].
3. Interior unloading modulus: 9.11 +/- 2.7 MPa (SI) vs "2.7 MPa" (thesis text) [Pathak2013density SI vs
   Mohan2014thesis]; the SI is likelier.
4. Punch vs compression: punch instability is 40% below compression buckling [Pathak2013jmr] but P_m/sigma_y = 1.15
   [Lu2012]; side shear is negligible in Lu2012 yet sets failure in Pathak2013jmr.
5. Softening slope h2 = -5 [Hutchens2011thesis] vs -1.5 [Mohan2014thesis]; the thesis gradient used against experiment
   (top at 40% of base) reads opposite to its gradient study, perhaps what the unread JMPS erratum fixes [Pi note].
