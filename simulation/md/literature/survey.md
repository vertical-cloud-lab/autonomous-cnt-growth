# Survey: an Fe/C/H ReaxFF force field for ethylene decomposition and carbon dissolution on Fe catalyst particles (run 8)

Compiled 2026-12-11 (UTC) from public scholarly APIs, open-access copies and openly downloadable parameter files.

**Companion files**
- `references.md`: one entry per source, with its access type and what was checked where.
- `reference_values.csv`: the section C numbers, one row each, with DOI and location.
- `sources.md`: every query and download.
- `ffield_availability.md`: where each parameter set can be found, with URLs, local paths and header lines.

Sections C and D were searched in parallel sub-searches. Their findings are included below, lightly edited.

**Tags.** Every claim carries one of these:
- `verified-full-text` ([V] in section C): read in an open full text; the page, table or figure is given.
- `verified-full-text (secondary)` ([V, quoted]): the number was read in the full text of a paper or review that quotes the primary source, but the primary itself was not read.
- `abstract-only` ([A]): only the abstract was read.
- `metadata-only` ([M]): only the bibliographic record was seen.
- `verified, file`: read directly from a parameter file (its header, element block and bond block).
- "my estimate" or "my arithmetic": my own calculation, not a published number.

## Summary for the simulation run

**1. Nothing has been validated for this problem.** No ReaxFF set has been tested for C2H4 decomposition plus C dissolution in an Fe nanoparticle at 1000-1200 K.
- Every Fe/C/H ReaxFF set descends from Zou, van Duin and Sorescu 2012 (Top. Catal. 55, 391), a Fischer-Tropsch parameterization [V].
- Its descendants were each validated only for their own target: H embrittlement (Islam 2016), C diffusion and carburization of α-Fe (Lu/Wen group 2018-2024) and metal dusting (Bentria 2020) [A].
- The main published criticism: "ReaxFF, with its conventional formalism, struggles to predict correctly the iron carburization that requires that C moves from a low-coordinated surface environment to a higher coordinated bulk state" (Bentria et al. 2022, Appl. Surf. Sci. 579, 152138, p. 2) [V].
- Zou 2012's own Fe3C heat of formation is 5.94 kcal/mol, against 4.37 measured: 36% too high (p. 394) [V].
- The two ReaxFF studies of C2H4 or C2H2 on Fe nanoparticles end in amorphous, very C-rich particles. Wang 2018 reports "FeC3.39", about 77 at.% C [A; the percentage is my arithmetic]. This suggests C uptake is overestimated.

**2. Ranking for "ethylene decomposition and carbon dissolution on an Fe nanoparticle at 1000-1200 K."** Training coverage counts first, availability of the file second. Details are in section A; files and URLs are in `ffield_availability.md`.

| Rank | Set | What it was trained on | Parameter file |
|---|---|---|---|
| 1 | Islam, Zou, van Duin, Raman 2016, PCCP 18, 761 (`CHFe`) | Zou 2012 Fe/C/H training (Fe phases, Fe3C, surfaces, H on and in Fe, small hydrocarbon radicals on Fe) merged with condensed-phase carbon C-2013 [A, V] | In hand (pre-existing collection): `ffields/files/ffield.reax.2016X5.CHFe` [verified, file] |
| 2 | Lu ... Wen 2018, PCCP 20, 775 ("RPOIC-2017", Fe-C, plus the H terms of ReaxFF-2012) | The only set trained explicitly on C diffusion barriers in bulk α-Fe and on surfaces, plus the Fe3C and Fe4C lattices [A] | Not obtained: RSC 403, ESI guess 404, not in SCM or OpenKIM |
| 3 | Zou, van Duin, Sorescu 2012 / Zou & van Duin 2012 JOM (`CHOFe.ff`) | The original Fe/C/H training (the error table in section A) [V]. Probably the set behind the C2H4-on-Fe study of Wang 2018 and the CH4 study of Cheng 2023, which both cite it; their abstracts do not say which set they used [M] | SCM AMS only. Only "selected" parameters are printed (Tables 1-4); transcribed to `literature/zou2012_printed_tables/`, which is not a usable ffield |
| 4 | Shin et al. 2015, ACS Catal. 5, 7226 (`CHOFeSCr`) | Fe/Cr/O/S, with Zou-lineage Fe; its Fe/C/H part was not re-validated [A] | In hand: `ffields/files/ffield.reax.040.CHOFeSCr` |
| 5 | Bentria et al. 2020, JPCC 124, 28569 ("extended ReaxFF", Fe/C/O) | Separate surface and bulk C descriptions; built for surface-to-bulk C transfer [A, V] | Not obtained (ACS SI 403); may need modified code |
| 6 | Lu et al. 2018, JPCC 122, 27582 (`COFe`, RPOFeCO-2018) | Fe/C/O, no H [A] | In hand: `ffields/files/ffield.reax.080.COFe`. Use only for the C-in-Fe tests |
| 7 | Aryanpour, van Duin, Kubicki 2010 (LAMMPS `ffield.reax.Fe_O_C_H`) | Fe/O/H. Its C-Fe terms differ from every later set (C-Fe De_σ 133.05 vs 103.26 in Zou 2012) [verified, file] | `ffields/files/ffield.reax.Fe_O_C_H`. Negative control only |

**Cross-checks that are not ReaxFF.**
- DeepCNT-22, the Fe-C DeePMD model of Hedman et al. 2024, with its LAMMPS inputs: `/tmp/run8-ff/deepcnt22_zenodo10215578/`. It handles C dissolution, segregation and cap nucleation on Fe55 but has no H [V].
- The Fe-C-H bond-order potentials of Zhou et al. 2020, for bulk Fe-C-H: `/tmp/run8-ff/lammps_FeCH_BOP/` [A; files verified].
- OpenKIM has no Fe-C ReaxFF model. Its only Fe ReaxFF is Aryanpour (Fe/H/O) [V, OpenKIM query API].

**3. Tests to run before trusting any set.** All values are in section C and `reference_values.csv`. Laid out as Khalilov et al. 2019 (Nanoscale Horiz. 4, 674, Table 1) did for Ni, these give a one-page pass/fail table [V].

