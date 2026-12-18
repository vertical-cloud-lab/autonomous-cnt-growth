# Run 8: publisher pages read through the lab Pi (2026-12-11)

**Method.** A headed Google Chrome 158, launched normally with its own profile in `/tmp` and
`--proxy-server` set to the local SOCKS port (no remote debugging port, no Playwright, no CDP), ran on a
virtual display (Xvfb) on the GitHub runner. Its traffic went through an SSH SOCKS tunnel to the lab's
CubXL Pi, which exited on BYU's network (AS6510 Brigham Young University, Utah, US). Chrome was driven
only with `xdotool` (address bar, clicks, find bar) and read from screenshots of the display. Plain
fetch from the runner came first for every page. Times are UTC on 2026-12-11; the session ran from 07:05
to 07:19, after which Chrome, the tunnel and the display were stopped and the profile and screenshots
deleted. Rules kept: no sign-in, no captcha solving, stop on a site at its first challenge, one page at
a time. PDFs open to the runner (Figshare, arXiv, OSTI, eScholarship) were streamed into memory for text
search and never written to disk. Only citations, locations, short quotes and summaries are recorded.

**Bottom line.** Every page that held the wanted full texts challenged the browser, even from BYU's
network: pubs.rsc.org and pubs.acs.org (Cloudflare "Verify you are human"), link.springer.com (text
captcha), Google Scholar (reCAPTCHA), the ResearchGate publication page (slider), Bing and SSRN. None
of the four targets' main texts was read. Other routes recovered:

- Wang 2018's Supporting Information (open on ACS's Figshare) names the force field. The production
  runs used the Shin et al. 2015 set, and a single check run used Zou 2012 C/H/Fe.
- A third-party benchmark (Mun et al. 2021, arXiv:2109.01712) ran the Islam et al. C/H/Fe parameters in
  LAMMPS and tabulates bulk Fe, diamond, Fe-C, Fe3C, Fe-H and C-H-in-Fe values against experiment or
  DFT. These are the best numbers to compare a reproduction with until Islam 2016's own tables are read.
- Abstracts (OpenAlex) for Islam 2016, Wang 2018, Liu 2023 and Lu 2018.

## 1. Islam, Zou, van Duin, Raman, PCCP 18, 761-771 (2016), doi:10.1039/C5CP06108C

**URLs tried**

- https://pubs.rsc.org/en/content/articlelanding/2016/cp/c5cp06108c: plain fetch 403 (Cloudflare "Just
  a moment..."). Through the Pi, Cloudflare's automatic check turned into a "Verify you are human"
  checkbox after about 40 s. **Captcha.** pubs.rsc.org was not opened again, so the Liu 2023 and Lu 2018
  pages were not tried through the Pi either.
- https://www.rsc.org/suppdata/c5/cp/c5cp06108c/c5cp06108c1.pdf (the usual ESI file name) and the
  folder URL, plain fetch: 404 ("404 page not found"). The same name pattern also gave 404 for Liu 2023
  and Lu 2018, so a 404 here does not show that the article has no ESI.
- ResearchGate through the Pi: the search page loaded and lists the article (publication 284175645,
  "Article, Dec 2015", with figure thumbnails); opening it gave "Verification Required" (slider).
  **Captcha.**
- Google Scholar (reCAPTCHA), Bing (first query gave unrelated results, the second a "One last step"
  challenge) and DuckDuckGo (plain fetch, anomaly page): **stopped**.

**(a) ESI and parameter file.** Not determined: the ESI link sits on the captcha-protected article page
and the guessed file name does not exist. A copy of the C/H/Fe file is already in the collection
(`ffield.reax.2016X5.CHFe`; see `ffield_availability.md`).

