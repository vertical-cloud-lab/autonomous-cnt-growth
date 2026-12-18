# Forest mechanics: validation data and model background for mesoscale compression runs

Run 9 (mesoscale forest models), literature helper, 2026-12-11. Purpose: give the LAMMPS
`pair_style mesocnt` (Volkov-Zhigilei mesoscopic model) compression runs measured targets to
validate against (compressive modulus, buckling or plateau stress and recovery versus density, CNT
diameter and walls, waviness) and the background on how earlier mesoscale and analytical models did.

- Numbers are in [`../data/forest_modulus_literature.csv`](../data/forest_modulus_literature.csv)
  (one row per forest or condition, 38 rows). Every search is in
  [`sources-mechanics.md`](sources-mechanics.md).
- Tags: **verified-full-text** means the number was read in the paper's text, table or figure (an
  open-access copy or a repository copy); **abstract-only** means only the abstract (or a repository
  record) was available. "Read off" means a value taken from a plot, with its reading uncertainty.
- **What could not be read.** Elsevier (ScienceDirect, including the open accepted manuscripts of all
  three Wittmaack papers), Wiley (including the open-access PDFs of Brieland-Shoultz 2014, Maschmann
  2012 and Yaglioglu 2012), ACS, RSC and Science full text were unreachable: Cloudflare or Elsevier
  captcha pages from the runner, through the lab Pi tunnel and in a real browser. Captchas were not
  solved, per the rules. **Google Scholar showed its "unusual traffic" captcha on the first query and
  was not used again.** The Wittmaack et al. simulation numbers (modulus versus density, strain rates)
  are therefore **not verified here**; see section 5 for how to get them.

## 1. Bottom line for the mesoscale runs

1. **The measured compressive modulus of CVD multiwall forests near 10^10 tubes/cm^2 spans three
   orders of magnitude, 0.2 to about 355 MPa**, for forests that look alike on paper (table in
   section 2). Much of the spread is in how "modulus" is defined (initial loading slope, unloading
   slope, CSM at small depth, Berkovich reduced modulus) and in the test geometry (pillar versus
   punch, edge versus bulk, top-layer probing), not in the forest. A simulation should report the
   same definition as the row it is compared with.
2. **Closest rows to a 5-15 nm MWCNT forest at 0.01-0.1 g/cm^3:** Cebeci, Stein and Wardle 2014
   (8 nm outer, 5 nm inner, 3-7 walls, 1 mm tall; as grown Vf = 1%, i.e. 0.017 g/cm^3 with their
   1.7 g/cm^3 tube density: indentation modulus 8.9 +/- 0.7 MPa with a 5 um sphere and 1.7 +/- 0.2
   MPa with a Berkovich tip; densified to 0.17 and 0.34 g/cm^3: 71.5-150 and 816-982 MPa; Table I;
   verified-full-text), Li et al. 2015 E-CNT (7 nm,
   2-3 walls, 0.039 g/cm^3, initial modulus 6.06 +/- 1.23 MPa, almost no recovery;
   verified-full-text), Poelma et al. 2014 uncoated pillars (9 nm, about 10^10 tubes/cm^2, CSM
   modulus 200 MPa at 1 um depth but collapse at 0.85 MPa and 4.8% strain, recovery <= 2%;
   verified-full-text), C. Cao 2010 MS thesis (about 14 nm, 1.2-1.4 mm tall, 13.2 +/- 0.3 MPa by
   spherical indentation; verified-full-text) and Abadi et al. 2012 (7.2 +/- 1.4 nm, 6 walls,
   maximum stress 1.3 MPa in bulk; no modulus reported; verified-full-text).
3. **Density scaling.** Reported exponents: linear (Misra 2011, floating catalyst,
   0.12-0.28 g/cm^3, E = k1 d + k2 with k1 = 30-38.6 MPa per g/cm^3 and a negative intercept;
   verified-full-text), E ~ rho^2.8 for alumina-coated forests (Brieland-Shoultz 2014;
   abstract-only), Ef ~ rho^1.9 and buckling load ~ rho^1.94 in 2D finite-element forests
   (Hajilounezhad 2021; verified-full-text), and the Gibson-Ashby ideal open-cell value of 2
   (written for VACNTs by Hutchens, Needleman and Greer 2012, Eq. 2; verified-full-text). The
   cleanest single-forest series, Cebeci 2014 (one forest densified from Vf 1 to 20%), is
   strongly nonlinear: local exponents computed from Table I are 0.9 (sphere) and 1.95 (Berkovich)
   between 1 and 10%, and 3.5 and 2.7 between 10 and 20% (our arithmetic); the authors fit a
   spacing law instead of a power law (Eq. 1, section 4). No single exponent fits across groups.