| Quantity | Target value | Source | Tag |
|---|---|---|---|
| C migration barrier in bcc Fe (octahedral to tetrahedral to octahedral) | 0.87 eV (expt; DFT 0.86-0.90) | Hepburn et al. 2013, p. 2 | [V, quoted] |
| C solution energy in bcc Fe, against graphite | 0.70 eV (PW91; expt 0.60-0.78) | Hepburn et al. 2013, p. 8 | [V] |
| Fe3C formation enthalpy | +0.05 eV/atom (expt), 0.01 (PBE); a, b, c = 5.08, 6.73, 4.52 Å | Liyanage et al. 2014, Table IV | [V, quoted] |
| C adsorption, Fe(110) long bridge and Fe(100) hollow | −7.60 eV (PW91), −6.99 (RPBE); −7.1 eV (RPBE) | Xu et al. 2017, Table 1; Chaudhary et al. 2023, p. 16 | [V] |
| C2H4 against C2H2 binding on Fe55 | −1.72 against −3.58 eV (vdW-DF) | Orbán & Höltzl 2024, Sec. 3.2 | [V] |
| H in bcc Fe, no zero-point energy | solution about 0.2 eV (tetrahedral site); migration 0.088 eV | Kholtobina et al. 2020, Table 3; Du et al. 2012 | [V] |
| H2 dissociation on Fe(100) | barrier 3.87 kcal/mol, reaction energy about −15 kcal/mol (DFT) | as quoted in Zou 2012, p. 395 | [V, quoted] |
| bcc Fe | a 2.855 Å, Ecoh 4.28 eV, B about 170 GPa, Evac about 2 eV | section C6 | [V, quoted] |
| Carbon phases | graphite 7.374 and diamond 7.346 eV/atom; graphene minus graphite about 0.05 eV/atom | Shin H et al. 2014 (J. Chem. Phys.), Table I | [V, quoted] |

- Compute every "against graphite" or "against H2" number with the force field's own graphite and H2.
- Absolute adsorption energies shift by 0.2-0.6 eV between PW91 and RPBE [V], so compare site orders and differences.
- The barriers for C2H4 dehydrogenation and C-C scission on Fe(110) or Fe(100) were not found in open full text. This is the largest gap.

**4. How to compare rates (section D).**
- Measured apparent activation energies for forests grown from ethylene on Fe/Al2O3 are 2.0-2.8 eV at 670-850 °C [V, quoted from Kharlamova 2017, Table 3]. They mix gas-phase chemistry, dissociation and catalyst deactivation, so they are not a target for an MD uptake barrier.
- Regimes limited by dissociation or diffusion give 0.6-1.5 eV:
  - laser-heated growth: 0.6 eV (dissociation) and 0.8 eV (surface diffusion) [V, van de Burgt 2014];
  - Meshot et al. 2009 with gas preheating: 1.0-1.9 eV [V, quoted];
  - Chen et al. 2015 (whose authors include R. C. Davis, apparently the project PI): Ea falls from 2.8 to 1.0 eV as the carbon fraction rises [V, quoted].
- MD feeding and growth rates run from about 50 to more than 10⁴ times faster than experiment:
  - Ding 2005: more than 10⁴ times [V];
  - Hedman 2024: 5730 µm/s, about 50-1000 times experiment [V].
- I found no Fe ReaxFF study that compares an apparent Ea with experiment. For Wang 2018 and Liu 2023, the two ReaxFF studies of C2H4 on Fe nanoparticles, this rests on the abstracts, since their full texts were not available [A; search details in sources.md]. Fit Arrhenius slopes from MD event or uptake rates at several temperatures and compare slopes, not absolute rates.
- The melting points that Ding's potential gives for Fe-C clusters are 950-1100 K [V, arXiv p. 2]. That is inside the planned 1000-1200 K window, so check the particle's phase in every run.

**5. How published MD handles time (section B).**
- Carbon is inserted at the particle center, which bypasses feedstock decomposition (Ding 2004; Hedman 2024) [V].
- Carbon is fed far faster than in experiment. Ding 2004 inserts 1 C per 10-100 ps, more than 10⁴ times experiment. Hedman 2024 feeds 0.5-1 C/ns, which still grows tubes 50-1000 times faster than measured [V].
- Temperatures run well above experiment: 1500 K in Maruyama and Shibuta 2004 [V], and 2000 K for ReaxFF on Ni in Khalilov et al. 2019 [V].
- MD alternates with force-bias Monte Carlo (fbMC or tfMC) relaxation (Neyts 2010; Khalilov 2015 and 2019) [A, V].
- Reported settings:
  - Hedman 2024: 2 fs time step, Nosé-Hoover chain, about 1 µs per tube, Fe55 [V].
  - Maruyama and Shibuta: 0.5 fs, Berendsen-type scaling with τ = 0.17 ps, 100 ns [V].
  - Khalilov 2019: Bussi thermostat [V].
- ReaxFF settings in the full texts I read:
  - Zou 2012: Fe432 and Fe3C (512-atom) clusters under H2, NVT with a Berendsen thermostat (100 fs damping), 250 ps at 500-750 K. The time step is not given there (p. 397; OSTI copy, PDF p. 7) [V].
  - Jongejan 2021 (Fe-C ReaxFF in AMS): velocity Verlet at 0.25 fs, NVT with 100 fs damping (PDF p. 15) [V].
  - Fukuhara et al. 2020 (ReaxFF Ni-C with metadynamics): 0.25 fs, 6×10⁷ steps, i.e. 15 ns (PDF p. 11) [V].
- The role of H2 is reported only for Ni, where hydrogen plays a dual role in cap incubation and nucleation (Khalilov 2015) [A]. H2 dissociation on Fe is slower on carbide-like surfaces (Zou 2012, p. 397) [V].

**6. Blocked from the runner (not retried; open in a browser).** The full list is in `ffield_availability.md` section C and in section D below. The ones that matter most for the force-field choice:
- https://pubs.rsc.org/en/content/articlelanding/2016/cp/c5cp06108c (Islam 2016; 403)
- https://pubs.rsc.org/en/content/articlelanding/2018/cp/c7cp05958b (Lu 2018 RPOIC-2017; 403)
- https://pubs.acs.org/doi/suppl/10.1021/acs.jpcc.0c09001/suppl_file/jp0c09001_si_001.pdf (Bentria 2020 SI; 403)
- https://pubs.acs.org/doi/suppl/10.1021/jp101332k/suppl_file/jp101332k_si_001.pdf (Aryanpour 2010 SI; 403)
- https://link.springer.com/article/10.1007/s11837-012-0463-5 (Zou & van Duin JOM 2012, for its ESM list; JavaScript bot check)
- https://www.nature.com/articles/npjcompumats201511.pdf (Senftle 2016; bot check)

**7. Gaps to close next.**
- The RPOIC-2017 and Islam 2016 ESI files: check whether either ESI holds an ffield.
- Barriers for C2H4 dehydrogenation and C-C scission on Fe surfaces: Govender et al. 2013 Table 2 is an image; Lo & Ziegler 2007 is not open access.
- Zou's 2011 dissertation, probably the fullest description of the training set (metadata-only).
- An experimental activation energy for H diffusion in Fe, verified from full text.
- The primary papers behind the ethylene-on-Fe Ea values: In 2011, Zhu 2007, Yasuda 2011 and Chen 2015, now read only through Kharlamova's review table.

## A. ReaxFF parameter sets containing Fe with C and/or H

**Bottom line.** I found no ReaxFF set that has been validated for C2H4 decomposition plus
carbon dissolution in an Fe nanoparticle at 1000-1200 K. The published Fe/C/H sets descend from
one Fischer-Tropsch parameterization (Zou, van Duin, Sorescu 2012) and were later refit for
three other targets: H embrittlement (Islam 2016), carbon diffusion and carburization of
α-Fe (Lu/Wen group 2018-2024), and CO-driven metal dusting (Bentria 2020). Each paper validates
only its own target. Which file to pick therefore has to be settled by our own tests (section C).