**(b) Test values.** Islam 2016's own tables were not reached. Third-party values for the same
parameters: Mun, Lee, Dickel, Adibi, Huddleston, Prabhu, Limmer, "A Modified Embedded Atom Method (MEAM)
Interatomic Potential for the Fe-C-H System", arXiv:2109.01712 (2021), https://arxiv.org/abs/2109.01712.
They ran LAMMPS (10 Aug 2019 version, C++ ReaxFF) and state "The FeCH parameters for ReaxFF and BOP1
compared in this work are from the work of Islam et al. 16 and of Zhou et al. 17, respectively." (p. 10).
Point defects use a relaxed 3x3x3 bcc Fe cell and the step-by-step procedures in the boxes on pp. 16 and
19 (for example, dilute heat of solution E_DH = E_int - E_base - E_C); match those references before
comparing. The values below are the printed ReaxFF "Calc." column. The extracted "Diff." columns do not
always equal Calc minus reference, so they are left out.

| Property | Reference (expt. or DFT, as printed) | ReaxFF, Islam et al. parameters | Location (arXiv PDF) |
|---|---|---|---|
| bcc Fe cohesive energy (eV/atom) | 4.29 | 4.345 | Table 4, p. 11 |
| bcc Fe lattice constant (Å) | 2.864 | 2.85 | Table 4, p. 11 |
| bcc Fe atomic volume (Å³) | 11.742 | 11.57 | Table 4, p. 11 |
| bcc Fe B, C11, C12, C44, C' (GPa) | 173.0, 242.2, 138.4, 121.5, 51.9 | 156.3, 239.9, 114.5, 114.5, 62.7 | Table 4, p. 11 |
| fcc Fe cohesive energy (eV/atom), lattice constant (Å), B (GPa) | 4.27, 3.562, 164 | 4.233, 3.622, 92.97 | Table 4, p. 11 |
| Diamond cohesive energy (eV/atom), lattice constant (Å) | 7.346, 3.567 | 7.567, 3.578 | Table 4, p. 11 |
| Diamond B, C11, C12, C44 (GPa) | 443.0, 1076.4, 125.2, 577.4 | 700.0, 1003.6, 548.2, 263.7 | Table 4, p. 11 |
| Dilute heat of solution of C in bcc Fe (eV) | 1.1 | 1.05 | Table 8, p. 16 |
| Fe vacancy formation energy (eV) | 1.79 | 2.52 | Table 8, p. 16 |
| Vacancy-C binding energy (eV); binding distance (a0) | -1; 0.419 | -1.50; 0.33 | Table 8, p. 16 |
| Fe3C a, b, c (Å) | 4.49, 5.03, 6.74 (Materials Project mp-510623) | 4.22, 5.22, 6.98 | Table 9, p. 18 |
| Fe3C volume (Å³, per atom judging by size) | 9.51 | 9.61 | Table 9, p. 18 |
| Fe3C B, G (GPa), Poisson ratio | 223, 81, 0.33 | 161, 90, 0.26 | Table 9, p. 18 |
| Fe3C C11, C22, C33 (GPa) | 393, 347, 325 | 270, 308, 249 | Table 9, p. 18 |
| ε-carbide Fe2.4C a, c (Å) | 4.662, 4.320 (mp-13154) | 4.932, 4.087 | Table 9, p. 18 |
| Dilute heat of solution of H in bcc Fe (eV) | 0.30 | 0.44 | Table 10, p. 19 |
| Vacancy-H binding energy (eV); binding distance (a0) | -0.48; 0.36 | -0.09; 0.36 | Table 10, p. 19 |
| H-vacancy-H binding energy (eV) | -1.20 | -0.19 | Table 10, p. 19 |
| C-H binding in bcc Fe, site 1 (C octahedral, H tetrahedral) (eV) | 0.4054 (DFT) | 0.3319 | unnumbered table, p. 20 |
| C-H binding, RMS error over the 8 sites (eV) | n/a | 0.234 | p. 20 |

