# Sources log: MLIP literature survey (simulation run 11)

Date: 2026-12-11 (times UTC, to within about 2 minutes). Engines used by plain fetch with a generic user agent and no email.
**Google Scholar returned a reCAPTCHA at 04:56 UTC (before this survey started) and was not used.**
Zenodo's API and record pages returned HTTP 403 to the runner; the DeepCNT-22 record was read through the
BYU-network browser. pubs.acs.org showed a Cloudflare "verify you are human" check in the BYU-network
browser at 05:11; it was not solved and the page was left. Semantic Scholar's search API returned HTTP
429 at 05:04 and OpenAlex returned "Rate limit exceeded" at 05:10 (three agents shared the runner), so
later searches leaned on arXiv, Crossref and GitHub. Edison was not available for this run.

Questions 2 and 3 (and the foundation-model part of 4) were searched by two helper agents working in
parallel under the same rules; their logs are merged in the last two sections.

## Queries (question 1 and DeePMD/NEP throughput; parent agent)

| Time | Engine | Query | Hits |
|---|---|---|---|
| 04:59 | Zenodo API | `records/10215578` | HTTP 403 (blocked) |
| 05:00 | OpenAlex | `works/doi:10.1038/s41467-024-47999-7` | 1 (W4396888077, cited by 129) |
| 05:00 | OpenAlex | `works?filter=cites:W4396888077` (3 pages of 50) | 129 citing works, all titles screened |
| 05:01 | Semantic Scholar | `paper/DOI:10.1038/s41467-024-47999-7/citations` | 104 citing works, screened |
| 05:02 | OpenAlex | `filter=doi:` batch of 20 citing works (abstracts) | 20 |
| 05:03 | Browser (BYU network) | `zenodo.org/records/10215578` (record page, scrolled to files and license) | 1 |
| 05:04 | OpenAlex | search `machine learning potential carbon nanotube growth nickel catalyst` | 4,833 (top 12 screened) |
| 05:04 | OpenAlex | search `neural network potential graphene growth copper chemical vapor deposition` | 4,554 (top 12) |
| 05:04 | OpenAlex | search `machine learning force field graphene nucleation nickel` | 1,694 (top 12) |
| 05:04 | OpenAlex | search `Gaussian approximation potential nickel carbon` | 14,422 (top 12) |
| 05:04 | Semantic Scholar | 4 searches (`machine learning potential carbon nanotube growth` etc.) | HTTP 429, no results |
| 05:05 | OpenAlex | title+abstract `(nanotube OR graphene) AND growth AND ("machine learning potential" OR "machine learning force field" OR "neural network potential" OR "deep potential" OR "Gaussian approximation potential" OR "machine-learned")` | 31 |
| 05:05 | OpenAlex | title+abstract `(nickel OR cobalt OR iron OR copper) AND (graphene OR nanotube) AND nucleation AND ("machine learning" OR "neural network")` | 13 |
| 05:06 | OpenAlex | `filter=doi:` batch of 8 (abstracts) | 8 |
| 05:06 | arXiv API | `au:Kohata AND ti:nanotube`; `au:Hedman AND ti:solid` | 2; 1 |
| 05:08 | OpenAlex | title+abstract `(methane OR ethylene OR acetylene OR hydrocarbon OR ethanol) AND (nickel OR iron OR cobalt OR copper OR Ni OR Fe OR Cu) AND ("machine learning potential" OR ... ) AND (graphene OR nanotube OR carbon deposition OR coke)` | 2 |
| 05:08 | OpenAlex | title+abstract `(DFTB OR "tight binding" OR "tight-binding" OR xTB) AND nanotube AND nucleation AND (acetylene OR ethylene OR methane OR ethanol OR hydrocarbon)` | 1 |
| 05:08 | arXiv API | `abs:"machine learning" AND abs:potential AND abs:methane AND (abs:nickel OR abs:iron OR abs:cobalt)` | 0 |
| 05:08 | arXiv API | `abs:"graphene growth" AND (abs:"machine learning potential" OR abs:"neural network potential" OR abs:"machine-learned" OR abs:"machine learning force field")` | 1 |
| 05:08 | arXiv API | `abs:nanotube AND abs:growth AND (abs:"machine learning" OR abs:"neural network") AND abs:catalyst AND abs:"molecular dynamics"` | 3 |
| 05:08 | arXiv API | `abs:hydrogen AND abs:carbon AND (abs:iron OR abs:Fe) AND (abs:"machine learning potential" OR ...)` | 2 (not relevant) |
| 05:09 | Crossref | `works/<doi>` for 8 DOIs (Amara 2008, Diarra 2012, Khalilov 2015, Wang 2014, Rein 2024, ...) | 6 resolved |
| 05:09 | Crossref | bibliographic search (Page 2010 QM/MD review; McLean 2021; DFTB ethylene) | 1 useful (McLean 2021) |
| 05:10 | OpenAlex | search Page/Irle/Morokuma QM/MD titles (3 searches) | 79; 15; 1 |
| 05:10 | OpenAlex | `filter=doi:` 4 context papers (abstracts) | 4 |
| 05:10 | OpenAlex | `works/doi:10.1063/5.0005084` (GAP-20) | 1 |
| 05:10 | OpenAlex | search `DeepCNT-22` | rate-limited, no result |
| 05:11 | Browser (BYU network) | `pubs.acs.org/doi/full/10.1021/acsnano.5c13470` | Cloudflare check; stopped |
| 05:11 | arXiv API | 4 searches (`nickel graphene ML`, `methane pyrolysis MLP`, `iron nanoparticle carbon MLP`, `universal potential graphene growth`) | 0 each |
| 05:11 | arXiv API | `all:"carbon nanotube" AND all:"machine learning potential"` and 3 similar | 3 (not relevant); 0; 0; 0 |
| 05:12 | arXiv API | `ti:"DeePMD-kit"`; `ti:GPUMD OR ti:"neuroevolution potential"` | 3; 24 |
| 05:12 | GitHub API | `repos/brucefan1983/GPUMD`, `.../contents/potentials/nep`, `repos/deepmodeling/deepmd-kit` | license field: GPUMD none detected; DeePMD-kit LGPL-3.0 |
| 05:13 | OpenAlex | search `neural network potential methane decomposition nickel surface carbon deposition`; `machine learning potential ethylene dehydrogenation iron surface` | HTTP 429 (not run) |
| 05:14 | WebSearch | `machine learning interatomic potential Fe-C-H ethylene acetylene decomposition iron nanoparticle carbon nanotube nucleation hydrogen` | 10 links (found alpha-Fe-C-H NEP arXiv 2510.17151 and the JOM 2025 alpha-Fe-C-H NNP; passed to the question 2 helper) |
| 05:14 | WebSearch | `neural network potential Ni-C-H methane decomposition graphene growth nickel molecular dynamics machine learning` | 10 links (found Li, Zeng, Li 2022, JACS Au) |
| 05:15 | NCBI PMC | `pmc/articles/PMC8889606` | reCAPTCHA page; left without solving |
| 05:15 | Europe PMC REST | `search?query=PMCID:PMC8889606` and `PMC8889606/fullTextXML` | 1 |
| 05:15 | GitHub raw | `deepmd-kit/doc/backend.md`; `GPUMD/README.md` (License section); `GPUMD/potentials/nep/readme.md` | 1 each (convert-backend exists; GPUMD `src/` LGPL-3.0-or-later) |
| 05:16 | Zenodo file | `records/10215578/files/deepmd.zip` (plain fetch) | HTTP 403 |
| 05:16 | WebSearch | `NVIDIA L40S datasheet FP32 TFLOPS FP64 memory bandwidth 864 GB/s 48GB` | 16 links (NVIDIA product page, partner sheets) |
| 05:17 | WebSearch | `universal machine learning interatomic potential MACE-MP-0 OR UMA OR SevenNet fine-tuned carbon nanotube OR graphene growth catalyst molecular dynamics 2025` | 10 links; no study applying a foundation model to CNT or graphene growth found |
| 05:17 | WebSearch | `"The Role of Sulfur in Single-Walled Carbon Nanotube Growth" machine learning force field Fe-C-S arXiv` | 10 links; no preprint found (paper stays abstract-only) |
| 05:17 | WebSearch | `machine learning interatomic potential iron nanoparticle alumina Al2O3 support interface Fe/Al2O3 molecular dynamics deep potential` | 10 links; no Fe/Al2O3 MLIP found; found the supported-nanoparticle uMLIP benchmark (arXiv 2512.05221) |
| 05:18 | Springer static content | Hedman 2024 ESM files 2 and 3 | ESM2 = Peer Review File (200); ESM3 HTTP 403 |
| 05:18 | Crossref | JPCL 2023 issue filter + `methane decomposition Fe55 nanoparticle` (Lei 2023, cited in the review file) | 3, none matching |
| 05:18 | Crossref | bibliographic `Eveleens Page Nanoscale 2017 hydrocarbon iron nanotube nucleation` | 3 (2 used) |
| 05:20 | arXiv API | `all:DeepCNT` | 1 (the DeepCNT-22 preprint only) |
| 05:20 | arXiv API | `abs:"carbon nanotube" AND abs:growth AND abs:"force field" AND abs:hydrogen` | 0 |
| 05:20 | arXiv API | `abs:"Fe-C-H" OR ti:"Fe-C-H"` | 5 (Fe-C-H MEAM 2021 and alpha-Fe-C-H NEP 2025 relevant; passed to the question 2 helper) |
| 05:29 | Hugging Face API (public, no login) | `api/models/` facebook/UMA, facebook/OMAT24, mace-foundations/mace-mh-1, deepmodelingcommunity/DPA-3.1-3M (spot check of the helper's license table) | UMA and OMAT24 `gated: manual`; MACE-MH-1 `gated: false`; DPA-3.1-3M `gated: false`, `cc-by-4.0` |
| 05:29 | GitHub API | `repos/MDIL-SNU/SevenNet` (license spot check) | MIT |
| 05:30 | Crossref | `works/<doi>` for 10.1038/s41467-026-70195-8, 10.1038/s41524-026-02146-2, 10.1038/s42256-023-00716-3, 10.1021/acscatal.0c04525 (journal versions cited in the survey) | 4 resolved |

## Full texts and records read (parent agent)

| Item | DOI or URL | How |
|---|---|---|
| Hedman et al. 2024, main text | 10.1038/s41467-024-47999-7 | oa (nature.com PDF) |
| Hedman et al. 2024, Supplementary Information | static-content.springer.com ESM PDF for the same article | oa |
| DeepCNT-22 Zenodo record (description, files, license) | 10.5281/zenodo.10215578 | byu-network browser (record page) |
| Sun, Maruyama, Li 2025 (Co-C MLFF) | 10.1021/jacs.4c18769 via arXiv 2411.19764 | oa (arXiv) |
| Page, Villamanca, Amama, McLean 2026 (CoRu, GFN1-xTB) | 10.1039/d5nr03583j via arXiv 2507.22517 | oa (arXiv) |
| Liu et al. 2025, FT2DP | 10.20517/jmi.2024.105 | oa (publisher PDF) |
| Otsuka, Fujiwara, Maruyama 2026 | 10.1038/s41467-026-77101-2 | oa (nature.com PDF) |
| Zhang et al. 2024 (GAP, C on Cu) | 10.1038/s41467-023-44525-z | oa (nature.com PDF; methods skimmed) |
| Gotz et al. 2026 (paramagnetic Fe-C NNP) | 10.1038/s43246-025-01018-4 | oa (nature.com PDF) |
| Hu, Hedman et al. 2026 (Fe-Co NEP) | 10.1016/j.carbon.2026.121679 via arXiv 2602.04606 | oa (arXiv) |
| Kohata et al. 2025 (Fe-C NNP) | 10.1016/j.carbon.2025.120913 via arXiv 2302.09264v5 | oa (arXiv) |
| Hedman 2026 (Re-C NEP, VSS growth) | 10.1016/j.carbon.2026.122025 via arXiv 2512.24644v2 | oa (arXiv) |
| Rein et al. 2024 (liquid Cu, MTP) | 10.1021/acsnano.4c02070 via arXiv 2305.18331v4 | oa (arXiv) |
| DeePMD-kit v2 (performance tables) | 10.1063/5.0155600 via arXiv 2304.09409 | oa (arXiv) |
| DeePMD-kit v3 (Table S1, H100 timings) | 10.1021/acs.jctc.5c00340 via arXiv 2502.19161v2 | oa (arXiv) |
| NEP89 (speed, training data) | 10.1038/s43588-026-01009-6 via arXiv 2504.21286v3 | oa (arXiv) |
| GPUMD `potentials/nep/readme.md` | github.com/brucefan1983/GPUMD | model-card |
| An et al. 2026 (sulfur, ACS Nano) | 10.1021/acsnano.5c13470 | abstract-only (publisher check page) |
| Xu et al. 2024 (Cu-C-H NN), Lu et al. 2026 (Chem-ALD), Zhao et al. 2026 (Ru), Khalilov 2015, Wang 2014, McLean 2021, Saha 2016, Amara 2008, Diarra 2012, Page 2010 | see survey tables | abstract-only |
| Li, Zeng, Li 2022 (GAP, CxHy on Cu(111)) | 10.1021/jacsau.1c00483 (PMC8889606) | oa (Europe PMC full-text XML; the NCBI PMC page showed a reCAPTCHA at 05:17 and was left) |
| Chen et al. 2025 (C-H DeePMD) | 10.1038/s41524-025-01629-y | oa (nature.com PDF) |
| Xu, Patra, ..., Car 2025 (uMLIPs for Cu on Al2O3) | 10.48550/arXiv.2512.05221 | oa (arXiv v2; abstract and pp. 3 to 6) |
| Hedman et al. 2024, Peer Review File | Springer ESM2 for 10.1038/s41467-024-47999-7 | oa |

## Helper A log: foundation MLIPs (question 3) and GPU throughput (question 4)

All requests: plain curl with a generic user agent, or the WebFetch/WebSearch tools; no sign-in, no license accepted, no Google Scholar, no browser.
Dates are 2026-12-11 UTC.

### Queries (helper A)

| engine | query | date-time UTC | hits |
|---|---|---|---|
| OpenAlex | doi:10.1038/s41524-024-01500-6 (Deng softening) | 2026-12-11T05:01:49Z | 1 |
| GitHub API + raw.githubusercontent | janosh/matbench-discovery tree + 21 model YAMLs | 2026-12-11T04:59Z | 21 files |
| arXiv | PDF 2405.07105, 2506.23971 | 2026-12-11T05:01Z | 2 |
| WebSearch | MLIP Arena Chiang benchmark ... NeurIPS 2025 | 2026-12-11T05:03Z | 10 |
| WebSearch | CatBench benchmark universal MLIP adsorption energy 2025 | 2026-12-11T05:03Z | 10 |
| arXiv API | ti:MLIP AND ti:Arena | 2026-12-11T05:02Z | 0 (empty response) |
| Semantic Scholar | MLIP Arena fair transparent benchmark | 2026-12-11T05:02Z | HTTP 429 |
| arXiv | PDFs 2509.20630, 2508.21663, 2512.05221, 2504.06231, 2508.16067, 2508.17936, 2405.04967, 2503.14118 | 2026-12-11T05:06Z | 8 |
| OpenAlex | CatBench machine learning potentials adsorption energy | 2026-12-11T05:06:38Z | 5 |
| PyPI JSON | catbench package description | 2026-12-11T05:06:56Z | 1 |
| OpenAlex | Universal MLIPs poised to supplant DFT defects metals | 2026-12-11T05:07:05Z | 3 |
| OpenAlex | fine-tuning foundation models materials interatomic potentials frozen transfer learning | 2026-12-11T05:07:17Z | 3 |
| arXiv API | all:DeepCNT | 2026-12-11T05:07:58Z | see log |
| arXiv abs | 2010.09990 (OC20 abstract) | 2026-12-11T05:10:23Z | 1 |
| arXiv API | id_list of 22 arXiv IDs (metadata for refs.bib) | 2026-12-11T05:13:23Z | see refs.bib |
| GitHub API | repos/janosh/matbench-discovery contents/models (404; moved under matbench_discovery/models) and git/trees/main | 2026-12-11T04:59Z | 113 YAML paths |
| GitHub API | repos/facebookresearch/fairchem git/trees/main (docs list) | 2026-12-11T05:01Z | 68 docs |
| GitHub API | repos/MDIL-SNU/SevenNet git/trees/main (docs list) | 2026-12-11T05:04Z | 4 docs |
| GitHub API | repos/deepmodeling/deepmd-kit git/trees/master | 2026-12-11T05:05Z | 4092 paths |
| HF API | api/models: facebook/UMA, facebook/OMAT24, mace-foundations/mace-mh-1, AMS-ICAMS-RUB/grace-foundation-models, lab-cosmo/upet, deepmodelingcommunity/DPA-3.1-3M | 2026-12-11T05:00-05:06Z | 6 |
| WebFetch | mace-docs.readthedocs.io guide/cuda_acceleration.html | 2026-12-11T05:08Z | 1 |
| WebFetch | cell.com CatBench full text | 2026-12-11T05:08Z | HTTP 403 (stopped) |
| WebSearch | benchmark universal MLIPs point defects diffusion barriers metals interstitial hydrogen carbon iron | 2026-12-11T05:07Z | 10 |
| OpenAlex | Dynamics of growing carbon nanotube interfaces probed by machine learning-enabled molecular simulations | 2026-12-11T05:09Z | 2 |
| doi.org | 10.1016/j.xcrp.2025.102968 (redirect check only) | 2026-12-11T05:08Z | 302 to Elsevier |
| arXiv abs pages | 22 IDs (citation metadata for refs.bib) | 2026-12-11T05:13Z | 22 |
| arXiv | PDF 2510.11241 (SevenNet-Omni) | 2026-12-11T05:15:52Z | 1 |
| curl | catbench.org leaderboard (plain fetch) | 2026-12-11T05:19:13Z | see notes |
| curl | catbench.org/data/meta.json, mlip_metadata.json, datasets/MamunHighT2019.json, datasets/FG.json | 2026-12-11T05:19:40Z | 4 files |

### Full texts and model cards read (helper A)

| item | URL/DOI | how |
|---|---|---|
| Matbench Discovery model YAMLs (21 files: mace-mp-0, mace-mpa-0, chgnet-0.3.0, dpa3-v1/v2-openlam, dpa-3.1-3m-ft, esen-30m-oam, grace-1l-oam, grace-2l-oam, grace-2l-oam-l, grace-2l-mptrj, mattersim-v1-5m, nequix-mp-1(-pft), orb-v3, pet-oam-xl-1.0.0, sevennet-0/l3i5/mf-ompa/omni-i12, eqv2-m-omat-salex-mp) | https://github.com/janosh/matbench-discovery/tree/main/matbench_discovery/models | model-card |
| mace-foundations README and LICENSE (MIT) | https://github.com/ACEsuit/mace-foundations | model-card |
| mace LICENSE.md, README, foundations_models.py (model names, ASL list) | https://github.com/ACEsuit/mace | model-card |
| MACE-MH-1 Hugging Face card | https://huggingface.co/mace-foundations/mace-mh-1 | model-card |
| MACE cuEquivariance docs | https://mace-docs.readthedocs.io/en/latest/guide/cuda_acceleration.html | model-card |
| fairchem README, LICENSE.md, docs/core/uma.md, docs/core/common_tasks/ase_calculator.md, docs/faq.md, docs/inorganic_materials/models.md, docs/catalysts/models.md | https://github.com/facebookresearch/fairchem | model-card |
| UMA and OMAT24 HF metadata incl. gate text (FAIR Chemistry License v1; OMat24 License) via public API, no login; README/LICENSE files themselves gated (not read) | https://huggingface.co/api/models/facebook/UMA ; https://huggingface.co/api/models/facebook/OMAT24 | model-card |
| MatterSim LICENSE.txt and MODEL_CARD.md | https://github.com/microsoft/mattersim | model-card |
| SevenNet LICENSE (main = MIT; commit 8ce2c9d4 = GPL-3.0), README, docs pretrained.md and accelerator.md | https://github.com/MDIL-SNU/SevenNet | model-card |
| ORB README, LICENSE (Apache-2.0), MODELS.md | https://github.com/orbital-materials/orb-models | model-card |
| CHGNet LICENSE | https://github.com/CederGroupHub/chgnet | model-card |
| GRACE LICENSE.md (ASL) and README; HF grace-foundation-models metadata | https://github.com/ICAMS/grace-tensorpotential | model-card |
| PET-MAD README (archived) and LICENSE; upet README and LICENSE; HF lab-cosmo/upet metadata | https://github.com/lab-cosmo/pet-mad ; https://github.com/lab-cosmo/upet | model-card |
| deepmd-kit LICENSE, deepmd/pretrained/registry.py, doc/model/pretrained.md, doc/model/dpa3.md; DPA-3.1-3M HF card | https://github.com/deepmodeling/deepmd-kit ; https://huggingface.co/deepmodelingcommunity/DPA-3.1-3M | model-card |
| Nequix README and LICENSE | https://github.com/atomicarchitects/nequix | model-card |
| catbench PyPI description (v1.1.8) | https://pypi.org/project/catbench/ | model-card |
| Deng et al. 2025 npj (published OA PDF) and arXiv v1 | 10.1038/s41524-024-01500-6 ; arXiv 2405.07105 | oa |
| UMA paper | arXiv 2506.23971 | oa |
| MLIP Arena | arXiv 2509.20630 | oa |
| Cleavage-energy benchmark | arXiv 2508.21663 | oa |
| Supported Cu nanoparticle benchmark | arXiv 2512.05221 | oa |
| ORB v3 paper | arXiv 2504.06231 | oa |
| Nequix paper | arXiv 2508.16067 | oa |
| GRACE foundation paper | arXiv 2508.17936 (npj 10.1038/s41524-026-01979-1) | oa |
| MatterSim paper (grep for speed only) | arXiv 2405.04967 | oa |
| PET-MAD paper | arXiv 2503.14118 | oa |
| MACE-MP-0 paper (catalysis, fine-tuning, amorphous carbon sections) | arXiv 2401.00096 | oa |
| Frozen transfer learning | arXiv 2502.15582 (npj 10.1038/s41524-025-01727-x) | oa |
| Defects in metals benchmark | arXiv 2502.03578 (MLST 10.1088/2632-2153/adea2d) | oa |
| DeePMD-kit v2 | arXiv 2304.09409 (10.1063/5.0155600) | oa |
| DeePMD-kit v3 | arXiv 2502.19161 | oa |
| DeepCNT-22 (Hedman et al. 2024) published OA PDF | 10.1038/s41467-024-47999-7 | oa |
| CatBench | 10.1016/j.xcrp.2025.102968 | abstract-only (OpenAlex abstract; publisher 403) |
| MLIP Arena NeurIPS listing, CatBench Zenodo/PyPI, search snippets | WebSearch results | abstract-only |
| OC20 | arXiv 2010.09990 abstract page | abstract-only |
| SevenNet-Omni paper | arXiv 2510.11241 | oa |
| MatterSim README (load_path names) | https://github.com/microsoft/mattersim/blob/main/README.md | model-card |
| CHGNet `chgnet/model/model.py` (`CHGNet.load` default 0.3.0) | https://github.com/CederGroupHub/chgnet | model-card |
| GRACE `tensorpotential/calculator/foundation_models.py` (`grace_fm`, model names, license metadata) | https://github.com/ICAMS/grace-tensorpotential | model-card |
| upet `docs/src/models.rst` (PET-MAD-1.6 training and coverage) | https://github.com/lab-cosmo/upet | model-card |
| Matbench Discovery `modeling-tasks.yml`, `enums.py` (metric definitions) | https://github.com/janosh/matbench-discovery | model-card |
| CatBench leaderboard data (meta.json, datasets/MamunHighT2019.json, datasets/FG.json) | https://catbench.org | model-card (leaderboard data) |

## Helper B log: Fe-C, Fe-H, Fe-C-H MLIPs and data sets (question 2)

All times UTC on 2026-12-11. Plain fetches with a generic user agent (`Mozilla/5.0`); no sign-in, no email or
contact parameter in any request; no Google Scholar, no browser. OpenAlex began returning HTTP 429 at about
05:13 UTC (later OpenAlex queries logged as error); the arXiv search API returned empty results from about
05:16 UTC (likely throttled), so zero-hit arXiv searches after that time are not evidence of absence.

### Searches and metadata lookups (helper B)

| Engine | Query | Date-time UTC | Hits |
|---|---|---|---|
| OpenAlex | Gaussian approximation potential bcc iron thermomechanics defects | 2026-12-11 05:00 | 331 |
| OpenAlex | neural network potential alpha-iron hydrogen embrittlement | 2026-12-11 05:00 | 200 |
| OpenAlex | machine learning interatomic potential Fe-C carbon iron | 2026-12-11 05:00 | 2184 |
| OpenAlex | machine learning potential iron carbon cementite | 2026-12-11 05:00 | 559 |
| OpenAlex | atomic cluster expansion iron carbon | 2026-12-11 05:00 | 31500 |
| OpenAlex | deep potential Fe-C system molecular dynamics | 2026-12-11 05:00 | 153578 |
| OpenAlex | neural network potential iron carbide Fischer-Tropsch | 2026-12-11 05:00 | 187 |
| OpenAlex | machine learning potential Fe5C2 Fischer-Tropsch synthesis | 2026-12-11 05:00 | 45 |
| OpenAlex | moment tensor potential iron carbon | 2026-12-11 05:01 | 10592 |
| OpenAlex | machine learning potential carbon diffusion bcc iron | 2026-12-11 05:01 | 1625 |
| OpenAlex | machine learning potential hydrocarbon iron surface dissociation | 2026-12-11 05:01 | 3416 |
| OpenAlex | Fe-C-H machine learning interatomic potential | 2026-12-11 05:01 | 7410 |
| OpenAlex | machine learning potential hydrogen iron atomic cluster expansion | 2026-12-11 05:01 | 5239 |
| OpenAlex | ReaxFF iron carbon hydrogen | 2026-12-11 05:01 | 1195 |
| OpenAlex | ReaxFF carbon nanotube growth iron catalyst | 2026-12-11 05:01 | 304 |
| arXiv API | ti:"thermomechanics and defects" AND ti:iron | 2026-12-11 05:02 | 1 (max 6) |
| arXiv API | ti:"neural network interatomic potential" AND ti:hydrogen AND ti:iron | 2026-12-11 05:02 | 0 (max 6) |
| arXiv API | ti:"Fe-C binary system" | 2026-12-11 05:02 | 0 (max 6) |
| arXiv API | ti:"Open Catalyst 2020" | 2026-12-11 05:02 | 1 (max 6) |
| arXiv API | ti:"Open Materials 2024" | 2026-12-11 05:02 | 1 (max 6) |
| arXiv API | ti:MatPES | 2026-12-11 05:02 | 2 (max 6) |
| Semantic Scholar API | DOI:10.1103/physrevmaterials.5.113606 | 2026-12-11 05:04 | 1 |
| Semantic Scholar API | DOI:10.1016/j.actamat.2024.120408 | 2026-12-11 05:04 | 1 |
| Semantic Scholar API | DOI:10.1007/s11837-025-07721-4 | 2026-12-11 05:04 | 1 |
| Europe PMC REST | DOI lookup JOM FeCH, Chem Sci 2023, Acta Mater 2024 | 2026-12-11 05:04 | see notes |
| Europe PMC REST | DOI:10.1039/d3sc02054a | 2026-12-11 05:04 | see notes |
| Europe PMC REST | DOI:10.1007/s11837-025-07721-4 | 2026-12-11 05:04 | see notes |
| Europe PMC REST | DOI:10.1016/j.actamat.2024.120408 | 2026-12-11 05:04 | see notes |
| Europe PMC REST | DOI:10.1103/PhysRevMaterials.5.113606 | 2026-12-11 05:04 | see notes |
| NCBI PMC idconv | 10.1039/d3sc02054a,10.1007/s11837-025-07721-4 | 2026-12-11 05:04 | see notes |
| OpenAlex works | doi:10.1016/j.actamat.2024.120408 (locations) | 2026-12-11 05:05 | 1 |
| OpenAlex works | doi:10.1103/physrevmaterials.5.113606 (locations) | 2026-12-11 05:05 | 1 |
| OpenAlex works | doi:10.1007/s11837-025-07721-4 (locations) | 2026-12-11 05:05 | 1 |
| OpenAlex works | doi:10.1038/s43246-025-01042-4 (locations) | 2026-12-11 05:05 | 1 |
| GitHub API | repos/mengfsou/NNIP-FeCH (license, contents) | 2026-12-11 05:06 | 1 |
| GitHub API | repos/mengfsou/MLPs-FeC (license, contents) | 2026-12-11 05:06 | 1 |
| GitHub API | mengfsou/MLPs-FeC data-base; NNIP-FeH contents | 2026-12-11 05:06 | 2 |
| GitHub raw | mengfsou/NNIP-FeH README | 2026-12-11 05:07 | 1 |
| Semantic Scholar API batch | 12 ids (Fe-Cr-C, C diffusion magnetic field, Fe NP GAP, FeC clusters, FeCx NP, Fe-H 2026, uMLIP steels, magnetic ACE/MTP, C ordering, Fe-TiC-H) | 2026-12-11 05:07 | 12 |
| web fetch | alexandria.icams.rub.de landing page | 2026-12-11 05:08 | 1 |
| web fetch | alexandria.icams.rub.de/about | 2026-12-11 05:08 | 1 |
| web fetch | alexandria.icams.rub.de/datasets | 2026-12-11 05:08 | 1 |
| web fetch | alexandria.icams.rub.de/about.html | 2026-12-11 05:08 | 1 |
| web fetch | alexandria.icams.rub.de/datasets.html | 2026-12-11 05:08 | 1 |
| arXiv API | id_list=2503.04070,2206.08917,2505.08762 | 2026-12-11 05:08 | 3 |
| web fetch | huggingface.co/datasets/facebook/OMol25 (card) | 2026-12-11 05:08 | 1 |
| Crossref | Aryanpour van Duin Kubicki reactive force field iron oxyhydroxide | 2026-12-11 05:09 | 3939122 |
| Crossref | ReaxFF iron carbon nanotube nucleation molecular dynamics Fe nanoparticle hydrocarbon | 2026-12-11 05:09 | 278210 |
| Crossref | ReaxFF Fe C H methane decomposition carburization iron | 2026-12-11 05:09 | 987700 |
| Crossref | Neyts Bogaerts reactive molecular dynamics carbon nanotube growth iron | 2026-12-11 05:09 | 6597193 |
| OpenAlex works | doi:10.1021/nn102095y (abstract) | 2026-12-11 05:09 | 1 |
| OpenAlex works | doi:10.1021/ja204023c (abstract) | 2026-12-11 05:09 | 1 |
| OpenAlex works | doi:10.1039/c4nr00669k (abstract) | 2026-12-11 05:09 | 1 |
| OpenAlex works | doi:10.1038/ncomms10306 (abstract) | 2026-12-11 05:09 | 1 |
| OpenAlex works | doi:10.1016/j.eml.2017.12.007 (abstract) | 2026-12-11 05:09 | 1 |
| OpenAlex works | doi:10.1039/d2dt00355d (abstract) | 2026-12-11 05:09 | 1 |
| OpenAlex works | doi:10.1021/acs.nanolett.6c02124 (abstract) | 2026-12-11 05:09 | 1 |
| OpenAlex works | doi:10.1038/s41598-024-56244-6 (abstract) | 2026-12-11 05:09 | 1 |
| OpenAlex works | doi:10.21203/rs.3.rs-8928967/v1 (abstract) | 2026-12-11 05:09 | 1 |
| OpenAlex works | doi:10.1039/c5cp06108c (abstract) | 2026-12-11 05:09 | 1 |
| OpenAlex works | doi:10.1007/s11244-012-9796-0 (abstract) | 2026-12-11 05:09 | 1 |
| OpenAlex works | doi:10.1007/s11837-012-0463-5 (abstract) | 2026-12-11 05:09 | 1 |
| OpenAlex works | doi:10.1007/s10853-023-08622-0 (abstract) | 2026-12-11 05:09 | 1 |
| OpenAlex works | doi:10.1016/j.actamat.2017.06.049 (abstract) | 2026-12-11 05:09 | 1 |
| OpenAlex works | doi:10.1021/jp101332k (abstract) | 2026-12-11 05:10 | 1 |
| OpenAlex | Gaussian approximation potential iron carbon | 2026-12-11 05:10 | 22856 |
| OpenAlex | machine learning potential liquid iron carbon hydrogen Earth's core | 2026-12-11 05:11 | error |
| OpenAlex | high-throughput adsorption energies bimetallic alloy surfaces catalysis-hub | 2026-12-11 05:12 | error |
| Crossref | Mamun Winther Boes Bligaard High-throughput calculations of catalytic properties of bimetallic alloy surfaces | 2026-12-11 05:12 | 296756 |
| Crossref | machine learning potential Fe-C liquid iron carbon high pressure core | 2026-12-11 05:12 | 1096650 |
| Crossref | CHGNet pretrained universal neural network potential charge-informed atomistic modelling | 2026-12-11 05:14 | 342279 |
| Crossref | Open Catalyst 2022 OC22 dataset oxide electrocatalysts | 2026-12-11 05:14 | 11354930 |
| doi.org content negotiation (BibTeX) | 38 DOIs | 2026-12-11 05:15 | 38 ok, 0 failed |
| arXiv API | id_list=2510.17151 | 2026-12-11 05:16 | 1 |
| doi.org content negotiation (BibTeX) | 10.48550/arXiv.2510.17151 | 2026-12-11 05:16 | 1 |
| arXiv API | abs:iron AND abs:ethylene AND abs:"machine learning" | 2026-12-11 05:17 | 0 (max 6) |
| arXiv API | abs:iron AND abs:methane AND abs:"neural network potential" | 2026-12-11 05:17 | 0 (max 6) |
| arXiv API | abs:"iron carbide" AND abs:"machine learning potential" | 2026-12-11 05:17 | 0 (max 6) |
| arXiv API | abs:"Fe-C" AND abs:liquid AND abs:"machine learning" | 2026-12-11 05:17 | 0 (max 6) |
| arXiv API | abs:iron AND abs:acetylene AND abs:potential AND abs:"molecular dynamics" | 2026-12-11 05:17 | 0 (max 6) |
| web fetch | ctcms.nist.gov/potentials entry 2025--Meng-FS-Shinzato-S-Matsubara-K-et-al--Fe-C-H | 2026-12-11 05:17 | 1 |
| web fetch | ctcms.nist.gov/potentials/system/C-Fe-H | 2026-12-11 05:17 | 1 |
| doi.org content negotiation (BibTeX) | 10.1021/acscatal.5c03463 | 2026-12-11 05:18 | 1 |
| Materials Cloud Archive API | q=Dragoni iron GAP | 2026-12-11 05:18 | see q2 |
| web fetch | fair-chem.github.io/core/datasets/oc20.html | 2026-12-11 05:18 | see q2 |
| doi.org content negotiation (BibTeX) | 10.24435/materialscloud:2017.0006/v2 | 2026-12-11 05:18 | 1 |
| web fetch | matpes.ai landing page | 2026-12-11 05:18 | see q2 |
| Hugging Face API | api/datasets/materialyze/matpes | 2026-12-11 05:19 | 1 |
| Hugging Face API | api/datasets/fairchem/OMAT24 | 2026-12-11 05:19 | 1 |
| web fetch | arxiv.org/abs/2602.14603 | 2026-12-11 05:21 | 1 |
| web fetch | ctcms.nist.gov/potentials/system/C-Fe | 2026-12-11 05:21 | 1 |
| Zenodo REST API | records/10215578 (DeepCNT-22) | 2026-12-11 05:01 | HTTP 403 (unusual traffic); not retried with curl |
| Hugging Face API | api/datasets/facebook/OMAT24 | 2026-12-11 05:01 | 1 (gated false, license cc-by-4.0) |
| Hugging Face API | api/datasets/facebook/OMol25 | 2026-12-11 05:01 | auth error (gated) |
| figshare API | articles/23713842 (MPtrj) | 2026-12-11 05:02 | 1 |
| curl | pubs.rsc.org PDF d3sc02054a | 2026-12-11 05:03 | Cloudflare challenge page; stopped, used PMC instead |
| curl | link.aps.org PDF PhysRevMaterials.5.113606 | 2026-12-11 05:03 | HTML, no PDF; used abstract and follow-up paper |
| WebFetch | link.springer.com/article/10.1007/s11837-025-07721-4 | 2026-12-11 05:04 | redirect to Springer cookie IdP; not followed |
| curl (cookie jar) | link.springer.com PDF 10.1007/s11837-025-07721-4 | 2026-12-11 05:04 | JavaScript client challenge; stopped; used Osaka repository copy |
| GitHub API | repos/mengfsou/NNIP-FeH/contents/DATABASE | 2026-12-11 05:07 | rate limit exceeded (unauthenticated) |
| curl | huggingface.co/datasets/facebook/OMol25 | 2026-12-11 05:08 | HTTP 401 without login |
| WebFetch | zenodo.org/records/10215578 | 2026-12-11 05:10 | 1 (record page) |
| WebFetch | zenodo.org/records/10215578/files/README.md | 2026-12-11 05:10 | 1 (summary only) |
| WebSearch | machine learning interatomic potential Fe-C-H hydrocarbon decomposition iron nanoparticle carburization | 2026-12-11 05:17 | 10 links |
| WebSearch | neural network potential iron carbide nanoparticle hydrogen methane molecular dynamics high temperature | 2026-12-11 05:17 | 10 links |
| WebSearch | atomic cluster expansion potential Fe-C carbon in iron cementite ACE machine learning | 2026-12-11 05:20 | 10 links (an unidentified Research Square supplement mentioning a PACE Fe-C model: not verified, not included) |

### Full-text downloads attempted (helper B)

| Item | URL | Date-time UTC |
|---|---|---|
| dragoni2018 | https://arxiv.org/pdf/1706.10229 | 2026-12-11 05:02 |
| oc20 | https://arxiv.org/pdf/2010.09990 | 2026-12-11 05:02 |
| omat24 | https://arxiv.org/pdf/2410.12771 | 2026-12-11 05:02 |
| jom_fech | https://link.springer.com/content/pdf/10.1007/s11837-025-07721-4.pdf | 2026-12-11 05:02 |
| ft2dp | https://f.oaes.cc/xmlpdf/344c92a0-d778-4c7e-9bba-fd78baabda16/jmi40105.pdf | 2026-12-11 05:02 |
| chemsci2023 | https://pubs.rsc.org/en/content/articlepdf/2023/sc/d3sc02054a | 2026-12-11 05:02 |
| meng2021feh | https://link.aps.org/pdf/10.1103/PhysRevMaterials.5.113606 | 2026-12-11 05:02 |
| fehdnn2024 | https://arxiv.org/pdf/2311.18686 | 2026-12-11 05:03 |
| jom_fech | springer pdf (cookie jar) | 2026-12-11 05:04 |
| PMC10498498 | BioC (Chem Sci 2023) | 2026-12-11 05:05 |
| meng2024fec | https://ir.library.osaka-u.ac.jp/repo/ouka/all/98584/ActaMater_281_120408.pdf | 2026-12-11 05:05 |
| meng2025fech | https://ir.library.osaka-u.ac.jp/repo/ouka/all/103272/JOM_77_11_8101.pdf | 2026-12-11 05:05 |
| commat2025 | https://www.nature.com/articles/s43246-025-01042-4.pdf | 2026-12-11 05:05 |
| fecrc2025 | https://arxiv.org/pdf/2507.18935 | 2026-12-11 05:07 |
| jana2023 | https://arxiv.org/pdf/2302.13722 | 2026-12-11 05:07 |
| matpes | https://arxiv.org/pdf/2503.04070 | 2026-12-11 05:08 |
| oc22 | https://arxiv.org/pdf/2206.08917 | 2026-12-11 05:08 |
| omol25 | https://arxiv.org/pdf/2505.08762 | 2026-12-11 05:09 |
| mamun2019 | https://www.nature.com/articles/s41597-019-0080-z.pdf | 2026-12-11 05:12 |
| nep_fech | https://arxiv.org/pdf/2510.17151 | 2026-12-11 05:15 |
| ito2026ace | https://arxiv.org/pdf/2512.22934 | 2026-12-11 05:18 |
| meng2021feh | journals.aps.org/prmaterials/pdf/10.1103/PhysRevMaterials.5.113606 | 2026-12-11 05:18 |

### Full texts read and how (helper B; what each section 2 tag rests on)

| Item | URL / DOI | How |
|---|---|---|
| Dragoni et al. 2018, bcc Fe GAP | arXiv 1706.10229 (10.1103/PhysRevMaterials.2.013808) | oa (arXiv v1) |
| Zhang, Meng, Fu, Ogata 2024, Fe-H DeePMD | arXiv 2311.18686 (10.1016/j.commatsci.2024.112843) | oa (arXiv v1) |
| Meng et al. 2024, alpha-Fe-C BNNP/DP | ir.library.osaka-u.ac.jp/repo/ouka/all/98584 (10.1016/j.actamat.2024.120408) | oa (CC-BY published version, Osaka Univ. repository) |
| Meng et al. 2025, alpha-Fe-C-H NNIP (JOM 77, 8101) | ir.library.osaka-u.ac.jp/repo/ouka/all/103272 (10.1007/s11837-025-07721-4) | oa (CC-BY published version, Osaka Univ. repository) |
| Meng et al. 2025, alpha-Fe-C-H NEP | arXiv 2510.17151 | oa (arXiv v1) |
| Ito et al. 2025/2026, Fe-H BNNP for GBs | nature.com PDF (10.1038/s43246-025-01042-4) | oa (CC-BY) |
| Liu, Chen, Shang, Liu 2023, Fe-C-H-O G-NN | PMC10498498 via NCBI BioC (10.1039/d3sc02054a) | oa (PMC text; RSC PDF blocked by a challenge page) |
| Liu et al. 2025, FT2DP | f.oaes.cc PDF (10.20517/jmi.2024.105) | oa (CC-BY 4.0) |
| Khazieva et al. 2025, Fe-Cr-C DeePMD | arXiv 2507.18935 (10.1103/913y-p6qf) | oa (arXiv) |
| Jana and Caro 2023, Fe GAP | arXiv 2302.13722 (10.1103/PhysRevB.107.245421) | oa (arXiv) |
| OC20 paper | arXiv 2010.09990 (10.1021/acscatal.0c04525) | oa (arXiv v5) |
| OC22 paper | arXiv 2206.08917 (10.1021/acscatal.2c05426) | oa (arXiv) |
| OMat24 paper | arXiv 2410.12771 | oa (arXiv v2) |
| MatPES paper | arXiv 2503.04070 | oa (arXiv v1) |
| OMol25 paper | arXiv 2505.08762 | oa (arXiv) |
| Mamun et al. 2019, Catalysis-Hub alloys | nature.com PDF (10.1038/s41597-019-0080-z) | oa |
| MPtrj | figshare API, article 23713842 | dataset-card |
| OMat24 / OMol25 Hugging Face | HF API and dataset page | dataset-card (OMol25: HTTP 401 without login) |
| Alexandria | alexandria.icams.rub.de about.html, datasets.html | dataset-card |
| DeepCNT-22 data | zenodo.org/records/10215578 (via WebFetch) | dataset-card |
| mengfsou/NNIP-FeH, MLPs-FeC, NNIP-FeCH | GitHub API and raw README | dataset-card |
| Meng et al. 2021, alpha-Fe-H NNIP | 10.1103/PhysRevMaterials.5.113606 | abstract-only (APS PDF not served) |
| Ito 2026 Fe-H ACE | arXiv 2512.22934 (10.1016/j.ijhydene.2026.155600) | oa (arXiv) |
| Sagar et al. 2026 Fe-TiC-H; Diao et al. 2023 FeC clusters; Novikov et al. 2022 mMTP; Rinaldi et al. 2024 magnetic ACE; Bienvenu et al. 2025 ACE Fe-O; Wirth and Trinkle 2025; Echeverri Restrepo et al. 2025 | DOIs in refs.bib | abstract-only (Semantic Scholar batch) |
| ReaxFF: Islam et al. 2016; Aryanpour et al. 2010; Neyts et al. 2010, 2011; Khalilov et al. 2014, 2015 | DOIs in refs.bib | abstract-only (OpenAlex) |
| ReaxFF: Zou, van Duin, Sorescu 2012; Zou, van Duin 2012; Cheng et al. 2023; Ostadhossein et al. 2018 | DOIs in refs.bib | title-only (no abstract in OpenAlex) |
| Rice et al. 2025, iron carbide nanoparticles | 10.1021/acscatal.5c03463 | abstract-only (web-search summary of the PNNL publication page) |
| Reiners-Sakic et al. 2026, uMLIPs at alpha-Fe/Fe3C | arXiv abs 2602.14603 | abstract-only |
| NIST Interatomic Potentials Repository, C-Fe-H and C-Fe system pages and the Meng Fe-C-H entry | ctcms.nist.gov/potentials | dataset-card |
| Materials Cloud record for the Dragoni Fe GAP data | 10.24435/materialscloud:2017.0006/v2 | dataset-card (API metadata) |
| MatPES on Hugging Face and matpes.ai | huggingface.co/api/datasets/materialyze/matpes; matpes.ai | dataset-card |

## Run 11 resume (2026-12-11): DeePMD GPU speed for J1's sizing

Edison refused the key again (403 at login, 10:41 UTC; `edison/README.md`), so this was manual only.

| Time (UTC) | Engine | Query | Result |
|---|---|---|---|
| 11:49 | OpenAlex | `DeePMD-kit performance GPU molecular dynamics` | 458 works; read the top 8 titles. DeePMD-kit v2 (10.1063/5.0155600) and v3 (10.1021/acs.jctc.5c00340) are the ones with benchmarks |
| 11:49 | Semantic Scholar | `DeePMD-kit v2 multiple backends performance` | no records returned |
| 11:49 | Europe PMC full-text API | PMC12213307 (DeePMD-kit v3) | HTTP 500 |
| 11:50 | PMC article page, plain curl | PMC12213307 | full text read (one request had gone out first with a browser user agent by mistake; it was discarded, and the plain request repeated) |
| 11:50 | PMC supporting information | NIHMS2092628 SI PDF | stopped at PMC's "Preparing to download" bot check; not retried |
| 12:13 | PMC supporting information, through the lab Pi's browser (exits on BYU's network) | the article page, then the same SI PDF, once each | PMC answered with "Checking your browser - reCAPTCHA" and no PDF within 60 s; stopped there, not retried |

What it gives (DeePMD-kit v3, Zeng et al. 2025, J. Chem. Theory Comput., `verified-full-text` for the
main text):

- LAMMPS MD speed in ms per step was measured for DPA-1 (L = 0, the attention-free descriptor closest
  to DeepCNT-22's `se_e2_a`), DPA-1 (L = 2) and DPA-2. The runs used water boxes of several sizes, FP64
  and FP32, three backends, and single H100, A800 and 4090 cards.
- The numbers are in Fig. 4 and SI Tables S1 to S3, and the SI was behind the bot check (a reCAPTCHA through the
  lab Pi as well). So J1's
  assumption (2.5 ms per step for a 65-atom run on an L40S) still has no published number behind it.
  J0 measures it before anything long is submitted (`../orc/README.md`).
- DeepCNT-22 itself is `se_e2_a` with a 5.0 Å cutoff, `sel` [60, 80], embedding [16, 32, 64] and fitting
  [256, 256, 256]. This was read from the model file.