**Lineage, with what each set was trained on and the errors it reports**

1. **Aryanpour, van Duin, Kubicki 2010** (JPCA 114, 6298; Fe/O/H) [abstract-only].
   - The paper's training is iron oxides and oxyhydroxides plus some Fe redox reactions.
   - The SCM documentation says the Fe-Fe parameters came from an unpublished bulk-Fe
     project (AFM bcc/fcc DFT), the O/H parameters from ReaxFF water, and that only Fe/O was
     refit [verified-full-text, SCM Included_Forcefields page, FeOCHCl.ff entry].
   - The files that circulate (LAMMPS `ffield.reax.Fe_O_C_H`, SCM `FeOCHCl.ff`) also carry
     C-Fe, H-Fe and Fe-C angle terms. Their values differ from every later Fe/C/H set; for
     example, De_σ(C-Fe) is 133.05 here against 103.26 in Zou 2012 [verified by reading the files].
   - OpenKIM packages this set as Fe/H/O only [verified, OpenKIM query API].
   - **Not suitable for Fe-C chemistry.** Use it only as a negative control.
2. **Zou, van Duin, Sorescu 2012** (Top. Catal. 55, 391; C/H/Fe), the first Fe/C/H set
   [verified-full-text, OSTI accepted manuscript].
   - Training data: spin-polarized GGA DFT (PAW and USPP) for:
     - bcc and fcc Fe equations of state, including AFM-double-layer fcc;
     - the Fe3C equation of state;
     - Fe5C2 surface energies;
     - bcc (100) and (110) surface energies;
     - H on Fe(100) and Fe(110) at three coverages;
     - H in bulk Fe (at vacancies and along diffusion paths);
     - iron hydride (pp. 392-395).
   - Reported errors:

     | Quantity | ReaxFF | Reference | Page |
     |---|---|---|---|
     | E(fcc) − E(bcc) | 3.17 kcal/mol | 3.64 kcal/mol (DFT) | 393 |
     | a(bcc) | 2.84 Å | 2.86 Å (USPP), 2.83 Å (PAW), 2.86 Å (expt) | 393 |
     | Surface energy, (100) / (110) | 14.5 / 9.96 kcal/mol | 14.38 / 9.78 kcal/mol (DFT) | 394 |
     | **Fe3C heat of formation** | **5.94 kcal/mol** | 4.14 (QM), **4.37 (expt)** kcal/mol | 394 |
     | Iron hydride heat of formation | 1.73 kcal/mol | 1.888 kcal/mol (QM) | 395 |
     | H2 dissociation on Fe(100), barrier / reaction energy (not trained) | 4.06 / −16.99 kcal/mol | 3.87 / about −15 kcal/mol (DFT) | 395 |

     The Fe3C heat of formation is about 36% too high.
   - Other findings: H adsorption at top sites is underestimated (p. 395). On a C-covered,
     carbide-like Fe surface the H2 dissociation barrier rises to 9.5 kcal/mol, about
     5 kcal/mol above bare Fe (p. 397).
   - According to Islam 2016 [abstract-only], the training also covered binding energies of
     small hydrocarbon radicals on several Fe surfaces and barriers of surface reactions.
   - Parameter file: only "selected" parameters are printed (Tables 1-4, pp. 393-394). The
     companion **Zou & van Duin 2012** (JOM 64, 1426; C/H/O/Fe, CO/H2 Fischer-Tropsch
     chemistry on Fe) is SCM `CHOFe.ff`, and a compiled index lists it as "not published as a
     parameter file" [verified-full-text, /tmp/run8-ff/collection README].
3. **Shin et al. 2015** (ACS Catal. 5, 7226; Fe/Cr/O/S with C/H) [abstract-only].
   - Its distributed file (`040.CHOFeSCr`) keeps Zou 2012's Fe-Fe σ-bond energy (41.4611)
     and changes C-Fe and H-Fe [verified, file comparison].
   - Tribology groups use it for hydrocarbons and organosulfur on Fe(100): Mohammadtabar 2018
     and 2019; Khajeh 2019, which adds P [metadata-only].
4. **Islam, Zou, van Duin, Raman 2016** (PCCP 18, 761; C/H/Fe) [abstract-only].
   - Merges Zou 2012 with the condensed-phase carbon parameters ReaxFF C-2013 (Srinivasan,
     van Duin, Ganesh, JPCA 119, 571, 2015), then refits Fe/C against the Zou training set.
   - Applied to H in α-Fe, Fe3C and ferrite-cementite interfaces, H diffusion coefficients, and
     GCMC nanovoid growth.
   - The file circulates as SCM `CHFe.ff` and as `2016X5.CHFe` in the collection. That file's
     C-C σ-bond energy (80.89) differs from the CHO-2008 value (158.20), which fits the C-2013
     merge, and its C-Fe value (103.55) is close to Zou's 103.26 [verified, file comparison;
     the attribution to the paper rests on the collection README].
   - I found no published test of its C diffusion barrier in Fe or of C2H4 chemistry.
5. **Lu, Huo, ... Wen 2018** (PCCP 20, 775; "RPOIC-2017", Fe-C) [abstract-only].
   - Keeps the H-related parameters of "ReaxFF-2012". Trained on DFT for:
     - the α-Fe equation of state;
     - Fe3C and Fe4C lattice constants;
     - periodic surfaces at several C coverages;
     - C diffusion barriers in bulk α-Fe and on surfaces.
   - Its C diffusion coefficient and barrier are said to beat MEAM.
   - Later work from the same group:
     - Lu 2018 JPCC: C diffusion at grain boundaries and dislocations;
     - Lu 2018 JPCC: RPOFeCO-2018 (Fe/C/O), CO on Fe surfaces;
     - Lu 2019 J. Catal.: CO on Fe nanoparticles;
     - Lu 2023 JPCC: Fe/FexCy interfaces;
     - Guo 2024 J. Catal.: carburization of Fe catalysts;
     - **Liu ... Wen 2023 PCCP**: CH4, C2H6, C2H4 and C2H2 on Fe nanoparticles
       [all abstract-only].
   - No parameter file was found openly. The RSC page is blocked and the guessed ESI URL
     returned 404.
