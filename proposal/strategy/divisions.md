<!-- memo-quotes: M-26-16 -->
# Which NSF unit should manage the MRI proposal: the top three, with contacts

Sterling's comment on the narrated video v3 at 11:06 (question 6, "the NSF division that would
manage it"): "figure out the best division (top three) including PMs."

**Status: agent-proposed (DEC-184), for Sterling and Rob to accept or change.** Built 2026-12-12 from
public NSF pages and NSF's public award API ([`fetch_nsf_awards.py`](fetch_nsf_awards.py), which
writes [`data/nsf_mri_awards.csv`](data/nsf_mri_awards.csv), [`data/analog_awards.csv`](data/analog_awards.csv)
and [`out/unit_stats.json`](out/unit_stats.json)). Names are public NSF staff names from award records
and program pages. No e-mail addresses or phone numbers are kept here.

## The answer

In Research.gov, NSF 27-500 proposals name a directorate and then a managing unit. NSF's instructions
say: "If available, select the managing unit most relevant to the primary research objectives for your
requested instrument." and "You may select and save more than one NSF managing unit to consider your
proposal." ([Research.gov steps for MRI, 2026-11-20](https://www.nsf.gov/funding/opportunities/mri-major-research-instrumentation-program/updates/120539)).

**Recommendation: select MPS Materials Research first and ENG CMMI second. Keep ENG CBET as the third
choice, for a proposal that leads with the reactor rather than the forest.**