4. **Waviness matters as much as density.** Stein, Lewis and Wardle 2015 attribute a more than
   three-orders-of-magnitude reduction of effective CNT stiffness in arrays to waviness
   (abstract; the model is read in full in Stein's 2016 MIT thesis, ch. 4-5, where measured waviness
   ratio w = a/lambda falls from about 0.2 to 0.1 as Vf rises from 1 to 20%, and torsion and shear,
   set by the CNTs' low shear modulus, carry >90% of the compliance; verified-full-text); Tong et
   al. explain a height-independent 0.2-0.25 MPa modulus with buckling guided by the tubes' natural
   waves (verified-full-text, conference version); Abadi 2012 found
   tortuosity, not density, set where the first buckle formed in a 280 um forest
   (verified-full-text).
5. **Strain rate.** Modulus and peak stress were rate-independent from 3e-4 to 0.5 /s in Misra 2011
   (verified-full-text), but recovery is strongly rate-dependent: about 100% at 0.04 /s and permanent
   buckles at 4e-4 /s in Pathak 2012 (abstract-only), which the authors attribute to the kinetics of
   van der Waals adhesion between tubes. Mesoscale simulations run many orders of magnitude faster
   than any experiment, so recovery is the least transferable output; Wittmaack et al. 2018 report
   that loading rate and CNT attachment to the indenter strongly affect the deformation mechanisms
   (abstract-only).

## 2. Measured forest compression data (validation targets)

Columns condensed from the CSV; all rows there carry DOI, figure or table, method, sample size,
rate and notes.

| Source (CSV key) | Method | CNT OD (nm), walls | Density | Height (um) | Modulus (MPa), definition | Buckling or plateau stress (MPa) | Recovery | Tag |
|---|---|---|---|---|---|---|---|---|
| Li et al. 2015 E-CNT (`li2015_E-CNT`), [10.1088/0957-4484/26/24/245701](https://doi.org/10.1088/0957-4484/26/24/245701) Table 1 | macro compression, ~1 mm cube, 100 um/min (about 1.7e-3 /s) | 7, 2-3 | 0.039 g/cm^3 | ~1000 | 6.06 +/- 1.23, initial linear (<5%) | buckling strain 4.33%; plateau modulus 0.43 | ~0 (plastic strain = applied strain to 60%) | verified-full-text |
| Li et al. 2015 EH-CNT | same | 23, ~22 | 0.045 | ~1000 | 0.59 +/- 0.07 | buckling strain 3.47% | >99% at 60% strain | verified-full-text |
| Li et al. 2015 X-CNT | same | 25, ~20 | 0.056 | ~1000 | 2.89 +/- 0.62 | buckling strain 5.29%; plateau modulus 1.33 | ~75% of 80% strain | verified-full-text |
| Misra et al. 2011 (`misra2011_*`), [10.1088/0957-4484/22/42/425705](https://doi.org/10.1088/0957-4484/22/42/425705) Fig. 3(b,c), Table 1 | quasi-static compression of freestanding 7 x 7 mm pieces, 3e-4 to 0.5 /s | not given (floating catalyst) | 0.14-0.26 g/cm^3 | ~2000 | 2.3-6.9 (read off, +/-0.2), initial linear | 10-30 = peak stress at 50% strain | not reported | verified-full-text |
| Poelma et al. 2014 uncoated (`poelma2014_uncoated`), [10.1002/adfm.201400693](https://doi.org/10.1002/adfm.201400693) AAM p. 4, 6-7, 13-14 | flat-punch pillar compression, CSM, 0.01 /s, 60-150 um pillars | ~9 | ~1e10 /cm^2 (SEM) | 100 | 200, CSM at 1 um depth | 0.85 at 4.8% strain, then collapse | <= 2% | verified-full-text |
| C. Cao 2010 MS thesis (`cao2010thesis_as-grown`), Stony Brook, ch. 3 p. 35-36 | spherical indentation, R = 5 um | ~14 | not given | 1200-1400 | 13.2 +/- 0.3, reduced modulus (12.7 with nu = 0.19) | n/a | n/a | verified-full-text |
| Abadi et al. 2012 LPCVD (`abadi2012_*`), [10.1039/c2nr30474k](https://doi.org/10.1039/c2nr30474k) Sec. 2, Fig. 3 | in situ SEM flat punch 60 x 80 um, 50 nm/s | 7.2 +/- 1.4, 6 (APCVD 8.8, 5; plasma-LPCVD 9.3, 5) | not quantified | 70, 190, 280 | not reported | 1.3 max (bulk), 1.0 (edge), 70 um forest | n/a | verified-full-text |
| Abadi et al. 2013, Al-capped edge (`abadi2013_Al-coated_edge`), [10.1063/1.4802080](https://doi.org/10.1063/1.4802080) Fig. 2(f) | same punch, edge | 7.2, 6 | n/a | 130-190 | 75 before buckling, 4-6 after | 0.885 (buckle plus delamination) | ~30% | verified-full-text |
| Tong et al. 2005 (`tong2005_*`), ASME NANO2005-87074 draft, Fig. 3, p. 3 | rigid plate 500 um x 2 mm on top surface | 20-30 | ~1e10 /cm^2 | 40; 500 | 0.23; 0.18-0.27, E_eff = (F/A)/(dL/L) | none observed | n/a | verified-full-text (conference draft) |
| Tong et al. 2008 (`tong2008`), [10.1021/nl072709a](https://doi.org/10.1021/nl072709a) | precision loading platform | (20-30, per Pathak 2009's citation) | dense | 15-500 | ~0.25, height-independent | n/a | n/a | abstract-only |
| Gheitaghy et al. 2020 (`gheitaghy2020_*`), [10.3390/nano10061189](https://doi.org/10.3390/nano10061189) Fig. 6(b) | flat-punch pillar compression, CSM, 0.01 /s | 30 +/- 4 | 110 +/- 10 /um^2 (1.1e10 /cm^2) | 120 | ~95 (150 um pillar) to ~355 (30-50 um pillars), initial slope | plateau ~2.2-2.8 (read off) | smaller pillars recover most of their height | verified-full-text |
| Pathak et al. 2013 SI (`pathak2013_*`), [10.1021/nn402710j](https://doi.org/10.1021/nn402710j) SI p. 12-13 | in situ flat-punch pillar compression | n/a | relative only (SEM edge-detection figure of merit) | n/a | 9.11 +/- 2.7 unloading (interior); 20-31 (edge pillars) | plateau 0.15-0.3 (interior) | 65.6 +/- 1.4% pre-, 57.9 +/- 0.9% post-densification (interior); 63.4 / 39.8% (edge) | verified-full-text (SI) |
| Pathak et al. 2012 (`pathak2012`), [10.1021/nn300376j](https://doi.org/10.1021/nn300376j) | in situ pillar compression, 4e-4 to 4e-2 /s | n/a | n/a | n/a | 6-fold rise after post-densification unloading | n/a | ~100% at 0.04 /s; down to 50% | abstract-only |
| Brieland-Shoultz et al. 2014 (`brieland-shoultz2014`), [10.1002/adfm.201400851](https://doi.org/10.1002/adfm.201400851) | compression of ALD-alumina-coated forests | n/a | low-density start | n/a | 14 MPa (lowest) to 20 GPa; E ~ rho^2.8 | 0.8 MPa to 0.16 GPa strength | n/a | abstract-only |
| Cebeci, Stein and Wardle 2014 (`cebeci2014_*`), [10.1063/1.4862273](https://doi.org/10.1063/1.4862273) Table I | nanoindentation, Oliver-Pharr unloading slope; 5 um sphere or Berkovich; 3 um (1%) or 1 um (10, 20%) deep | 8 (ID 5), 3-7 | Vf 1% (0.017 g/cm^3) as grown; 10% (0.17) and 20% (0.34) biaxially densified | ~1000 | sphere 8.9, 71.5, 816; Berkovich 1.7, 150, 982 (all +/- 6-12%) | n/a | full (no residual marks in SEM) | verified-full-text |
| Su et al. 2017 bare forest (`su2017_bare_VACNT`), [10.3390/ma10020206](https://doi.org/10.3390/ma10020206) Table 1 | Berkovich nanoindentation, 30 uN | MWCNT, n/a | n/a | 1140 | 1.766 reduced modulus | hardness 0.149 | n/a | verified-full-text |
| Pathak et al. 2009 SiC-derived brush (`pathak2009_*`), [10.1016/j.carbon.2009.03.042](https://doi.org/10.1016/j.carbon.2009.03.042) AAM Table 1 | spherical nanoindentation | 1-3, 1-4 | ~0.95 g/cm^3 | 0.2; 1.2-1.4 | 17,000-18,000 | 90-590 (size effect with indenter radius) | n/a | verified-full-text |
| Samira et al. 2024 single bundle (`samira2024_bundle`), [10.1088/1361-6528/ad0f51](https://doi.org/10.1088/1361-6528/ad0f51) | in situ TEM axial compression, 5 nm/s | bamboo MWCNT | n/a | sub-um bundle | 83,900 effective | 190 | n/a | verified-full-text |

Reading the table:

- **Definition effects are large.** In the same uncoated Poelma pillars the CSM modulus at 1 um depth
  is 200 MPa while the stress-strain secant to collapse (0.85 MPa at 4.8%) is under 20 MPa
  (verified-full-text). Pathak 2013's unloading moduli (9-31 MPa) are not comparable to initial
  loading slopes. Berkovich and small-sphere indentation (Su 2017, Cao 2010) probe the entangled top
  crust rather than the column.
- **Pillar or punch size effects.** Gheitaghy 2020 found the initial modulus rose from about 95 to
  about 355 MPa as pillar diameter fell from 150 to 30-50 um at the same height (read off Fig. 6b;
  verified-full-text). Pathak 2009 found the indentation buckling stress fell from 0.59 to 0.09 GPa
  as indenter radius rose from 1 to 13.5 um (Table 1; verified-full-text).
- **Diameter and walls control recovery.** Li 2015: the 7 nm, 2-3 wall forest kept all of its
  deformation while the 23 nm, ~22 wall forest recovered >99% (Fig. 2c; verified-full-text); the
  authors tie this to bending stiffness (p. 6). Poelma's 9 nm forest recovered <= 2%.
- **Height.** Tong's spring constant scaled as 1/L between 40 and 500 um, so the effective modulus was
  height-independent (verified-full-text, conference draft; journal abstract agrees for 15-500 um).
- **Density and tortuosity gradients set where buckles start.** Bottom-to-top sequential buckling
  in forests that are less dense at the base (Pathak 2013 abstract and SI; Hutchens 2010 abstract),
  but in a 280 um forest a tortuous lower region pushed the first buckle about 100 um up (Abadi
  2012, Fig. 6 and PDF p. 5; the paper gives this forest as 280 um in Methods and 290 um in the
  discussion; verified-full-text). Li 2015's three forests show a 3.47-5.29% critical
  buckling strain (Table 1).
- **Context range.** Samira et al. 2024 summarize forest moduli as "ranging from a few MPa ...
  through tens of MPa ... to GPa" (article p. 2, citations omitted;
  verified-full-text); Hajilounezhad et al. 2021 give "10–100 MPa" as typical (p. 1;
  verified-full-text). The rows above confirm the lower end reaches 0.2 MPa.

### Candidate sources not extracted (full text unreachable this run)

Cao et al. 2005 Science 310:1307 ([10.1126/science.1118957](https://doi.org/10.1126/science.1118957);
abstract has no numbers), Hutchens, Needleman and Greer 2011 JMPS 59:2227
([10.1016/j.jmps.2011.05.002](https://doi.org/10.1016/j.jmps.2011.05.002); CaltechAUTHORS file
restricted), Qi et al. 2003 JMPS 51:2213
([10.1016/j.jmps.2003.09.015](https://doi.org/10.1016/j.jmps.2003.09.015)), Zbib et al. 2008
Nanotechnology 19:175704 ([10.1088/0957-4484/19/17/175704](https://doi.org/10.1088/0957-4484/19/17/175704);
not OA), Mesarovic et al. 2007 Scripta Mater 56:157
([10.1016/j.scriptamat.2006.09.021](https://doi.org/10.1016/j.scriptamat.2006.09.021)), McCarter et
al. 2006 J Mater Sci 41:7872 ([10.1007/s10853-006-0870-5](https://doi.org/10.1007/s10853-006-0870-5)),
Raney, Misra and Daraio 2011 Carbon 49:3631
([10.1016/j.carbon.2011.04.066](https://doi.org/10.1016/j.carbon.2011.04.066)), Bradford et al.
2011 Carbon 49:2834 ([10.1016/j.carbon.2011.03.012](https://doi.org/10.1016/j.carbon.2011.03.012)),
Maschmann et al. 2012 AFM 22:4686 DIC
([10.1002/adfm.201200676](https://doi.org/10.1002/adfm.201200676); OA but behind Cloudflare),
Yaglioglu et al. 2012 AFM 22:5028 ([10.1002/adfm.201200852](https://doi.org/10.1002/adfm.201200852);
OA but behind Cloudflare; abstract: forest density tunable over the range of conventional foams
with "stiffness ∼10× higher", open-cell foam model), Gao et al. 2012 Carbon 50:3789
([10.1016/j.carbon.2012.04.004](https://doi.org/10.1016/j.carbon.2012.04.004); modulus near top and
base versus density and alignment), Maschmann et al. 2014 Carbon 66:377
([10.1016/j.carbon.2013.09.013](https://doi.org/10.1016/j.carbon.2013.09.013)) and Won et al. 2013
PNAS 110:20426 ([10.1073/pnas.1312253110](https://doi.org/10.1073/pnas.1312253110); in-plane modulus
of aligned SWCNT films; abstract-only, the PMC record had no body). Cola et al. 2009 and a
"Lattanzi/Wardle" forest-compression paper were not located in the time available. These are the
first ones to pull when a browser session with library access is available (section 5).

## 3. Mesoscale and coarse-grained simulations of forests

| Work | Model and CNT | Density, waviness, size | Loading and rate | Predicted mechanics and scaling | Bundling | Comparison with experiment | Cost | Tag |
|---|---|---|---|---|---|---|---|---|
| Zhigilei, Wei and Srivastava 2005, PRB 71:165417, [10.1103/PhysRevB.71.165417](https://doi.org/10.1103/PhysRevB.71.165417) | CNTs as "breathing flexible cylinders" of variable segment count; internal force field fitted to atomistic MD; "virtual surface" for intertube contact | n/a (method) | n/a | reproduces dynamic behavior of individual CNTs from atomistic MD | n/a | atomistic MD only | "a minor fraction of the computational cost" of atomistic MD | abstract-only |
| Volkov and Zhigilei 2010, J Phys Chem C 114:5513, [10.1021/jp906142h](https://doi.org/10.1021/jp906142h) | tubular van der Waals potential between straight SWCNT segments of arbitrary length and orientation | first runs: thousands of CNTs, micrometer domains | n/a | n/a | spontaneous self-assembly into a continuous network of bundles with partial hexagonal order | structures "similar to" CNT films and mats | n/a | abstract-only |
| Volkov and Zhigilei 2010, ACS Nano 4:6187, [10.1021/nn1015902](https://doi.org/10.1021/nn1015902) | same model with bending buckling of (10,10) SWCNTs | films | n/a | bending buckling and CNT length control network stability; critical length ~120 nm for (10,10) | without buckling, networks disintegrate into bundles even for micrometer-long CNTs | n/a | n/a | abstract-only |
| Wittmaack, Banna, Volkov and Zhigilei 2018, Carbon 130:69-86, [10.1016/j.carbon.2017.12.078](https://doi.org/10.1016/j.carbon.2017.12.078) | same model; growth-free generation of vertically aligned networks of bundles | not read | n/a | n/a | self-organization of VA CNTs into networks of bundles (title) | not read | not read | title only (no abstract in OpenAlex, Semantic Scholar or Crossref; full text blocked) |
| Wittmaack, Volkov and Zhigilei 2018, Compos Sci Technol 166:66-85, [10.1016/j.compscitech.2018.03.014](https://doi.org/10.1016/j.compscitech.2018.03.014) | same model; VACNT samples "with different densities and microstructures (bundle size distribution and degree of nanotube alignment)" | not read | uniaxial compression and five load-unload cycles; rate not read | collective buckling across bundle cross-sections; interplay of bundle deformation modes; morphology "can strongly alter" behavior at the same radius, length and density | central | "good agreement" with in situ tests "for the general trends and magnitudes of loss coefficients" | not read | abstract-only (Semantic Scholar) |
| Wittmaack, Volkov and Zhigilei 2019, Carbon 143:587-597, [10.1016/j.carbon.2018.11.066](https://doi.org/10.1016/j.carbon.2018.11.066) | same model | one forest of 2-um-long CNTs and three structurally distinct forests of 0.6-um-long CNTs | uniaxial compression; rate not read | compression proceeds as a phase transformation from a low-density vertically aligned bundle phase to a densified phase with horizontal CNTs, through an advancing interfacial layer; reproduces the three-stage curve (elastic peak, plateau, densification) in all runs | bundles fold together in the 2 um forest ("hinting on the origin of the collective buckling") | qualitative (three-stage curve, collective buckling) | listed in the XSEDE RY4 annual report as run on Stampede2 (TACC) under allocation TG-MSS180008 (national supercomputer time; node-hours not given) | abstract-only (Semantic Scholar) |
| LAMMPS MESONT package: `pair_style mesocnt`, `bond_style mesocnt`, `angle_style mesocnt` (C++ re-implementation by Philipp Kloza, Cambridge; the original Fortran `mesont/tpm` by Shugaev, Volkov and Zhigilei was removed in early 2023) | segments are bonds between nodes; chain mode (segment to (semi-)infinite tube) or segment mode; `mesocnt/viscous` adds friction; bending is harmonic up to a buckling angle and linear beyond (`angle_style mesocnt`, presets from Zhigilei 2005) | potential files per chirality (M,N) from `phankl/cntpot` (1-4 h to generate on Skylake CPUs) | MD time integration | chain mode costs "the same order of magnitude as for regular bead spring models" with `lj/cut`; buckled CNTs switch to segment mode | yes (vdW tubular potential) | n/a | see left | verified-full-text (LAMMPS docs, MESONT README, cntpot README) |
| Kateris, Kloza, Qiao, Elliott and Boies 2020, J Phys Chem C, [10.1021/acs.jpcc.9b10479](https://doi.org/10.1021/acs.jpcc.9b10479) | adaptive chain-of-nodes CNT model (tensile and torsion springs, mesoscopic LJ) | dilute gas-phase CNTs (FCCVD aerogel) | n/a | bundling time scale | yes | n/a | adaptive node spacing up to 5x faster than non-adaptive | abstract-only |
| Issman, Kloza, ..., Elliott, Boies 2022, ACS Nano, [10.1021/acsnano.2c02875](https://doi.org/10.1021/acsnano.2c02875) | mesoscale CNT model of field alignment of ultralong (>300 um) CNTs in FCCVD | gas phase | n/a | model predicted field intensity an order of magnitude above the effective experimental one | n/a | qualitative | n/a | verified-full-text (Europe PMC XML); no LAMMPS details given |
| Maschmann 2015, Carbon 86:26-37, [10.1016/j.carbon.2015.01.013](https://doi.org/10.1016/j.carbon.2015.01.013), as used in Hajilounezhad et al. 2021, npj Comput Mater 7:134, [10.1038/s41524-021-00603-8](https://doi.org/10.1038/s41524-021-00603-8) | 2D finite elements: Euler-Bernoulli frame elements grown from the base each step; vdW contacts as linear springs; Brazier kinking (Eq. 1); inner radius 0.7 of outer (2021 Methods); 1 TPa beam modulus in the model's validation cases (Hajilounezhad 2020 dissertation, sec. 2.3.1) | 50-200 CNTs per 10 um span (2.5e9-4e10 /cm^2), outer diameters 10, 16, 22 nm, growth-rate CV 3-9%; 10 um periodic span, 20 um tall; waviness and bundling emerge from growth | rigid plate moved 20 nm per quasi-static step; stiffness from tangent at 1.5 um, buckling load at 0.4 um offset | Ef ~ rho^1.9, Ef ~ D^1.34, Ef ~ CV^0.13; buckling load ~ rho^1.94, D^1.01, CV^0.25 (p. 4); stiffness and buckling load span >3 orders over 63 classes | emerges from growth; denser forests have shorter, smaller waves (p. 3) | exponents compared with 2D foam scaling (2) and with coated-forest experiments (2.8, 2.9) | 22,106 simulations in MATLAB; about 2.5 h to grow a 55 um forest at 100 nm pitch (Hajilounezhad 2020 dissertation, ch. 5) | verified-full-text (2021 paper and 2020 dissertation); Maschmann 2015 itself not read |
| Cranford and Buehler 2010, Nanotechnology 21:265706, [10.1088/0957-4484/21/26/265706](https://doi.org/10.1088/0957-4484/21/26/265706) | bead-spring coarse-grained SWCNT and DWCNT model, in silico assembly of buckypaper | porosity 0.3-0.9 | simulated nanoindentation | Young's modulus 0.2-3.1 GPa, tuned by tube type and density | yes | agrees with measured buckypaper moduli | n/a | abstract-only |
| Stein, Lewis and Wardle 2015, Nanoscale 7:19426, [10.1039/c5nr06436h](https://doi.org/10.1039/c5nr06436h); model read in I. Y. Stein, PhD thesis, MIT 2016 (hdl 1721.1/104126), ch. 4-5 | stochastic 3D random-walk CNT morphology confined by neighbors; compliance of each wavy tube from virtual work with extension, shear, bending and torsion terms (thesis Eqs. 5.1-5.3); MWCNT 8 nm OD, 5 nm ID, shear coefficient ~1.3 | 1e5 simulated CNTs; Vf 1-40%; measured w ≈ 0.2 +/- 0.1 at Vf 1%, falling to ~0.1 at 20% | elastic, axial | E(w)/E(0) ≲ 1e-2 at w ~ 0.05 and lower beyond (thesis Fig. 5.5a); torsion dominates compliance at w ≈ 0.2 (Fig. 5.3); with G ≈ 0.9 +/- 0.3 GPa reproduces the Cebeci 2014 modulus-Vf data (Fig. 5.5b) | no (non-interacting tubes in confining boxes) | Cebeci 2014 indentation data; thesis p. 76 notes buckling alone explains only ~10x of the 4-6 orders of magnitude drop | analytic per tube; 1e5 tubes give standard error ≲0.5% | verified-full-text (thesis); paper abstract-only |
| Ginga, Chen and Sitaraman 2014, Carbon 66:57, [10.1016/j.carbon.2013.08.042](https://doi.org/10.1016/j.carbon.2013.08.042) | waviness model of forest modulus (title: "Waviness reduces effective modulus of carbon nanotube forests by several orders of magnitude") | not read | not read | cited by Stein's thesis as showing waviness is the main cause of the low forest modulus | not read | not read | not read | title only |
| Won et al. 2013, PNAS 110:20426, [10.1073/pnas.1312253110](https://doi.org/10.1073/pnas.1312253110) | molecular simulations plus microresonator measurement | aligned SWCNT films | in-plane | zipping and unzipping, alignment and entanglement govern local in-plane modulus | yes | yes (same paper) | n/a | abstract-only |
| Drozdov et al. 2020 and Grebenko et al. 2022 (mesoscopic distinct element method, Dumitrica group), [10.1063/5.0025505](https://doi.org/10.1063/5.0025505), [10.1016/j.carbon.2022.05.047](https://doi.org/10.1016/j.carbon.2022.05.047) | vector-based mDEM | thin SWCNT films (not forests) | densification | network restructuring | dendritic bundles | microscopy, ellipsometry | large scale | abstract-only (arXiv copies exist: 2008.13046, 2203.06387; not read) |

Continuum and constitutive models (not mesoscale, but used to interpret the same tests): Hutchens,
Needleman and Greer 2011 JMPS (viscoplastic solid with plastic non-normality and a
hardening-softening-hardening flow relation; Pathak 2013 abstract) and its relative-density extension
in Hutchens, Needleman and Greer 2012 APL 100:121910 ([10.1063/1.3697686](https://doi.org/10.1063/1.3697686);
verified-full-text); Liang et al. 2017 IJSS ([10.1016/j.ijsolstr.2017.06.025](https://doi.org/10.1016/j.ijsolstr.2017.06.025),
phase-transition description; title only); Torabi, Radhakrishnan and Mesarovic 2014 JMPS
([10.1016/j.jmps.2014.07.009](https://doi.org/10.1016/j.jmps.2014.07.009), micromechanics of
collective buckling; title only); Fraternali et al. 2011 bistable mass-spring chains (not looked up).

Notes on the mesoscale record:

- **The Wittmaack et al. numbers the brief asked for (modulus versus density, strain rates, size
  and the quantitative comparison with experiment) are not in this file**, because only the two
  abstracts could be read. From the abstracts: the 2018 study varied density and
  microstructure (bundle size distribution, alignment), ran five load-unload cycles, found that
  morphology alone can change the response at the same CNT radius, length and density and that the
  loading rate and CNT attachment to the indenter strongly affect the deformation, and agreed
  with in situ experiments in the general trends and magnitudes of loss coefficients; the 2019
  study used 0.6 and 2 um long CNTs, so its forests are one to three orders of magnitude shorter
  than measured forests (40-2000 um in section 2).
- **Author lists.** The MESONT README and OpenAlex both give Banna as a coauthor of the 2018 Carbon
  paper (self-organization), not of the 2018 Compos Sci Technol paper (compression); the brief had
  them the other way round.
- **"Kloza and Elliott."** No standalone method paper by Kloza and Elliott on `mesocnt` was found
  (OpenAlex author record, nine works). The LAMMPS pages cite Volkov and Zhigilei 2010 (J Phys Chem
  C) and a 2008 APS abstract for the method and Zhigilei et al. 2005 for the bond and angle
  parameters; the C++ implementation is credited to Kloza in the package documentation. Cite the
  LAMMPS documentation and the Volkov-Zhigilei papers for the model.
- **What these models leave out for our forests.** The Volkov-Zhigilei presets are for single-walled
  (n,m) tubes; a 5-15 nm multiwall tube needs its own bending stiffness, buckling angle and
  intertube potential (cntpot takes only a chiral vector). This is an inference from the LAMMPS
  documentation, not a published statement; check it before relying on it.

## 4. Analytical models of forest modulus

All equations are transcribed as printed in the cited source.

1. **Wave-guided multimode buckling (Tong et al.).** Conference draft Tong, Zhao, Delzeit, Majidi,
   Groff, Reddy, Majumdar, Kashani and Meyyappan, ASME NANO2005-87074 (open copy on a CMU lab page),
   p. 3-4; journal version Tong et al. 2008 Nano Lett 8:511 (abstract-only). Each tube is an elastica
   of length L, modulus E, second moment I, clamped at the base; it buckles at
   F_cr = pi^2 E I / (4 L^2). For small tip rotation the local spring constant is (Eq. 4)

   k_local = k_0 = pi^2 E I / (8 L^3),

   and a tube that buckles in its n-th mode, guided by its natural waves (period p = L/n), behaves as
   4n such sections in series (Eq. 5):

   k_n = (1/(4n)) * pi^2 E I / (8 (L/(4n))^3) = 16 n^2 k_0.

   Multiplying by the areal density N_A and by L gives an array modulus (our arithmetic, not printed
   in the source) E_eff = N_A k_n L = 2 pi^2 N_A E I / p^2, independent of height when p is a
   material property, as measured. With the authors' inputs (E = 200 GPa, D = 25 nm, d = 10 nm,
   10^10 tubes/cm^2) the measured spring constants require n ≈ 5.5 at L = 40 um and n ≈ 82 at
   500 um, a wave period of about 6-7 um (p. 4; verified-full-text). The form makes the sensitivities
   explicit: E_eff ∝ N_A, ∝ (D^4 - d^4) and ∝ 1/p^2. For example (our arithmetic), a 10 nm outer,
   5 nm inner tube with E = 1 TPa at 10^10 /cm^2 gives 0.9 MPa for p = 1 um and 3.6 MPa for
   p = 0.5 um.
2. **Ideal open-cell foam (Gibson-Ashby) written for VACNTs.** Hutchens, Needleman and Greer 2012,
   APL 100:121910, p. 121910-2, Eq. (2):

   E / E_s = C (rho/rho_s)^2,  sigma_pl = C' (rho/rho_s)^2,  epsilon_d = 1 - alpha (rho/rho_s),

   with C ≈ 1, C' ≈ 0.05 and alpha between 1.4 and 2.0, and "phi ~ 0.13" for VACNTs (their ref. 8)
   (verified-full-text). Note the printed plateau-stress relation carries no strut-property factor
   (in Gibson and Ashby it multiplies E_s or the strut strength); the paper uses only relative
   changes in phi, so the constants do not matter there.
3. **Foam exponents quoted for forests.** Hajilounezhad et al. 2021, p. 4: ideal 2D open-cell foams
   and honeycombs E ~ rho^2 and sigma_y ~ rho^2; isotropic 3D foams, including isotropic CNT foams,
   E ~ rho^3 and sigma_y ~ rho^3; alumina-coated CNT forests E ~ rho^2.8 and sigma_y ~ rho^2.9
   (citing Brieland-Shoultz 2014); their 2D simulations give 1.9 (verified-full-text).
4. **Linear fit (Misra et al. 2011).** Eq. (1) E = k_1 d + k_2 and Eq. (2) sigma = k_3 d + k_4, with
   Table 1: k_1 = 30.0-38.6, k_2 = -1.0 to -3.6, k_3 = 133.6-165.7, k_4 = -7.2 to -13.9 for strain
   rates 0.03-50 %/s (E and sigma in MPa, d in g/cm^3; verified-full-text). The negative intercepts
   mean E extrapolates to zero near 0.03-0.1 g/cm^3, i.e. steeper than linear at low density.
5. **Kink limit used in the 2D growth models.** Hajilounezhad et al. 2021, Methods, Eq. (1):
   M_kink = 0.4683 E D t^2 / sqrt(1 - nu^2), with t the wall thickness and nu = 0.17
   (verified-full-text).
6. **Waviness and tortuosity metrics.** Jahangiri 2017, Nanotechnology 28 (2017),
   [10.1088/1361-6528/aa7f6a](https://doi.org/10.1088/1361-6528/aa7f6a), p. 2: waviness index w = A/L
   (amplitude over wavelength of y = A sin(2 pi x / L)); tortuosity factor of Zhou et al. = curved
   length between two points divided by their straight-line distance; Herman's orientation factor
   from X-ray scattering (verified-full-text). Stein et al. 2015 use a waviness ratio w
   (abstract-only).
7. **Proximity (spacing) law for densified arrays.** Cebeci, Stein and Wardle 2014, APL 104:023117
   (MIT open-access manuscript, p. 3), Eq. (1):

   E(V_f) ≃ E_1% [(Gamma_1% - Gamma_min) / (Gamma(V_f) - Gamma_min)]^2,

   with Gamma the average inter-CNT spacing (78.0, 18.5 and 10.3 nm at Vf 1, 10 and 20%, Table I),
   Gamma_min the minimum spacing set by intertube interactions (4-6 nm fits) and E_1% ~ 4 MPa
   (verified-full-text). Our check: Gamma_min = 5 nm gives 117 and 759 MPa at 10 and 20%, inside
   the measured ranges.
8. **Wavy-tube compliance (Stein thesis, MIT 2016, ch. 4-5; parts published as Stein, Lewis and
   Wardle 2015).** Tortuosity of a sinusoidal tube from its waviness ratio w = a/lambda (Eq. 4.1a):
   tau_sin(w) = integral from 0 to 1 of sqrt(1 + (2 pi w cos(2 pi z))^2) dz, and for a helix
   (Eq. 4.1b) tau_helix = sqrt(1 + (2 pi w)^2). Per unit cell between two nodes (Eqs. 5.1a-d), the
   compliances are xi_extension = [Dz^2/(Dr^2 + Dz^2)] L3D/(Y A), xi_shear =
   [Dr^2/(Dr^2 + Dz^2)] L3D/(G A) (the second printed form carries the shear coefficient alpha),
   xi_bending = [Dr^2 Dz^2/(Dr^2 + Dz^2)] L3D/(Y I) and
   xi_torsion = [Dr^4/(Dr^2 + Dz^2)] L3D/(G J), where L3D is the arc length, Y and G the wall Young's
   and shear moduli, A, I, J the section properties and alpha ≈ 1.3 the MWCNT shear coefficient
   (Eq. 5.2). Then K(w) = (sum of xi)^-1 and E_cnt(w) = K(w) L3D Vf / A (Eqs. 5.3a-b)
   (verified-full-text; the thesis also expresses Dr and Dz through functions chi(w) and zeta(w)).
9. **Indentation into a forest of tubes (Wang, Ortiz and Boyce 2011).** J Eng Mater Technol
   133:011014, [10.1115/1.4002648](https://doi.org/10.1115/1.4002648), MIT open-access copy of the
   published version, p. 011014-3 and -4. For a spherical indenter of radius R on tubes of length L,
   modulus E, section A_0 and areal density m, before buckling (Eq. 4):
   F = m E A_0 pi (R h^2 - h^3/3) / L. Euler buckling (Eq. 5): P_cr = alpha pi^2 E I / L^2 with
   alpha = 1/4 for a frictionless (clamped-free) and 2 for a fully rough (clamped-pinned) contact;
   critical strain (Eq. 8) epsilon_cr = alpha pi^2 I / (L^2 A_0). Bending of tube i first touched at
   depth h_i with lateral offset d_i (Eq. 17): P_i = (pi^2 E I / (4 L^2)) [1 - 1/((h - h_i) R^2 /
   (L d_i^2) + 1)^n] with n = 1.15 fitted to the exact elastica (Eq. 16). The forest indentation
   stiffness scales linearly with m, E and R and with I/L^2 (abstract and p. 4; verified-full-text).
   The same paper summarizes Qi et al. 2003 as AFM-tip nanoindentation in which "each tube was
   modeled as a cantilevered beam subjected to bending imparted by the penetrating indenter" (p. 2).
10. **Not quoted (full text unreachable):** Qi et al. 2003 JMPS bending model of nanoindentation into
   forests (only the secondary description above), Mesarovic 2007 and Zbib 2008
   coordinated-buckling models, Yaglioglu 2012 open-cell model, Maschmann 2014 anisotropic
   continuum buckling analysis. Their equations should be added from the
   papers before any of them is used.

Converting between mass and areal density (our arithmetic, for setting up simulations): with wall
density rho_w (about 2.1-2.3 g/cm^3 for graphitic walls, an assumption), N_A = rho_forest /
(rho_w pi (D^2 - d^2)/4). A 10/5 nm tube at 10^10 /cm^2 gives about 0.013 g/cm^3, so Li 2015's
7/5 nm E-CNT forest at 0.039 g/cm^3 would hold roughly 9 x 10^10 tubes/cm^2 if all mass were tubes.

## 5. What this means for the run-9 compression simulations, and what to fetch next

- **Validation set.** Primary: Cebeci 2014 (8 nm, 3-7 walls, 0.017 g/cm^3 as grown, 8.9 MPa with a
  5 um sphere; densified 0.17 and 0.34 g/cm^3; the only single-forest density series found with
  diameter, walls and density all stated); Li 2015 E-CNT (7 nm, 0.039 g/cm^3, 6.06 MPa initial, ~0
  recovery);
  Abadi 2012/2013 (7.2 nm, 6 walls; stress level 0.9-1.3 MPa, buckles from the base or above a
  tortuous layer); Poelma 2014 (9 nm, 10^10 /cm^2, collapse at 0.85 MPa and 4.8%). Trend checks:
  Misra 2011 (modulus and peak stress versus density, rate-independent), Tong 2005/2008 (height
  independence), Li 2015 (diameter and walls versus recovery), Gheitaghy 2020 and Pathak 2009
  (pillar or indenter size effects). Out of range, for bounds only: Pathak 2009 (0.95 g/cm^3,
  17-18 GPa), Samira 2024 (single bundle, 84 GPa).
- **Match definitions.** Report the initial loading slope below 2-5% strain, the stress at the
  first load drop and the plateau stress, and the unloading slope separately; compare each with the
  row that uses the same definition.
- **Rates.** Experiments span 1e-4 to 0.5 /s; MD-type mesoscale runs are many decades faster.
  Treat simulated recovery and hysteresis as qualitative unless a rate study shows convergence
  (Pathak 2012; Wittmaack 2018 abstract).
- **Scale.** Measured forests are 40-2000 um tall; Wittmaack 2019 used 0.6-2 um CNTs and the 2D FE
  models 20 um. Height independence (Tong) and wave periods of a few micrometers suggest the
  simulated height must cover several wave periods to represent the modulus.
- **To fetch (needs a browser session with library access, Sterling's or a BYU library request):**
  the three Wittmaack papers (all have open accepted manuscripts on ScienceDirect, behind a
  captcha for this runner), Maschmann 2015, Brieland-Shoultz 2014 (open, Wiley), Yaglioglu 2012
  (open, Wiley), Qi 2003, Hutchens 2011, Cao 2005, Gao 2012, Bradford 2011, Raney 2011, Tong 2008,
  Stein 2015 (open, RSC). Edison's `mesoscale-forest-mechanics` and `forest-modulus-data` tasks in
  [`edison/`](edison/) may return these numbers; read them against the papers before use.
