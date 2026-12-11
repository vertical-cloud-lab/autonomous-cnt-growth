# Literature for the power, heat and utilities budget (run 5)

Manual search, 2026-12-11, scholarly APIs (OpenAlex, Semantic Scholar, Crossref, arXiv, OSTI) plus web
search for agency reports and datasheets. Every query is in [`search-log.csv`](search-log.csv). Copyrighted
PDFs were kept only in `/tmp`. Tags: **full text** means the number was read in the document itself;
**abstract only** or **secondhand** means it was not, and nothing important should rest on it alone.
"Derived" lines are our own arithmetic, not the source's.

Semantic Scholar returned HTTP 429 (rate limit) for most queries in this run; OpenAlex, Crossref and
OSTI worked. Blocked to the runner (recorded as BLOCKED in the log): Wiley `pdfdirect` (403),
eScholarship (403 / empty challenge), the WHOI archive (captcha redirect), DukeSpace (bot check),
some OSTI and NREL PDFs (403 or timeout).

## Most useful numbers (details, pages and quotes in the sections below)

| Topic | Number | Source (access) |
|---|---|---|
| 1 CNT CVD energy | Electricity for CVD SWNT synthesis alone: 276 to 916 GJ/kg. "infrastructure … (environmental conditioning etc)" comes on top. | Gutowski et al. 2010, doi:10.1109/ISSST.2010.5507687 (full text) |
| 1 | Heating the reactant gases is "the most energetically expensive component of CVD synthesis" | Plata et al. 2009, doi:10.1021/es901626p (abstract) |
| 1 | On-substrate (forest) CVD: 28.55 kg CO2e/g, against 0.48 for fluidized bed | Teah et al. 2020, doi:10.1021/acssuschemeng.9b04542 (abstract) |
| 2 Exhaust | Fan power 0.3, 0.6, 0.9 W/cfm (better, good, standard) on the supply + exhaust normalization; observed range 0.3 to 1.9 | Mathew 2007, doi:10.2172/919399 (full text) |
| 2 | Per exhausted cfm with matched supply: 0.6, 1.2, 2.0 W/cfm; "Roughly half" of lab electricity goes to ventilation fans | PG&E 2011 sourcebook (full text) |
| 2 | One 6 ft hood costs $4,200 to $8,200 per year | Mills & Sartor 2005, doi:10.1016/j.energy.2004.11.008 (abstract; LBNL-55400 record) |
| 2 | Provo, 100 % outside air (derived): about $1.9 to $4.4 per cfm per year (central $2.7), or about $2,000 per year for 750 cfm. Fuel 40 to 55 kWh plus 7.5 to 22 kWh of electricity per cfm per year | Section 2.8 (our arithmetic) |
| 3 Furnace | Holding power at 1100 C, ends insulated: MTF 12/25/250 0.2 of 0.7 kW; MTF 12/38/250 0.2 of 1.0 kW; TZF 12/38/400 0.3 of 1.3 kW. For the OTF-1200X-S (derived): 0.25 to 0.5 kW, 6 to 12 kWh per day | Carbolite 1999 brochure; Carbolite Gero catalog p. 53 (full text) |
| 3 | Open-ended tube furnace held at 750 C, measured with a wattmeter: 0.95 kW | NBS Report 10170, doi:10.6028/NBS.RPT.10170 (full text) |
| 4 Heater in H2 | Ar to Ar/H2 at 1 atm: about 15 % more power; He/H2 about 25 % (read off a plot; no vacuum baseline) | Hart 2006 MIT thesis, hdl:1721.1/38257 (full text) |
| 4 | k(H2) is about 10 times k(Ar) from 300 to 1000 K (0.384 vs 0.0375 W/m·K at 800 K). Our 1 in. heater (derived): about 1.5 to 2 times the vacuum power in H2-rich gas | NIST WebBook (data); section 4.2 |
| 5 UPS | Aging 1.25 (end of life at 80 %); temperature factor 1.00 at 25 C, 1.04 at 21 C; design margin 1.10 to 1.15 | TSEWG TP-4 2008, citing IEEE 485 (full text) |
| 5 | 12 V 7.2 Ah VRLA to 1.67 V per cell: 172 W or 3.7 Ah (52 %) for 15 min; 58 W or 4.95 Ah (69 %) for 1 h | CSB GP1272F2 datasheet (full text) |
| 6 Plug loads | ASHRAE lab heat gains 5 to 25 W/ft2 (54 to 269 W/m2). Designers assume 10 to 12 W/ft2; measured 15-minute peaks are 3.75 to 6 W/ft2. Building peak demand never above 15 W/gsf | Frenze et al. 2005, LBNL-60604 (full text) |
| 7 Weather | Provo BYU: 4,968 heating and 1,205 cooling degree days (base 65 F). 99.6 % heating 5 F; 0.4 % cooling 95 F with 63 F mean coincident wet-bulb. Station pressure 25.5 in. Hg | NOAA NCEI normals and Engineering Weather Data (data) |

## 1. Energy use of CVD CNT synthesis and CNT forest growth

**What the literature supports.** Per gram, CVD CNTs are among the most energy-intensive materials
known (hundreds of GJ of electricity per kg at lab or pilot scale), the figure spans about three orders
of magnitude between studies, and the published numbers cover synthesis only: building services
("environmental conditioning") and utility losses come on top. Plata et al. single out heating the
reactant gases as the most energy-expensive step of the CVD process. **No source found here measures
how a lab CVD run's energy divides among furnace, gases, vacuum and ventilation, or states that
ventilation dominates for CNT growth specifically.** The "ventilation dominates" argument rests on the
general lab-building literature in topic 2 (PG&E 2011; Mills & Sartor 2005; LBNL 2017).

### 1.1 Gutowski, Liow & Sekulic 2010 (full text)
- Gutowski, T.G., Liow, J.Y.H., Sekulic, D.P. (2010). Minimum exergy requirements for the manufacturing
  of carbon nanotubes. *2010 IEEE International Symposium on Sustainable Systems and Technology (ISSST)*,
  Washington, DC, pp. 1-6. DOI [10.1109/ISSST.2010.5507687](https://doi.org/10.1109/ISSST.2010.5507687).
- Full text: **yes**, MIT Open Access Articles (final published version),
  <http://hdl.handle.net/1721.1/61332>.
- Numbers (Table 1, p. 1, "electrical energy per mass for the production synthesis process"):
  CVD/SWNT from CH4: 915.8 GJ/kg (Isaacs et al. 2006) and 276 GJ/kg (Healy et al. 2008); HiPco/SWNT
  5.8 to 465.8 GJ/kg; arc/SWNT 83.7 to 458.7 GJ/kg; CVD carbon nanofiber 0.76 to 3.1 GJ/kg (Khanna et
  al. 2008). Footnote 2: "Electricity for synthesis reaction only, does not include loss at utility."
- p. 1: estimates show "considerable variation in energy estimates (as much as 3 orders of magnitude)".
- p. 4: "additional energy required for infrastructure needs to be added (environmental conditioning
  etc), and 5) losses at the electric utility". Embodied energy "in the region of 0.1- 1.0 TJ/kg".
- p. 4 (worked example): "36GJ of electricity per kilogram or 36MJ/g. This is equal to 10 kWh/g."
- Applies: per-gram energy figures for CNTs are synthesis-only and leave out HVAC and ventilation. A
  budget for a lab instrument should report kWh per run and per day, with building services listed
  as a separate line.

### 1.2 Plata, Hart, Reddy & Gschwend 2009 (abstract only)
- Plata, D.L., Hart, A.J., Reddy, C.M., Gschwend, P.M. (2009). Early evaluation of potential
  environmental impacts of carbon nanotube synthesis by chemical vapor deposition. *Environ. Sci.
  Technol.* 43(21), 8367-8373. DOI [10.1021/es901626p](https://doi.org/10.1021/es901626p).
- Full text: **no** (closed access; the open copy in Plata's 2009 MIT/WHOI thesis,
  doi:10.1575/1912/2970, redirected to a captcha: BLOCKED). Abstract from OpenAlex/PubMed 19924971.
- Abstract: thermal pretreatment of ethene/H2 formed "over 45 side-products"; methane "up to 1.7%";
  benzene and 1,3-butadiene "up to 36000 ppmv". On energy: delivering intermediates without thermal
  treatment "would eliminate the most energetically expensive component of CVD synthesis (heating
  reactant gases)".