6. **Bentria et al. 2020** (JPCC 124, 28569; "extended ReaxFF", Fe/C/O) [abstract-only], and
   its application **Bentria et al. 2022** (Appl. Surf. Sci. 579, 152138) [verified-full-text,
   UdeM accepted copy].
   - **This is the main published criticism of the older sets.** "ReaxFF, with its conventional
     formalism, struggles to predict correctly the iron carburization that requires that C
     moves from a low-coordinated surface environment to a higher coordinated bulk state"
     (2022 paper, p. 2). Their fix uses separate carbon descriptions for surface and bulk.
   - For the surface region they use the Zou 2012 set (2022 paper, p. 5).
   - They report D(C) = 5.3×10⁻¹⁰ cm²/s in bulk Fe at 773 K and attribute faster-than-real
     carbon diffusion to a ReaxFF "coordinate bond" artifact (p. 6).
   - However, the "experimental" range they quote (0.16-0.39×10⁻¹¹ cm²/s) looks inconsistent
     with the standard α-Fe diffusivity, which is of order 10⁻⁸ cm²/s at 773 K. With
     Q = 0.87 eV (Wert 1950, as quoted by Hepburn et al. 2013, p. 2; see section C) and a
     textbook D0 of about 0.02 cm²/s, which I did not verify here, D(773 K) ≈ 4×10⁻⁸ cm²/s.
     Their 5.3×10⁻¹⁰ cm²/s would then be about 80 times too slow, not too fast. That
     comparison needs rechecking [my estimate].
7. **Other sets with Fe and C or H that are not suited to this problem.**
   - Shabnam 2019 file: C-Fe and H-Fe bond energies are zero [verified, file].
   - Petucci 2018: no Fe bonds at all [verified, file].
   - Jongejan 2021 MSc thesis, Fe-C: the author reports no carbide formed in annealing and
     that no version "performed well enough" [verified-full-text, thesis abstract].
   - SCM-only combinations: Tavazza 2015 v3, Zou 2015 v2, Zheng 2017, Pitman 2012,
     Castro-Marcano 2013, Moerman 2021 (Fe-S clusters). None targets Fe-C chemistry [verified on the SCM page; the papers themselves were not read].
   - Ostadhossein et al. 2018 (EML 20, 29) combined C-2013, Zou 2012 Fe/C/H and Shin Fe/O for
     the mechanics of CNTs attached to Fe and Ni nanoparticles. That paper does not involve
     growth [verified-full-text, Lirias copy, p. 5].
8. **Later evaluations of ReaxFF sets and the non-ReaxFF alternatives.**
   - Lu et al. 2026 (Phys. Scr. 101, 415903) benchmarked ReaxFF against universal ML force
     fields for CH4 conversion on Fe oxygen carriers. ReaxFF product evolution was "more
     consistent with known CLC mechanisms" [abstract-only; IOP PDF blocked].
   - Zhou et al. 2020 (J. Comput. Chem. 41, 1299) state that Fe-C steels with H had not been
     simulated "due to the lack of an Fe-C-H ternary interatomic potential". They built two
     Fe-C-H bond-order potentials, which ship with LAMMPS [abstract-only; files verified].
   - Fe-C(-H) machine-learning potentials, all trained to DFT:
     - DeepCNT-22 (Fe-C; Hedman 2024; on Zenodo);
     - an Fe-C NNP for SWCNT growth (Kohata 2025);
     - an α-Fe-C-H NNIP for bulk steel (Meng 2025) [abstract-only].

**Ranking for "ethylene decomposition and carbon dissolution on an Fe nanoparticle at 1000-1200 K".**
The ranking weighs training coverage first and file availability second.

1. **Islam 2016 `CHFe`**: Fe/C/H trained on hydrocarbon radicals on Fe surfaces, carbides and
   H in Fe, with condensed-phase carbon from C-2013 for graphitic carbon. A file is in hand
   (`ffields/files/ffield.reax.2016X5.CHFe`). Untested for C diffusion and for
   gas-phase C2H4/H2 energetics, and C-2013 was built for condensed carbon.
2. **Lu 2018 RPOIC-2017, plus the H terms of Zou 2012**: the only set trained explicitly on C
   diffusion barriers in α-Fe, and its group applied the lineage to C2H4 and C2H2 on Fe
   nanoparticles (Liu 2023). **File not obtained.**
3. **Zou 2012 / Zou & van Duin 2012 (`CHOFe.ff`)**: the original hydrocarbon-on-Fe training
   and the set behind the C2H4-on-Fe-nanoparticle study (Wang 2018) and the CH4 study
   (Cheng 2023). Fe3C heat of formation is +36% against experiment, and the "conventional
   formalism" criticism applies. **File in SCM only.**
4. **Shin 2015 `CHOFeSCr`**: in hand, with Zou-lineage Fe. Its Fe/C/H part was not
   re-validated.
5. **Bentria 2020 extended ReaxFF**: best surface-to-bulk C transfer in principle, but Fe/C/O
   only, it may need modified code, and its SI is blocked.
6. **Lu 2018 `COFe`**: in hand, but has no H. Use it only for the C-in-Fe dissolution tests.
7. **Aryanpour 2010 / LAMMPS `Fe_O_C_H`**: negative control.

For cross-checks without ReaxFF: **DeepCNT-22** for C dissolution, segregation and cap
nucleation on Fe55 (no H), and the **Fe-C-H BOP** pair for bulk Fe-C-H.

## B. MD studies of hydrocarbon decomposition, C dissolution, cap nucleation and CNT growth on Fe (Ni for contrast)

