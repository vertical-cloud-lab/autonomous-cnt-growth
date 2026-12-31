# Edison tasks: pore structure, the droplet test and run-to-run spreads (issue 122)

**Status (2026-12-31).** Four Edison Scientific literature tasks (`job-futurehouse-paperqa3`, `edison-client` 0.19.0)
were submitted at 22:44 UTC by [`edison/edison_tasks.py`](edison/edison_tasks.py): q1 `5d7acd96-5901-44fa-92df-13a67a76e0b6`,
q2 `5c5bff6c-c916-4c73-addf-59434912d848`, q3 `6182a1d2-c40d-4e27-ba0c-08bf00cbcdcb`, q4 `7cfa81e0-fa56-4511-b5f3-8f49196ce8f2`
([`task-ids.json`](edison/task-ids.json); questions in [`queries.md`](edison/queries.md)). All four had ended `success`
when the script's `wait` step ran at 23:23 UTC ([`wait-log.json`](edison/wait-log.json)); it fetched them with `get_task`
(plain, verbose and with history), scrubbed e-mail addresses, signed URLs and account fields (`redactions.json`), and
wrote each folder's `answer.md`, `references.json`, `trajectory-steps.json` and raw responses
([`fetch-summary.json`](edison/fetch-summary.json)). The raw agent-state dumps and the PaperQA Docs pickles (up to
158 MB) are withheld, as each folder's `withheld.json` records with sha256: they hold verbatim full-text chunks and page
images of copyrighted papers, and the pickles exceed GitHub's 100 MB limit. Re-fetch them by task id. Papers found and
cited: q1 136 and 10, q2 66 and 11, q3 138 and 15, q4 64 and 14. No paper was read for this summary; it compares
Edison's answers with [`droplet-physics.md`](../../../metrology/pore-structure/literature/droplet-physics.md) and
[`spreads-and-sem.md`](../../../metrology/pore-structure/literature/spreads-and-sem.md).