- Applies: the closest published precedent for our gas-preheat furnace (decoupled ethylene/H2
  preheating ahead of a cold substrate). It supports treating the preheat furnace as the largest
  process-energy line, and it sets the effluent (VOC, PAH, CH4) that the exhaust has to carry. The
  per-run kWh is not in the abstract.

### 1.3 Kushnir & Sandén 2008 (abstract only)
- Kushnir, D., Sandén, B.A. (2008). Energy requirements of carbon nanoparticle production. *J. Ind.
  Ecol.* 12(3), 360-375. DOI [10.1111/j.1530-9290.2008.00057.x](https://doi.org/10.1111/j.1530-9290.2008.00057.x).
- Full text: **no** (Wiley pdfdirect 403, BLOCKED; Chalmers record
  <https://research.chalmers.se/en/publication/86680> has the abstract only).
- Abstract: covers fluidized-bed and floating-catalyst CVD, CO disproportionation, pyrolysis, laser,
  arc and solar furnace routes; carbon nanoparticles are "on the order of 2 to 100 times more
  energy-intensive than aluminum, even with idealized production models".
- Secondhand (Gutowski 2010, Table 1): HiPco 5.8 GJ/kg from this paper.
- Applies: an order-of-magnitude anchor for the proposal's "energy intensity" context only.

### 1.4 Healy, Dahlben & Isaacs 2008 (secondhand)
- Healy, M.L., Dahlben, L.J., Isaacs, J.A. (2008). Environmental assessment of single-walled carbon
  nanotube processes. *J. Ind. Ecol.* 12(3), 376-393. DOI
  [10.1111/j.1530-9290.2008.00058.x](https://doi.org/10.1111/j.1530-9290.2008.00058.x).
- Full text: **no** (closed; no OA copy listed in OpenAlex; no abstract in OpenAlex or Semantic
  Scholar).
- Secondhand via Gutowski 2010: CVD/SWNT 276 GJ/kg of electricity (Table 1); energy is "< 1%" of
  manufacturing cost (p. 4). Companion paper: Isaacs, Tanwani, Healy, Dahlben (2010), Economic
  assessment of single-walled carbon nanotube processes, *J. Nanopart. Res.* 12, 551-562, DOI
  [10.1007/s11051-009-9673-3](https://doi.org/10.1007/s11051-009-9673-3) (not read).
- Applies: background only.

### 1.5 Teah et al. 2020, on-substrate (forest) vs. fluidized-bed CVD (abstract only)
- Teah, H.Y., Sato, T., Namiki, K., Asaka, M., Feng, K., Noda, S. (2020). Life cycle greenhouse gas
  emissions of long and pure carbon nanotubes synthesized via on-substrate and fluidized-bed chemical
  vapor deposition. *ACS Sustainable Chem. Eng.* 8(4), 1730-1740. DOI
  [10.1021/acssuschemeng.9b04542](https://doi.org/10.1021/acssuschemeng.9b04542).
- Full text: **no** (closed). Abstract (OpenAlex): emissions "ranged from 28.55 (on-substrate) to 0.48
  (fluidized-bed) kg CO2e/g CNTs", based on "years-long experiments" in the Noda group; carrier/purge
  gas (Ar vs N2) and catalyst deposition (sputtering vs CVD) were varied.
- Applies: the only LCA found for on-substrate (forest) CVD. On-substrate growth is about 60 times
  more GHG-intensive per gram than fluidized-bed growth, so forest growth is dominated by fixed
  per-run overheads (heating, gas, purge), not by the mass grown. Reading the full text for the
  kWh-per-batch breakdown is worth doing through the BYU network.
- Related, same group: Teah, H.Y., Zhang, Q., Yasui, K., Noda, S. (2024). Life cycle assessment of
  lithium-sulfur batteries with carbon nanotube hosts: insights from lab experiments. *Sustain. Prod.
  Consum.* 48, 280-288. DOI [10.1016/j.spc.2024.05.022](https://doi.org/10.1016/j.spc.2024.05.022)
  (open access per OpenAlex; not read).

### 1.6 Visentin et al. 2026, lab-scale CVD (MOCVD) LCA (abstract only)
- Visentin, F., Battiston, S., Fiameni, S., Galenda, A., El Habra, N., Deambrosis, S.M., Losurdo, M.,
  Armelao, L. (2026). Enhancing sustainability in materials synthesis: a life cycle assessment of metal
  organic chemical vapor deposition. *J. Clean. Prod.* 557, 148222. DOI
  [10.1016/j.jclepro.2026.148222](https://doi.org/10.1016/j.jclepro.2026.148222).
- Full text: **no** (the Padova repository copy timed out from the runner; the publisher page is a
  redirect). Abstract: "heating, evacuation, and cleaning were revealed to contribute most
  significantly to the overall environmental impact (78.9%)"; the precursor step "contributed less
  than 1.2%".
- Applies: lab-scale CVD footprints are dominated by utilities (heating, pumping, purge gas), not by
  chemistry. This matches how our budget is structured.

### 1.7 Searched, not used
- Gavankar, Suh & Keller (2015), The role of scale and technology maturity in life cycle assessment
  of emerging technologies: a case study on carbon nanotubes, *J. Ind. Ecol.* 19(1), 51-60, DOI
  [10.1111/jiec.12175](https://doi.org/10.1111/jiec.12175). Lab- vs. industrial-scale MWCNT CVD would be
  directly useful, but Wiley and eScholarship were both BLOCKED and OpenAlex has no abstract.
- Gutowski et al. (2009), Thermodynamic analysis of resources used in manufacturing processes,
  *Environ. Sci. Technol.* 43, 1584-1590, DOI [10.1021/es8016655](https://doi.org/10.1021/es8016655):
  closed, not read.
- Temizel-Sekeryan, Wu & Hicks (2021), *Int. J. LCA*, DOI
  [10.1007/s11367-020-01862-1](https://doi.org/10.1007/s11367-020-01862-1): closed, not read.

## 2. Laboratory exhaust and fume hood energy

**What the literature supports.** In labs, ventilation drives energy use: "roughly half" of lab
electricity goes to fans (PG&E 2011), and labs use 3 to 5 times the energy of offices (LBNL 2017). For
fan power per cfm, use the Labs21 benchmark of 0.6 W/cfm ("good") on the supply + exhaust normalized
basis (0.3 better, 0.9 standard; observed range 0.3 to 1.9). Per cfm of exhausted air with matched
100 % outside-air supply, the PG&E table gives 0.6 (better), 1.2 (good) and 2 W/cfm (standard).
Mills & Sartor put a standard 6 ft hood at $4,200 to $8,200 per year. Rules of thumb run $3.50 to $5
(and up to about $7) per cfm per year, but those come from mild or coastal climates and gray
literature. For Provo, use the derived first-principles estimate in 2.8 instead.

### 2.1 Mills & Sartor 2005 (abstract and LBNL report record; full text not read)
- Mills, E., Sartor, D. (2005). Energy use and savings potential for laboratory fume hoods. *Energy*
  30(10), 1859-1864. DOI [10.1016/j.energy.2004.11.008](https://doi.org/10.1016/j.energy.2004.11.008).
  LBNL report version: LBNL-55400 (2004), OSTI record <https://www.osti.gov/biblio/862161> (no full
  text on OSTI: the purl returns 404).
- Full text: **no** (Elsevier closed; the Semantic Scholar abstract is elided by the publisher). Abstract
  read on RePEc <https://ideas.repec.org/a/eee/energy/v30y2005i10p1859-1864.html>: each hood
  consumes "more energy than three homes in an average U.S. climate"; new designs "reduce energy use by
  75%"; US savings potential "$1.5 billion annually".
- LBNL-55400 abstract (OSTI record): "per-hood energy costs range from $4,200 for moderate climates such
  as Seattle, USA to $8,200/year for extreme cooling climates such as Singapore"; US stock about
  750,000 hoods; "approximately $3.8billion, with a corresponding peak electrical demand of 5,000
  megawatts". (A later LBNL version, per the LBNL publications page, gives $4,600 for Los Angeles to
  $9,300 for Singapore and $4.2 billion: secondhand from a search snippet, not opened.)
- Derived: if the hood draws about 900 cfm (a typical 6 ft hood with an 18 in. sash stop, Mathew 2007,
  p. 5), $4,200 to $8,200 per year is about $4.7 to $9.1 per cfm per year. Mills & Sartor's own airflow
  assumption is not in the abstract, so this conversion is unverified.
- Applies: the standard citation that one exhausted hood costs thousands of dollars a year. Our
  750 cfm is a little less than one 6 ft hood running continuously.

### 2.2 Mathew 2007, Labs21 Metrics and Benchmarks (full text)
- Mathew, P. (2007). *Laboratories for the 21st Century: Metrics and Benchmarks for Energy Efficiency
  in Laboratories*. US EPA and US DOE FEMP, prepared at LBNL, October 2007. DOI
  [10.2172/919399](https://doi.org/10.2172/919399), <https://www.osti.gov/servlets/purl/919399>.
- Full text: **yes** (OSTI).
- Table of benchmarks (p. 10): "V4 Overall Airflow Efficiency (sup&exh W/ sup&exh cfm)": Standard 0.9,
  Good 0.6, Better 0.3 W/cfm; V5 total system pressure drop 9.7, 6.2, 3.2 in. w.g.; V2 6 ACH occupied
  and 4 ACH unoccupied for "Better".
- p. 5: "There is a wide range of efficiencies, from 0.3 W/cfm to 1.9 W/cfm."
- p. 5: "A typical 6-ft fume hood with an 18” sash-stop operates at about 900 cfm." The minimum is
  "about 300 cfm" (NFPA 45, 25 cfm/ft2 of work surface).
- p. 4: "Values higher than 6 ACH (when occupied) and 4 ACH (unoccupied) should be explicitly
  justified".
- Applies: the fan-power benchmark. Note the normalization: total supply plus exhaust fan W divided by
  total supply plus exhaust cfm. For 100 % outside air (supply = exhaust), the fan power per cfm
  *exhausted* is twice the metric: 750 cfm × 2 × 0.6 W/cfm = 0.90 kW (good), 1.35 kW (standard),
  0.45 kW (better).

### 2.3 Mathew, Greenberg & Sartor 2009, Self-benchmarking Guide (full text)
- Mathew, P., Greenberg, S., Sartor, D. (2009). *Self-benchmarking Guide for Laboratory Buildings:
  Metrics, Benchmarks, Actions*. LBNL. DOI [10.2172/983250](https://doi.org/10.2172/983250),
  <https://www.osti.gov/servlets/purl/983250>.
- Full text: **yes** (OSTI). Most benchmark values are in figures (images), not extractable text.
- p. 2: "0.6 W/cfm may be considered “good practice” for ventilation airflow efficiency."
- p. 14 (V4): "the total fan power required per unit of airflow"; "Airflow efficiency is typically
  the most significant way to influence overall lab efficiency." (p. 15)
- Applies: confirms 0.6 W/cfm as "good practice" and defines the plug-load metrics used in topic 6.

### 2.4 PG&E 2011, High Performance Laboratories sourcebook (full text)
- Pacific Gas and Electric Company (2011). *High Performance Laboratories: A Design Guidelines
  Sourcebook* (Laboratory Design Guidelines), January 2011.
  <https://PGE.com/assets/pge/docs/save-energy-and-money/rebate-and-incentives/Labs_BestPractices.pdf>.
- Full text: **yes**.
- Part 1, p. 7 of the PDF: "Roughly half of the electrical use in a laboratory can be attributed to fan
  power for ventilation"; labs are "frequently designed and operated to support 6 – 10 ACH".
- Part 2 table (printed p. 26): total supply plus exhaust pressure drop 10.32, 6.15 and 3.3 in. w.g.
  (Standard, Good, Better) gives "Approximate fan power requirement (W/cfm)" of 2, 1.2 and 0.6,
  assuming "0.62 fan system efficiency (70% efficient fan, 90% efficient motor, 98% efficient drive)".
  This is per cfm of lab airflow, because the supply and exhaust pressure drops are summed.
- Part 2: "a 25% reduction in airflow results in about a 58% reduction in the fan power required."
- Applies: per cfm of exhaust with matched 100 % OA supply, 0.6 to 2 W/cfm, so 750 cfm takes 0.45 to
  1.5 kW of building fan power, all day, every day. This agrees with 2.2 once the normalization is
  accounted for.

### 2.5 Shehabi et al. 2017, Characterizing the Laboratory Market (full text)
- Shehabi, A., Ganeshalingam, M., DeMates, L., Mathew, P., Sartor, D. (2017). *Characterizing the
  Laboratory Market*. LBNL-1007254. <https://www.osti.gov/servlets/purl/1350977>.
- Full text: **yes** (OSTI).
- p. 1: "Laboratories are estimated to be 3-5 times more energy intensive than typical office
  buildings", which it attributes to "ventilation requirements, the research instruments used".
- p. 9 (CBECS analysis): no significant difference in ventilation energy intensity between lab and
  non-lab buildings, "despite the necessity of energy-intense fume hood ventilation systems".
- Applies: context for the proposal. Note the caveat that the CBECS sample does not show the
  ventilation gap.

### 2.6 Rules of thumb in dollars per cfm per year (gray literature)
- Brase, W.C., Gudorf, M. (2012). *Safely Cut Your Laboratory Energy Usage in Half*. Labs21 2012 Annual
  Conference pre-conference training, UC Irvine.
  <https://ehs.uci.edu/energy/_docs/SafelyCutYourLaboratoryEnergyUseinHalf.pdf>. Full text **yes**.
  Slide p. 182: "The HVAC savings of 1 CFM/ft2 at $4-5 per CFM" (UC Irvine, a mild climate).
- Tufts University (2004). *Fume Hood Study: Tufts University. Available Fume Hood Technologies and
  University Survey*. <https://sustainability.tufts.edu/wp-content/uploads/FumeHoodPaper.pdf>. Full
  text **yes** (student/staff report; cites industry representatives). p. 18: "$6.68 per CFM/yr" (one
  vendor representative, northeast US); "$3.50 is a commonly used by industrial rate"; climate
  adjustment "can raise that figure to $5 per CFM/yr".
- University of Minnesota Duluth (2011), *The Energy Consumption of Fume Hoods at the University of
  Minnesota-Duluth* (student report), <https://conservancy.umn.edu/server/api/core/bitstreams/bbadc66b-f50f-4c35-abcc-d88bde024337/content>.
  Full text **yes**. p. 3-4: one hood "can use 3.5 times more energy than a house" (citing Harvard
  Medical School "Shut the Sash", 2011); "Each hood uses approximately 34,871 kWh/year". Weak source;
  this is where the "3.5 times a house" figure comes from, which is not Mills & Sartor's wording.
- Labconco (fume hood manufacturer) gives $4 to $12 per cfm per year ($7 average, 6,240 h/yr):
  **secondhand** from a search-engine summary, page not opened.
- Applies: a sanity range of $3.50 to $7 per cfm per year for the proposal text. The Provo figure in
  2.8 should be the one used in the budget.

### 2.7 Inputs for the derived estimate
- Sensible heating of ventilation air: BPI (2014), Formula Sheet (1-23-14), p. 3: "Annual BTUs Lost from
  Ventilation = 1.08 x CFM x Annual HDD x hrs/day of Fan Operation". <https://exams.bpi.org/site/resources/public/online-testing/Formula_Sheet_1-23-14.pdf>.
  Full text **yes**. 1.08 = 60 min/h × 0.075 lb/ft3 × 0.24 Btu/lb·F, the ASHRAE sensible-heat constant
  at standard density. **Derived correction for Provo (about 4,550 ft, 1,387 m):** the standard
  atmosphere gives about 85.7 kPa, so air density is about 0.85 of sea level and the constant is about
  0.91 Btu/h·cfm·F per actual cfm.
- Utah prices: EIA *Electric Power Monthly*, Table 5.6.A (released 2026-11-24): Utah commercial
  10.57 ¢/kWh (September 2026), 11.12 ¢/kWh (September 2025).
  <https://www.eia.gov/electricity/monthly/epm_table_grapher.php?t=epmt_5_6_a>. EIA natural gas prices,
  Utah commercial: $8.31 per thousand ft3 (2025), $11.42 (2024), $11.85 (2023).
  <https://www.eia.gov/dnav/ng/ng_pri_sum_dcu_SUT_a.htm>.

### 2.8 Derived: annual energy and cost per cfm of 100 % outside air in Provo (our arithmetic)
Inputs, all cited above or in topic 7:
- Degree days, NOAA 1991-2020 normals for Provo BYU (USC00427064), read through the NCEI API:
  - Heating degree days: 4,968 (base 65 F), 3,819 (base 60 F), 2,810 (base 55 F).
  - Cooling degree days: 1,205 (base 65 F), 2,696 (base 55 F), 487 (base 72 F).
  - Mean annual temperature: 54.6 F.
  - Heating degree days at base 72 F are not published. About 6,840, from HDD = CDD + 365 × (base − mean);
    the same identity gives 5,001 at base 65 F against the published 4,968.
- Air: 0.91 Btu/h per actual cfm per F at Provo's altitude.
- Fans: 0.6, 1.2 and 2.0 W per exhausted cfm (PG&E table, matched supply).
- Equipment and prices: 80 % boiler efficiency; chiller plant at 1 kW/ton; electricity at 10.57 ¢/kWh;
  natural gas at $0.80/therm (EIA 2025 Utah commercial, $8.31/Mcf at 1,037 Btu/ft3), or $1.10/therm at
  the 2024 price.

| Per cfm, running 8,760 h/yr | Energy | Cost |
|---|---|---|
| Heating, base 65 F | 1.09 therm (31.8 kWh thermal); 1.36 therm of fuel | $1.09 (2025 gas), $1.49 (2024 gas) |
| Heating, base 72 F (no credit for internal gains) | 1.49 therm (43.8 kWh thermal); 1.87 therm of fuel | $1.49 to $2.05 |
| Sensible cooling, base 65 F to base 55 F (55 F supply air) | 2.2 to 4.9 ton-h, so 2.2 to 4.9 kWh | $0.23 to $0.52 |
| Fans (supply plus exhaust): 0.6, 1.2, 2.0 W/cfm | 5.3, 10.5, 17.5 kWh | $0.56, $1.11, $1.85 |
| **Total** | **about 40 to 55 kWh of fuel plus 7.5 to 22 kWh of electricity** | **about $1.9 (low) to $2.7 (central) to $4.4 (high) per cfm per year** |

- For 750 cfm, the central case is about $2,000 per year. The range is $1,400 to $3,300. It
  breaks down as about 1,000 therms of gas, about 7.9 MWh of fan electricity and 1.7 to 3.7 MWh of
  cooling.
- Peak loads for 750 cfm:
  - Heating at the 99.6 % design (5 F outside, 72 F room): about 13.4 kW.
  - Sensible cooling at the 0.4 % design (95 F, cooled to 55 F supply): about 8.0 kW.
  - Latent load: in Provo's dry summer (63 F MCWB), outdoor air is usually below a 55 F supply dew
    point, so it is small.
- Utah's low energy prices and dry climate put these figures below the $3.50 to $7 per cfm per year rules of
  thumb (2.6). The gap is not because the airflow is cheap: those rules also include reheat,
  humidification and plant losses that this sensible-only estimate leaves out. Quote "about $2 to $4 per
  cfm per year in Provo" with this table, not the national rule of thumb. BYU's own utility rates may
  differ from the EIA state averages.

## 3. Tube furnace heat loss and holding power

**What the sources support.**
- Carbolite publishes "holding power" for small tube furnaces with the tube ends insulated:
  - MTF 12/25/250 (25 mm tube, 250 mm heated): 0.2 kW at 1100 C, against a 0.7 kW maximum.
  - MTF 12/38/250: 0.2 kW against 1.0 kW.
  - TZF 12/38/400: 300 W against 1300 W.
- In those tables holding power is 0.20 to 0.30 of the maximum for small solid units and 0.36 to 0.40
  for large-bore split units. The split-unit figures are for up to 100 mm bores and 2 to 2.5 kW maximums.
- The only wattmeter measurement found is an open-ended vertical NBS/ISO test furnace: 0.95 kW to hold
  750 C. It has no end plugs, so it is a pessimistic bound.
- MTI, Thermo (Mini-Mite) and Nabertherm give only rated power: MTI OTF-1200X-S 1.2 kW, Mini-Mite
  TF55030A 800 W, Nabertherm R 50/250/12 1.9 kW. None gives holding power.
- Derived planning value for the OTF-1200X-S at 900 to 1000 C: **about 0.25 to 0.5 kW, or 6 to 12 kWh
  per day held hot**. Each cold ramp adds about 1 to 2 kWh at up to the 1.2 kW nameplate.

### 3.1 Carbolite, Tube Furnaces brochure, 1999 (full text)
- Carbolite (1999). *Tube Furnaces* (4-page brochure, footer "Tube Furnace 4pp 24/11/99"); distributor
  copy at <https://www.clarksonlab.com/car/PDF/Tube_Furnace_all.pdf>. The same values are on the
  reseller table <https://keison.co.uk/carbolite/carb21.htm>.
- Full text: **yes** (helper agent read it; I re-checked the table lines in the extracted text).
- p. 4 (MTF/CTF table), "Max. Power (kW) 0.4 0.4 0.4 0.7 1.0 1.0 1.5 …" and "Holding Power (kW) (d)
  0.1 0.1 0.1 0.2 0.3 0.2 0.3 …". Note (d): "Holding power at 100°C below maximum, tube ends
  insulated."
  - MTF 10/25/130 (25 mm ID, 130 mm heated): 0.4 kW maximum, 0.1 kW holding at 900 C, 10 min heat-up.
  - MTF 12/25/250 (25 mm ID, 250 mm): 0.7 kW maximum, **0.2 kW at 1100 C**, 15 min to 1100 C.
  - MTF 12/25/400: 1.0 kW, 0.3 kW, 25 min.
  - MTF 12/38/250 (38 mm, 250 mm): 1.0 kW, 0.2 kW, 30 min.
  - MTF 12/38/400: 1.5 kW, 0.3 kW, 25 min.
- p. 5, split units, holding at 1100 C, ends insulated, up to 100 mm bore: HST 12/--/400 2.5 kW
  maximum, 0.9 kW holding; VST 12/--/200 2.0 kW, 0.8 kW.
- Applies: the MTF 12/25/250 is the closest catalog analog to our 1 in. by 8 in. split furnace. Its
  holding/maximum ratio is 0.29 at 1100 C.

### 3.2 Carbolite Gero current catalog, p. 53, CTF/TZF (full text of the page)
- Carbolite Gero. *CTF, TZF – Large Tube Furnaces*, catalog p. 53; single page hosted at
  <https://phy.uniri.hr/wp-content/uploads/2025/03/Carbolite20catalog.11.pdf>.
- Full text: **yes** (one page; I re-checked the row in the extracted text).
- Row "TZF 12/38/400 … 1300 300": 1300 W maximum, 300 W holding at 1100 C, 25 min heat-up, 38 mm tube,
  400 mm heated. Note: "Holding power is measured at continuous operating temperature". CTF 12/65/550:
  2000 W maximum, 600 W holding.
- Applies: the manufacturer's definition of holding power (at continuous operating temperature, with
  insulation plugs). The 1999 values carry forward unchanged for the CTF models.

### 3.3 NBS Report 10170, wattmeter-measured holding power (full text)
- National Bureau of Standards (about 1970). *Report of Test on Calibration of ISO Noncombustibility
  Furnace for United States Coast Guard*. NBS Report 10170. DOI
  [10.6028/NBS.RPT.10170](https://doi.org/10.6028/NBS.RPT.10170),
  <https://nvlpubs.nist.gov/nistpubs/Legacy/RPT/nbsreport10170.pdf>.
- Full text: **yes** (I re-checked the quotes in the extracted text).
- p. 2 (report), section 3.1: "the power input was maintained at a constant level (0.95 KW) so as to
  yield a 750 °C temperature". Section 3.2: "power input to the furnace using a wattmeter". Table 2:
  0.86 to 1.02 kW.
- Applies: a measured upper bound for an open-ended (unplugged, chimney-draft) small tube furnace at
  750 C. It argues for keeping end blocks or radiation shields in our preheat tube.

### 3.4 Thermo Scientific Lindberg/Blue M Mini-Mite manual (full text)
- Thermo Fisher Scientific. *Lindberg/Blue M Mini-Mite Tube Furnace, Installation and Operation
  Manual*, 304243H01 Rev F.
  <https://knowledge1.thermofisher.com/@api/deki/files/5355/304243H01_-_Rev_F_-_Lindberg_Blue_Mini-Mite_Tube_Furnace_-_Installation_and_Operation_Manual.pdf?revision=2>.
- Full text: **yes** (specification and installation sections).
- p. 4, Table 1: TF55030A, 800 W, 120 VAC, chamber 1 in. diameter × 12 in. long, maximum 1100 C. p. 6:
  "The furnace draws approximately 6.7 amps at 120 VAC."
- Applies: a 1 in., 12 in. long, 1100 C furnace needs only 800 W nameplate, so holding power for the
  1 in. class is well below 0.8 kW.

### 3.5 MTI OTF-1200X-S product page and manual (full text)
- MTI Corporation. *1200°C Compact Split Tube Furnace (8" heating zone) w/ Vacuum Flanges & Optional
  Tube Size*, OTF-1200X-S. <https://mtixtl.com/en-internon/products/OTF-1200X-S>.
- MTI. *OTF-1200X-S50-LVT Operational Manual*, copy hosted by UC Riverside MSE:
  <https://www.mse.ucr.edu/media/466/download>.
- Full text: **yes** (product page, and the manual's specification pages).
- Product page: "120VAC, 20 A … 1.2 KW"; "≤1100°C ( continuous)"; "Heating Rate ≤20 °C/min";
  heating zone 8 in. (200 mm), single zone; 1 in. quartz tube 25 mm OD × 20.5 mm ID × 450 mm; "fibrous
  ceramic thermal blocks … to limit heat dissipation". No holding power is given.
- Manual (S50 variant, indicative only), p. 4: "Power:1200W"; "Suggested Normal Heating Rate: ≤10 °C
  /min"; "Max. Heating Rate: ≤ 30 °C /min".
- Applies: the nameplate and ramp limits for our preheat furnace. A cold start to 1000 C takes 49 min
  at 20 C/min or 98 min at 10 C/min, drawing up to 1.2 kW (derived).

### 3.6 Nabertherm R 50/250/12 (product page)
- Nabertherm. *Compact Tube Furnaces up to 1300 °C*.
  <https://nabertherm.com/en/products/labor/tube-furnaces/compact-tube-furnaces-1300-degc>.
- Full text: **yes** (table). R 50/250/12: 1200 C, 50 mm outer tube diameter, 250 mm heated length,
  "1.9" kW connected load, single phase. No holding power or heat-up time is given; the catalog PDF
  returned 404.
- Applies: one more rated-power data point (rated power is not holding power).

### 3.7 Context (not 700 to 1100 C holding data)
- UND/EERC (2023). *Laboratory-Scale Coal-Derived Graphene Process*, final report to DOE NETL. DOI
  [10.2172/1981328](https://doi.org/10.2172/1981328). Full text **yes** (energy section). Energy was
  measured "with a Kill-A-Watt device or a Fluke® power logger"; carbonization took 15.57 kWh per
  lab-scale batch (Table 12, printed p. 52), with a 1600 C program and a 2 h hold. Shows that metering a
  lab furnace with a plug-in logger is accepted practice in a DOE report.
- Not obtained: Teah et al. 2020 SI (ACS, 403) and Cossutta, McKechnie & Pickering 2017, *Green Chem.*,
  DOI [10.1039/c7gc02444d](https://doi.org/10.1039/c7gc02444d). The OpenAlex full-text index matches
  "electricity consumption was measured" and "tube furnace", but the RSC and Nottingham copies were 403.
  Both are the best leads for metered CVD tube-furnace energy.

### 3.8 Derived for our budget (our arithmetic, flagged)
- Holding/maximum is 0.20 to 0.30 for small solid Carbolite units with insulated ends at 1100 C, and
  0.36 to 0.40 for split units. Applied to the OTF-1200X-S (1.2 kW, split, ceramic end blocks):
  **about 0.25 to 0.5 kW at 900 to 1000 C, or 6 to 12 kWh per day** if it stays hot 24 h.
- Heating the process gas itself is small: about 21 W per slpm of Ar/H2 heated by 975 K
  (Cp about 29 J/mol·K).
- Electrical: budget the 1.2 kW nameplate (10 A at 120 V) during ramps, on a dedicated 20 A, 120 V
  circuit, which is what MTI specifies.
- Replace the estimate with a plug-in power-logger measurement at 750, 900 and 1000 C (a cheap
  proof-of-concept test).

### 3.9 TDK-Lambda Z+ datasheet: the 400 W stage supply proposed for G84 (full text)
- TDK-Lambda. *Z+ programmable DC power supplies, 200 W, 400 W, 600 W and 800 W* datasheet, distributor
  copy <https://static.rapidonline.com/pdf/515765_da_en_01.pdf> (4 pages; text read with pypdf 6.1.1).
- p. 1, model table: "Z20-20 0 - 20 0 - 20 400 5 50 30 81 / 83" (0 to 20 V, 0 to 20 A, 400 W, efficiency
  81 % at 100 VAC and 83 % at 200 VAC); the Z20-10 (200 W, in the BOM as G84) is 82 / 84 %.
- p. 2: "Power Factor Correction - Complies with EN61000-3-2 Class A (0.99 typ)"; "Input Voltage /
  Frequency (3) VAC 85-265VAC, 47-63Hz"; "Inrush Current A < 25A".
- Not in this copy: the input current per power class. A web search summary attributes 5.25 A at
  100 VAC and 2.57 A at 200 VAC for 400 W to TDK's newer Z+ low-voltage datasheet, but TDK's EMEA copy
  returned "Access Denied" and Arrow's copy reset the connection, so that figure is **not verified**.
- Derived (our arithmetic): 400 W / 0.81 / 0.99 / 100 V = 5.0 A at 100 VAC at full output, about 4.2 A at
  120 VAC. The budget carries 5.5 A for the circuit check and an efficiency of 0.83 (0.78 to 0.86 in the
  Monte Carlo), which covers the stated 81 %.

## 4. Heat loss from small substrate heaters in 1 atm H2 vs. vacuum (cold-wall CVD)

**What the literature supports.** No source was found that reports the same cm-scale heater's power
in both vacuum and 1 atm H2 or Ar. The best measured precedent is Hart's 2006 suspended-Si CNT
platform at 1 atm. Holding the same temperature in Ar/H2 took roughly 15 % more power than in Ar, and
in He/H2 roughly 25 % more. These percentages are read off a plot; there is no vacuum baseline and the
H2 fraction is not stated. At 1 atm, the gas loss is set by the gas thermal conductivity (continuum
regime). H2 conducts about 10 times better than Ar from 300 to 1000 K (NIST). For our 1 in. button
heater, pure H2 adds at least about 27 W at 800 C: that is a free-disk conduction lower bound, our
arithmetic, against 49.8 W in vacuum. So budget **at least 1.5 times, and plausibly about 2 times, the
vacuum power** in H2-rich gas. With 50 % H2, the extra is about 0.44 of the pure-H2 value. Treat these
as estimates to be replaced by a bench measurement (a cheap proof-of-concept test).

### 4.1 Hart 2006, MIT PhD thesis (full text)
- Hart, A.J. (2006). *Chemical, mechanical, and thermal control of substrate-bound carbon nanotube
  growth*. PhD thesis, Massachusetts Institute of Technology, Department of Mechanical Engineering.
  <https://dspace.mit.edu/handle/1721.1/38257> (no DOI).
- Full text: **yes** (MIT DSpace PDF; the p. 248 figure was inspected as an image).
- Setup: a resistively heated, suspended p++ Si platform (1 × 5 cm × 0.3 mm) for CNT CVD at 1 atm in a
  small sealed chamber with flowing gas.
- p. 237: the platform "is heated to ~800 °C in ≈5 seconds using 140 W (4.5 A, 30 V)" (gas not stated
  in that sentence).
- p. 241: "a higher current is required to maintain a particular temperature in the lighter
  atmospheres (Fig. 6-14)".
- p. 247 (Fig. 6-13 caption): "constant-current temperature is lower for a surrounding gas of higher
  thermal conductivity".
- Fig. 6-14 (p. 248), steady temperature at a constant 4.87 A, read off the plot (±2 C): Ar 876 C,
  air 862 C, Ar/H2 845 C, He 828 C, He/H2 823 C. The H2 fractions are not stated.
- Fig. 6-15a (p. 248), power vs. temperature read off the plot: about 60 W at 600 C, 95 W at 700 C,
  140 W at 800 C and 187 W at 860 C. The slope is about 0.8 W/C near 850 C.
- Derived (helper's reading): the 31 C drop from Ar to Ar/H2, at 0.8 W/C, is about 25 W, or about 15 %
  of about 180 W. He/H2 is about 25 %. This is approximate, because the platform's resistance
  changes with temperature.
- Applies: measured evidence, from a 1 atm CNT reactor, that adding H2 raises holding power
  noticeably but not by a large factor. The platform also loses heat by conduction to its clamped
  electrodes, so the percentages are indicative only.
- Journal version: van Laake, L.C., Hart, A.J., Slocum, A.H. (2007). Suspended heated silicon platform
  for rapid thermal control of surface reactions with application to carbon nanotube synthesis. *Rev.
  Sci. Instrum.* 78, 083901. DOI [10.1063/1.2760936](https://doi.org/10.1063/1.2760936). Abstract only:
  closed access, and the group's PDF link returned 404.

### 4.2 NIST Chemistry WebBook, thermal conductivity of H2 and Ar at 1 atm (data read)
- Lemmon, E.W., et al. *Thermophysical Properties of Fluid Systems*, NIST Chemistry WebBook, SRD 69.
  Isobaric data at 0.101325 MPa, normal hydrogen (C1333740) and argon (C7440371).
  <https://webbook.nist.gov/cgi/fluid.cgi?Action=Data&Wide=on&ID=C1333740&Type=IsoBar&Digits=5&P=0.101325&THigh=1200&TLow=300&TInc=100&RefState=DEF&TUnit=K&PUnit=MPa&DUnit=kg%2Fm3&HUnit=kJ%2Fkg&WUnit=m%2Fs&VisUnit=uPa*s&STUnit=N%2Fm>
  (same URL with `ID=C7440371` for argon).
- k in W/(m·K), H2 / Ar (ratio):
  - 300 K: 0.1867 / 0.01784 (10.5)
  - 500 K: 0.2710 / 0.02673 (10.1)
  - 700 K: 0.3464 / 0.03413 (10.1)
  - 800 K: 0.3839 / 0.03746 (10.2)
  - 900 K: 0.4218 / 0.04060 (10.4)
  - 1000 K: 0.4604 / 0.04358 (10.6)
  - 1200 K: H2 not tabulated / 0.04916
- Underlying correlations, per the helper and not confirmed on the WebBook page:
  - H2: Assael, M.J., Assael, J.-A.M., Huber, M.L., Perkins, R.A., Takata, Y. (2011). Correlation of the
    thermal conductivity of normal and parahydrogen from the triple point to 1000 K and up to 100 MPa.
    *J. Phys. Chem. Ref. Data* 40, 033101. DOI [10.1063/1.3606499](https://doi.org/10.1063/1.3606499).
  - Ar: Lemmon, E.W., Jacobsen, R.T. (2004). Viscosity and thermal conductivity equations for nitrogen,
    oxygen, argon, and air. *Int. J. Thermophys.* 25, 21-69. DOI
    [10.1023/B:IJOT.0000022327.04529.f3](https://doi.org/10.1023/B:IJOT.0000022327.04529.f3).
- Applies: the input for any conduction estimate. At 1 atm the gas loss scales with k, not pressure.
- Derived (helper's arithmetic, our numbers): a 25.4 mm disk in still gas, with shape factor 8r and
  Q = 8r ∫k dT from 300 K, gives:
  - Pure H2: 19.8 W at 650 C, 26.8 W at 800 C, 31.9 W at 900 C.
  - Pure Ar: 1.9 W, 2.6 W and 3.1 W at the same temperatures.

  The water-cooled wall about 17 mm away steepens the gradient, so the real loss is higher.
  Natural convection is small in H2 (Rayleigh number about 10) but not in Ar (about 500). For mixtures,
  Wassiljewa with Mason-Saxena at 800 K gives k_mix = 0.059, 0.095, 0.167, 0.262 and 0.384 W/(m·K) at
  10, 25, 50, 75 and 100 % H2. This mixing rule is unchecked for H2-Ar; Assael & Wakeham (1980), *Ber.
  Bunsenges. Phys. Chem.* 84, 840-848, DOI [10.1002/bbpc.19800840904](https://doi.org/10.1002/bbpc.19800840904),
  measured H2-Ar mixtures at 35 C (abstract only).

### 4.3 Spruit 2017, TU Delft MSc thesis, MEMS nanoreactor heater (full text)
- Spruit, R.G. (2017). *Optimized MEMS-based Nanoreactor for In-Situ Transmission Electron Microscopy
  Studies at High Temperature and Atmospheric Pressure*. MSc thesis, TU Delft, report 2017.045.
  <https://repository.tudelft.nl/file/File_fad40373-6317-4c78-9d61-f3f00e94a885>.
- Full text: **yes**.
- Fig. 4.3 (printed p. 51) plots measured heater power vs. temperature in vacuum and in 1 bar N2 or He.
  "the gas layer and the top chip have a major impact on the power consumption".
- Literature summary (printed p. 18; secondhand from the thesis's references): "total power consumption values
  of 10–65 mW in vacuum or 100–250 mW in air at 1000 ◦C".
- Applies: direct evidence that 1 bar of high-conductivity gas multiplies heater power. The size of the
  multiplier does not transfer: conduction grows relative to radiation as heaters shrink, so a 25 mm
  heater's multiplier is much smaller.

### 4.4 Bointon et al. 2015, resistively heated cold-wall graphene CVD (full text, arXiv)
- Bointon, T.H., Barnes, M.D., Russo, S., Craciun, M.F. (2015). High quality monolayer graphene
  synthesized by resistive heating cold wall chemical vapour deposition. *Adv. Mater.* 27, 4200-4206.
  DOI [10.1002/adma.201501600](https://doi.org/10.1002/adma.201501600); arXiv
  [1506.08569](https://arxiv.org/abs/1506.08569).
- Full text: **yes** (arXiv preprint and SI).
- SI p. 31: "a resistively heated cold walled furnace [this work] is 0.3KW for the ramping to the growth
  temperature". The system is a Moorfield nanoCVD-8G at low pressure (heater tests at 0.05 and
  5 Torr).
- Applies: a scale check only (a commercial cold-wall stage draws hundreds of watts). There is no
  1 atm or H2 power ratio.

### 4.5 Searched, not obtained
- Langmuir, I. (1912). Convection and conduction of heat in gases. *Phys. Rev.* 34, 401. DOI
  [10.1103/PhysRevSeriesI.34.401](https://doi.org/10.1103/PhysRevSeriesI.34.401): classic hot-wire heat
  loss in H2 vs. air at 1 atm. Not read.
- Not reached in the time: HeatWave Labs application notes on gas operation, Noda- and
  Maruyama-group cold-wall heaters, and ETEM MEMS heater power in H2 (Creemer et al. 2008,
  *Ultramicroscopy*, DOI [10.1016/j.ultramic.2008.04.014](https://doi.org/10.1016/j.ultramic.2008.04.014),
  closed). Robofurnace (Oliver et al.) is a hot-wall tube furnace, so it does not bear on this question.

## 5. UPS and VRLA battery sizing

**What the sources support.**
- IEEE 485's method, as quoted in open DoD and industry documents: size for end of life (80 % capacity),
  so the aging factor is **1.25**.
- Temperature correction factor: 1.00 at 25 C, 1.04 at 21 C, 1.11 at 15.6 C. This is the vented-cell
  table; for VRLA use the manufacturer's data.
- Design margin: **1.10 to 1.15**.
- Short discharges cut usable capacity sharply. A 12 V, 7.2 Ah VRLA block gives about 3.7 Ah (52 %) at
  the 15 min rate and about 5 Ah (69 %) at 1 h, to 1.67 V per cell at 25 C. That is 172 W for 15 min,
  100 W for 30 min, 58 W for 60 min. The Peukert-type exponent is about 1.2 to 1.3. The IEEE 1184 and
  IEEE 485 texts themselves were not read (paywalled).

### 5.1 TSEWG TP-4, Stationary Battery and Charger Sizing (full text)
- Tri-Service Electrical Working Group (2008). *TSEWG TP-4: Stationary Battery and Charger Sizing*,
  07/16/08. US DoD; Whole Building Design Guide. <https://www.wbdg.org/FFC/DOD/STC/twewg_tp4.pdf>.
- Full text: **yes** (I re-checked these quotes and their pages in the extracted text).
- p. 1: "ANSI/IEEE 485 is the best industry reference for this type of cell sizing".
- p. 2-3: capacity "will eventually fall to 80 percent, which is the commonly accepted point at which the
  battery should be replaced". p. 3: "the calculated cell size is made 25 percent larger to ensure that it
  can supply the required load at end of life" (aging factor 1.25).
- p. 3, Table 1 (vented lead-acid, 1.215 specific gravity), temperature correction factor: 77 F (25 C)
  1.000; 72 F 1.029; 70 F 1.040; 68 F 1.056; 60 F 1.110; 50 F 1.190; 40 F 1.300. Same page: "VRLA cells
  can have a completely different temperature response".
- p. 4: "A design margin of 10 percent to 15 percent is typical." Worked example: 5 × 1.25 × 1.11 × 1.10
  = 7.63, rounded up.
- p. 5-7, UPS example: 7.5 kVA × 0.8 = 6.0 kW ÷ 0.92 inverter efficiency = 6.52 kW, × 1.25 × 1.11 =
  9.05 kW for 30 min. p. 6: "the designer chose not to add design margin because the UPS is already
  assumed to be fully loaded". p. 7 refers to IEEE 1184 for UPS batteries.
- Applies: the citable public source for the IEEE 485 factors and the UPS sizing sequence.
- Same text: UFC 3-520-01 (2002), Appendix E, third-party mirror
  <https://buildingcriteria2.tpub.com/ufc_3_520_01/ufc_3_520_010231.htm>. Read by the helper agent:
  "The aging correction factor is 1.25".

### 5.2 McDowall 2000, aging factors in battery sizing (full text)
- McDowall, J. (2000). Aging factors in battery sizing: prudent engineering or waste of effort? *Battcon
  2000*. <https://www.vertiv.com/48dd3b/globalassets/documents/battcon-static-assets/2000/aging-factors-in-battery-sizing.pdf>.
- Full text: **yes** (helper agent).
- p. 1: "IEEE standards for battery sizing recommend that compensation for aging be included";
  "Typically, this involves increasing the required capacity by 25%."
- p. 2: "It is quite common to size these batteries for 15 minutes at the full inverter load, with no
  aging factor". He calls this a fundamental flaw in many UPS designs.
- Applies: apply 1.25 even to a small, short-runtime UPS, because commodity UPS runtime charts
  describe new batteries.

### 5.3 Malley & Williamson 2018, end-of-life run time (full text, pp. 1-2)
- Malley, R., Williamson, A. (2018). Alternative battery sizing method for end-of-life run time. *Battcon
  2018*. <https://www.vertiv.com/4afb99/globalassets/documents/battcon-static-assets/2018/alternative-battery-sizing-method-for-end-of-life-run-time.pdf>.
- p. 2: IEEE 485 "defines end of life for typical lead-acid batteries (VLA and VRLA) as 80% of the initial
  capacity."
- Applies: confirms that the 80 % end-of-life basis covers VRLA too.

### 5.4 IEEE 1184-2022 (standard page only)
- IEEE (2022). *IEEE 1184-2022, IEEE Guide for Batteries for Uninterruptible Power Supply Systems*
  (supersedes 1184-2006; board approval 2022-03-24). <https://standards.ieee.org/ieee/1184/6969/>.
- Full text: **no** (paywalled; only the status page was read).
- Applies: cite IEEE 1184-2022 as the UPS battery guide and attribute the numeric factors to IEEE 485
  via 5.1 to 5.3. The factors were not seen in the 1184 text itself.

### 5.5 CSB GP1272F2, 12 V 7.2 Ah VRLA (datasheet, full text)
- CSB Battery. *GP1272F2 (12V 28W) Datasheet*, rev. RA260131 (2026-01-31).
  <https://csb-battery.com/wp-content/uploads/2026/03/CSB-Datasheet-GP1272F2-12V28W-01312026.pdf>.
- Full text: **yes** (I re-checked the table and column headers in the extracted text).
- p. 2, constant current per battery at 25 C to 10.02 V (1.67 V per cell): 5 min 31.9 A, 10 min 20.4 A,
  **15 min 14.9 A**, 30 min 8.65 A, 60 min 4.95 A, 90 min 3.50 A.
- p. 2, constant power to 1.67 V per cell: 5 min 339 W, 10 min 229 W, **15 min 172 W**, 30 min 100 W,
  60 min 58.1 W. p. 1: "(15-Min 1.67 VPC @ 25°) 28.6" W per cell.
- Derived, ampere-hours delivered: 2.66 Ah at 5 min, 3.40 at 10 min, **3.73 at 15 min (52 % of 7.2 Ah)**,
  4.33 at 30 min, 4.95 at 60 min (69 %). Peukert exponent between 15 and 60 min: 1.26. The 7.2 Ah
  family rating was not in this sheet's extracted text.

### 5.6 Power-Sonic PS-1270; Yuasa NP7-12 and NP7.2-12FR; Panasonic LC-P127R2P (datasheets, full text)
- Power-Sonic. *PS-1270* datasheet (2016), distributor copy <https://lightingsupply.com/cdn/shop/files/PS1270.pdf>.
  p. 1: "20-hr. (350mA to 10.50 volts) 7.00 AH"; "1-hr. (4.5A to 9.00 volts) 4.50 AH"; "15-min. (14A to
  9.00 volts) 3.50 AH" (50 % at 15 min, to a deeper 9.0 V cutoff than a UPS uses).
- Century Yuasa. *NP7.2-12FR* specification, <https://www.farnell.com/datasheets/1791987.pdf>. p. 1: "1
  hour rate to 1.60Vpc 4.50Ah"; "20 hour rate to 1.75Vpc 7.2Ah" (62.5 %).
- Yuasa. *NP7-12* data sheet, <https://res.cloudinary.com/sonepar-fr/raw/upload/s--wpLzFKbh--/v1/documents/894/NP7-12.pdf>.
  p. 2: 7 Ah at 20 h to 10.5 V (20 C); "1 minute (A) 48" maximum discharge; design life up to 5 years
  at 20 C.
- Panasonic. *LC-P127R2P* individual data sheet (2005), <https://api.pim.na.industrial.panasonic.com/file_stream/main/fileversion/3551>.
  This is the sister part to the LC-R127R2P. 20 h 7.2 Ah, 1 h 4.9 Ah (68 %). Capacity vs. temperature
  (20 h rate): 0 C 85 %, 25 C 100 %. Trickle life "Approx. 6 years at 25°C". The column mapping comes
  from extracted text; check it against the PDF.
- Full text: **yes** for all four (helper agent).
- Applies: the short-discharge derating for small VRLA blocks is consistent across makers: 50 to 52 % of
  the 20 h capacity at 15 min and 62 to 69 % at 1 h.

### 5.7 Derived for our budget (our arithmetic, flagged)
- Required new-battery capability = (load W ÷ inverter efficiency) × 1.25 (aging) × temperature factor
  (1.00 at 25 C; about 1.04 at 21 C) × design margin (1.10 to 1.15).
- Example: 150 W of controls for 15 min gives 150 × 1.25 × 1.04 × 1.10 = 215 W of 15 min capability. Two
  CSB-class 7.2 Ah blocks give 344 W. Inverter efficiency still has to be applied.
- The preheat furnace (0.25 to 0.5 kW holding, 1.2 kW ramping) and the button heater should stay off the
  small UPS. Their safe state is unpowered.

## 6. Laboratory plug loads and internal heat gains

**What the literature supports.** Design allowances for lab equipment are typically 10 to 12 W/ft2
(108 to 129 W/m2), and ASHRAE's range is 5 to 25 W/ft2 (54 to 269 W/m2). Measured 15-minute peaks are
much lower, 3.75 to 6 W/ft2 (40 to 65 W/m2), in UC Davis labs. Whole-building peak electrical demand in
the Labs21 database never exceeded 15 W/gsf. Labs21 recommends justifying any design-to-measured sizing
factor above 2.

### 6.1 Frenze et al. 2005, Labs21 Right-Sizing Laboratory Equipment Loads (full text)
- Frenze, D., Greenberg, S., Mathew, P., Sartor, D., Starr, W. (2005). *Right-Sizing Laboratory
  Equipment Loads*. Laboratories for the 21st Century: Best Practices, US EPA and US DOE FEMP.
  LBNL-60604. <https://www.osti.gov/servlets/purl/922847>.
- Full text: **yes** (OSTI).
- p. 2: "none of the facilities have total peak electrical loads of more than 15 W/gsf" (about
  70 Labs21 facilities, all end uses).
- p. 2: "it is common for designers to assume equipment loads alone at 10-12 W/sf or more".
- p. 2, footnote 1: "ASHRAE indicates that heat gains in laboratories range from 5 W/sf to 25 W/sf".
- p. 3 (UC Davis, metered for about two weeks per space): space A peak actual 7.5 W/sf, maximum
  15-minute interval 3.75 W/sf; space B peak 29 W/sf, maximum interval about 6 W/sf; design assumptions
  were "2 to 5 times the peak instantaneous power".
- The same data, with author list Mathew, Greenberg, Frenze, Morehead, Sartor, Starr, appear in
  LBNL-58497 (HPAC Engineering, 2005), <https://www.osti.gov/servlets/purl/929009>. Full text **yes**.
  It also gives modeled right-sizing from 12 to 8 and 4 W/sf.
- Applies: the comparison for our internal gains. Divide the instrument's continuous heat release to
  the room by the floor area it takes, and compare the result with 5 to 25 W/ft2 (ASHRAE), 10 to 12
  W/ft2 (a typical design allowance) and 4 to 6 W/ft2 (measured 15-minute peaks).

### 6.2 Mathew 2007 (full text; see 2.2)
- p. 7: "it is recommended that sizing factors greater than 2 be carefully evaluated and justified";
  Figure 6 compares design and measured (UC Davis) plug loads. For HVAC sizing, use "the maximum of the
  15-minute interval averages (rather than maximum instantaneous load)".
- p. 8: lighting allowance "ASHRAE 90.1-2004 allows a maximum of 1.4 W/sf" (Title 24: 1.3 W/sf).
- Applies: size the room's HVAC to the 15-minute average heat release, not to nameplate (the
  furnace's 1.2 kW nameplate against its holding power).

### 6.3 Mathew, Greenberg & Sartor 2009 (full text; see 2.3)
- Plug-load metrics P1 to P4 (W/ft2 design, W/ft2 measured, sizing factor, kWh/ft2-yr), p. 30-33. The
  benchmark ranges are "based on measurements in about 40 laboratories" (Labs21 bulletin), shown in
  figures.
- Applies: the vocabulary for the budget table (design vs. measured, 15-minute peak).

### 6.4 Shehabi et al. 2017 (full text; see 2.5)
- p. 9: labs "report significantly higher energy intensity for miscellaneous equipment".

## 7. Provo and Salt Lake City design weather

**What the data support.**
- NOAA 1991-2020 normals, Provo BYU: 4,968 heating and 1,205 cooling degree days (base 65 F).
- NOAA engineering weather data (1988-2017), Provo: 99.6 % heating 5 F; 0.4 % cooling 95 F with 63 F
  mean coincident wet-bulb.
- Salt Lake City: 10 F heating and 99 F / 63 F cooling.
- The ASHRAE Handbook tables themselves could not be read: ashrae-meteo.info returned HTTP 429 to the
  runner.

### 7.1 NOAA NCEI U.S. Climate Normals 1991-2020, annual/seasonal (data read)
- NOAA NCEI (2021). U.S. Climate Normals 1991-2020, dataset `normals-annualseasonal-1991-2020`, read
  through the NCEI access API:
  <https://www.ncei.noaa.gov/access/services/data/v1?dataset=normals-annualseasonal-1991-2020&stations=USC00427064,USW00024127&dataTypes=ANN-HTDD-NORMAL,ANN-CLDD-NORMAL,ANN-TAVG-NORMAL&format=json&includeStationName=true&includeStationLocation=1>.
- PROVO BYU (USC00427064, elevation 1,392.9 m):
  - Heating degree days: 4,968.0 at base 65 F; 3,819.0 at base 60; 2,809.7 at base 55.
  - Cooling degree days: 1,204.8 at base 65; 664.9 at base 70; 487.3 at base 72; 2,696.4 at base 55.
  - Mean annual temperature: 54.6 F.
- SALT LAKE CITY INTL AP (USW00024127, 1,287.8 m): 5,153.9 heating and 1,419.7 cooling degree days
  (base 65 F); mean annual temperature 54.7 F.
- Applies: the degree days for the ventilation energy in 2.8.

### 7.2 NOAA NCEI Engineering Weather Data, period 1988-2017 (data read)
- NOAA NCEI, *Engineering Weather Data*, Provo Muni (KPVU), p. 1:
  <https://www.ncei.noaa.gov/pub/access/cebrequests/engineeringwx/ICAO_KPVU_EWD_IP.pdf> (SI version
  `ICAO_KPVU_EWD_SI.pdf`).
  - Heating: 99.6 % dry-bulb 5 F (-15 C); 99 % 10 F.
  - Cooling: 0.4 % dry-bulb 95 F (35 C) with mean coincident wet-bulb 63 F (17 C); 1 %: 93 / 63 F.
  - 0.4 % wet-bulb: 67 F with mean coincident dry-bulb 87 F.
  - Station pressure: 25.50 in. Hg.
- Salt Lake City Intl (KSLC), p. 1:
  <https://www.ncei.noaa.gov/pub/access/cebrequests/engineeringwx/ICAO_KSLC_EWD_IP.pdf>.
  - Heating: 99.6 % 10 F; 99 % 14 F.
  - Cooling: 0.4 % 99 F with mean coincident wet-bulb 63 F.
  - 0.4 % wet-bulb: 66 F with mean coincident dry-bulb 87 F.
  - Station pressure: 25.74 in. Hg.
- Older edition (Air Force/NCDC, 1980-1996), Provo WMO 725724:
  <https://www.ncei.noaa.gov/pub/data/EngineeringWeatherData_CDROM/engwx/provo_ut.pdf>: 99.6 % 4 F;
  0.4 % 95 F with mean coincident wet-bulb 64 F.
- Applies:
  - Peak ventilation loads: 99.6 % heating 5 F; 0.4 % cooling 95 F / 63 F mean coincident wet-bulb.
  - Air density: station pressure is about 15 % below sea level, so air is about 15 % less dense. That
    derates air-cooled equipment and changes fan and flow sizing.
- These are NCEI's percentile tables, computed the same way as ASHRAE's, not the ASHRAE Handbook itself.

### 7.3 Not obtained
- ASHRAE Handbook Fundamentals climatic design data (ashrae-meteo.info: HTTP 429 every time, BLOCKED;
  the Handbook and Standard 169 are paywalled). A web-search summary attributes SLC 99.6 % = 7.0 F to
  the 2005 Handbook: secondhand and unverified. Next step: open <https://ashrae-meteo.info/v2.0/> in a
  browser (WMO 725724 Provo, 725720 SLC), or use the blocked-site-search skill.