| Study | Potential / method | Catalyst | Precursor and amount | T | Time step, thermostat | Simulated time, acceleration | Observations | Tag |
|---|---|---|---|---|---|---|---|---|
| Maruyama & Shibuta, TANSO 2004 (213), 158 (review of Shibuta & Maruyama CPL 382, 381, 2003) | Brenner C-C plus metal-metal and metal-C potentials fit to DFT of small MCn clusters (M = Fe, Co, Ni) | Fe108, Co108, Ni108 (fcc start, annealed 2 ns at 1500 K) | 500 isolated C atoms in a 20 nm periodic cube; free C interacts only via LJ, as a feedstock proxy | 1500 K | 0.5 fs velocity Verlet; Berendsen-type separate scaling of translation, rotation and vibration, τ = 0.17 ps | Up to 100 ns. Density and temperature are set above experiment to compress time. | C covers the entire Fe cluster surface, while Co forms a pseudo-crystal embedded in the hexagonal network and graphitizes best. | verified-full-text (pp. 161-162, Japanese) |
| Ding, Rosén, Bolton, JCP 121, 2775 (2004) | Fe-Fe second-moment tight binding; Fe-C Johnson potential fit to Fe carbide data, with strength depending on C bond saturation; Brenner for precipitated C; LJ for dissolved C | FeN, N = 10-200 | C inserted at the cluster center, 1 atom per 10-100 ps | 800-1100 K for surface growth (abstract) | Berendsen | Insertion rate is more than 10⁴ times experiment | At least about 20 Fe atoms are needed for a well-formed tube; tube diameter scales with particle size. The same PES gives a Fe-C eutectic at about 20% C and an N^-1/3 melting-point dependence. | verified-full-text (arXiv cond-mat/0607800, pp. 5-6) |
| Ding, Rosén, Bolton, Carbon 43, 2215 (2005) | same PES | Fe clusters | C insertion | several | n/a | n/a | Liquid particles feed tubes by bulk diffusion, solid particles by surface diffusion. | abstract-only |
| Raty, Gygi, Galli, PRL 95, 096103 (2005) | ab initio MD | Fe nanoparticle, about 1 nm | C from hydrocarbon precursors | n/a | n/a | tens of ps | sp² cap forms and "floats". C does not penetrate the 1 nm particle, because Fe-C alloying is unlikely at that size. Root growth on Fe, none on Au. | abstract-only |
| Ohta, ... Irle, Morokuma, ACS Nano 3, 3413 (2009) | DFTB MD | Fe38 | one C2 every 1.0 ps for 30 ps | n/a | n/a | plus 410 ps annealing | Polyyne chains form a Y-junction, which closes into a pentagon nucleus and then fused rings. | abstract-only |
| Wang Y ... Irle, Carbon 72, 22 (2014) | DFTB QM/MD | Fe38 | C2H2 | n/a | n/a | n/a | Acetylene-based growth mechanisms. | metadata-only (accepted manuscript at ScienceDirect blocked) |
| McLean, Page, Ding, JAP 139, 074301 (2026) | DFTB MD | Fe nanoparticle with varying O content | C | n/a | n/a | n/a | Oxygen in the particle speeds C-chain growth by weakening C-C and strengthening Fe-C bonds. | abstract-only |
| Neyts, Shibuta, van Duin, Bogaerts, ACS Nano 4, 6665 (2010); Neyts et al. JACS 133, 17225 (2011) | ReaxFF Ni/C(/H) with force-biased MC | Ni | C atoms | n/a | n/a | MD alternating with fbMC relaxation | Defined chirality; both root and tip growth; defects heal during relaxation. | abstract-only / metadata-only |
| Khalilov, Bogaerts, Neyts, Nat. Commun. 6, 10306 (2015) | ReaxFF with time-stamped force-bias MC | Ni | hydrocarbons | n/a | n/a | MD/tfMC | Hydrogen plays a dual role in the incubation and nucleation of caps; results agree with experiment and QM. | abstract-only (the D fork has the UA full text) |
| Khalilov et al., Nanoscale Horiz. 4, 674 (2019) | ReaxFF "Zou" Ni/C/H/O, compared against ReaxFF-Mueller | Ni55 on a virtual Al surface (z-integrated LJ) | CH2O, C2H6O and methyl lactoside, impinging one by one at constant number density | 2000 K | Bussi thermostat | MD/tfMC | Force-field test table (Table 1). Ecoh(Ni): −4.45 (Zou) vs −4.50 (Mueller) vs −4.44 eV (expt). C heat of solution: 0.62 (Ni864) and 0.29 (Ni55) vs 0.42-0.49 eV (expt). H2 desorption barrier: 1.22 vs 1.66 vs 1.2-1.3 eV (expt). This is the template for our Fe test table. | verified-full-text (pp. 4-5 of the UA copy) |
| Wang X, Xue, Zhang, JPCC 122, 10835 (2018) | ReaxFF; Fe set not stated in the abstract (cites Zou JOM 2012 and Shin 2015) | Fe nanoparticle | C2H4 pyrolysis | n/a | n/a | n/a | Chemisorption and stepwise dehydrogenation to C2Hx, then C-chain growth on the surface and inside the particle, ending in an amorphous, C-rich "FeC3.39". That is about 77 at.% C, far beyond any equilibrium carbide, which suggests overestimated C uptake (my reading). | abstract-only |
| Liu, Yuan, Lu, ... Wen, PCCP 25, 4313 (2023) | ReaxFF, Wen-group lineage (cites Islam 2016, Zou 2012, Lu 2018) | Fe nanoparticles and slabs | CH4, C2H6, C2H4, C2H2 | n/a | n/a | n/a | Alkanes dehydrogenate while adsorbed, while alkenes and alkynes break bonds on adsorption. C-H breaks before C-C. C2H4 and C2H2 build long branched chains and rings; C2 from C2H2 diffuses quickly into the bulk. Fe(110) carburizes most. | abstract-only |
| Cheng, Zhang, Conejo, Liu, Wang, J. Mater. Sci. 58, 9420 (2023) | ReaxFF (cites Zou JOM 2012 and Lu 2018) plus experiment | Fe | CH4 | n/a | n/a | n/a | Methane decomposition and carburization, compared with experiment. | metadata-only |
| Bentria et al., Appl. Surf. Sci. 579, 152138 (2022) | extended ReaxFF (surface region uses Zou 2012) | multigrain Fe slab, 5115 atoms, 40 Å cube plus 50 Å gas region | CO2/H2/Ar with 0-15% H2O | 773 K | NPT | 800-1200 ps | Water first promotes and then blocks C uptake through oxide formation. D(C) is 5.3×10⁻¹⁰ cm²/s at 773 K (p. 6). | verified-full-text |
| Hedman, McLean, Bichara, Maruyama, Larsson, Ding, Nat. Commun. 15, 4076 (2024) | DeepCNT-22 (DeePMD trained on optB86b-vdW DFT; RMSE 13.5 meV/atom and 325 meV/Å) | Fe55 | C monomers inserted at the particle center: 40 at 5 ns⁻¹, then 0.5-1.0 ns⁻¹ | 1200-1500 K (best about 1300 K) | 2 fs; Nosé-Hoover chain | Up to about 1 µs per tube (0.852 µs for a 4.88 nm (6,5) tube) | Growth rate is 5730 µm/s, which the authors put at about 50-1000 times experiment and 10-100 times slower than earlier MD. Tubes grow defect-free when supply rate and temperature match. | verified-full-text (arXiv 2302.09542, pp. 2-4, 11-12; Zenodo inputs) |
| Kohata, ... Bichara, Otsuka, Maruyama, Carbon 247, 120913 (2025) | NNP for carbon and metal | Fe clusters | C | n/a | n/a | n/a | Defect-free growth with dynamic edge rearrangements; vacancies heal by adatom diffusion along the edge. | abstract-only |
| Yamanaka, Jono, Tejima, Fujita, Sci. Rep. 14, 5625 (2024) | classical MD | Fe3C nanoparticle (floating-catalyst CVD), under tensile strain | C | 1273 K | n/a | n/a | (6,4) tubes add hexagons at about 1 mm/s; armchair and zigzag tubes stall. | abstract-only |
| Sun, Maruyama, Li, JACS 147, 7103 (2025) | Co-C MLFF plus microkinetics | Co | C | n/a | n/a | n/a | Reproduces the observed chirality-dependent growth and defect kinetics. | abstract-only |
| Amara, Bichara, Ducastelle, PRL 100, 056105 (2008) | tight binding with grand-canonical MC | Ni | C chemical potential | n/a | n/a | n/a | Caps nucleate above a critical surface C concentration; C solubility in the outer layers is what controls nucleation. | abstract-only |
| Fukuhara, Bal, Neyts, Shibuta, Carbon 171, 806 (2021; online 2020) | ReaxFF with metadynamics | Ni nanoparticles | dissolved C | several | 0.25 fs; 6×10⁷ steps (15 ns) per run (PDF p. 11) | metadynamics, µs-scale free-energy surfaces | Example of enhanced sampling for C segregation. | verified-full-text (pp. 1, 11 of the UAntwerp copy) |
| Khosravifard et al., Research Square (2026) | non-reactive MD (DL_POLY) | Fe nanoparticle on SiO2 | C | 971-1298 K | NVT | n/a | Best clustering of C near 1162 K; no chemistry is modeled. | abstract-only |