Not in that paper for ReaxFF: H or C migration barriers, surface adsorption energies, Fe3C formation
enthalpy. Its Table 5 (p. 12) has alkane atomization energies, but the ReaxFF values are "Adjusted by
increment of heat" and the extracted columns do not line up, so they are omitted here; the text gives a
ReaxFF RMS error of 1.664 eV over the alkane set (p. 12). Elsewhere: in bicrystal tension the ReaxFF
cell formed FCC and fractured at 30 % strain (p. 21), and MEAM ran 6.7 times faster than ReaxFF (p. 23).

A further third-party remark (Morrissey et al., Mol. Simul. 48, 1214 (2022),
doi:10.1080/08927022.2022.2077936; citation context from the Semantic Scholar API, not read in full):
Islam et al. "also observed a significant underprediction of the diffusion coefficient of hydrogen when
developing the CHFe ReaxFF potential."

**(c) How the force field was built** (abstract, via OpenAlex; PubMed 26626108). It starts from Zou
2012 Fe/C/H, which "especially had been trained for surface formation energies, binding energies of small
hydrocarbon radicals on different surfaces of iron and the barrier heights of surface reactions". Then:
"We merged this force field with the latest ReaxFF carbon parameters [...] and used the same training
data set to refit the Fe/C interaction parameters." The carbon set is Srinivasan, van Duin, Ganesh, J.
Phys. Chem. A 119, 571-580 (2015), doi:10.1021/jp510274e (the abstract prints the journal ISSN,
1089-5639, in place of the pages). The abstract's applications are H in α-Fe, Fe3C and ferrite-cementite
interfaces with a vacancy cluster, GCMC nanovoid growth in α-Fe, H diffusion coefficients, a work of
separation that falls as H concentration rises, and H accumulating at the interface in MD. It gives no
numbers.

The same set is used by Izquierdo-Sánchez, Oila, Charles, J. Phys. Mater. 9, 025007 (2026),
doi:10.1088/2515-7639/ae5130 (open access, read through the Pi): "This ternary Fe–C–H potential was
adapted by Islam et al [30] to study hydrogen embrittlement." (Section 1). An in-page search for "lattice
parameter" found nothing, and the sections read show no validation numbers.

## 2a. Wang, Xue, Zhang, J. Phys. Chem. C 122, 10835-10845 (2018), doi:10.1021/acs.jpcc.8b01481

**URLs tried**

- https://pubs.acs.org/doi/10.1021/acs.jpcc.8b01481: plain fetch 403 (Cloudflare). Through the Pi, the
  automatic check became "Verify you are human". **Captcha.**
- Supporting Information on ACS's Figshare: item 6272423, file `jp8b01481_si_001.pdf` (8 pages,
  CC BY-NC 4.0, doi:10.1021/acs.jpcc.8b01481.s001),
  https://acs.figshare.com/articles/journal_contribution/Early_Events_of_the_Carburization_of_Fe_Nanoparticles_in_Ethylene_Pyrolysis_Reactive_Force_Field_Molecular_Dynamics_Simulations/6272423 .
  **Read** (plain fetch, in memory).

**Force field.**

- **Production runs:** they compare the check run "with the results obtained from using the parameter
  by Shin et.al." (SI section S3, p. S6). In the Crossref reference list this is ref. 39: Shin, Kwak,
  Vasenkov, Sengupta, van Duin, "Development of a ReaxFF Reactive Force Field for Fe/Cr/O/S and
  Application to Oxidation of Butane over a Pyrite-Covered Cr2O3 Catalyst", ACS Catal. 5, 7226-7236
  (2015), doi:10.1021/acscatal.5b01766. Miliate et al. 2025 (p. 5, below) note that this set was
  developed starting from Zou 2012's H/C/Fe parameters.