| Rank | Research.gov choice | Who manages its MRI awards (public award records, July 2024 on) | Why it fits | What weakens it |
|---|---|---|---|---|
| 1 | MPS → **Materials Research** (MRS; the Division of Materials Research, DMR, before NSF's 2026 reorganization) | **Krystle Wilson** (15 of 22 MRI awards), **Beth Masimore** (7 of 22) | 9 of the 21 proposed science questions ask how growth conditions set a carbon material's structure (SQ-01, 02, 03, 07, 32, 33, 34, 35, 72). The Ceramics program covers "inorganic carbon-based materials" and lists "Nucleation and growth of thin films" and "Deposition techniques". 8 of its 68 MRI awards since 2022 were development awards (CMMI: 7 of 61), and 15 of the 68 were within 3 % of this request's range. | The Ceramics page says machine learning "should play a supporting role and not be the primary focus". Write AI as the instrument's tool, and the growth science as the aim. |
| 2 | ENG → **Civil, Mechanical and Manufacturing Innovation** (CMMI) | **Lesley Sneed** (30 of 31) | 10 of the 21 questions are mechanics: indentation, cyclic loading, bending on foil, growth under load (SQ-04, 05, 06, 51 to 55, 71, 73). MAMS "supports research related to material response, including contact, fracture, and fatigue"; AMDO names "robotics, artificial intelligence" as of special interest. CMMI's recent development MRIs are the closest in kind: a metal printer "with In-situ Characterization and Closed-loop Control" ([2510512](https://www.nsf.gov/awardsearch/show-award/?AWD_ID=2510512)) and "Machine-Learning Assisted" fiber deposition ([2509047](https://www.nsf.gov/awardsearch/show-award/?AWD_ID=2509047)). | Growth chemistry and the reactor are outside its mechanics programs, so reviewers may read the instrument as materials synthesis. |
| 3 | ENG → **Chemical, Bioengineering, Energy and Transport Systems** (CBET) | **Fangyu Cao** (15 of 18) | The reactor questions: run-to-run variation (SQ-08), gas preheat against substrate temperature (SQ-31) and the water window (SQ-35). Chemical Process Systems "spans reaction engineering and molecular thermodynamics; reactor design; catalysis" and supports "in situ and operando characterization" and "process design and optimization that uses tools such as artificial intelligence, machine learning". | Its MRI record is mostly acquisitions: 2 development awards of 36 since 2022, both analytical (an optical super-resolution instrument and a $4.0M mass spectrometry platform). |

**If the science questions change, so does the order.** The order counts the questions as proposed
in [`requirements/questions.yaml`](../../requirements/questions.yaml); none is accepted yet. If Rob
keeps mainly the mechanics questions (the SQ-5x set), put CMMI first and Materials Research second. If he
keeps mainly the gas-phase and reactor questions, CBET moves up to second.

**Fourth, and not recommended: MPS Chemistry** (CHE; Tanya Whitmer 18 and Catherine Costello 11 of its
29 MRI awards since July 2024). Its development MRIs are spectrometers and microscopes (for example
[2117616](https://www.nsf.gov/awardsearch/show-award/?AWD_ID=2117616) and
[2511211](https://www.nsf.gov/awardsearch/show-award/?AWD_ID=2511211)), and none of the 21
questions is mainly chemistry. **Not a fit: CISE** (OAC, CST, CPIS). All 18 of CPIS's MRI awards since
2022 are computing clusters or computing platforms, and this instrument's software runs on one
workstation.

## Who to contact, from public NSF pages only

- **The MRI program itself.** NSF 27-500 gives only the program's shared contact address and says
  "For up-to-date contacts, see the MRI webpage"; the [MRI page](https://www.nsf.gov/funding/opportunities/mri-major-research-instrumentation-program)
  also gives only that address. The MRI town hall pages of 2026-12-09 and 2026-12-10 say "Contact
  Joseph Whitmeyer" ([town hall, 2026-12-09](https://www.nsf.gov/events/nsf-major-research-instrumentation-town-halls/2026-12-09)).
  MRI sits in the Office of Integrative Activities' [Integrative Research and Incubation section](https://www.nsf.gov/od/oia/integrative-research-incubation),
  whose page names no one.
- **Materials Research.** [Unit page](https://www.nsf.gov/mps/materials-research). MRI program
  managers on its awards: Krystle Wilson and Beth Masimore. [Ceramics](https://www.nsf.gov/funding/opportunities/cer-ceramics)
  lists a "Ceramics Program" team, not a person. [Solid State and Materials Chemistry](https://www.nsf.gov/funding/opportunities/solid-state-materials-chemistry)
  names Birgit Schwenzer, Program Director.
- **CMMI.** [Unit page](https://www.nsf.gov/eng/civil-mechanical-manufacturing-innovation). MRI program
  manager on its awards: Lesley Sneed. [MAMS](https://www.nsf.gov/funding/opportunities/mams-mechanics-advanced-materials-systems)
  and [AMDO](https://www.nsf.gov/funding/opportunities/amdo-advanced-manufacturing-design-operations)
  list program teams, not people.
- **CBET.** [Unit page](https://www.nsf.gov/eng/chemical-bioengineering-energy-transport-systems). MRI
  program manager on most of its awards: Fangyu Cao (15 of 18 since July 2024). [Chemical Process Systems](https://www.nsf.gov/funding/opportunities/chemical-process-systems)
  lists a "CPS Program Team".

The program manager on an award is the "Program Manager" line of its public award page (each award id
below links to it; NSF's award API returns the same name). Staff move between programs, so check the
names on the unit pages before writing. In 2026's MRI awards (the latest in the data is dated
2026-08-31), Krystle Wilson managed all 6 of Materials Research's and Lesley Sneed all 8 of CMMI's;
Beth Masimore's latest was in August 2025. CBET's 5 were split: Fangyu Cao 2, Catherine Walker 2 and
Steve Zehnder 1.

A draft introductory e-mail to Krystle Wilson is in
[`outreach/nsf/mri-program-officer-intro.txt`](../../outreach/nsf/mri-program-officer-intro.txt), for
Sterling to send or not. It asks the two things this ranking can't settle from public pages: which managing unit or units to
select (Materials Research alone, or with CMMI added), and whether the integrated instrument reads as
development. NSF 27-500 has no tracks, so the draft names none.

## MRI awards by unit since 2022

From NSF's award API, a keyword search for MRI (awards starting 2022-01-01 or later, helium recovery
awards excluded). Counts are lower bounds, because the keyword search misses awards whose title and
abstract never say MRI. "In range" means within 3 % of this proposal's request, $735,097 to $1,074,612
([overview](../../docs/overview.md), question 33).

| Unit | MRI awards | Median award | In range | Development | Since July 2024 | Program managers since July 2024 |
|---|---|---|---|---|---|---|
| MPS Materials Research (MRS, with DMR) | 68 | $549,877 | 15 | 8 | 22 (4 development) | Krystle Wilson 15, Beth Masimore 7 |
| ENG CMMI | 61 | $589,262 | 12 | 7 | 31 (4 development) | Lesley Sneed 30, Kiran Solanki 1 |
| ENG CBET | 36 | $581,289 | 6 | 2 | 18 (1 development) | Fangyu Cao 15, Catherine Walker 2, Steve Zehnder 1 |
| MPS Chemistry (CHE) | 90 | $397,489 | 9 | 5 | 29 (1 development) | Tanya Whitmer 18, Catherine Costello 11 |
| ENG ECCS | 25 | $762,500 | 9 | 3 | 11 (1 development) | Margaret Kim 6, and three others |
| CISE CST | 20 | $1,157,498 | 5 | 6 | 11 (4 development) | Deepankar Medhi 11 |
| CISE CPIS | 18 | $909,242 | 7 | 2 | 9 (0 development) | Andrey Kanaev 9 |

## Precedents: awards that look like this one

| Award | Year | Unit | Program manager | Amount | Institution | Title | Why it's relevant |
|---|---|---|---|---|---|---|---|
| [2510512](https://www.nsf.gov/awardsearch/show-award/?AWD_ID=2510512) | 2025 | CMMI | Lesley Sneed | $650,000 | University of Louisiana at Lafayette | MRI: Track 1 Development of Metal 3D Printing Research Instrument with In-situ Characterization and Closed-loop Control Capability | a development MRI for a process tool with in-situ characterization and closed-loop control |
| [2509047](https://www.nsf.gov/awardsearch/show-award/?AWD_ID=2509047) | 2025 | CMMI | Lesley Sneed | $582,289 | Mississippi State University | MRI: Track 1 Development of Machine-Learning Assisted Continuous Fiber Deposition for Multi-Material Additive Manufacturing | machine learning steering a deposition process |
| [2216298](https://www.nsf.gov/awardsearch/show-award/?AWD_ID=2216298) | 2022 | CMMI | Lesley Sneed | $410,900 | Northwestern University | MRI: Development of Multi-Material Printing and Multi-Modal Sensing Capabilities for Directed Energy Deposition | multi-modal in-situ sensing on a deposition tool |
| [2509529](https://www.nsf.gov/awardsearch/show-award/?AWD_ID=2509529) | 2026 | CMMI | Lesley Sneed | $600,678 | University of Texas at Austin | MRI: Acquisition of a Multimodal, MEMS-Based Nanoindenter | the commercial route for the measurement this instrument builds in |
| [2214855](https://www.nsf.gov/awardsearch/show-award/?AWD_ID=2214855) | 2022 | CMMI | Alex Leonessa | $586,231 | Arkansas State University | MRI: Acquisition of a Nanoindenter for Materials Science and Biomaterials Research | the same |
| [2018008](https://www.nsf.gov/awardsearch/show-award/?AWD_ID=2018008) | 2020 | Materials Research | Krystle Wilson | $637,898 | Stanford University | MRI: Development of Layered Quantum Materials Synthesis Facility | a development MRI for materials synthesis |
| [1726395](https://www.nsf.gov/awardsearch/show-award/?AWD_ID=1726395) | 2017 | Materials Research (DMR) | Guebre Tessema | $523,999 | Lehigh University | MRI: Development of a High Pressure Spatial CVD for Functional Materials | a development MRI for a custom CVD system |
| [1743343](https://www.nsf.gov/awardsearch/show-award/?AWD_ID=1743343) | 2017 | Materials Research (DMR) | Leonard Spinu | $547,399 | Texas A&M Engineering Experiment Station | MRI: Development of ... the Next Generation Nanomechanical Testing Laboratory | a development MRI for nanomechanical testing |
| [2320276](https://www.nsf.gov/awardsearch/show-award/?AWD_ID=2320276) | 2023 | Materials Research | Beth Masimore | $3,596,000 | University of Illinois Urbana-Champaign | MRI: Track 2 Acquisition of an Automated High-Throughput System for Combinatorial Design and Development of Complex Polymer Systems | automated, high-throughput synthesis |
| [2116265](https://www.nsf.gov/awardsearch/show-award/?AWD_ID=2116265) | 2021 | Materials Research (DMR) | Guebre Tessema | $547,830 | University of Washington | MRI: Acquisition of a High-Throughput Small Angle X-ray Scattering Instrument for Data-Driven Materials Design | high-throughput data for data-driven materials design |
| [2215267](https://www.nsf.gov/awardsearch/show-award/?AWD_ID=2215267) | 2022 | Materials Research (DMR) | Z. Ying | $1,298,294 | Lehigh University | MRI: Acquisition of a Plasma Focused Ion Beam System for Dynamic In-situ Micro-Mechanical Testing ... | in-situ micromechanical testing |
| [2117616](https://www.nsf.gov/awardsearch/show-award/?AWD_ID=2117616) | 2021 | CHE | Tanya Whitmer | $766,944 | Purdue University | MRI: Development of a Machine Learning Multimodal Ultrafast Optical Microscope | a development MRI built around machine learning |
| [1828355](https://www.nsf.gov/awardsearch/show-award/?AWD_ID=1828355) | 2018 | ECCS | Ale Lukaszew | $1,530,219 | University of Louisville | MRI: Development of a Multiscale Additive Manufacturing Instrument with Integrated 3D Printing and Robotic Assembly | a development MRI with robotic handling |
| [2026847](https://www.nsf.gov/awardsearch/show-award/?AWD_ID=2026847) | 2020 | CMMI (not MRI) | Tom Kuech | $657,420 | University of Missouri-Columbia | Discovering the Self-Assembly Mechanisms of Carbon Nanotube Forests Using an Intelligent Autonomous Research Robot | CMMI has funded research on CNT forests with an autonomous robot |

What the precedents say: development MRIs for process tools with in-situ sensing and closed-loop control
have gone through CMMI (three since 2022), and development MRIs for synthesis and for custom CVD through
Materials Research. Nanoindenter acquisitions went through CMMI. No award found combines growth,
in-situ characterization and at-line mechanical testing in one instrument.

## How the national priorities memo fits each unit

The memo (OSTP/OMB M-26-16, in [`reference/policy/`](../../reference/policy/README.md)) asks agencies;
it does not require anything of proposers. The section-by-section mapping and what not to claim are in
[`proposal/national-priorities.md`](../national-priorities.md).

- **All three.** "Integration of AI with Scientific Instrumentation" asks agencies to invest in
  "robotics, automated laboratories" (M-26-16, p. 6) and to "drive the redesign of these instruments with
  open interfaces, standardized data formats, and cross-vendor interoperability" (M-26-16, p. 6). It also
  asks agencies to "fund research that uses AI as a new instrument of scientific discovery, not merely as
  a tool to augment existing capabilities" (M-26-16, p. 5).
- **Materials Research.** The Chemistry and Materials Science priority names "the structure,
  properties, synthesis, and characterization of materials" (M-26-16, p. 3).
- **CMMI.** The Engineering Sciences priority names "solid mechanics and the mechanics of materials"
  (M-26-16, pp. 3-4).
- **CBET.** The same Chemistry and Materials Science priority names "catalysis, synthesis, and reaction
  mechanisms" (M-26-16, p. 3).

Don't stretch it: the instrument is not a user facility, a foundation model or a large-scale experiment <!-- overreach: ok -->
(section 4 of `national-priorities.md`).

## Sources

- NSF 27-500, MRI solicitation: <https://www.nsf.gov/funding/opportunities/mri-major-research-instrumentation-program/nsf27-500/solicitation>
- Research.gov steps for MRI (managing unit): <https://www.nsf.gov/funding/opportunities/mri-major-research-instrumentation-program/updates/120539>
- Unit and program pages, as linked above (read 2026-12-12).
- NSF award API: <https://api.nsf.gov/services/v1/awards.json> (fields listed in `fetch_nsf_awards.py`).