Reviews worth reading first: Elliott, Shibuta, Amara, Bichara, Neyts, Nanoscale 5, 6662 (2013);
Irle et al., Nano Res. 2, 755 (2009); Page et al., Acc. Chem. Res. 43, 1375 (2010) [metadata-only;
RSC and Springer PDFs blocked from the runner].

**Patterns across these studies.**
- Every reactive MD study of growth compresses time:
  - C insertion 10³-10⁴ times faster than experiment, about 1 C per 1-100 ps in the older work
    and 1 per 1-2 ns in Hedman 2024;
  - temperatures far above experiment, such as 2000 K for ReaxFF on Ni;
  - or MC relaxation steps (fbMC/tfMC).
- No ReaxFF Fe study reports a decomposition or uptake rate or an apparent activation energy that
  can be compared with experiment. Section D covers rate comparisons.
- The ReaxFF results for C2H4 on Fe (Wang 2018; Liu 2023) show massive C uptake into C-rich
  amorphous carbides. DFT-based studies show either surface diffusion without bulk penetration in
  about 1 nm Fe particles (Raty 2005) or dissolution followed by segregation (Hedman 2024).
  **The fraction of carbon dissolved is therefore the first thing to test against DFT and
  experiment.**

## C. Reference values for testing an Fe/C/H ReaxFF force field

All values are in `/tmp/run8-lit/reference_values.csv` (96 rows: 88 verified-full-text, 8 abstract-only). Full citations are in `references.md`. Tags: [V] verified-full-text (page/table given), [V, quoted] the source reproduces an experimental or third-party number and we read the source but not the original, [A] abstract-only. Some lines include my own arithmetic; those are labeled "my arithmetic" and are not published numbers.

### What is solid, and what a ReaxFF test should use

**C1. C adsorption on Fe(110) and Fe(100).** Against a gas-phase C atom, C binds at the long-bridge site of Fe(110) with -7.60 eV (PW91) or -6.99 eV (RPBE) at 0.25 ML; the top site is -5.23 eV (Xu et al. 2017, Table 1 p. 6) [V]. On Fe(100), C takes the fourfold hollow, -7.1 eV (RPBE) at 0.06 ML and about 0.12 eV weaker at 1 ML (Chaudhary et al. 2023, p. 16) [V]. Jiang & Carter (PRB 71, 045402, 2005) find C binds more strongly on Fe(100) than on Fe(110), prefers subsurface octahedral sites, and enters the subsurface over 1.18 eV (110) and 1.47 eV (100); they also predict graphite forms more easily on C-covered Fe(110) [A]. Surface diffusion of C on Fe(110) costs 1.21 eV (PW91; 1.12 RPBE) (Xu Table 4 p. 10) [V]. No experimental C adsorption energies were found. Note: the task's "Surf. Sci. 583, 60 (2005)" is Jiang & Carter on H2S/Fe(110); the C paper is PRB 71, 045402 (2005) [metadata, Crossref].
- *Use for testing:* site order (Fe(110) long bridge over top; Fe(100) hollow), the Fe(100) minus Fe(110) difference, surface-to-subsurface barriers (1.18/1.47 eV), and C adsorption relative to graphite computed with the force field's own graphite. Absolute values depend on the functional: PW91 and RPBE differ by 0.61 eV for C on Fe(110) [V], so compare relative energies or stay within one functional. My arithmetic: with the PBE graphene cohesive energy of 7.91 eV/atom (Shin 2014 Table I), C on Fe(110) sits within a few tenths of an eV of graphite, which is why the surface-C versus graphene balance is delicate.

**C2. C in bcc Fe.** The solution energy of octahedral C relative to graphite is 0.70 eV (PW91, Hepburn et al. 2013, p. 8, computed against diamond plus the 20 meV/atom experimental diamond-graphite offset) [V], against an experimental 0.60-0.78 eV (Shumilov et al., as quoted there) [V, quoted]; Jiang & Carter (2003) give 0.74 eV, reference state not stated in the abstract [A]. Forst et al. 2006 give 0.58 eV with the C chemical potential pinned by bcc Fe + Fe3C (Table I p. 2) [V]; adding the Fe3C formation energy per C (0.04-0.2 eV) recovers 0.62-0.78 eV vs graphite (my arithmetic), so the values agree. Liyanage 2014's DFT 1.25 eV (Table IV) [V] is an outlier (supercell not stated) and should not be used. The migration barrier (oct -> tet -> oct) is the best-constrained number: DFT 0.86 (Jiang & Carter; Lau et al.), 0.87 (Fu et al.) and 0.90 eV (Domain et al.), experiment 0.87 eV (Wert 1950), all as quoted in Hepburn 2013 p. 2 [V, quoted]; Jiang & Carter's abstract states 0.86 vs 0.87 eV [A]. The tetrahedral site sits 0.89 eV above the octahedral one in PBE (Liyanage Table IV) [V].
- *Use for testing:* barrier 0.87 eV (target window 0.80-0.95 eV) and solution energy 0.70 eV (window 0.6-0.8 eV) vs graphite, both computed with the force field's own graphite and bcc Fe. These two numbers set C uptake and transport through an Fe particle at 1000-1200 K.

**C3. Fe3C (cementite).** Experiment: +0.05 eV/atom vs bcc Fe + graphite (Meschel & Kleppa 1997, as quoted in Liyanage Table IV p. 6) [V, quoted], which matches 4.37 kcal/mol per formula unit (Miyamoto et al. 2007, as quoted in Zou 2012 p. 394) [V, quoted] (4.37 kcal/mol = 0.19 eV/f.u. = 0.047 eV/atom, my arithmetic). DFT gives 0.01 eV/atom (PBE, Liyanage) or 4.14 kcal/mol (Henriksson et al. 2008, as quoted by Zou) [V]. The Zou 2012 ReaxFF set gives 5.94 kcal/mol, 36% above experiment (p. 394) [V]. Lattice parameters (Pnma): a, b, c = 5.08, 6.73, 4.52 A (neutron data, Wood et al. 2004, as quoted) vs 5.06, 6.70, 4.51 A (DFT, Shein et al.); 9.67 A^3/atom; bulk modulus 174 +- 6 GPa (expt) vs 224 GPa (DFT) (Liyanage Table IV) [V, quoted].
- *Use for testing:* sign and size of the Fe3C formation energy (small and positive, so cementite is metastable against Fe + graphite), and the three lattice parameters within about 2%. A force field that makes Fe3C strongly stable will carburize particles instead of precipitating graphene.