- **Check run:** "we performed a new MD simulation on our system using the ReaxFF parameter developed by
  Zou and van Duin (Top Catal. 2012, 55, 391–401), which is developed for C/H/Fe system." (p. S6). It
  covered only 1500 K at 0.1 g/cm³, for 1.8 ns. The authors "find that they exhibit a similar evolution
  mechanism with two different ReaxFF parameters" (p. S6), with stepwise C2H4 → C2H3 → C2H2 → C2H → C2
  on the surface and C2 in the subsurface (Figures S5 and S6, p. S7).

**Conditions visible in the SI.** Cell density 0.1 g/cm³ at 1500, 2000 and 2500 K with snapshots to
10 ns (Figures S1 and S2, pp. S2-S3); 0.01 g/cm³ at 2500 K to 10 ns (Figure S3, p. S4); species counts
at 2500 K and 0.1 g/cm³ plotted to about 14 ns (Figure S4, p. S5). Table S1 (p. S8), most frequent
primary reactions in the first 2 ns at 2500 K: C2H4 + H → C2H3 + H2 (46 events), C2H2 + C2H3 → C4H5
(24), C2H3 → C2H2 + H (24).

The main text is behind the captcha, so these were not found: particle size and atom count, number of
C2H4 molecules, box size, time step, thermostat and code.

**Main results** (abstract). C2H4 chemisorbs, then dehydrogenates to C2Hx (x = 0-3), and finally "an
amorphous C-rich carbide FeC 3.39 is obtained". Carbide formation runs in four repeating stages:
chemisorption and dehydrogenation; diffusion and polymerization of C2Hx into short C chains on the
surface and in the bulk; chain growth and branching; and cross-linking. Neither the abstract nor the SI
gives rates or activation energies. A 2022 citing paper on oily sludge with iron oxide (Semantic Scholar
context) summarizes the runs at "1500, 2000 and 2500 K" and says the authors "found that the reaction
path showed the similarity, only exhibiting the different reaction rates."

## 2b. Liu, Yuan, Lu, Chen, Song, Yang, Li, Wen, PCCP 25, 4313-4322 (2023), doi:10.1039/D2CP01991D

**URLs tried.** https://pubs.rsc.org/en/content/articlelanding/2023/cp/d2cp01991d gave 403 by plain
fetch. It was not opened through the Pi because pubs.rsc.org had just shown a captcha. The ESI guess
https://www.rsc.org/suppdata/d2/cp/d2cp01991d/d2cp01991d1.pdf gave 404. **Abstract only** (OpenAlex;
PubMed 36688704).

**Abstract.** CH4, C2H6, C2H4 and C2H2 on Fe nanoparticles by reactive MD. Alkanes dehydrogenate while
adsorbed, but olefins and alkynes "undergo bond-breaking while adsorbed"; "The C-H bond is more likely to
break than the C-C bond." Carbon-rich sources carbonize faster; C2H4 and C2H2 give long C chains with
branches and rings; C2 from C2H2 diffuses rapidly into the particle, freeing surface sites. Products are
carbon-rich FeCx with source-dependent Fe/C, and "the Fe(110) surface exhibits the strongest carburizing
ability". No temperatures, sizes, rates or compositions in the abstract.

