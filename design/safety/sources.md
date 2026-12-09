# Sources for the safety, facility and shared-use work (issue 25)

All read on 2026-12-09 unless a date says otherwise.

How each was read:
- **pdf**: downloaded to `/tmp` and searched with pypdf. Nothing third-party is committed.
- **web**: read with a fetch tool.
- **snippet**: seen only in search results.
- **repo**: read from a pinned commit of a lab repository.

## BYU

| Source | How | Used for |
|---|---|---|
| BYU College of Engineering Safety & Health Risk Assessment Matrix (v2), [byu-vcl@4549479](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/byu-engineering-safety-and-health-risk-assessment-matrix-v2.pdf) | repo, pdf | consequence × probability → level I/II/III in `risks.csv` |
| BYU College of Engineering Safety & Health Hazard Checklist, [byu-vcl@4549479](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/byu-engineering-safety-and-health-hazard-checklist.pdf) | repo, pdf | hazard classes in `risks.csv` |
| Ira A. Fulton College of Engineering, *Laboratory & Shop Safety Plan (Including Chemical Hygiene Plan)*, March 26, 2024, copy in [byu-vcl@4549479](https://github.com/vertical-cloud-lab/byu-vcl/blob/4549479/byu-engineering-lab-safety-plan-chemical-hygiene-plan-2024.pdf) | repo, pdf | JHA review team (p. 5); JHA and SOP review every other year (pp. 7, 8); electrical "Approved" and "Accepted" per OSHA 1910.399 and NFPA 70E (p. 11); lasers, ANSI Z136.1 and FDA labels (p. 12); pressure vessels and the 6 in. State inspection threshold, vacuum chambers among the examples (pp. 12 to 14) |
| BYU Risk Management and Safety: [what we do](https://risk.byu.edu/what-we-do), [training](https://risk.byu.edu/training), [who should I contact](https://risk.byu.edu/training-matrix/who-should-i-contact), [fire](https://risk.byu.edu/fire), [fire extinguishers](https://risk.byu.edu/fire-extinguishers), [safety and health program](https://risk.byu.edu/ehs/shp), [laboratory and chemical safety program](https://risk.byu.edu/00000177-ac92-d076-ab7f-aed6c1b00001/laboratory-and-chemical-safety-program) | web | which program covers which review (roles only; no names or numbers committed) |
| [BYU Risk Management and Safety Policy](https://policy.byu.edu/view/risk-management-and-safety-policy) | web | responsibilities |
| [College of Engineering safety](https://engineering.byu.edu/safety) and [college health and safety documents](https://engineering.byu.edu/college-health-safety-documents) | web | the college plan, checklist, matrix and SOP template |
| [BYU Chemical Hygiene Plan](https://chem.byu.edu/documents/1767/byu_chemical_hygiene_plan.pdf) | web | training, SOPs, exposure monitoring |
| S. Black, *Maximizing Carbon Nanotube Forest Growth with 99.5% Pure Ethylene*, BYU Physics 492R capstone report, July 31, 2009, [physics.byu.edu/docs/thesis/170](https://physics.byu.edu/docs/thesis/170) | pdf (title page checked 2026-12-09) | design-basis flows (hydrogen 190 to 378 sccm, ethylene 59 to 174 sccm) |

## Codes and standards

| Source | How | Used for |
|---|---|---|
| International Fire Code 2024 as adopted by Utah, chapters [1](https://up.codes/viewer/utah/ifc-2024/chapter/1/scope-and-administration), [50](https://up.codes/viewer/utah/ifc-2024/chapter/50/hazardous-materials-general-provisions), [58](https://up.codes/viewer/utah/ifc-2024/chapter/58/flammable-gases-and-flammable-cryogenic-fluids) and [60](https://up.codes/viewer/utah/ifc-2024/chapter/60/highly-toxic-and-toxic-materials) (UpCodes viewer) | web | 105.5.9; Table 5003.1.1(1) and notes d, e; 5003.8.5.3; 5003.8.6.1 to 5003.8.6.3; 5801.1; 5803.1.3 to 5803.1.3.2. BYU EHS confirms the edition it applies |
| ICC Building Safety Journal, [Code Corner: 2024 IFC Tables 5003.1.1(1) and 5003.1.1(2)](https://www.iccsafe.org/building-safety-journal/bsj-technical/code-corner-2024-international-fire-code-tables-5003-1-11-and-5003-1-12-maximum-allowable-quantities) | web | reading the MAQ table notes |
| NFPA 45 (2024), public copy at [law.resource.org](https://law.resource.org/pub/us/cfr/ibr/inc/nfpa/nfpa.45.2024.pdf) | pdf | 3.3.61; 7.3.1; 7.4.1; 7.4.8; 7.4.9; 10.1.2; 10.1.4.1; 10.1.5; 10.1.6; 10.2.3 to 10.2.5; 11.2.1.6; 11.3.3.4; 11.3.3.6 to 11.3.3.8; A.11.2.1.5 |
| ANSI Z136.1 sample pages ([LIA](https://www.lia.org/sites/default/files/pdf/ansi-standards/samples/Sample%20-%20Z136.1%20-2022-Print.pdf)) and university laser manuals ([Purdue](https://www.purdue.edu/REM/documents/programs/laserguide.pdf), [University of Washington](https://www.ehs.washington.edu/system/files/resources/lasermanual.pdf)) | pdf | MPE, NOHD and OD formulas in `safety_calcs.py`. Screening only; the LSO decides |
| [OSHA 1910.134](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.134) | web | 19.5 % oxygen-deficiency definition |
| NIOSH CIB 65, *Occupational Exposure to Carbon Nanotubes and Nanofibers* (2013), DOI [10.26616/NIOSHPUB2013145](https://doi.org/10.26616/NIOSHPUB2013145) | cited by DOI | REL of 1 µg/m3 respirable elemental carbon, 8 h TWA; NIOSH Method 5040 |
| NFPA 55, NFPA 86, NFPA 70, NFPA 79, UL 508A, ISO 10218-1/-2, ANSI/A3 R15.08, ISO/TS 15066, ISO 13850 | named only | EHS decides which apply |
| University gas-safety guides used to cross-check readings: [Stanford gas cabinets](https://web.stanford.edu/dept/EHS/cgi-bin/lcst/docs/Gas_Cabinets.pdf), [UM-Dearborn compressed gases](https://umdearborn.edu/sites/default/files/unmanaged/pdf/ehs/process-for-evaluating-compressed-gases-in-a-laboratory2.pdf), [Oklahoma State cylinders](https://ehs.okstate.edu/site-files/documents/lab_compressed_gas_cylinders.pdf), [Purdue NFPA 45 chapter](https://www.chem.purdue.edu/docs/chemsafety/chem/chap8-NFPA-45.pdf) | pdf | cross-checks only; nothing rests on them alone |

## Gas properties and recipes

| Source | How | Used for |
|---|---|---|
| PubChem entries for hydrogen and ethylene (PUG View) | web | LFL, UFL, autoignition temperatures in `safety_calcs.py` |
| D. Copic et al., *JoVE* 65 (2012) e3980, DOI [10.3791/3980](https://doi.org/10.3791/3980) | Crossref metadata | a published forest recipe (H2 100, He 400, C2H4 100 sccm at 775 °C) |
| D. N. Hutchison et al., *J. Microelectromech. Syst.* 19 (2010), DOI [10.1109/JMEMS.2009.2035639](https://doi.org/10.1109/JMEMS.2009.2035639) | Crossref metadata | the PIs' nanotube-templated microfabrication (shared-use plan) |

## Policy and NSF

| Source | How | Used for |
|---|---|---|
| OSTP/OMB M-26-16 (July 21, 2026), [`reference/policy/`](../../reference/policy/README.md) | pdf | quotes on pp. 6, 7 and 10 in `proposal/shared-use-plan.md`, checked against the PDF text |
| NSF, [Statement of NSF priorities](https://www.nsf.gov/updates-on-priorities) (April 18, 2025) | web | the broadening-participation sentence quoted in the shared-use plan |
| NSF 27-500 (MRI), summary in [`nsf-27-500.md`](../../.claude/skills/proposal-consistency-check/nsf-27-500.md) | repo | what MRI does not fund; Instrument Management Plan items; no user letters; over $1.4 million rules |

## Vendor pages (BOM)

Prices and dates are in [`bom.csv`](bom.csv), in `price_basis` and `price_date`.
- **Fetched (2026-11-22)**: prices that digital-alloy-lab fetched for the same parts on that date.
- **Snippet**: seen in search results on 2026-12-09.
- Pages that blocked this runner:
  - McMaster-Carr: empty, then 403 through the lab Pi;
  - Kele: 403;
  - Airgas: header overflow on plain fetch.

## Not available this session

- **Edison Scientific:** the API returned 403 at login, so the queries in [`edison/`](edison/) were
  not run. The literature was searched by hand.
- **Google Scholar:** not used.