**Tags.** `Edison-only`: Edison's claim, not checked. `matches manual` or `conflicts with manual`: the same paper or
number is in one of the two syntheses (file, section and the manual's own tag named). Figure numbers are Edison's.

## q1: drops on CNT forests ([answer](edison/q1-droplet-on-cnt-forests-5d7acd96-5901-44fa-92df-13a67a76e0b6/answer.md))

What a 0.1 to 5 µL drop does on as-grown and coated forests, and whether drop penetration has given a pore size.

| No. | Finding | Source | Tag |
|---|---|---|---|
| 1 | The one CNT case where a wetting front gave a pore size: water fed from a capillary bridge (not a finite drop) into 48 and 57 µm Al₂O₃-coated forests, radial Darcy fit, effective pitch 77 and 78 nm. Bare forests cracked and densified; 40 ALD cycles left cracks, 80 or more (about 8 nm) stopped both. | Zhao, Jacob, Stone, Hart 2016, doi:10.1021/acs.langmuir.6b03661, Figs. 2 to 4 | matches manual: droplet-physics.md Summary 1 and Q3 (verified-full-text), same pitches and thresholds |
| 2 | Water misleads on as-grown forests: 28 µm forests (4.9 and 13.1 × 10¹⁰ tubes/cm²) gave static angles of 152° and 146° (advancing 150°, receding 104° on the denser), yet on the sparser one the angle fell to about 50° and the water soaked in after about 3 min, a pinhole could start collapse within seconds, and the denser one stayed pinned for over 25 min. Dried spots showed rings and cells. | Zhou et al. 2019, doi:10.1016/j.carbon.2019.06.012, Table 1, Figs. 2 to 5 | conflicts with manual: droplet-physics.md Summary 6 and Q5 say water does not enter as-grown forests at all (from Boncel 2011's 0.74 mm film) |
| 3 | Low-surface-tension liquids enter a bare forest at once: 5 µL hexadecanethiol, acetone and dimethoxyethane read 0° (infiltrated), water 128°. A 5 to 30 nm pPFDA coating on an intact crust kept even dimethoxyethane out; with the crust plasma-opened, hexadecanethiol entered at once and the coated forest did not shrink. | Sojoudi et al. 2017, doi:10.1021/acsami.7b13713, Table 1, Figs. 2 to 5 | matches manual: droplet-physics.md Q2 and Q3 (verified-full-text) for the crust and the 5 to 30 nm coating; the Table 1 angles are new |
| 4 | On a thin porous film the wetted region under the surface ends well outside the visible drop: 3.1 to 15.6 µL silicone-oil drops on 114 to 138 µm nitrocellulose reached final wetted radii of 3.06 to 7.70 mm against largest base radii of 1.74 to 3.39 mm. On porous glass a 100-fold viscosity rise lengthened absorption 94-fold (0.64 to 60 s) while the final radius went only from 3.10 to 3.50 mm. | Starov et al. 2003, doi:10.1016/S0001-8686(03)00039-3, Tables 3 and 4 | matches manual for the model (droplet-physics.md Q1 (iv), read via Chao 2015 and Johnson 2019) and for time linear in viscosity (Boncel 2011, Q5); the tables are Edison-only |
| 5 | A fully wetting reference liquid can calibrate a bed before the test liquid: about 3 µL of silicone oil, then water, gave water's effective contact angle without knowing permeability or pore radius. Uptake grew as about t^0.8, not t^0.5. | Liu et al. 2017, doi:10.1021/acs.langmuir.6b03589, Eqs. 7 to 18, Table 4, Fig. 5 | Edison-only (paper new to both files); the idea matches droplet-physics.md "What this means" item 5 (two liquids per forest type) |
| 6 | Penetration time τ = 1.35 V0^(2/3) µ / (ε² R γ cos θ); times from 0.45 s (8.5 µL water, glass beads, ε 0.42) to 126 s (5.5 µL HPC solution, lactose, ε 0.62); a wrong ε or R spoils the inversion. | Hapgood et al. 2002, doi:10.1006/jcis.2002.8527, Eq. 1, Tables 5 and 9 to 11 | matches manual: droplet-physics.md Q1 (iii) has the same 1.35 form (unverified there, re-derived as 1.37) and the 0.45 to 126 s range (abstract-only) |
| 7 | Wetting then drying densifies: ethanol cut the in-plane area of a 0.5 mm tall, 0.5 cm² forest by 87 % (95 % in smaller pieces); pillar area densification factors were about 5 (300 µm pillars), 15 to 20 (30 and 100 µm) and about 30 after crust removal. | Verploegen et al. 2011, doi:10.1063/1.3584759, Figs. 1 and 2; De Volder et al. 2011, doi:10.1088/0960-1317/21/4/045033, Figs. 5 and 6 | matches manual in direction (droplet-physics.md Q3: evaporation drives densification); papers and numbers Edison-only |
| 8 | No CNT study gives final wetted radius, uptake time and pore size together for 0.1 to 5 µL drops, and none tests a nonvolatile oil on an as-grown or carbon-infiltrated forest. | whole answer | matches manual: droplet-physics.md Q6 and Gaps 3 |

## q2: published spreads ([answer](edison/q2-byu-reproducibility-5c5bff6c-c916-4c73-addf-59434912d848/answer.md))

Run-to-run, plate-to-plate and sample-to-sample spreads for BYU's patterned and infiltrated forests, and others.

| No. | Finding | Source | Tag |
|---|---|---|---|
| 1 | Automated furnace: height CV 15 % and density CV 23 % over 26 identical runs, against 31 % and 63 % in a manual furnace (data of the 280-sample ACS Nano study, doi:10.1021/nn400507y). | Oliver et al. 2013 (RSI), doi:10.1063/1.4826275, Fig. 13 | matches manual: spreads-and-sem.md A.4 (same CVs; n for density differs, see Claims to distrust) |
| 2 | Height 1.25 ± 0.11 mm (CV 8 %, 6 runs) for the steadiest recipe against 0.39 ± 0.27 mm (CV 69 %, 7 runs) for the least steady; 95 forests in all. | Lee, Abdulhafez, Bedewy 2019, doi:10.1021/acs.iecr.9b01725, Table 1, Fig. 4 | Edison-only for this study; already in [`science/literature/bib.csv`](../../../science/literature/bib.csv) as lee2019c (verified-full-text there: vacuum baking cut the height CV sixfold) |
| 3 | TLC development time over 30 mm on plates of one design: 175 and 181 s (Type I), 138, 146 and 140 s (Type II), 165 and 165 s (Type IV); Type III one plate (131 s). Growth-run counts are not stated, and differences between designs are not run-to-run scatter. | Jensen 2012 (BYU dissertation), Table 6.2 | matches manual: spreads-and-sem.md A.3, same times (its "CV 2.4 to 2.9 %" leaves out Type IV's identical pair, 0 %) |
| 4 | Reflectance at 633 nm 0.06 ± 0.01 % as grown and 3.3 ± 0.3 % after 5 min of infiltration (sample SD, n not stated); tube radius 4.1 ± 1.5 nm to 21.5 ± 3 nm (150 to 200 tubes). | Laughlin 2022 (BYU dissertation), Figs. 2.3 and 2.5C | matches manual: spreads-and-sem.md A.2; Edison missed the thesis's three separately grown samples at about 11 % RSD (PDF p. 50 and 52) |
| 5 | Infiltration grew CICNT diameter by over 400 % in 15 min while the static water angle stayed above 145° with no significant dependence on diameter, pattern, substrate or time (3 to 4 spots, 20 or more tubes per condition). | Stevens et al. 2018, doi:10.1063/1.5034471, Figs. 2 and 3 | matches manual in direction: droplet-physics.md Q2, contact angle gives no pore size (Stevens abstract-only there) |
| 6 | Modulus 19.6 ± 14.5, 67.7 ± 22.7 and 168 ± 62.3 MPa after 0, 15 and 30 s of infiltration (CV 74, 34 and 37 %; 15, 25 and 14 electrodes from ten arrays): electrode to electrode, not run to run. | Roberts et al. 2026, doi:10.3389/fnins.2026.1864874, Table 1 | matches manual: spreads-and-sem.md A.4 |
| 7 | The ± on Kanyal's Rf values (0.06 ± 0.001 to 0.90 ± 0.002) belong to six bands on one plate, not six plates; efficiencies 39,900 to 139,000 plates/m. | Kanyal 2014 (BYU dissertation), Table 3.1 | matches manual: spreads-and-sem.md A.3 (same reading); the efficiency range is Edison-only |
| 8 | No run-level SD with a stated n for pore size, porosity, infiltrated mass, wall width or collimator transmission; Hutchison 2010, Moulton 2012, Westover 2022 and Laughlin et al. 2022 were not readable. | whole answer | matches manual: spreads-and-sem.md A.1 and Gaps 1 and 2 |

## q3: measuring porosity and pore size ([answer](edison/q3-pore-size-methods-6182a1d2-c40d-4e27-ba0c-08bf00cbcdcb/answer.md))

How porosity and pore size of as-grown and coated forests have been measured, and whether the methods agree.

| No. | Finding | Source | Tag |
|---|---|---|---|
| 1 | 70 to 152 tubes/µm² counted on Ni- or epoxy-filled FIB faces (87 to 128 nm hexagonal nearest-neighbor distance); coated radius about 10 nm at 1 min to over 20 nm at 6 min, read on fracture faces because FIB-deposited carbon hid diameters; weighed and count-based densities within 15 %. | Noyce et al. 2019, doi:10.1039/c8na00101d, Fig. 3 | matches manual: spreads-and-sem.md A.4 and B.2 (verified-full-text); Edison's void fractions are in Claims to distrust |
| 2 | Impedance porosimetry with a pore-distribution model: mean spacing 77 to 110 nm (σ 40 to 60 nm) at 1 vol % CNT and 9 to 15 nm (σ 4 to 5 nm) at 26 vol %, with larger means and spreads than local SEM. | Mutha et al. 2017, doi:10.1088/1361-6528/aa53aa | Edison-only numbers (spreads-and-sem.md has Mutha 2017 abstract-only, full text blocked); 77 to 110 nm brackets Stein and Wardle 2013's 79.5 ± 7.8 nm at 1 vol % (B.1) |
| 3 | X-ray attenuation in 10 µm slices through forests up to 2 mm tall: the integrated mass matched a microbalance, density changed strongly with height, peak about 9 × 10⁹ tubes/cm² (90 per µm²). | Bedewy et al. 2011, doi:10.1021/nn203144f | Edison-only (the manual cites Bedewy 2009, abstract-only); 90 per µm² falls inside Noyce's range |
| 4 | N₂ sorption and mercury intrusion are bulk and destructive: BET 502 m²/g and BJH 2 to 100 nm (mode about 20 nm) on a mm-tall few-wall forest; mercury modes of 22 to 95 nm on buckypapers, and the pressure can rearrange a soft forest. | Zhao et al. 2012, doi:10.1007/s00339-012-6884-8; Kobashi et al. 2017, doi:10.1186/s11671-017-2384-2 | Edison-only (neither file covers sorption or mercury) |
| 5 | Gaps need a transverse (plan) face; a cleave along the tubes shows height, alignment and coating continuity only. Evidence that broad-ion-beam polishing preserves fragile structure comes from wood, not a forest. | Stein and Wardle 2014, doi:10.1016/j.carbon.2013.12.001; Hatano et al. 2022, doi:10.1038/s41598-022-13122-3 | matches manual: spreads-and-sem.md B.1, B.2 and Gaps 3 |
| 6 | Local thickness, chords, distance-map watershed and Fourier methods give different numbers, and Otsu, local thresholds and watershed can give different porosities: label each distribution by its algorithm. | Mura et al. 2023, doi:10.3390/ma16175808 | matches manual: spreads-and-sem.md B.3 |
| 7 | In one 400 µm forest after 40 min of Si deposition at 530 °C the coated diameter fell from 48 nm near the top to 40 nm near the base. | Song et al. 2011, doi:10.1002/adfm.201001851 | Edison-only (the manual has the dissertation's 14 ± 3 nm Si coating at 40 min) |
| 8 | Capillary flow porometry and gas permeability need a sealed, free-standing membrane (buckypaper: 32 nm mean pore, 783 kPa bubble point), so they do not fit a Si-backed twin. | Dumée et al. 2011, doi:10.3390/ma4030553 | Edison-only |

## q4: wicking rate and pore size ([answer](edison/q4-wicking-pore-size-7cfa81e0-fa56-4511-b5f3-8f49196ce8f2/answer.md))

How D = x²/t depends on geometry and liquid, how well it inverts to a pore size, and what sets a drop's soak-in.

| No. | Finding | Source | Tag |
|---|---|---|---|
| 1 | Darcy front: D = 2kPc/(εµ); for an ideal bundle of straight pores D = γ r_p cos θ / (2µτ), so one rate fixes only r_p cos θ / τ. | Schoelkopf 2002 (thesis), doi:10.24382/4125; Lee 2021 (thesis); Hicks et al. 2012 (report) | matches manual for the Darcy form (droplet-physics.md Q1 (i)); the bundle inversion conflicts with its 1d (Claims to distrust) |
| 2 | The final spot A ≈ V0/(εSH) is set by capacity, not pore radius: 1 µL at ε 0.95 fills 10.5 mm² of a 100 µm layer and 1.05 mm² of a 1 mm one. Alleborn and Raszillier model a finite layer on an impermeable base. | Alleborn, Raszillier 2004, doi:10.1016/j.jcis.2004.08.003 | matches manual: droplet-physics.md 1b (Chao 2015 Eq. 3); the manual's Alleborn entry is a different 2004 paper (Chem. Eng. Sci., metadata only) |
| 3 | In tall pillar arrays side-wall drag makes height matter little; open arrays wick only if cos θ > (1 − φt)/(rs − φt), with θ the intrinsic angle, not the apparent angle of a drop on top. | Ishino et al. 2007, doi:10.1209/0295-5075/79/56005; Natarajan et al. 2020, doi:10.1021/acs.langmuir.0c02737 | matches manual: droplet-physics.md 1d and Q2 (Ishino abstract-only, hemiwicking form unverified there) |
| 4 | Published D spans 0.07 to 169 mm²/s across pillar geometries and liquids; Si nanopillars 0.275 to 7 µm tall gave 0.07 to 0.17 mm²/s with a 39 mPa s liquid. | Natarajan et al. 2020, Table S1; Mai et al. 2012, doi:10.1021/la302262g | Edison-only |
| 5 | Precision: 13 % SD over 37 determinations of a reduced velocity constant on silica TLC plates, put down to plate porosity, solvent vapor and wettability. Pillar model-collapse slopes fall within ±10 % across geometries (about ±20 % in D), which is not repeatability. | Guiochon, Körösi, Siouffi 1980, doi:10.1093/chromsci/18.7.324; Kim, Moon, Kim 2016, doi:10.1017/jfm.2016.386 | Edison-only; the manual found Guiochon 1980 but the PDF was blocked ([`sources-droplet.md`](../../../metrology/pore-structure/literature/sources-droplet.md)); the vapor effect matches droplet-physics.md Q4; spreads-and-sem.md A.3 has a tighter CNT number, 0 to 2.9 % CV in development time (hence D) between BYU plates of one design |
| 6 | Radii inferred from imbibition have differed from independent ones by 2× and, in particulate media, by 10 to 100×, from pore networks and uncertain contact angles. | Schoelkopf 2002; Lee 2021 | matches manual in direction: droplet-physics.md 1c (Boncel 2011's 50 nm against a 310 nm spacing; 12 to 40× between capillary-pressure forms) |
| 7 | Test the exponent before fitting x²/t: a pipette-fed film on square pillars advanced as t^(1/3) by zipping and a drop-fed fringe as t^(1/2); drops on superhydrophilic textures spread as t^(1/4). | Kim et al. 2011, doi:10.1017/jfm.2011.210; Kim et al. 2013, doi:10.1063/1.4821985 | matches manual: droplet-physics.md Q4 (Kim 2011 abstract-only); Kim 2013 Edison-only |

## New to the manual searches

Papers Edison cites whose DOI, or first author and year, appear in neither synthesis, its sources log nor its `.bib`.

| Paper | Task | Why it matters |
|---|---|---|
| Zhou et al. 2019, Carbon 152:474, doi:10.1016/j.carbon.2019.06.012 | q1, q2 | Timed water drops on short as-grown forests: angles, hysteresis, delayed invasion, aggregates after drying |
| Starov et al. 2003, Adv. Colloid Interface Sci. 104:123, doi:10.1016/S0001-8686(03)00039-3 | q1 | The measured base and wetted radii behind the thin-layer model the manual read only second-hand |
| Liu et al. 2017, Langmuir 33:56, doi:10.1021/acs.langmuir.6b03589 | q1 | A published reference-liquid protocol: a template for the two-liquid calibration |
| Verploegen et al. 2011, J. Appl. Phys. 109:094316, doi:10.1063/1.3584759; De Volder et al. 2011, J. Micromech. Microeng. 21:045033, doi:10.1088/0960-1317/21/4/045033; Hill et al. 2009, J. Micromech. Microeng. 19:094015, doi:10.1088/0960-1317/19/9/094015 | q1 | How far wetting and drying shrink forests (87 % area loss with ethanol; factors of 5 to 30 by feature width and crust; about sevenfold for drawn fibers), so the patterned piece and the plain twin will not densify alike; Verploegen also uses SAXS as a non-destructive structure check |
| Bedewy et al. 2011, ACS Nano 5:8974, doi:10.1021/nn203144f | q3 | X-ray mass agreed with a microbalance, and density varies with height, so one weighing is an average |
| Zhao et al. 2012, Appl. Phys. A 108:351, doi:10.1007/s00339-012-6884-8; Kobashi et al. 2017, Nanoscale Res. Lett., doi:10.1186/s11671-017-2384-2 | q3 | The only N₂ sorption and mercury numbers on CNT forests or papers in either search |
| Stein and Wardle 2014, Carbon 68:807, doi:10.1016/j.carbon.2013.12.001 | q3 | Weighing-based matrix porosity (61 ± 5 %) of a carbon-matrix forest composite |
| Hatano et al. 2022, doi:10.1038/s41598-022-13122-3; Mura et al. 2023, doi:10.3390/ma16175808; Dumée et al. 2011, doi:10.3390/ma4030553; Castellano et al. 2020, doi:10.1016/j.carbon.2019.10.012; Berenguer-Murcia et al. 2009, doi:10.1007/s10853-009-3629-y; Santos et al. 2021, arXiv:2107.12792; Kurttepeli 2015 (thesis) | q3 | Method examples: broad-ion-beam preservation (wood) and a FIB tomography review (non-CNT support for the B.2 choices), porometry, gas flow, ellipsometric porosimetry and SAXS; none on a Si-backed forest |
| Alleborn and Raszillier 2004, J. Colloid Interface Sci. 280:449, doi:10.1016/j.jcis.2004.08.003 | q4 | A drop on a finite porous layer over an impermeable base: the geometry of a forest on Si |
| Guiochon, Körösi and Siouffi 1980, J. Chromatogr. Sci. 18:324, doi:10.1093/chromsci/18.7.324 | q4 | A repeatability figure for a wicking constant on conventional TLC (13 % SD), beside the 0 to 2.9 % development-time CV between BYU CNT plates in spreads-and-sem.md A.3 |
| Natarajan et al. 2020, Langmuir 37:188, doi:10.1021/acs.langmuir.0c02737; Kim, Moon and Kim 2016, doi:10.1017/jfm.2016.386; Kim et al. 2013, Phys. Fluids 25:092110, doi:10.1063/1.4821985; Schoelkopf 2002 (thesis, doi:10.24382/4125), Lee 2021 (thesis), Hicks et al. 2012 (report) | q4 | Hemiwicking models, a compiled table of D and drop spreading laws on superhydrophilic textures; the theses and report are the secondary sources for the inversion-error claim |
| Mai et al. 2012, doi:10.1021/la302262g; Zhang, Wang and Adera 2023, doi:10.1063/5.0158385; Aslannejad et al. 2021, doi:10.1016/j.porgcoat.2020.106054 | q4 | Nanopillar wicking (the scale nearest a forest), a hemiwicking predictor (errors under 20 %), drop imbibition into a thin coating |
| Lee, Abdulhafez and Bedewy 2019, Ind. Eng. Chem. Res. 58:11999, doi:10.1021/acs.iecr.9b01725 | q2 | Height CV by recipe; new to these two files but already in `science/literature/bib.csv` |

**Read first** (full text, before any of these numbers enters a requirement):

1. Zhou et al. 2019: drop volume, forest density, whether any alkane or oil was tried, and how invasion time scales.
2. Starov et al. 2003: Tables 3 and 4 and the separate horizontal-wicking measurement of k·Pc.
3. Liu et al. 2017: the reference-liquid equations (Eqs. 7 to 18) as the protocol for hexadecane plus a second liquid.
4. Alleborn and Raszillier 2004 (J. Colloid Interface Sci.): whether, on a finite layer, time separates k·Pc from εh.
5. Guiochon et al. 1980: what the 37 determinations span before 13 % is used as a precision benchmark. Also retry
   Mutha et al. 2017 (blocked for the manual), the only bulk-against-image spacing check on forests besides Noyce's.

**Manual papers Edison missed.** No task found Boncel et al. 2011 (the only drop-disappearance series on an as-grown
forest), Chao et al. 2015, Yoshimoto et al. 2019, Natarajan et al. 2015, Hajilounezhad et al. 2021 or Kemper 2025;
Chakrapani 2004 and Futaba 2006 are named but were not retrieved. Edison supplements the manual searches.

## Claims to distrust

1. **Zhao 2016 as "droplet-driven"** (q2 table and its `files/` copy): the water came from a capillary bridge, as q1
   and droplet-physics.md (verified-full-text) say, so the 77 to 78 nm pitch is not a finite-drop result.
2. **Pore radius from the ideal-bundle inversion** (q4, r_p = 2µτD/(γ cos θ)): for sideways flow across sparse aligned
   tubes droplet-physics.md 1d derives D ≈ (γa/2µ)(ln(1/εs) − 1.476), so the rate mostly reports the tube radius a and
   only logarithmically the spacing. On an as-grown twin the bundle formula would return a number closer to a tube
   radius than to a gap. Conflicts with manual (its own derivation, untested). Edison's "one to two orders of
   magnitude" error for such inversions rests on two theses and a report, not on CNT data.
3. **Noyce's void fraction "92 % to 8 % over 0 to 18 min"** (q3): 8 % solid does not fit as-grown forests (Noyce's
   counts give 0.4 to 0.7 % solid, spreads-and-sem.md B.1; Kemper's 48 kg/m³ is about 2 %). Check Noyce Fig. 3 for
   which infiltration time the 92 % belongs to.
4. **Oliver Robofurnace n** (q2): Edison gives 26 runs for both CVs; the repo's full-text transcription
   ([`run_to_run_variation.csv`](../../../simulation/validation-data/growth/run_to_run_variation.csv), Fig. 13b) has
   n = 29 for density and notes that the inset means look swapped against the histograms.
5. **Kim 2016's ±10 %** (q4) is the scatter of a fitted collapse slope, neither precision nor accuracy; Krishnan et al.
   2019 (droplet-physics.md Q4) found Kim et al.'s velocity scale nearly 5 times the observed value.
6. **t ≈ 12µa³/(γf²h²)** (q4) is Edison's own algebra (Kim 2013's empirical t^(1/4) footprint law for superhydrophilic
   micropillars plus a volume balance), not a published or CNT result, and it has no pore-radius term.
7. **Guiochon's 13 % SD** (q4): Edison does not say whether the 37 determinations are one solvent on many plates or
   many solvents reduced to one constant, so it is not yet a same-recipe plate-to-plate number.
8. **BJH mode near 20 nm as the intertube distance** (q3, Zhao 2012): BJH's range ends near 100 nm, where BYU's 80 to
   107 nm gaps sit (spreads-and-sem.md B.1, from Noyce 2019), and N₂ also condenses in bundle interstices and tube
   interiors. Do not carry it over.
9. **Where Jensen's Table 6.2 is published** (q2): Edison found no journal paper containing the eight plate times;
   spreads-and-sem.md A.3 says "published as Jensen et al. 2013" (abstract-only there). Cite the dissertation until
   the paper is checked. Edison also flags its own recipe count for Lee 2019 (11 in the abstract, 13 table rows).