**Force field: not confirmed.** The ReaxFF-related entries of the Crossref reference list (55 refs) are
[26] van Duin 2001, [27] Islam 2016, [28] Sahputra et al., Phys. Status Solidi B 254, 1600408 (C on and
in Fe(110), with empirical potentials), [29] LAMMPS (Plimpton 1995), [31] Shin 2015, [33] van Duin 2003,
[34] Chenoweth 2008, [35] Zou 2012, [42] Mueller 2010, and [25]/[55] Lu et al., JPCC 122, 27582 (2018),
"Developing ReaxFF to Visit CO Adsorption and Dissociation on Iron Surfaces". [27] sits right after the
ReaxFF method paper and before LAMMPS, where a methods section usually names its parameter set (an
inference from citation order, not a reading). Against that, Miliate et al., Appl. Surf. Sci. 701,
163219 (2025), doi:10.1016/j.apsusc.2025.163219 (open copy
https://escholarship.org/content/qt7sq2g5wb/qt7sq2g5wb.pdf, pp. 5-6) list Wang 2018 [33] and Liu 2023
[34] among uses of the Shin 2015-derived set for "H/C molecules on an Fe particle"; a few words are lost
at the page break in the extracted text, so this is only indicative. Liu 2023's Methods would settle it.

## 3. Zou, van Duin, Sorescu, Top. Catal. 55, 391-401 (2012), doi:10.1007/s11244-012-9796-0

**URLs tried**

- https://link.springer.com/article/10.1007/s11244-012-9796-0: plain fetch returned 200 with a "Client
  Challenge" (JavaScript check). Through the Pi, Springer Nature showed a text captcha ("Enter the
  characters seen in the image below"). **Captcha.**
- https://static-content.springer.com/esm/art%3A10.1007%2Fs11244-012-9796-0/MediaObjects/11244_2012_9796_MOESM1_ESM.pdf
  through the Pi: a Google Cloud Storage "AccessDenied" XML that adds "(or it may not exist)", the same
  answer as from the runner. **Inconclusive**, most likely no file of that name.
- OSTI accepted manuscript https://www.osti.gov/servlets/purl/1081572 (11 pages; plain fetch, in memory).
  It never mentions supplementary or supporting material, a parameter file, or availability on request
  (searched for "supplement", "supporting", "available from/upon/on request", "parameter file" and
  "Electronic").

**Finding.** There is no evidence of Electronic Supplementary Material holding a parameter file. The
paper prints selected parameters only (Tables 1-4; see `zou2012_printed_tables/`).

## 4. Lu, Huo, Guo, Liu, Zhou, Peng, Yang, Li, Wen, PCCP 20, 775-783 (2018), doi:10.1039/C7CP05958B

**URLs tried.** https://pubs.rsc.org/en/content/articlelanding/2018/cp/c7cp05958b gave 403 by plain fetch
and was not opened through the Pi (pubs.rsc.org captcha). The ESI guess
https://www.rsc.org/suppdata/c7/cp/c7cp05958b/c7cp05958b1.pdf gave 404. **Abstract only** (OpenAlex;
PubMed 29177358).

**Abstract.** RPOIC-2017 "inherited some partial parameters in 2012 (ReaxFF-2012) which are suitable for
hydrogen adsorption and dissociation". DFT training data: equations of state of α-Fe, lattice constants
of Fe3C and Fe4C, periodic surfaces with varying C coverage, and C diffusion barriers in bulk α-Fe and on
several surfaces. It claims success in predicting the C diffusion coefficient and barrier, "superior to
that of the traditional MEAM potential".

**ESI contents and the C migration barrier in bcc Fe** (RPOIC-2017 vs DFT): **not reached.** The 15
citation contexts on Semantic Scholar quote no numbers. The group later describes it as one of their
reparametrized "Fe–C [33] and Fe/C/O [34]" ReaxFF sets.

## What would close the gaps

A person opening the RSC and ACS article pages in a normal browser on BYU's network (the Cloudflare
checkbox is one human click, which this session did not attempt) could read Islam 2016's ESI list and
validation tables, Lu 2018's C migration barrier and ESI, and the Methods of Liu 2023 and Wang 2018
(force field, particle size, molecule counts, time step). That needs Sterling's own session.

## Page log

"Plain" = runner, no proxy; "Pi" = Chrome through the Pi tunnel. Times marked "c." are approximate.