**C4. Hydrogen.** On Fe(110), H sits in the 3-fold hollow at -3.02 eV vs the H atom (PW91; -2.86 RPBE), against an experimental -2.88 +- 0.05 eV from H2 TDS (Kurz & Hudson 1988, as quoted in Xu Table 1) [V, quoted]; surface diffusion 0.18 eV (Xu Table 4) [V]. With the experimental H2 binding energy (about 4.75 eV) the experimental number corresponds to about -1.0 eV per dissociated H2 (my arithmetic; compute it with the force field's own H2). H2 dissociation on Fe(100) has a 3.87 kcal/mol (0.17 eV) barrier and about -15 kcal/mol reaction energy (DFT, Sorescu 2005, as quoted in Zou 2012 p. 395) [V, quoted]. In bulk bcc Fe, H prefers tetrahedral sites; the PBE solution energy vs 1/2 H2 is 0.22 eV in the dilute limit (other DFT 0.19-0.27 eV), the octahedral site 0.37 eV, and experiment 0.28-0.30 eV, or 0.18-0.20 eV once zero-point energy (0.10 eV) is removed (Kholtobina et al. 2020, Table 3 p. 10) [V]; Samin et al. 2019 give 0.24 eV (0.35 eV with ZPE) (Table 1) [V]. The T-T migration barrier is 0.088 eV without ZPE (Du et al. 2012, p. 3-4) [V] and 0.035-0.044 eV with ZPE (Hayward & Fu 2013, as quoted by Samin) [V, quoted]. H enters the subsurface over 1.02 eV (Fe(110)) or 0.38 eV (Fe(100)) (Jiang & Carter 2004, as quoted in Kholtobina p. 2) [V, quoted].
- *Use for testing:* ReaxFF is classical (no ZPE), so the targets are the no-ZPE values: solution about 0.2 eV in T sites, T below O by about 0.13-0.15 eV, migration about 0.09 eV; surface H about -3.0 eV vs the atom. An experimental bulk H diffusion activation energy was not verified from full text here.

**C5. Hydrocarbons on Fe.** On Fe(110) (PW91, vs gas-phase radicals): CH -6.85 eV (long bridge), CH2 -4.32 eV, CH3 -2.09 eV (hollow); CH4 does not chemisorb; surface diffusion CH 0.68 eV, CH3 0.17 eV (Xu Tables 2 and 4) [V]. Ethylene and acetylene on Fe clusters (C09-vdW-DF): C2H4 -130 to -170 kJ/mol and C2H2 -230 to -350 kJ/mol over Fe3-Fe10, Fe13 and Fe55; on Fe55, -166 kJ/mol (-1.72 eV) and -345 kJ/mol (-3.58 eV); on an fcc(111) Fe slab, -171 and -375 kJ/mol (Orban & Holtzl 2024, Sec. 3.2, Fig. 2) [V]. On Fe(100) (PW91): C2 -8.78, CCH -6.28, CCH3 -6.26 eV; C-C coupling barriers 0.49-0.71 eV; ethylidene C-C scission 0.04 eV and C-H scission 0.02 eV; ethyl -> ethylene 0.66 eV; ethylene binds di-sigma (Govender et al. 2013, pp. 3809, 3816-3817) [V]. Experimentally, C2H4 and C2H2 adsorb molecularly on Fe at 100 K and decompose above room temperature (as summarized by Orban 2024) [V, quoted].
- *Gap:* barriers for C2H4 -> C2H3 + H and for C-C scission of C2H2/vinyl on Fe(110) or Fe(100) were not found in open full text. Govender's Table 2 (an image) and Lo & Ziegler 2007 (not OA) hold them; open them in a browser or OCR the Molecules table. The surface-science TPD papers (Hung & Bernasek 1995; Erley 1982; Brucker & Rhodin 1977; Seip 1984) are metadata-only.
- *Use for testing:* C2H2 binding about twice as strong as C2H4, C2H4 about -1.7 eV on Fe55 (vdW-DF; a ReaxFF trained on PBE without dispersion should come out somewhat weaker), and CHx binding order on Fe(110).

**C6. Fe and carbon reference phases.** bcc Fe: a = 2.855 A at 0 K (Basinski 1955, as quoted in Dragoni Table III p. 7) or 2.853 A (Haas 2009, as quoted in Kholtobina Table 1) and 2.866 A at room temperature (as quoted in Xu p. 4) [V, quoted]; PBE gives 2.83-2.835 A and PW91 2.850 A [V]. Cohesive energy 4.28 eV/atom (Kittel, as quoted in Liyanage Table II) [V, quoted]. Bulk modulus 170-173 GPa at low temperature (Dragoni Table III; Kholtobina Table 1) vs 180-200 GPa from PBE [V]. Vacancy formation: experiments scatter from 1.4 to 2.2 eV; PBE gives 2.02-2.22 eV (Kholtobina Table 2 p. 9; Dragoni Table IV p. 16) [V]. Carbon: graphite 7.374 and diamond 7.346 eV/atom (Brewer, as quoted in Shin 2014 Table I p. 12) [V, quoted]; graphene 7.464 eV/atom by DMC and 7.906 by PBE, so PBE overbinds sp2 carbon by about 0.4 eV/atom; graphite interlayer binding 0.056 eV/atom (DMC) [V]. The experimental diamond-graphite difference is 20 meV/atom (as quoted in Hepburn 2013 p. 8) [V, quoted].
- *Use for testing:* Fe a within 1%, B 170 GPa, Ec 4.28 eV, vacancy formation about 2 eV; graphite more stable than diamond by tens of meV/atom; graphene-graphite difference about 0.05 eV/atom.

### Where DFT functionals disagree

- Adsorption energies shift by 0.2-0.6 eV between PW91 and RPBE (C on Fe(110) 0.61 eV, CH3 0.49 eV, H 0.16 eV; Xu Tables 1-2) [V]. Zou 2012 trained on GGA (PAW/USPP) data [V], so its targets are PW91/PBE-like.
- PBE overbinds graphene and diamond by about 0.4 eV/atom against DMC and experiment (Shin Table I) [V]; any "relative to graphite" number must use one method's graphite.
- Ethylene binding needs dispersion: Orban used vdW-DF (C09) [V]; plain GGA numbers will be weaker.
- PBE overestimates bcc Fe's bulk modulus by about 5-17% and underestimates a by about 0.7-0.9% [V].

### Five numbers to check first

1. C migration barrier in bcc Fe: 0.87 eV (expt; DFT 0.86-0.90) [V, quoted; Hepburn 2013 p. 2].
2. C solution energy in bcc Fe vs graphite: 0.70 eV (PW91) [V; Hepburn 2013 p. 8]; expt 0.60-0.78 eV [V, quoted].
3. Fe3C formation enthalpy vs Fe + graphite: +0.05 eV/atom (expt) [V, quoted; Liyanage Table IV]; 4.37 kcal/mol/f.u. [V, quoted; Zou p. 394].
4. C adsorption: Fe(110) long bridge -7.60 eV (PW91) [V; Xu Table 1]; Fe(100) hollow -7.1 eV (RPBE) [V; Chaudhary p. 16]; subsurface entry 1.18/1.47 eV [A].
5. C2H4 vs C2H2 binding on Fe55: -1.72 vs -3.58 eV (vdW-DF) [V; Orban Sec. 3.2].

## D. Rate comparisons

**Experimental apparent activation energies for ethylene on Fe span 0.1 to 2.8 eV, and the spread is mostly about which step limits the rate.** It does not pin down a single carbon-in-iron barrier. Kharlamova's 2017 review tabulates the reported values (0.1 to 2.8 eV across all systems; Beilstein J. Nanotechnol. 8, 826, Table 3, pp. 844-846; verified-full-text). The ethylene/Fe thin-film rows are listed below. They are verified-full-text (secondary) unless noted: the primary papers were not read.
- Thermal CVD forests on Fe/Al2O3 at 670-850 C give 2.0-2.8 eV. Zhu et al. 2007: 2.09 eV, 670-710 C, assigned to surface reaction. Bronikowski 2007: 2.0 eV with an Al2O3 barrier (abstract-only), and 2.16 eV with SiO2. In et al. 2011: 2.6 eV, 750-850 C, assigned to gas-phase production of an active precursor. Yasuda et al. 2011: 2.83 eV for water-assisted SWCNT forests, 750-850 C.
- Bronikowski 2007 also reports 3.4 eV for catalyst deactivation (abstract-only). Because deactivation has the higher barrier, forests grow taller at lower temperature.
- Chen, Davis, ..., Futaba, Hata 2015 (Nanoscale 7, 8873) studied about 330 water-assisted forests at 725-825 C. With C2H4 the apparent Ea falls from 2.8 to 1.0 eV as the carbon fraction rises from 3 to 10%. Kharlamova reads this as the limiting step moving from feed dissociation/adsorption to bulk carbon diffusion. Growth rate and catalyst lifetime are inversely related (abstract-only for the primary). R. C. Davis on this paper appears to be the project PI.
- Gas preheating changes the measured Ea. Meshot et al. 2009 report 1.02, 1.28, 1.44 and 1.88 eV for preheat temperatures of 980, 1020, 1070 and 1120 C (substrate 675-875 C). Nessim et al. 2009 report 0.1 eV without preheating (475-600 C) and 0.9 eV with it. Both groups attribute rate limitation to gas-phase decomposition (Nessim abstract-only).
- Laser-heated growth (C2H4/H2/Ar on 1.5 nm Fe/20 nm Al2O3) gives 0.8 eV when surface diffusion limits, 0.6 eV when dissociation limits, and 0.36 or 0.25 eV in mass-transport or adsorption-limited regimes (van de Burgt et al. 2014, arXiv:1401.2341 p. 5 Fig. 7 and Fig. 11; verified-full-text). This setup is the closest published analog to a laser-heated in situ instrument.
- For comparison with other systems:
  - Fe-Co/Al2O3 powder with C2H4: 1.35 eV, assigned to the first H abstraction (Pirard 2007; secondary).
  - C2H2 on Fe/Mo: 2.2 eV (Puretzky 2005; secondary).
  - C2H2 on Fe forests: 0.93-0.98 eV, rate proportional to P^0.6 (Wirth 2009; abstract-only plus secondary).
  - Ethanol on Co/Mo: 1.5 eV from initial rates, with lifetime tau = 4.5 +/- 2.5 min (Einarsson 2008, arXiv pp. 5-6; verified-full-text).
  - PECVD with Fe: 0.35 eV (Hofmann 2005; abstract-only plus secondary). The same paper's DFT gives C2H2 dissociation barriers of at least 1.3 eV on Ni(111).
- Reference barriers for carbon diffusion, quoted by van de Burgt (arXiv p. 5, from Jourdain and Bichara 2013 and Smithells): bulk diffusion about 1.53-1.57 eV in fcc Fe and about 0.8 eV in bcc Fe; surface diffusion about 0.2-0.3 eV (verified-full-text, secondary).

Implication for a ReaxFF test at 1000-1200 K: the 2-2.8 eV forest values are not comparable with an MD carbon-uptake barrier. They mix gas-phase chemistry, adsorption and dissociation, and catalyst deactivation. A better comparison is a decomposition or uptake Ea measured in MD with the gas preheating question removed, set against 0.6-1.5 eV (dissociation- or diffusion-limited regimes) and against the bcc/fcc C diffusion barriers.

**MD growth rates are 10^2 to 10^4 times faster than experiment, and no Fe ReaxFF study was found that reports an apparent Ea against experiment.**
- Ding, Rosen and Bolton 2005 (Fe300, R = 1 nm, Ding-Bolton-Rosen Fe-C potential) inserted 1 C per 50 ps. They state this is more than four orders of magnitude faster than the upper limit for CCVD experiments. They also give cluster melting points of 1100 K for Fe300 and 950-1000 K with 10-20% C (arXiv:cond-mat/0607797 p. 2; verified-full-text).
- Hedman et al. 2024 (DeepCNT-22 MLFF, Fe55, carbon inserted at the particle center so that feedstock decomposition is bypassed, 0.5-1 C/ns, 1200-1500 K) grew a (6,5) tube at 5730 um/s. That is about 50-1000 times faster than measured rates and 10-100 times slower than earlier MD (arXiv:2302.09542 pp. 3-4; verified-full-text).
- Khalilov, Bogaerts and Neyts 2015 used ReaxFF Ni/C/H (Mueller) with hybrid MD/tfMC on Ni55 with CH4, C2H2 or C6H6 at 1000-2000 K, Bussi thermostat. They report only qualitative agreement with experiment (UAntwerp copy pp. 5-6; verified-full-text).
- Mueller, van Duin and Goddard 2010 ran 100 ps temperature-programmed ramps from 500 to 2500 K on Ni468 and call the result "consistent with available experimental reactivity data". This is a qualitative check, not a rate comparison (abstract-only).
- Searches for ReaxFF studies of C2H4 or C2H2 decomposition on Fe nanoparticles with an apparent Ea returned none (the top results of two OpenAlex queries, 14 and 271 hits, were Ni-based or non-ReaxFF).
- Practical consequence: plan to fit an Arrhenius slope from MD first-event or uptake rates at several temperatures (1000-1400 K) and compare slopes, not absolute rates.
- In situ experimental anchors for the Fe catalyst's phase: Rao et al. 2013 found that Fe catalyst lifetime jumps near 1100 C, which they attribute to the catalyst melting (abstract-only). Ding's simulated Fe-C cluster melting points of 950-1100 K bracket the 1000-1200 K MD window. Phase should therefore be checked in any 1000-1200 K test.

**Blocked from the runner:**
- nature.com PDFs (bot page): Hedman, Khalilov. Alternate copies on arXiv and UAntwerp were read instead.
- pubs.rsc.org PDF of Chen, Davis et al. 2015 (403).
- link.springer.com, Puretzky 2005 landing page (bot page).
- sciencedirect.com author manuscript of Wang/Irle 2014 (403).
- deepblue.lib.umich.edu, Bedewy thesis (403).
- hal.science, Jourdain and Bichara 2013 (two timeouts).
- repository.cam.ac.uk, Glerum 2025 (503).
