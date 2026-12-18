# Gas-phase mechanism candidates for the C2H4/H2 preheater (Run 3)

Which published kinetic mechanism to trust for ethylene pyrolysis in H2 at 600-1000 C, 1 atm and
0.7-4 s, with ppm-level O2/H2O. Checked 2026-12-11 by the API and open-access pass (a helper agent
downloaded and counted every file it could reach; the lead session checked the DETCHEM file and the
counts the run's own `scripts/mechanisms.py` already records). Queries are in [`sources.md`](sources.md)
(section B), citations in [`references.bib`](references.bib) (section E).

Tags: **[file-inspected]** = counted or grepped in the mechanism file itself; **[verified-full-text]** =
read in the paper; **[abstract-only]** = abstract, metadata or a web page only.

**Bottom line.** No candidate has a published comparison against seconds-long, 1 atm flow-reactor
ethylene pyrolysis, and none was built for H2-rich feeds. The only verified near-1-atm ethylene
pyrolysis comparison is NUIGMech (shock tube, milliseconds). The only mechanism built and validated for
carbon CVD from ethylene (Norinaga-Deutschmann) has no oxygen chemistry and no inert gas. So the run has
to validate whichever it uses against the measured data in [`validation_data/`](validation_data/)
before trusting preheater predictions: first Nakashio 1972 (H2-diluted, 900-1100 C, measured T(z)) and
Soler 2024 (3% C2H4 in Ar, 1000-1200 C, about 3 s), then Nessim 2009, Plata 2009, Norinaga 2008.

## Comparison

| Mechanism | Paper, DOI | Species / reactions | O chemistry | Inert | Ethylene-pyrolysis validation | Download (exact file) | License or terms |
|---|---|---|---|---|---|---|---|
| CRECK C1-C3 HT (C1_C3_HT_114_1999, version 2003) | Ranzi et al. 2012, [10.1016/j.pecs.2012.03.004](https://doi.org/10.1016/j.pecs.2012.03.004); Ranzi et al. 2014, [10.1002/kin.20867](https://doi.org/10.1002/kin.20867) | 114 / 1,999 [file-inspected; also in the run's converted cache] | yes | Ar, He, N2 | none found for pyrolysis; C2H4 + M = C2H2 + H2 + M matches the rate Ren et al. 2012 measured behind shock waves [file-inspected; Ren abstract-only]; includes 2 C2H4 = C2H5 + C2H3 and benzene, naphthalene [file-inspected] | `https://raw.githubusercontent.com/CRECKMODELING/Kinetic-Mechanisms/main/Gas-Phase/CoreMechanism_C0-C4/C1_C3_HT_114_1999/kinetics.CHEMKIN.CKI` plus `thermo.CHEMKIN.CKT`, `TOT2003.TRAN` (commit e70c7b7 pinned in `scripts/mechanisms.py`) | no LICENSE file; README "freely available"; site footer "All Rights Reserved" |
| CRECK TOT_HT_SOOT_452_24041 and CVI-CVD (CVICVD_2210) | Pejpichestakul et al. 2019, [10.1016/j.proci.2018.06.104](https://doi.org/10.1016/j.proci.2018.06.104); Serse et al. 2023, [10.1016/j.cartre.2023.100263](https://doi.org/10.1016/j.cartre.2023.100263) | 452 / 24,041 each; the two files differ in 1,535 reaction lines [file-inspected] | yes | Ar, He | Serse 2023 validates carbon deposition from light hydrocarbons; figures not seen [abstract-only] | `.../Gas-Phase/Diesel-Biodiesel/Soot-NOx/TOT_HT_SOOT_452_24041/kinetics.CHEMKIN.CKI`; `.../Heterogeneous-Mechanisms/CVI-CVD/CVICVD_2210.cki` (plus `.CKT`, `.TRAN`, `.surface`) in the same repository | as above; Serse paper CC BY-NC-ND |
| Norinaga-Deutschmann (DETCHEM file, version 1.0, March 2005) | Norinaga and Deutschmann 2007, [10.1021/ie061207p](https://doi.org/10.1021/ie061207p); validation in Norinaga et al. 2008, [10.1002/kin.20302](https://doi.org/10.1002/kin.20302) | file: 230 / 758, elements C and H only [file-inspected]; the 2007 paper's mechanism is 227 / 827 (Pi helper, from the 2008 paper p. 201) | **no** (no O-containing species) | **none** (Ar or He must be added) | its own data: pure C2H4, C2H2, C3H6 at 8 kPa, 1073-1373 K, measured T(z) (2008); 900 C, 2-15 kPa, up to 1.6 s (2007) [verified-full-text for 2008 via the Pi; 2007 abstract-only]; butadiene and vinylacetylene overpredicted 3-4x, large PAHs underpredicted below 1323 K (2008, p. 204-206) | `https://detchem.com/mechanisms/pyrolysis-of-ethylene-acetylene-and-propylene-in-cvd-of-carbon-10-march-2005/download/gm_C2H4_C2H2_C3H6_2005_chemkin.txt` and `.../download/td__C2H4_C2H2_C3H6_2005.txt` (SHA-256 starts 947731dd9158cdae and 8a043785ba1554b8) | no license or terms on the page (Pi helper); file header calls it "a first version that needs further improvements" |
| NUIGMech1.1 HT | Nagaraja et al. 2020, [10.1016/j.combustflame.2020.06.021](https://doi.org/10.1016/j.combustflame.2020.06.021) (CC BY) | 923 / 5,966 [file-inspected] | yes | Ar, He | single-pulse shock tube: 2% C2H4 at 2 bar, 1000-1950 K (Fig. 1); 1% C2H4 at 1 and 2 bar plus Stanford 5 atm data (Fig. 2); millisecond residence; credits a new rate for H abstraction from C2H4 by H [verified-full-text, for NUIGMech1.0] | `https://www.universityofgalway.ie/media/researchcentres/combustionchemistrycentre/files/NUIGMECH_1.1_HT.MECH` plus `NUIGMech1.1.THERM`, `.TRAN` | none in the file; site footer "All Rights Reserved" |
| AramcoMech 3.0 | Zhou et al. 2018, [10.1016/j.combustflame.2018.08.006](https://doi.org/10.1016/j.combustflame.2018.08.006) | 581 / 3,037 [file-inspected] | yes | Ar, He | dashed lines in Nagaraja 2020 Fig. 1 (same shock-tube set); NUIGMech1.0 does better [verified-full-text]; the 346-page C2 validation document has no pyrolysis case [file-inspected] | `https://www.universityofgalway.ie/media/researchcentres/combustionchemistrycentre/files/mechanismdownloads/aramcomech30/AramcoMech3.0.MECH` plus `ARAMCOMECH30.THERM`, `AramcoMech3.0.TRAN` | none in the file; site footer "All Rights Reserved" |
| ABF (1 bar file) | Appel, Bockhorn, Frenklach 2000, [10.1016/S0010-2180(99)00135-2](https://doi.org/10.1016/S0010-2180(99)00135-2) | 101 / 544 [file-inspected] | yes (C1-C2 core from GRI-Mech 1.2) | Ar, N2 (no He) | none; premixed C2 flames only; lacks 2 C2H4 = C2H5 + C2H3 [file-inspected] | `http://combustion.berkeley.edu/soot/mechanisms/abf_files/abf_mech1bar.dat` plus `abf_thermo.dat`, `abf_transport.dat` (HTTPS certificate mismatch; HTTP works) | none stated |
| USC Mech II | web release, May 2007 (no DOI) | 111 / 784 [file-inspected] | yes | Ar only | none (flow-reactor validation is H2 and CO); lacks 2 C2H4 = C2H5 + C2H3 [file-inspected] | `https://ignis.usc.edu:80/Mechanisms/USC-Mech%20II/USC_Mech_ver_II.txt` plus `thermdat.txt`, `trandat.txt` (TLS on port 80, certificate mismatch) | none stated |
| CaltechMech 2.3 | Blanquart et al. 2009, [10.1016/j.combustflame.2008.12.007](https://doi.org/10.1016/j.combustflame.2008.12.007); Narayanaswamy et al. 2010, [10.1016/j.combustflame.2010.07.009](https://doi.org/10.1016/j.combustflame.2010.07.009) | 174 / 1,896 per the web page (not counted: file server timed out) | yes | not checked | shock tube only: Pilla et al. 2011 C2H4 histories at 1392-1870 K and about 3 atm; Hidaka et al. 1999 6% C2H4 in Ar, about 1400-1800 K [web reports, file-inspected] | `http://cvs.theforce.caltech.edu/cgi-bin/viewvc.cgi/CaltechMech/CaltechMech.chmech?view=co` (timed out three times) | none on the page; says the CHEMKIN version "may contain errors" |
| KAUST KM2 | Wang, Raj, Chung 2013, [10.1016/j.combustflame.2013.03.013](https://doi.org/10.1016/j.combustflame.2013.03.013) | not verified (no file found) | presumably | ? | none; premixed and counterflow C2H4 flames [abstract-only] | not located | unknown |
| UCSD (San Diego) 2016-12-14 | web release (no DOI) | 59 / 271 [file-inspected] | yes | Ar, He | none; lacks C4H4, C4H2, benzene and C2H3 + C2H4 = C4H6 + H, so no growth chemistry [file-inspected] | `https://web.eng.ucsd.edu/mae/groups/combustion/sdmech/sandiego20161214/sandiego20161214_mechCK.txt` | "All rights reserved" (UC Regents) |
| GRI-Mech 3.0 | Smith et al., web release | 53 / 325 | yes | Ar | not a pyrolysis mechanism (natural-gas combustion; no C3+ growth) | ships with Cantera (`gri30.yaml`) | not checked here |

The run's `scripts/mechanisms.py` already fetches and hash-checks CRECK C1-C3 HT, ABF and AramcoMech 3.0
into the gitignored cache. None of the files above carries an open license, so none is committed: fetch
at run time and pin the SHA-256 (helper pass, first 16 hex digits: C1_C3_HT kinetics ff072615efdc3837,
TOT_HT_SOOT a6bbec7a30ee3b8b, CVICVD_2210 30680c312ec898a3, abf_mech1bar da2e22261984403a,
USC_Mech_ver_II 1f999b6523cb4a7f, AramcoMech3.0 4c1bbcc0e9b7e5ef, NUIGMECH_1.1_HT d5d941755f5d4863,
San Diego 728aa95e372aa71c; the first, fourth and sixth match `scripts/mechanisms.py`).

## Notes

- **CRECK C1-C3 HT** is the natural base case: O2 + H2 chemistry for the O2-to-water dosing, Ar and He,
  pressure-dependent rates (1,037 PLOG lines), the bimolecular initiation 2 C2H4 = C2H5 + C2H3 that matters
  at 600-800 C, and benzene and naphthalene [file-inspected]. Its weakness is that no ethylene-pyrolysis
  comparison was found; the only CRECK pyrolysis comparison located is for acetylene (Saggese et al.
  2014) [abstract-only]. The CVI-CVD release adds surface deposition if wall carbon matters.
- **Norinaga-Deutschmann** is the only candidate designed for carbon CVD from ethylene and validated on
  ethylene pyrolysis flow-reactor data with a measured temperature profile. The downloadable file is the
  March 2005 version 1.0 (230 species, 758 reactions, C and H only), not exactly the 227-species,
  827-reaction mechanism of the 2007 paper; its header notes that some A factors were adjusted. To use
  it: add Ar or He as an inert, apply it only downstream of complete O2 consumption, and validate at
  1 atm (its own data are at 2-15 kPa). The Nagoya group page links return 404 and the 2007 SI returned
  403 to the runner (helper pass).
- **NUIGMech1.1 HT** supersedes AramcoMech 3.0 for ethylene and is the only candidate with a verified
  near-1-atm ethylene pyrolysis comparison (Nagaraja et al. 2020, open access), but at millisecond times
  and above 1000 K, with no PAH beyond benzene.
- **ABF and USC Mech II** lack the 2 C2H4 initiation step and He; keep them only to bracket the spread.
  **UCSD** cannot form C4 or benzene and should not be used. **GRI-Mech 3.0** is a combustion mechanism
  and is not a candidate.
- **Pyrocarbon CVD mechanisms** from Nancy (608 gas + 275 surface steps) and Bordeaux are for propane at
  2-3 kPa and have no public files [abstract-only].

## Which mechanism the CNT studies used

None of the CNT studies read in full names a gas-phase mechanism: Meshot et al. 2009, Plata et al. 2009
and 2010, Nessim et al. 2011 and 2012, and Lee, Abdulhafez and Bedewy 2019 (preheater residence 10.4 s)
[verified-full-text]. Plata's thesis argues that existing kinetics "cannot" be relied on because they
were built for combustion (p. 130-131) [verified-full-text]. Shibuya et al. 2020 fitted a semi-empirical
kinetic model to gas analysis during C2H4 super-growth, Chen, Sugime and Noda 2026 combined GC with an
unnamed kinetic simulation for C3 feeds, and Lewis et al. 2013 (graphene) used equilibrium only
[abstract-only]. The pyrolytic-carbon CVD literature (Norinaga, Deutschmann, Li; Becker and Hüttinger)
is where detailed ethylene mechanisms meet deposition.

## Data sets each mechanism should be run against (in this repo)

| Data set | Why | File |
|---|---|---|
| Nakashio et al. 1972 | H2-diluted (10-15% C2H4), 900-1100 C, 1 atm, measured T(z), up to 0.9 s; ethane, methane, acetylene | `nakashio1972_*.csv` |
| Soler 2024 (Zaragoza) | 3% C2H4 in Ar, 1000-1200 C, 1 atm, 2.8-3.3 s (our residence time); C2H4, C2H2, CH4 (H2 fails mass balance) | `soler2024_tfm_ethylene_pyrolysis.csv` |
| Nessim 2009 thesis | C2H4/H2/Ar 150/400/200 sccm, 22 mm tube, 710-770 C; ethane, methane, benzene | `nessim2009_thesis_effluent.csv` |
| Plata 2009 thesis | C2H4/H2 70/330 sccm, 4 mm tube, 690-1040 C wall, tens of ms; 14 species (no acetylene) | `plata2009_thesis_effluent.csv` |
| Norinaga et al. 2008 | pure C2H4 at 8 kPa, 1073-1373 K, measured T(z) | `norinaga2008-*-pi.csv` |

Not found open, so not in the repo: Kunugi et al. 1969 (703-854 C, 1 atm; the only set at our low
end), Ruiz et al. 2007 and Sánchez et al. 2012 (Zaragoza, neat C2H4), Towell and Martin 1961 (open on
Deep Blue, which blocks the runner), Hidaka et al. 1999 and Pilla et al. 2011 (shock tubes).

## Not verified

- CaltechMech counts (file server unreachable); the KM2 file (not found anywhere).
- Figures of Serse 2023, Norinaga 2007, Sánchez 2012, Ruiz 2007, Hidaka 1999, Pilla 2011, Blanquart
  2009 and ABF 2000 were not seen.
- Whether the 2005 DETCHEM file reproduces the 2008 validation; that is a calculation for the run.
- The USC Mech II file was fetched over a TLS connection with a certificate mismatch (header as expected).