| Time (UTC) | Route | URL | Outcome |
|---|---|---|---|
| 07:05:42 | plain | https://pubs.rsc.org/en/content/articlelanding/2016/cp/c5cp06108c | 403 (Cloudflare) |
| 07:05:42 | plain | https://pubs.acs.org/doi/10.1021/acs.jpcc.8b01481 | 403 (Cloudflare) |
| 07:05:42 | plain | https://pubs.rsc.org/en/content/articlelanding/2023/cp/d2cp01991d | 403 (Cloudflare) |
| 07:05:43 | plain | https://link.springer.com/article/10.1007/s11244-012-9796-0 | 200 "Client Challenge" |
| 07:05:43 | plain | https://pubs.rsc.org/en/content/articlelanding/2018/cp/c7cp05958b | 403 (Cloudflare) |
| 07:06 | Pi | tunnel check (organization only) | exits via AS6510 Brigham Young University |
| 07:07:07 | Pi | https://pubs.rsc.org/en/content/articlelanding/2016/cp/c5cp06108c | captcha at 07:07:49 |
| 07:08:38 | Pi | https://pubs.acs.org/doi/10.1021/acs.jpcc.8b01481 | captcha at 07:08:55 |
| c. 07:08 | plain | api.openalex.org works for the five DOIs | abstracts (4 of 5) |
| 07:09:17 | Pi | https://link.springer.com/article/10.1007/s11244-012-9796-0 | captcha (text) |
| 07:09:55 | plain | https://www.rsc.org/suppdata/c5/cp/c5cp06108c/c5cp06108c1.pdf (and folder) | 404 |
| 07:09:59 | plain | https://www.rsc.org/suppdata/c7/cp/c7cp05958b/c7cp05958b1.pdf | 404 |
| 07:10:02 | plain | https://www.rsc.org/suppdata/d2/cp/d2cp01991d/d2cp01991d1.pdf | 404 |
| 07:10:32 | Pi | https://scholar.google.com/scholar?q=... (Islam 2016 title) | captcha (reCAPTCHA) |
| c. 07:10 | plain | api.figshare.com search; https://ndownloader.figshare.com/files/11461463 | Wang 2018 SI read |
| c. 07:11 | plain | api.crossref.org (Wang 2018, Liu 2023 references); api.semanticscholar.org citations | read |
| c. 07:12 | plain | https://arxiv.org/pdf/2109.01712 | read (Tables 4, 8, 9, 10) |
| c. 07:13 | plain | https://arxiv.org/pdf/2510.17151 | cites Islam 2016 only, no ReaxFF values |
| 07:14:00 | Pi | https://www.researchgate.net/search/publication?q=... (Islam 2016 title) | loaded |
| 07:14:25 | Pi | https://www.researchgate.net/publication/284175645_Interactions_of_hydrogen_with_the_iron_and_iron_carbide_interfaces_a_ReaxFF_molecular_dynamics_study | captcha (slider) |
| c. 07:14 | plain | html.duckduckgo.com (4 queries for ESI names) | anomaly page |
| c. 07:15 | plain | https://escholarship.org/content/qt7sq2g5wb/qt7sq2g5wb.pdf | read (pp. 5-6) |
| 07:15:22 | Pi | https://www.bing.com/search?q=%22c5cp06108c%22 | unrelated results |
| 07:15:43 | Pi | https://www.bing.com/search?q=site%3Arsc.org+c5cp06108c | challenge, stopped |
| c. 07:16 | plain | https://www.osti.gov/servlets/purl/1081572 | read (no ESM mention) |
| 07:16:55 | Pi | https://static-content.springer.com/esm/art%3A10.1007%2Fs11244-012-9796-0/MediaObjects/11244_2012_9796_MOESM1_ESM.pdf | AccessDenied |
| 07:16:56 | plain | https://iopscience.iop.org/article/10.1088/2515-7639/ae5130 (and /pdf) | 403 (Cloudflare) |
| 07:17:30 | Pi | https://iopscience.iop.org/article/10.1088/2515-7639/ae5130 | read (open access) |
| 07:18:42 | Pi | https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4868544 | captcha |
| 07:19:11 | - | Chrome closed, tunnel and Xvfb stopped, profile deleted | done |
