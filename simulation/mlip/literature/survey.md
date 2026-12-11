# MLIP literature survey for simulation run 11 (CNT nucleation, growth and Fe catalyst deactivation)

Date: 2026-12-11. Scope: which machine-learned interatomic potential (MLIP) to use for production MD
of CNT growth from C2H4 + H2 on Fe/Al2O3 at 700 to 900 C (973 to 1173 K), on BYU L40S GPUs.
Query log and full-text log: [`sources-survey.md`](sources-survey.md). BibTeX:
[`references-survey.bib`](references-survey.bib).

**Evidence tags.** `verified-full-text`: read in the open-access full text or SI (section or page given).
`model-card`: read in the code repository, model card or LICENSE file. `abstract-only`: from the
abstract or metadata only (OpenAlex, Semantic Scholar, Crossref); details not checked.
`dataset-card`: read in a data set's README, API metadata or landing page. `not-verified`: recalled or
inferred and not checked this run; treat as a lead, not a fact. Page numbers refer to the version read
(publisher PDF, or the arXiv or repository copy named in the row).

**How it was done.** Question 1 and the DeePMD/NEP part of question 4 were searched by the parent agent;
questions 2 and 3 and the foundation-model part of 4 by two helper agents in parallel, all with plain
fetches (OpenAlex, Semantic Scholar, Crossref, arXiv, Europe PMC, GitHub, Hugging Face API, web search)
and, for Zenodo, the BYU-network browser. Google Scholar was not used (reCAPTCHA at 04:56 UTC). No
sign-in, no license accepted, no paywalled full text read: paywalled papers are `abstract-only`.

## Summary

- **CNT-growth MLIPs (section 1).** DeepCNT-22 (Hedman et al. 2024) is the reference model: DeePMD
  `se_e2_a`, Fe and C only, 22,975 optB86b-vdW structures, test RMSE 13.5 meV/atom and 325 meV/A,
  microsecond growth runs at 1200 to 1500 K with a 2 fs step; model, data and inputs are on Zenodo under
  CC BY-SA 4.0 with no login. The later growth MLIPs (Kohata Fe NNP, Sun Co DeePMD, Hedman's Re and Fe-Co
  NEPs) are also C-only. **No CNT-growth MLIP includes H or a hydrocarbon precursor**; carbon is fed as
  atoms. The DeepCNT-22 authors told reviewers they aim to add H in a future model; none was found as of
  2026-12-11. H-containing growth simulations exist only as DFTB/xTB QM/MD (hundreds of ps on 55-atom
  particles) and ReaxFF.
- **Fe-C, Fe-H, Fe-C-H (section 2).** The only public Fe-C-H MLIP (Meng et al. 2025, n2p2, 62,743
  spin-polarized DFT configurations; also in the NIST repository) targets H embrittlement in bulk
  alpha-Fe and cementite, with only a few CH4 configurations. Fe-C-H-O potentials for Fischer-Tropsch
  (FT2DP, LASP G-NN) cover CHx on iron carbide surfaces at 523 K. Public data: OC20 has the right C1/C2
  adsorbates but is RPBE without spin polarization; OMat24, MPtrj, Alexandria and MatPES are bulk only.
  No public data set combines spin-polarized Fe surfaces or particles, C2H4/H2 and graphitic carbon.
- **Foundation models (section 3).** Models with OC20-type adsorbate training (UMA `oc20`, SevenNet-Omni,
  MACE-MH-1, DPA-3.1-3M, eSEN-30M-OAM) reach about 0.1 to 0.2 eV for C, CHx and H on alloy surfaces in
  CatBench data; bulk-only models miss CH2/CH3 by 0.35 to 0.87 eV. None has been tested on C or H in Fe,
  C2H4/H2 barriers on Fe, or CNT growth; softening (Deng et al. 2025) biases barriers low, and uMLIPs are
  weaker for magnetic Fe. Licenses: UMA and eSEN-OAM are gated on Hugging Face (manual approval);
  MACE-OMAT, MACE-MATPES, MACE-MH-1 and GRACE are under the non-commercial Academic Software License;
  SevenNet (MIT, current release), DPA-3 weights (CC-BY-4.0), ORB v3 (Apache-2.0), MatterSim (MIT),
  MACE-MP-0/MPA-0 (MIT) and PET-MAD (BSD-3) download without login.
- **Throughput (section 4).** Foundation models run at about 10^4 atom-steps/s per GPU (direct L40S
  numbers: GRACE-1L about 1.5x10^4; ORB v3 FP32, MatterSim and MACE-OMAT-0 6x10^3 to 8x10^3;
  SevenNet-MF-OMPA and eSEN below 10^3). DeePMD `se_e2_a` reaches 4x10^5 to 9x10^5 atom-steps/s on an
  A100 at large sizes and 1.9 to 3.5 ms per step at 768 to 1,536 atoms on an H100; a NEP ran Re-C growth at
  up to 150 ns/day on a T4. NVIDIA publishes no FP64 rating for the L40S, and ORB v3 in FP64 ran 17 times
  slower there than in FP32: run everything in FP32.
- **Recommendation (section 5).** Use DeepCNT-22 now for carbon-only growth and deactivation questions,
  after a check at 973 to 1173 K. For the C2H4/H2 chemistry, benchmark the open adsorbate-trained
  foundation models (SevenNet-Omni, DPA-3.1-3M, MACE-MH-1; UMA if Sterling obtains access) on about 150
  to 300 held-out spin-polarized PBE points and NEB paths, fine-tune the best with replay or frozen layers
  on 500 to 2,000 structures, then distill into a DeePMD or NEP ensemble with active learning (1,000 to
  3,000 more DFT points) for microsecond production on the L40S.

## 1. MLIPs and ML-accelerated MD for CNT and graphene growth on Fe, Co, Ni

### 1.1 DeepCNT-22 (Hedman, McLean, Bichara, Maruyama, Larsson, Ding 2024)

Hedman et al., "Dynamics of growing carbon nanotube interfaces probed by machine learning-enabled
molecular simulations", Nat. Commun. 15, 4076 (2024), doi:10.1038/s41467-024-47999-7. Model, data and
inputs: Zenodo doi:10.5281/zenodo.10215578. All items below are `verified-full-text` (main text and
SI, open access) unless tagged otherwise.

| Item | What the paper says | Where |
|---|---|---|
| Architecture | DeePMD Deep Potential-Smooth Edition (`se_e2_a` descriptor, type embedding, type map [Fe, C]); embedding net 16/32/64, 8 axis neurons; fitting net 3 x 256; GELU; cutoff 5.0 A (smooth from below that); trained 300,000 batches with Adam, energy/force loss weights 0.1/1.0 | Methods, "Machine learning force field" (p. 7) |
| Code versions | DeePMD-kit **2.1.1** for training; LAMMPS 29 Sep 2021 Update 3 with `pair_style deepmd` | Methods (p. 7) |
| Elements | **Fe and C only. No H, no hydrocarbons.** Carbon is inserted as atoms directly inside the catalyst (no precursor decomposition) | Methods; main text p. 2 ("carbon atoms are supplied directly inside") |
| Dataset size | 22,975 structures (Fig. 1 sketch map) | Fig. 1 caption, p. 2 |
| Data generation | Initial set from SCC-DFTB MD (DFTB+ 21.1, trans3d-0-1 parameters, 1.0 fs, electronic temperature 10,000 K, NVT 1500 K) of Fe13, Fe38, Fe55 clusters bare or (Fe13) with 20, 30, 40 C; randomly perturbed structures; carbon allotropes from the GAP-20 data set; then active learning (ensemble model deviation during growth MD, DP-GEN style) until deviation stayed low; farthest-point sampling on DFTB energies to pick structures | Methods, "Density functional tight binding" (p. 6) |
| Label level | DFT, **not DFTB**: VASP 6.3.0, PAW (Fe 06Sep2000, C 08Apr2002), **optB86b-vdW** functional, 600 eV cutoff, spin-polarized (initial 3 muB per Fe), Gaussian smearing 0.05 eV, KSPACING 0.25 per A (Gamma only for clusters, at least 10 A vacuum), single points only | Methods, "Density functional theory" (p. 6) |
| Test errors | Held-out 10 % (2,297 energies, 229,012 force components): energy RMSE **13.51 meV/atom**, force RMSE **325.48 meV/A** | SI section 1, Fig. S1 |
| On-the-fly check | Ensemble model deviation during growth peaks near 250 meV/A, the same for defective and defect-free interfaces | SI Fig. S1c; main text p. 2 |
| Physical validation | SWCNT curvature energy vs diameter (matches the DFT fit gamma = 2.038 eV A^2); tube-Fe55 adhesion energy vs chirality (trend reproduced, values not exact, outside the training data); graphene on Fe(111) 1D PES for fcc-hollow and fcc-top (both minima reproduced; adhesion plateaus at the 5 A cutoff); chirality distribution of 106 grown tubes and tube/catalyst diameter ratio | SI section 1, Figs. S2 to S4 |
| Not validated | No melting point of Fe or Fe-C clusters, no carbon solubility or Fe-C phase diagram, no bulk C diffusion coefficient or barrier, no Fe3C, no surface-adsorbate chemistry, no support (Al2O3) | absence checked in main text and SI |
| Hydrogen | Only a separate DFT check (SI section 5): 9, 18 or 37 H atoms adsorbed on Fe55 change the tube-catalyst adhesion energy only slightly; the authors argue H is few and away from the interface, so H is left out of the model | SI section 5, Fig. S6; main text p. 2 |
| MD settings | NVT, Nose-Hoover chain (length 3, damping 0.1 ps), **2.0 fs timestep**, C inserted one at a time at rate k (ns^-1) inside a sphere of diameter d_C/4 at the catalyst center, re-centered each step; suitable window k <= 1.0 ns^-1 at **1200 to 1500 K** | Methods p. 7; main text p. 2; SI Fig. S9 |
| System and time | Fe55 catalyst (also other sizes in SI Fig. S4), (6,5) tube grown for **0.852 us** at 1300 K and k = 0.5 ns^-1; further 1 to 2 us runs at several T without C addition (Table 1) | p. 2 to 4, Table 1 |
| Compute | **Not reported** (no GPU type, ns/day or GPU-hours). Acknowledgments list the CMCM "Cimulator" and IBS "Olaf" clusters and SNIC (Sweden) allocations | Acknowledgments |
| Availability | Model, data set, (6,5) trajectory, and VASP/DeePMD/LAMMPS inputs deposited at Zenodo 10.5281/zenodo.10215578; DFT-relaxed structures as Supplementary Data 1 | Data availability (p. 7) |

Later reuse: Otsuka, Fujiwara and Maruyama, Nat. Commun. (2026), doi:10.1038/s41467-026-77101-2, ran
DeepCNT-22 with **DeePMD-kit 3.1.2** and LAMMPS 29 Aug 2024 (Fe120 particle growing by Fe addition,
1400 K, carbon inserted inside the particle at about 4.3 atoms/ns and unstable carbon removed with an
effective chemical potential of -6.6 eV), which shows the 2.1.1-trained frozen model runs under a
current DeePMD-kit (Methods, "Molecular dynamics simulations for SWCNT growth"; `verified-full-text`).

Peer review file (open access with the article, `verified-full-text`): two reviewers asked about
hydrogen from the hydrocarbon feed and H2. The authors answered that C-H scission on Fe has low barriers,
that surface H passivates dangling carbon bonds and slows ring condensation before it desorbs as H2
(citing DFTB work by Eveleens and Page, McLean et al. and Wang et al.), and wrote that they "aim to
incorporate hydrogen into a future MLFF" (Response to Reviewer 2). No such H-containing successor was
found in the 129 forward citations as of 2026-12-11. The same file confirms the (k, T) map of defect-free
length is qualitative, because the simulated growth rates are 50 to 1000 times faster than experiment.

Zenodo record contents and license: see 1.2 (the runner's direct fetch of Zenodo was refused with HTTP
403; checked through the BYU-network browser).

### 1.2 DeepCNT-22 Zenodo record (doi:10.5281/zenodo.10215578)

Read on the record page through the BYU-network browser on 2026-12-11 (`model-card`; the API returned
HTTP 403 to the runner). "DeepCNT-22 - Model and Dataset", version v1, published 2023-12-01, record
"Open" (public, downloads without login; concept DOI 10.5281/zenodo.10215577). **License: Creative
Commons Attribution Share Alike 4.0 International (CC BY-SA 4.0)**: use and fine-tuning are allowed with
attribution, but a redistributed derivative data set or model must carry the same license. Files
(5.8 GB total):

| File | Size | Content (from the record's description) |
|---|---|---|
| `deepcnt-22.pb` | 1.2 MB | the trained model, a frozen TensorFlow graph (DeePMD-kit TensorFlow backend) |
| `dataset.zip` | 135.8 MB | training, validation and test sets in ASE-db (`training.db`, `validation.db`, `test.db`) and DeePMD format; each image has energy (eV), forces (eV/A) and stress (eV/A^3) |
| `db_to_deepmd.py` | 5.1 kB | ASE-db to DeePMD conversion script |
| `deepmd.zip` | 709 B | DeePMD training input |
| `lammps.zip` | 2.8 kB | LAMMPS growth inputs |
| `vasp.zip` | 483 B | VASP labeling inputs |
| `6,5_traj.dump` | 5.6 GB | full (6,5) growth trajectory every 2 ps, with per-atom energy and C-C coordination |
| `README.md` | 1.4 kB | file list |

DeePMD-kit version needed: trained with 2.1.1 (paper); a frozen `.pb` runs under DeePMD-kit 2.x and under
3.x with the TensorFlow backend (Otsuka et al. 2026 used 3.1.2). DeePMD-kit's backend documentation
(`doc/backend.md` on GitHub, `model-card`) says `dp convert-backend` converts a model between two backends
that both support it (TensorFlow `.pb`, PyTorch `.pth`/`.pt2`, JAX, Paddle); whether a `.pb` frozen with
2.1.1 converts cleanly was not tested here (`not-verified`). The simplest route on an L40S is DeePMD-kit
3.x with its TensorFlow backend and the LAMMPS plugin, as Otsuka et al. did. Because the data set ships with energies,
forces and stresses at the optB86b-vdW level, it can seed a fine-tuning or retraining set that adds H
(the labels would have to be recomputed for any other functional, e.g. PBE, before mixing with
OC20/OMat-type data).

### 1.3 Other MLIP (and ML-accelerated) growth studies, 2019 to 2026

Found by OpenAlex forward citations of Hedman 2024 (129 citing works, all titles screened), Semantic
Scholar citations (104), OpenAlex title/abstract searches and arXiv searches (log in
`sources-survey.md`). "H?" says whether H or a hydrocarbon precursor is in the model.

| Study | DOI | MLIP type | Metal | Training data: level and size | H? | Validation reported | System and time span | Compute | Availability | Tag |
|---|---|---|---|---|---|---|---|---|---|---|
| Hedman et al. 2024, DeepCNT-22 | 10.1038/s41467-024-47999-7 | DeePMD se_e2_a | Fe | optB86b-vdW (VASP), 22,975 structures from DFTB MD, perturbations, GAP-20 carbon, active learning | **No** (C atoms inserted inside the particle) | E RMSE 13.5 meV/atom, F RMSE 325 meV/A; curvature energy; adhesion; graphene/Fe(111) PES; chirality distribution | Fe55 (and other sizes), up to 0.85 us growth plus 1 to 2 us runs, 1200 to 1500 K, 2 fs | not reported | Zenodo, CC BY-SA 4.0 | verified-full-text |
| Kohata, Yoshikawa, Hisama, Bichara, Otsuka, Maruyama 2025 | 10.1016/j.carbon.2025.120913 (arXiv 2302.09264) | DeePMD se_e2_a NNP, cutoff 4.0 A | Fe | PBE, spin-polarized, VASP 5.4.4, 400 eV; 44,391 configurations (21,744 disordered, 16,871 defective graphene, 5,776 growth) sampled with a Tersoff-type potential and the NNP | **No** (C atoms fed from the gas phase) | E MAE 16.1 meV/atom, F MAE 0.248 eV/A (test); graphene defect and edge energies vs DFT; bulk bcc Fe melting 1887.5 +/- 12.5 K by two-phase MD (experiment 1811 K) and latent heat 0.15 eV/atom (experiment 0.143); Fe nanoparticle melting vs size (Gibbs-Thomson, bcc to icosahedral switch between Fe600 and Fe800); Fe120Cn melting 814 K falling to 740 K at about 2.5 % C | Fe55 to Fe120 in a 200 A box, 1100 to 1500 K, 0.5 fs | not stated in the preprint | not stated in the preprint | verified-full-text (arXiv v5) |
| Sun, Maruyama, Li 2025 | 10.1021/jacs.4c18769 (arXiv 2411.19764) | DeePMD DeepPot-SE, home-built active learning | Co | DFT (functional in the SI, not checked); 6,523 structures, 529,211 atoms | **No** (atomic C deposited on the surface) | 11-fold CV: E RMSE 8.4 meV/atom, F RMSE 0.28 eV/A; equations of state of C and Co allotropes; melting of bulk Co (SI) | Co55, 1500 K, 210 runs (34 grown to ten defect-free layers), us scale | not stated | not stated in the main text | verified-full-text (arXiv) |
| Hedman 2026, VSS growth on Re | 10.1016/j.carbon.2026.122025 (arXiv 2512.24644) | NEP (GPUMD) | Re (not Fe) | rev-vdW-DF2 (VASP 6.3.2, spin-polarized, two-step magnetic initialization); 86,474 training + 9,549 validation structures | No | E RMSE 11.4 meV/atom, F RMSE 399 meV/A; melting vs particle size and surface C; facet C diffusion | us-scale growth, 2 fs | **up to 150 ns/day of growth on one NVIDIA T4** (size dependent) | not checked | verified-full-text (arXiv v2) |
| Hu, Hedman et al. 2026, Fe-Co clusters | 10.1016/j.carbon.2026.121679 (arXiv 2602.04606) | NEP (GPUMD 4.2), Fe-Co-Si-O, "still under development" | Fe-Co | spin-polarized DFT (VASP), active learning; details to be published separately | No (no C in the cluster-structure MD) | ensemble model deviation below 200 meV/A during melting runs | Fe407Co154 and others, cooling MD, 2 fs | not stated | not released | verified-full-text (arXiv) |
| Otsuka, Fujiwara, Maruyama 2026 | 10.1038/s41467-026-77101-2 | uses DeepCNT-22 | Fe | (DeepCNT-22) | No | compared with isotope-labeled growth histories | Fe120 growing by Fe addition, 1400 K | not stated | Zenodo (data) | verified-full-text |
| An, Qian, Ding et al. 2026, role of sulfur | 10.1021/acsnano.5c13470 | MLFF (type not in abstract) | Fe (+S) | not in abstract | not in abstract | defect-free growth with S on Fe clusters | not in abstract | - | - | abstract-only |
| Zhang, Yi, Lai, Peng, Li 2024 | 10.1038/s41467-023-44525-z | GAP with active learning, MD + time-stamped force-biased MC | Cu(111); also Cr(110), Ti(001), O-contaminated Cu | PBE + D3 | **No** (C atoms deposited) | monomer/dimer diffusion, chain and ring formation, edge passivation by Cu | slabs | - | - | verified-full-text (functional); rest abstract-only |
| Xu, Wu, Fan, Liu, Zeng, Li 2024 | 10.1021/acs.jpcc.3c08138 | DP-type NN (DPTorch) | Cu(111) | not in abstract | **Yes: Cu-C-H**, hydrocarbon species | reaction energies and barriers of elementary steps vs DFT | global optimization, not growth MD | DPTorch scales over CPUs and GPUs | - | abstract-only |
| Rein, Gao, Heenen, ..., Reuter, Jankowski 2024, graphene on liquid Cu | 10.1021/acsnano.4c02070 (arXiv 2305.18331) | MTP | liquid Cu | PBE + MBD, active learning by furthest-point sampling | **No** (C monomer and dimer only; CH4/H2 only in the experiment) | free-energy barriers of monomer/dimer attachment vs measured kinetics (detachment 1.87 and 1.99 eV) | umbrella sampling at 1370 K | - | - | verified-full-text |
| Zhao, Qian, ... Ding 2026, graphene on Ru(0001) | 10.1021/acsnano.6c16771; data 10.5281/zenodo.23233845 | NEP (GPUMD), "MLP-C/Ru" | Ru | PBE-D3 | No (per data record) | moire island shapes vs experiment | us-scale MD | - | Zenodo: train/test xyz and potential | abstract-only (paper); model-card (Zenodo description via OpenAlex) |
| Lu, ... Wang 2026, Chem-ALD CVD-MLFF | 10.1021/jacs.6c12198 | distilled MLFF from active learning | graphene and h-BN on several substrates | not in abstract | precursors are "vapor precursors" (H content not stated) | nucleation pathway | - | - | - | abstract-only |
| Liu, Deng, Zhao, Wang, Chen, Jiang 2025, FT2DP | 10.20517/jmi.2024.105 | DPA-2 (DPA-2.2.0 OpenLAM) fine-tuned from the OC2M head, DeePMD-kit 3.0.0 | Fe and Fe carbides (chi-Fe5C2, theta-Fe3C, eta-Fe2C) | **PBE** (ABACUS, NAO DZP, SG15 ONCV, spin-polarized); 30,656 Fe-C-H-O frames after cleaning | **Yes: Fe-C-H-O** surfaces, adsorbates, H2 and CO dissociation, C-H and C-C coupling, CH4 desorption | E RMSE about 10 meV/atom, F RMSE 0.117 eV/A; NEB paths vs pure DFT on chi-Fe5C2(510); relaxed surfaces within 1.2 meV/atom of PBE | slabs, NEB, genetic-algorithm search (523 K FTS conditions) | - | AIS Square (dataset FT2DP-dataset-FeCHO-v1 and model); paper CC BY 4.0 | verified-full-text |
| Gotz, Marchand, Michels, Akola 2026, graphite from Fe-C melt | 10.1038/s43246-025-01018-4 | NNP, spin-aware then a paramagnetic (spin-averaged) NNP | Fe-C liquid, austenite, graphite | spin-polarized DFT (CP2K); graphite/melt and austenite/melt interfaces | No | melting fcc 1816 K and bcc 1880 K vs FactSage 1801 and 1811 K; austenite liquidus matches; graphite liquidus about 2 at.% too C-rich | 1600 K, enhanced sampling | - | not checked | verified-full-text |
| Page, Villamanca, Amama, McLean 2026, CoRu | 10.1039/d5nr03583j (arXiv 2507.22517) | **not an MLIP**: GFN1-xTB QM/MD (DFTB+) | Co55-xRux | GFN1-xTB, checked against PBE | **Yes: CH4** decomposition (CHx adsorbed every 2 ps) | Lindemann melting of particles | 500 ps per run, 20 runs, 1000 K, 1 fs | - | - | verified-full-text |

What this means for us:

- **No published CNT-growth MLIP includes H.** DeepCNT-22, the Kohata Fe NNP, the Sun Co model and the
  Re/Fe-Co NEPs are Fe(Co, Re)-C only, and all feed bare C atoms; the hydrocarbon chemistry (C2H4
  adsorption, dehydrogenation, H2 recombination and desorption, H etching of carbon) is outside them.
  The only H-containing growth simulations are QM/MD (DFTB, GFN1-xTB; Page, McLean and co-workers) at
  hundreds of ps on 55-atom particles, the Cu-C-H NN of Xu et al. (static search, Cu not Fe) and FT2DP
  (Fe and Fe carbide surfaces at Fischer-Tropsch conditions, 523 K, with O).
- **Temperature mismatch.** All Fe growth MLIP runs use 1100 to 1500 K to speed carbon kinetics; our
  furnace is 973 to 1173 K. Kohata's NNP melts Fe120C3 near 740 K, so small Fe particles at our
  temperatures are liquid-like in that model; whether DeepCNT-22 gives the same was not reported.
- **Magnetism.** Bulk Fe's Curie point (1043 K) and alpha-gamma transition (1185 K) sit inside or near
  our window. All growth MLIPs were trained on collinear spin-polarized DFT started ferromagnetic; Gotz
  et al. 2026 show a paramagnetic (spin-averaged) training set changes the Fe-C melt energetics enough
  to need a separate model. This matters for C solubility and diffusion in larger (multi-nm) particles.
- **Functional mismatch.** DeepCNT-22 labels are optB86b-vdW; Kohata, FT2DP and the foundation models
  are PBE (OC20 is RPBE). Fine-tuning or merging data sets needs one functional, or a multi-head model.

### 1.4 Non-ML growth simulations that do include H (context, and a source of reference data)

| Study | DOI | Method | Metal, precursor | Note | Tag |
|---|---|---|---|---|---|
| Page, Ohta, Irle, Morokuma 2010 (review of their QM/MD work) | 10.1021/ar100064g | SCC-DFTB QM/MD | Fe, Ni; mostly C atoms and C2 | the DFTB approach DeepCNT-22's initial data came from | abstract-only (title and metadata) |
| Wang, Gao, Qian, Ohta, Wu, Eres, Morokuma, Irle 2014 | 10.1016/j.carbon.2014.01.020 | DFTB QM/MD | Fe, **C2H2** | acetylene-based growth mechanisms | abstract-only (title and metadata) |
| Saha and Page 2016 | 10.1016/j.carbon.2016.04.002 | DFTB QM/MD | Fe | effect of the Fe magnetic moment on nucleation | abstract-only (title only) |
| McLean, Kauppinen, Page 2021 | 10.1063/5.0030814 | nonequilibrium QM/MD | ferrocene with **C2H4, CH4, CO, CO2** | competing precursor pathways in floating-catalyst CVD | abstract-only |
| Eveleens and Page 2017 | 10.1039/c6nr08222j | DFTB QM/MD | Fe, hydrocarbons with NH3 | C-H scission on the Fe surface, H desorbs as the particle saturates with C (as summarized by Hedman et al. in their peer-review response) | abstract-only (Crossref metadata; summary from the Hedman peer-review file) |
| Eveleens and Page 2019 | 10.1021/acs.jpcc.8b12276 | DFTB QM/MD | catalyst- and etchant-dependent nucleation | etchant (H-containing) effects on nucleation | abstract-only (Crossref title) |
| Page, Villamanca, Amama, McLean 2026 | 10.1039/d5nr03583j | GFN1-xTB QM/MD | CoRu, **CH4** | 500 ps, 55-atom particles (see 1.3) | verified-full-text |
| Khalilov, Bogaerts, Neyts 2015 | 10.1038/ncomms10306 | ReaxFF MD/force-biased MC | Ni, **hydrocarbons** | H plays a role in cap nucleation (H passivates unstable C) | abstract-only |
| Amara, Bichara, Ducastelle 2008 | 10.1103/PhysRevLett.100.056105 | tight-binding grand-canonical Monte Carlo | Ni-C | nucleation mechanism | abstract-only (Crossref metadata) |
| Diarra, Zappelli, Amara, Ducastelle, Bichara 2012 | 10.1103/PhysRevLett.109.185501 | tight-binding Monte Carlo | Ni-C | carbon solubility and wetting of Ni particles control SWCNT growth | abstract-only (Crossref metadata) |

The hydrocarbon studies agree with Hedman et al.'s premise only partly: Khalilov et al. argue H matters for
cap nucleation, whereas Hedman et al. argue surface H is sparse at the tube-catalyst interface (SI section
5). For C2H4 at 700 to 900 C the open question is the surface chemistry before carbon dissolves (C2H4
dehydrogenation, H coverage, H2 recombination, carbon supply rate), which none of the CNT-growth MLIPs
model.

### 1.5 H-containing building blocks (models or data that cover part of the C2H4/H2 chemistry)

| Study | DOI | Elements | Level and size | Covers | Availability | Tag |
|---|---|---|---|---|---|---|
| Liu et al. 2025, FT2DP | 10.20517/jmi.2024.105 | Fe-C-H-O | PBE (ABACUS, spin-polarized), 30,656 frames; DPA-2 fine-tuned | H2 dissociation, CHx coupling, CH4 and C2H4 formation on Fe carbide surfaces (523 K chemistry) | AIS Square (model and data set) | verified-full-text |
| Chen, Xu, Wang, Gao, Song, Ma 2025 | 10.1038/s41524-025-01629-y | C-H (no metal) | VASP, PBE stated together with **optB86b-vdW** (600 eV, PREC = Accurate: the same settings as DeepCNT-22); 29,885 structures (about 9.6 million atoms); DeePMD | crystal to amorphous hydrogenated carbon; deposition of **C2H2 and CH4**; friction, fracture | model on GitHub (`TianbaoMa/MLP_CH_deepmd`); data on request | verified-full-text |
| Li, Zeng, Li 2022 | 10.1021/jacsau.1c00483 | Cu-C-H | PBE + D2 (VASP, 400 eV); one GAP per adsorbate system, about 2,150 structures each, iterative (3000 K AIMD seed, then GAP MD near CVD temperature) | equilibrium concentration and diffusivity of CxHy on Cu(111) at 1000 to 1600 K; anharmonic high-temperature effects (site switching, surface mobility, thermal expansion); **0.5 fs timestep with H, 2 fs without** | paper CC BY-NC-ND 4.0 | verified-full-text (Europe PMC full text) |
| Xu et al. 2024 | 10.1021/acs.jpcc.3c08138 | Cu-C-H | not checked | hydrocarbon species and elementary barriers on Cu(111) | not checked | abstract-only |
| NEP89 training set (Liang et al. 2026) | 10.1038/s43588-026-01009-6 | 89 elements | mixed sources (OMat24 subset, MPtrj, SPICE, ANI-1xnr, a "CH dataset for general and reactive CH systems", UNEP-v1 metals, water, a reactive CHONPS set), aligned before training | general; Fe-C-H surface reactions not targeted | model files in the GPUMD repo (`potentials/nep/nep89_20250409`) | verified-full-text (p. 3) |

Because Chen et al. used the same optB86b-vdW settings as DeepCNT-22, their C-H model is the closest
functional match for adding H to DeepCNT-22's Fe-C data; the Fe-H and Fe-C-H cross terms would still
need new DFT labels.

## 2. Fe-C, Fe-H and Fe-C-H MLIPs and DFT data sets (question 2)

Searched by a helper agent (05:00 to 05:45 UTC) under the same rules. Scope: MLIPs and DFT data sets for
Fe-C, Fe-H and Fe-C-H chemistry; CNT-growth MLIPs are in section 1 and foundation models in section 3.

Tags: `verified-full-text` (read in the full text; "p." = PDF page of the version read, arXiv or
repository copy as noted), `dataset-card` (from the dataset's README, API metadata or landing page),
`abstract-only` (title, abstract or bibliographic metadata only; "title-only" where no abstract was
available). Numbers are as the authors report them; "DFT" in the validation column means the
reference value the paper itself quotes.

### 2.1 Fe-C, Fe-H and Fe-C-H MLIPs

#### Potentials that contain Fe plus C and/or H

| Study | DOI | MLIP type | Elements | DFT level and training-set size | Validation relevant to us | Potential file (where, license) | Tag |
|---|---|---|---|---|---|---|---|
| Meng, Shinzato, Matsubara, Du, Yu, Ogata 2025, alpha-Fe-C-H NNIP (JOM 77, 8101) | 10.1007/s11837-025-07721-4 (CC-BY; Osaka Univ. repository copy read) | Behler-Parrinello NN (n2p2); the paper says a NEP on the same database is also in the repo (not seen in the repo listing at 05:06 UTC) | Fe, C, H | Spin-polarized DFT with the settings of the 2021 Fe-H work; 62,743 configurations (6.05e6 atomic environments): unary Fe, C, H2; binary Fe-H, Fe-C; ternary Fe-C-H; "a few" CH4 configurations | C barrier in alpha-Fe (O-T-O) 0.84 eV vs DFT 0.86 and 0.87 eV; C and H solution energies vs strain; C and H trapping at vacancies, GBs, screw dislocations; cementite bulk, point defects, cementite-ferrite interfaces; H trapping at a vacancy holding a C atom; H diffusion barrier in Fe3C about 0.8 eV vs 0.09 eV in alpha-Fe (p. 10). Built for hydrogen embrittlement of ferritic (alpha-Fe) steel, not for surfaces at high T or hydrocarbon chemistry | GitHub mengfsou/NNIP-FeCH (input.nn, scaling.data, weights files; no license file in the repo) and the NIST Interatomic Potentials Repository (entry 2025--Meng-FS-Shinzato-S-Matsubara-K-et-al--Fe-C-H, file NNIP-FeCH.zip, LAMMPS pair_style hdnnp from the ML-HDNNP package; the NIST C-Fe-H system page lists this as its only potential); database "upon reasonable request" | verified-full-text (p. 3 Methodology; p. 7 C in alpha-Fe; p. 17 data statement) |
| Meng, Shinzato, Zhao, Du, Gao, Fan, Ogata 2025, alpha-Fe-C-H NEP (arXiv preprint, CC BY-NC-SA 4.0) | 10.48550/arXiv.2510.17151 (no journal DOI found) | Neuroevolution potential (NEP4, GPUMD 4.2; up to 4-body descriptors) | Fe, C, H | Same database as the JOM NNIP: 62,743 configurations (6.05e6 local environments), spin-polarized DFT, 90/10 split (p. 4); RMSE(E) 5.11 and 5.14 meV/atom, RMSE(F) 96.3 and 96.1 meV/A train/test (p. 7) | Table 1 (p. 8): C at O-site formation energy -8.281 eV (NEP), -8.402 (NNIP), -8.414 (DFT, this work); C at T-site -7.497 (NEP), -7.606 (NNIP), so the O-to-T difference (the C barrier, T being the saddle) is 0.78 eV for NEP and 0.80 for NNIP (my arithmetic from Table 1); H at T and O sites, H in vacancy; Fe3C lattice and elastic constants (Table 2) and point defects; C-decorated screw-dislocation kinks; H diffusion paths in Fe3C. Speed: 61.1 million atom-steps/s for 5.55 million atoms on eight H100 GPUs (p. 6); abstract: at the same power consumption, speeds "comparable to, or even faster than" bond-order potentials | "Will be made available upon reasonable request" (p. 12); the JOM paper says a NEP on the same database is in github.com/mengfsou/NNIP-FeCH (repo listing showed only n2p2 files at 05:06 UTC) | verified-full-text (arXiv v3 p. 4, 6-8, 12) |
| Meng, Shinzato, Zhang, Matsubara, Du, Yu, Geng, Ogata 2024, alpha-Fe-C | 10.1016/j.actamat.2024.120408 (CC-BY; Osaka Univ. repository copy read) | Two MLIPs on one database: BNNP (n2p2) and DP (DeePMD-kit 2.2.3) | Fe, C | Spin-polarized DFT (VASP); 32,002 configurations (2.78e6 atomic environments), 90/10 split, energies and forces only (no virials); RMSE(E) 3.58 meV/atom (BNNP), 4.71 (DP) | C diffusion barrier 0.88 eV (BNNP), 0.78 eV (DP) vs DFT 0.86 and 0.87 eV (these properties were in training); C solution energy vs strain; C with vacancies, GBs, screw dislocations; theta-Fe3C lattice, elastic constants, defects, surfaces, ferrite-cementite interfaces. Other carbides (chi-Fe5C2, h-Fe7C3, Fe2C, ...) tested although "none data regarding these carbides" were in training (p. 9) | GitHub mengfsou/MLPs-FeC (n2p2 files and a DeePMD frozen model; the repo's data-base file links the training database to a Google Drive folder; no license file); both models are also NIST Interatomic Potentials Repository entries (2024--Meng-F-S-Shinzato-S-Zhang-S-et-al--Fe-C-BNNP and --Fe-C-DP), the only ML potentials on the NIST C-Fe system page (the other C-Fe entries are EAM, MEAM and bond-order types) | verified-full-text (p. 2-3 Sec. 2; p. 6 Sec. 3.3.1; p. 9 Tables 5-6) |
| Meng, Du, Shinzato, Mori, Yu, Matsubara, Ishikawa, Ogata 2021, alpha-Fe-H NNIP | 10.1103/PhysRevMaterials.5.113606 (CC-BY per OpenAlex) | Behler-Parrinello NN (n2p2) | Fe, H | "Extensive" spin-polarized DFT database: 21,928 DFT calculations (stated in the 2024 DeePMD follow-up, p. 3; the APS PDF was not served to the runner). Abstract: covers H with vacancies, surfaces, GBs, dislocations, H-H interaction, and H2 formation and dissociation at Fe surfaces | From the 2024 DeePMD follow-up (next row), n2p2 values: H at T-site 0.236 eV vs DFT 0.22; T-T H barrier 0.108 eV vs DFT 0.092; first H trapped at a vacancy 0.592 eV vs DFT 0.584 | GitHub mengfsou/NNIP-FeH: POTENTIAL folder (n2p2 + LAMMPS pair_style nnp) and DATABASE folder (split tar.gz of the DFT database in n2p2 input.data format); no license file seen | abstract-only (paper); dataset-card (repo README); numbers verified-full-text in the 2024 paper |
| Zhang, Meng, Fu, Ogata 2024, Fe and Fe-H DeePMD | 10.1016/j.commatsci.2024.112843 (arXiv 2311.18686 read) | DeePMD (se_e2_a + se_e3 hybrid descriptor), trained on the Meng 2021 Fe-H database | Fe, H | Same DFT data as Meng 2021: 21,928 calculations, 20% held out for validation; no virials (p. 3); RMSE 4.8 meV/atom and 72.0 meV/A | H at T-site 0.267 eV (DFT 0.22); T-T H barrier 0.099 eV (DFT 0.092); first H at a vacancy 0.713 eV (DFT 0.584); Fe vacancy formation 2.327 eV; H adsorption on (001) 0.49 eV. Speed: 0.64 us/atom/step for DeePMD on A100 GPUs vs 27.4 for the n2p2 NNIP, "more than 40 times faster" (p. 4) | Not checked | verified-full-text (arXiv v1 p. 3-4; Table 1 p. 17) |
| Ito, Otaki, Yokoi, Hyodo, Mori, Commun. Mater. 7, 30 (2026; online 2025), Fe-H for general GBs | 10.1038/s43246-025-01042-4 (CC-BY) | Behler-Parrinello NN (n2p2); training set built by DP-GEN concurrent learning (DeePMD-kit) | Fe, H | VASP PAW, spin-polarized PBE, 520 eV cutoff, 18x18x18-equivalent k mesh; 36,438 structures (initial set plus 8 DP-GEN subsets incl. H on surfaces, H in vacancy clusters, H at tilt GBs, single H and H2) | H solution, trapping and GB segregation vs DFT (segregation-energy RMSEs of 0.042 and 0.103 eV on two GB test sets); embrittlement focus | GitHub KazumaIto0810/Fe-H_BNNP (potential and n2p2 configuration files); other data on request, with permission from Nippon Steel | verified-full-text (Table 1 p. 2-3; Methods; Data availability) |
| Ito 2026, fast Fe-H ACE (Int. J. Hydrogen Energy) | 10.1016/j.ijhydene.2026.155600 (arXiv 2512.22934 read) | ACE (PACE) | Fe, H | Concurrent-learning Fe-H dataset of 36,438 structures (1,549,196 atomic environments) (p. 7), the same structure count as the Fe-H BNNP for GBs | Lattice defects incl. screw and edge dislocations with H; deformation of H-segregated nanopolycrystals; cost "several tens of times" that of empirical potentials and "more than an order of magnitude faster" than earlier MLIPs (abstract, p. 2); embrittlement focus | GitHub KazumaIto0810/Fe-H_PACE (p. 41); license not checked | verified-full-text (arXiv PDF, version stamp not printed; p. 2, 7, 41) |
| Sagar, Dey, Maresca 2026, Fe-TiC-H | 10.1103/75wj-b4n1 | MLIP (type not read) | Fe, Ti, C, H | Not read | Abstract: H binding at C vacancies in TiC and at TiC/Fe interfaces | Not checked | abstract-only |
| Liu, Chen, Shang, Liu 2023, Fe-C-H-O G-NN for Fischer-Tropsch on iron carbides | 10.1039/d3sc02054a (Chem. Sci. 14, 9461; CC BY-NC; PMC10498498 read) | Global neural network (G-NN; atom-centered NN with power-type structure descriptor) fitted to stochastic-surface-walking (SSW) global PES data, LASP code | Fe, C, H, O | 38,755 structures; G-NN RMS 4.155 meV/atom and 0.113 eV/A; key minima and transition states rechecked with VASP GGA-PBE (450 eV cutoff): RMS 1.18 meV/atom on those | CO activation and C-C coupling on reconstructed theta-Fe3C, chi-Fe5C2 and Fe7C3 terraces (FTS chemistry from CO + H2); no validation for bulk C dissolution or high-temperature dynamics seen in the Methods | Potential and training set "openly available" on the LASP website (terms not checked; LASP is the group's own code) | verified-full-text (Methods section of the PMC text) |
| Liu, Deng, Zhao, Wang, Chen, Jiang 2025, FT2DP | 10.20517/jmi.2024.105 (J. Mater. Inf.; CC-BY 4.0) | DPA-2 pre-trained large atomic model (OpenLAM 2.2.0) fine-tuned with DeePMD | Fe, C, H, O | ABACUS, spin-polarized PBE, SG15 ONCV pseudopotentials, DZP numerical atomic orbitals; 30,656 frames (derived from the Liu et al. 2023 Fe-C-H-O data after removing about 8,000); energy RMSE about 10 meV/atom, force RMSE 0.117 eV/A (whole set) | CO dissociation and C-C coupling barriers on iron carbide surfaces vs DFT transition-state searches | Dataset (FT2DP-dataset-FeCHO-v1, id 306) and model (id 307) on AIS Square | verified-full-text (p. 4 DFT; p. 7 dataset; p. 9 error table; p. 15 availability) |
| Rice, Groh, Dwarica, Gibson, Mayer, Raugei 2025, iron carbide nanoparticles under H and CO (ACS Catal.) | 10.1021/acscatal.5c03463 | SSW-NN (neural-network-assisted stochastic surface walking) for global optimization, then DFT and MD | Fe, C, H, O | Not read | Per a web-search summary of the PNNL publication page: a 270-atom Fe182C88 nanoparticle, H- and CO-induced surface restructuring; whether the NN potential is released was not checked | Not checked | abstract-only (PNNL page summary; no abstract in OpenAlex) |
| Diao, He, Liu, Tong, Yang, Liu 2023, iron carbide clusters | 10.3389/frqst.2023.1190522 | ML potential (type not read) | Fe, C (H adsorption predicted) | Abstract: data from 177k clusters | Abstract: structure-stability ranking of FexCy clusters, H adsorption sites on cluster surfaces | Not checked | abstract-only |
| Khazieva, Chtchelkatchev, Katkov, Ryltsev 2025, Fe-Cr-C | 10.1103/913y-p6qf (arXiv 2507.18935 read) | DeePMD, two versions: DP-NM (non-magnetic DFT) and DP-M (spin-polarized fine-tune) | Fe, Cr, C | VASP PAW PBE; about 5,000 configurations from 14 DP-GEN active-learning rounds (non-magnetic, crystal and liquid), plus 600 spin-polarized examples for fine-tuning | Melting points (two-phase method): Fe 1820 K (DP-NM), 1685 K (DP-M), experiment 1811 K; Fe3C 1525 K (DP-NM), 1510 K (DP-M), experiment 1525 K. Abstract: DP-NM reproduces viscosity and melting, DP-M density; the authors argue local moments self-average at high T | Not checked | verified-full-text (arXiv v1 p. 2-3 methods; Table 1 p. 4) |

#### Pure-Fe potentials (the metal-catalyst baseline)

| Study | DOI | MLIP type | Elements | DFT level and training-set size | Validation relevant to us | Potential file | Tag |
|---|---|---|---|---|---|---|---|
| Dragoni, Daff, Csanyi, Marzari 2018, bcc Fe GAP | 10.1103/PhysRevMaterials.2.013808 (arXiv 1706.10229 read) | GAP (SOAP) | Fe | Quantum ESPRESSO, collinear spin-polarized GGA-PBE, ultrasoft pseudopotentials, ferromagnetic start; 12,193 configurations (about 1.5e5 atomic environments) in 8 sub-databases: bulk/elastic, phonons, MD-sampled bulk, vacancies, interstitials, surfaces | Mono/di/tri-vacancies, self-interstitials, phonons and thermal expansion, stacking faults, surfaces, screw dislocation core and Peierls barrier. The authors state it is reliable only up to about two-thirds of the Curie point (1043 K), because the paramagnetic state is not trained; about 60 ms/atom/cpu-core | Training database and potentials on Materials Cloud Archive, 10.24435/materialscloud:2017.0006/v2, CC BY 4.0 (dataset-card), and libatoms.org; GAP via libAtoms/QUIP | verified-full-text (arXiv v1 Sec. III.B p. 5; Sec. III p. 6; Conclusions p. 15-16) |
| Jana and Caro 2023, general-purpose Fe GAP for nanoparticles | 10.1103/PhysRevB.107.245421 (arXiv 2302.13722 read) | GAP | Fe | VASP PAW PBE (8 valence electrons), 400 eV, collinear spin-polarized; for each structure the lowest-energy magnetic configuration was kept, so magnetism is implicit; bulk phases, transition paths, surfaces, nanoparticles and liquid (counts in the SM, not read) | Phase diagram up to Earth-core conditions; low-energy Fe nanoparticles up to 200 atoms rechecked with DFT | GAP "available for free on Zenodo" (p. 15) | verified-full-text (arXiv v2 p. 2 database and DFT; p. 15 availability) |
| Novikov, Grabowski, Kormann, Shapeev 2022, magnetic MTP for bcc Fe | 10.1038/s41524-022-00696-9 | Magnetic MTP (collinear moments as extra degrees of freedom) | Fe | Not read | Abstract: phonons in different magnetic states, MD with fluctuating moments | Not checked | abstract-only |
| Rinaldi, Mrovec, Bochkarev, Lysogorskiy, Drautz 2024, non-collinear magnetic ACE for Fe | 10.1038/s41524-024-01196-8 | Magnetic ACE | Fe | Collinear and non-collinear spin DFT (size not read) | Abstract: ground-state and magnetic properties of several Fe phases | Not checked | abstract-only |
| Bienvenu, Todorova, Neugebauer, Raabe, Mrovec, Lysogorskiy 2025, ACE for Fe and its oxides | 10.1038/s41524-025-01574-w | ACE with magnetism | Fe, O | Not read | Abstract: whole Fe-O composition range, magnetic degrees of freedom | Not checked | abstract-only |

Related, not an MLIP: Wirth and Trinkle 2025 (10.1103/j4sg-qmg7, abstract-only) compute C diffusivity in
bcc Fe at high temperature with DFT on Heisenberg-sampled magnetic moments and find that magnetic disorder
lowers the C barrier. Fe-C MLIPs trained only on ferromagnetic (or lowest-energy collinear) DFT may miss that
effect above the Curie point. Echeverri Restrepo et al. 2025 (10.1088/1361-651X/adb483, abstract-only) test
universal MLIPs on steels, and Reiners-Sakic, Schnitzer and Holec 2026 (10.48550/arXiv.2602.14603,
abstract-only) benchmark universal MLIPs against DFT for solute segregation at alpha-Fe/Fe3C interfaces
(GRACE-2L-OAM and GRACE-2L-OMAT closest to DFT); both are not followed up here (section 3 covers foundation models). Searches for
an Fe-C GAP, an Fe-C ACE and an Fe-C MTP returned nothing specific in the time available (one query each; not exhaustive).

### 2.2 Public DFT data sets that cover Fe-C-H

| Dataset | DOI / URL | DFT level | Size | Fe-C / Fe-H / Fe-C-H coverage | License | Download without login | Tag |
|---|---|---|---|---|---|---|---|
| MPtrj (CHGNet training set) | 10.6084/m9.figshare.23713842 (v2); paper 10.1038/s42256-023-00716-3 | VASP GGA and GGA+U from Materials Project (2022.9) relaxation trajectories; MP2020 energy corrections applied to the energy label; magnetic moments included | 1,580,395 structures, 49,295,660 force vectors, 7,944,833 magmoms (12.2 GB JSON) | Bulk crystals only (whatever Fe-C and Fe-H phases MP holds); no surfaces, adsorbates or molecules; Fe-C/Fe-H counts not stated | Not given in the figshare API metadata (check the landing page) | Yes (figshare) | dataset-card |
| Alexandria (Schmidt et al.) | alexandria.icams.rub.de; 10.1002/adma.202210788 (3D PBE) | VASP PBE (3D and 2D sets), plus PBEsol and SCAN sets; geometry-optimization paths listed for PBEsol | About 4.5 million materials (per OMat24 paper p. 10) | Bulk crystals; no surfaces or adsorbates | CC BY 4.0 (about page) | Yes (direct downloads, OPTIMADE) | dataset-card |
| OMat24 (Meta FAIR) | 10.48550/arXiv.2410.12771; huggingface.co/datasets/fairchem/OMAT24 | VASP PAW (v54), PBE and PBE+U (U for oxides and fluorides with Fe etc., MP defaults); all structures initialized ferromagnetic (p. 5) | 118 million structures (p. 2) | Bulk only, but far from equilibrium: rattled Boltzmann sampling at 300, 500 and 1000 K, AIMD at 1000 and 3000 K, rattled relaxations (p. 10); Fe-C and Fe-H content not quantified (structures were sampled from Alexandria). No surfaces or molecules | CC BY 4.0 (dataset); checkpoints custom license (p. 1) | Yes: the HF API for facebook/OMAT24 reports gated = false and license cc-by-4.0 (the paper links fairchem/OMAT24) | verified-full-text + dataset-card |
| MatPES (Kaplan et al. 2025) | 10.48550/arXiv.2503.04070; matpes.ai, MPContribs | VASP single points in PBE and r2SCAN, ISPIN = 2, no +U (LDAU False), 680 eV (Table S6 p. 38) | 504,811 structures in v2025.1 (p. 4) | Bulk, sampled from 300 K NpT MD of 281,572 MP ground states (p. 5); no surfaces or molecules | BSD-3-Clause (HF dataset materialyze/matpes, API metadata) | Yes: HF API reports gated = false; matpes.ai links Parquet train/validation/test files and a `matpes` pip tool | verified-full-text + dataset-card |
| OC20 (Open Catalyst 2020) | 10.1021/acscatal.0c04525 (arXiv 2010.09990v5 read) | VASP RPBE, no spin polarization (p. 6) | 1,281,040 relaxations (about 264,890,000 single points) plus about 950k MD frames and 30M rattled calculations (p. 1, 7) | 82 adsorbates on slabs of unary, binary and ternary materials from 55 elements; C1/C2 list includes *H, *C, *CH, *CH2, *CH3, *CH4, *C*C, *CCH, *CH*CH, *CCH2, *CHCH2, *CCH3, *CH2*CH2 (di-sigma ethylene), *CH2CH3 (Table 10 p. 33). Whether and how many surfaces contain Fe was not verified (element list is a figure). Non-spin-polarized Fe is a poor reference for ferromagnetic Fe | Not verified in this run (paper says public at opencatalystproject.org) | Not tested | verified-full-text |
| OC22 (Open Catalyst 2022) | 10.1021/acscatal.2c05426 (arXiv 2206.08917v3 read) | VASP PBE+U, spin-polarized (p. 7) | 62,331 relaxations (about 9,854,504 single points) (p. 1) | Oxide surfaces only; 9 adsorbates: OER intermediates plus H*, O*, N*, C*, CO* (p. 5). Relevant only to the Fe-oxide precursor state | Not checked | Not tested | verified-full-text |
| OMol25 (Meta FAIR) | 10.48550/arXiv.2505.08762; huggingface.co/facebook/OMol25 | omegaB97M-V/def2-TZVPD | More than 140 million single points, up to 350 atoms, 83 elements (p. 1-2) | Molecules: metal complexes, electrolytes, biomolecules, reactive systems; whether specific Fe-hydrocarbon species are present was not checked; no periodic metal or carbide | CC BY 4.0 (p. 2) | No: the HF dataset page returns HTTP 401 without login (gated) | verified-full-text + dataset-card |
| DeepCNT-22 data (Hedman et al.) | 10.5281/zenodo.10215578 | VASP 6.3.0, optB86b-vdW, 600 eV, spin-polarized (paper Methods; inputs in vasp.zip) | 22,975 structures; dataset.zip 135.8 MB (train/validation/test in ASE-db and DeePMD formats; energy, force, stress) | Fe and C only (no H): Fe13 to Fe55 clusters with C, carbon allotropes, growth snapshots (section 1.1) | CC BY-SA 4.0 | Yes (open access; the Zenodo API refused the runner, the record page loaded) | dataset-card |
| Catalysis-Hub bimetallic alloys (Mamun, Winther, Boes, Bligaard 2019) | 10.1038/s41597-019-0080-z; catalysis-hub.org | Quantum ESPRESSO, BEEF-vdW; spin-polarized only for alloys with Fe, Ni, Co or Mn (p. 3) | More than 90,000 calculations; 2,035 bimetallic alloy surfaces of 37 metals, Fe among them (p. 1; Fig. 1) | Atomic C and H on all surfaces; CH, CH2, CH3 (and NH, OH, SH, H2O) on a 16-metal subset (about 25,000 calcs); relaxed structures, not trajectories | Article CC BY; data license not checked | Yes (Catalysis-Hub web/API; not tested) | verified-full-text |
| Meng et al. Fe-H database (with the 2021 NNIP) | github.com/mengfsou/NNIP-FeH | Spin-polarized DFT | 21,928 DFT calculations (per Zhang et al. 2024, p. 3) | Fe-H: bulk, defects, surfaces, H2 | No license file | Yes (GitHub) | dataset-card |
| Meng et al. Fe-C database (2024) | github.com/mengfsou/MLPs-FeC (points to a Google Drive folder) | Spin-polarized DFT (VASP) | 32,002 configurations | Fe-C incl. cementite and interfaces | No license file | Google Drive link (not tested) | verified-full-text + dataset-card |
| Liu et al. Fe-C-H-O SSW data / FT2DP data | LASP website; AIS Square FT2DP-dataset-FeCHO-v1 | VASP PBE (LASP set); ABACUS spin-polarized PBE (FT2DP) | 38,755 / 30,656 | Fe-C-H-O: iron carbide surfaces with CO, H and CHx/CnHm intermediates (FTS) | Not checked | Not tested | verified-full-text |
| Dragoni Fe GAP database and potentials | 10.24435/materialscloud:2017.0006/v2 ("Gaussian Approximation Potentials for iron from extended first-principles database (Data Download)") | QE spin-polarized PBE | 12,193 configurations | Pure bcc Fe | CC BY 4.0 (Materials Cloud API) | Yes (Materials Cloud Archive) | verified-full-text + dataset-card |

Not checked in the time available: NOMAD and ioChem-BD sets for C on Fe, Materials Cloud records for Fe-C,
and per-element counts inside OC20, MPtrj, OMat24 and Alexandria (these need the metadata files, not the
papers).

### 2.3 ReaxFF Fe-C-H parameter sets (context)

| Study | DOI | Elements and purpose | Tag |
|---|---|---|---|
| Zou, van Duin, Sorescu 2012, Top. Catal. | 10.1007/s11244-012-9796-0 | Fe/C/H; H2 adsorption and dissociation on Fe and iron carbide surfaces; per Islam et al. 2016 this is the published Fe/C/H ReaxFF "originally developed to describe Fischer-Tropsch (FT) catalysis" | title-only (abstract not in OpenAlex); role confirmed by the Islam 2016 abstract |
| Zou, van Duin 2012, JOM | 10.1007/s11837-012-0463-5 | ReaxFF for iron surface catalytic chemistry | title-only |
| Islam, Zou, van Duin, Raman 2016, PCCP 18, 761-771 | 10.1039/C5CP06108C | Fe/C/H refit for H with Fe and iron carbide interfaces (H embrittlement) | abstract-only |
| Aryanpour, van Duin, Kubicki 2010, J. Phys. Chem. A | 10.1021/jp101332k | Fe/O/H (iron oxides, oxyhydroxides); not a metal Fe-C-H set | abstract-only |
| Cheng, Zhang, Conejo, Liu, Wang 2023, J. Mater. Sci. | 10.1007/s10853-023-08622-0 | Methane decomposition and carburization of Fe with ReaxFF | title-only |
| Ostadhossein, Yoon, van Duin, Seo, Seveno 2018, Extreme Mech. Lett. | 10.1016/j.eml.2017.12.007 | Ni and Fe nanoparticles and CNT strength (force field not read) | title-only |
| Neyts, Shibuta, van Duin, Bogaerts 2010 (ACS Nano); Neyts, van Duin, Bogaerts 2011 (JACS); Khalilov, Bogaerts, Neyts 2014 (Nanoscale), 2015 (Nat. Commun.) | 10.1021/nn102095y; 10.1021/ja204023c; 10.1039/c4nr00669k; 10.1038/ncomms10306 | ReaxFF CNT nucleation and growth, incl. from hydrocarbons; the 2011 abstract names a nickel cluster, the others do not name the metal in the abstract. None was confirmed to be Fe | abstract-only |

### 2.4 What is missing for C2H4/H2 on Fe at 700 to 900 C

No public MLIP covers the full chemistry. The Ogata-group alpha-Fe-C-H NNIP (Meng et al. 2025) is the
only Fe-C-H potential (without O) found with a public file, and the NIST repository lists it as its only
C-Fe-H potential; its NEP sibling is "on request". Both were built for hydrogen embrittlement of ferritic
steel: a few CH4 configurations, no C2Hx adsorbates on Fe or Fe3C surfaces, no gas-surface dissociation
paths, no graphitic carbon on Fe. The Fe-C-H-O potentials for Fischer-Tropsch (LASP G-NN, FT2DP) do contain
CHx species and C-C coupling on iron carbide surfaces, but for CO-derived chemistry and under LASP or AIS
Square terms. Our window, 973 to 1173 K, straddles the Curie point of Fe (1043 K). Dragoni et al. state their
ferromagnetic-trained GAP is reliable only up to about two-thirds of it, Wirth and Trinkle (abstract) find
that magnetic disorder lowers the C barrier, and the Fe-Cr-C study found the non-magnetic DP better for
melting and viscosity, so any Fe-C MLIP trained only on ferromagnetic DFT needs a high-temperature check
before production use. The Ogata-group training sets are built around bcc alpha-Fe (the Fe-H set does
include many liquid pure-Fe configurations, per Zhang et al. 2024 p. 6), so fcc Fe (stable for pure Fe above
912 C and at lower temperature with dissolved C, textbook phase diagram, not from the surveyed papers), Fe-C
liquid and premelted nanoparticle surfaces are not part of their stated scope (Jana and Caro's Fe GAP and the
Fe-Cr-C DP-NM include liquid). On the data side, OC20 has the right adsorbates (*C up to
*CH2*CH2) but RPBE without spin polarization; OMat24, MPtrj, Alexandria and MatPES are bulk only
(PBE/PBE+U, or PBE and r2SCAN for MatPES); OMol25 is molecular (omegaB97M-V); Catalysis-Hub has CHx on
Fe-containing alloy surfaces at BEEF-vdW but relaxed minima only. No public set puts spin-polarized Fe and
carbide surfaces or nanoparticles, gas-phase C2H4/H2 and graphitic carbon on one level of theory, so a
production potential will likely need new spin-polarized PBE (or r2SCAN) data: C2Hx/CHx/H on Fe, Fe3C and
Fe-C liquid surfaces at 1000 to 1200 K, dissolved C and H in fcc and bcc Fe, and graphene and cap edges on
Fe, probably fine-tuned from one of the potentials above or from a foundation model.

## 3. Foundation (universal) potentials (question 3)

Searched by a helper agent (04:59 to 05:45 UTC) under the same rules.

Tags: `verified-full-text` = read in the paper's full text (page or section given); `model-card` = read in the
repo README/LICENSE/docs or the Hugging Face (HF) card/API metadata; `abstract-only` = abstract or search
snippet only. "MBD YAML" = the model's metadata file in `janosh/matbench-discovery` (main branch, fetched
2026-12-11), which is the leaderboard's source of truth (tag `model-card`).

Matbench Discovery (MBD) metrics quoted below: F1 on the unique-prototype subset, kappa_SRME (lower is better),
and "RMSD-AUC", which is the geometry-optimization metric now stored in the YAMLs (the older RMSD in Å is no
longer in them; higher RMSD-AUC ranks better, judging from the ordering). Where the older RMSD (Å) is
quoted it comes from the UMA paper's Table 4.

### 3.1 Model table

| model | version string to load | training data | DFT level | license (with where verified) | download without login | published numbers relevant to us | tag | DOI or URL |
|---|---|---|---|---|---|---|---|---|
| MACE-MP-0 (a) small / medium / large | `mace_mp(model="small")`, `"medium"`, `"large"` (mace-torch; names in `mace/calculators/foundations_models.py` lines 110-112; the code's `large` points to `MACE_MPtrj_2022.9.model`, while the README table links a different large file) | MPtrj (1.58M structures, bulk relaxation trajectories) | PBE / PBE+U | MIT, weights and code (mace-foundations README table and LICENSE; mace LICENSE.md) | yes (GitHub releases) | MBD (medium, 2023-12-03): F1 0.669, kappa_SRME 0.682, RMSD-AUC 0.642 (MBD YAML). Softening: force MAE 0.176 eV/Å on high-energy states, cMAE 0.155 (Deng 2025, p.5). MLIP Arena: only MACE-MP(M) and EqV2(OC20) ignited H2/O2 within the 2380-3000 K window (p.22); MACE-MP(M), MatterSim, ORBv2 relaxed vacancy-migration NEBs most robustly; MACE-MP(M) best for HCP paths (p.8). a-C: sp3 fraction vs density matches DFT/experiment; low-density graphitization (4,096 atoms, 2000 K) qualitatively agrees with C-GAP-17, high-density (3.5 g/cm3, 4000 K) poor; "unstable at 9000 K" (MACE-MP-0 paper App. A.3, p.47-48). Cleavage energies: MACE-MP median APE 24.6% vs MACE-OMAT 6.1% (Mehdizadeh 2025, sec. 3.3) | verified-full-text (Deng; MLIP Arena; MACE-MP-0 paper); model-card (license, names, MBD) | 10.48550/arXiv.2401.00096 |
| MACE-MP-0b / 0b2 / 0b3 | `mace_mp(model="small-0b")`, `"medium-0b"`, `"small-0b2"`, `"medium-0b2"`, `"large-0b2"`, `"medium-0b3"` | MPtrj | PBE / PBE+U | MIT (mace-foundations README) | yes | README: 0b improves pair repulsion and isolated atoms; 0b2 high-pressure stability; 0b3 fixes phonon issues. MACE-MP-0b3(+D3) on transition-metal surfaces: O vs OH scaling slope 0.71 vs PBE 0.64; lack of C vs O correlation reproduced; NEB of CO oxidation on Cu and CH2O2 to CH2+O on In2O3 qualitative only; after fine-tuning on five single-point DFT calculations per profile, NEBs agree with DFT in almost all cases (MACE-MP-0 paper p.8, Fig. 2) | verified-full-text (p.8); model-card | 10.48550/arXiv.2401.00096 |
| MACE-MPA-0 | `mace_mp(model="medium-mpa-0")` (the default model since mace 0.3.10, per the code's printed note) | MPtrj + sAlex ("3.5M new crystals" per README) | PBE / PBE+U | MIT (mace-foundations README) | yes | MBD: F1 0.857, kappa_SRME 0.412, RMSD-AUC 0.729; RMSD 0.073 Å (UMA paper Table 4, p.10). Speed in section (c) | model-card; verified-full-text (UMA Table 4) | 10.48550/arXiv.2401.00096 |
| MACE-OMAT-0 small / medium | `mace_mp(model="small-omat-0")`, `mace_mp(model="medium-omat-0")` | OMat24 (about 100M non-equilibrium bulk structures, rattled and AIMD up to 3000 K) | PBE / PBE+U, VASP 54 PAWs | ASL (Academic Software License: non-commercial, GPL-v2-like copyleft). README table says ASL; `mace_mp` prints an ASL notice for these URLs (foundations_models.py lines 174-183) | yes (GitHub release; the ASL is accepted by use, no login) | Not on the MBD leaderboard (OMat24 PBE54 settings are incompatible with WBM). Cleavage: median APE 6.1% (Mehdizadeh, sec. 3.3). Supported Cu nanoparticles on Al2O3: binding energies comparable to a domain-specific DP model; force RMSE 0.051 eV/Å (Cu), 0.135 (gamma-Al2O3), 0.115 (alpha-Al2O3) vs 0.049/0.060/0.055 for DP-UniAlCu (Xu 2025, Table 3); qualitatively reproduces Cu MSD at 800 K "at roughly two orders of magnitude higher cost" (abstract and p.13) | model-card; verified-full-text (Xu; Mehdizadeh) | https://github.com/ACEsuit/mace-foundations |
| MACE-MATPES-PBE-0 / MACE-MATPES-r2SCAN-0 | `mace_mp(model="mace-matpes-pbe-0")`, `mace_mp(model="mace-matpes-r2scan-0")` | MatPES PBE or MatPES r2SCAN (about 400K structures per the MACE-MH-1 card), fine-tuned from an OMAT model (file names `*-omat-ft.model`) | PBE without +U, or r2SCAN | ASL (README; ASL notice in code) | yes | No independent benchmark read this session; not verified | model-card | https://github.com/ACEsuit/mace-foundations |
| MACE-MH-1 (multi-head; added because it has an OC20 head) | `mace_mp(model="mh-1", head="omat_pbe")`; other heads `oc20_usemppbe`, `matpes_r2scan`, `spice_wB97M`, OMOL | OMat24 pre-training, then multi-head fine-tuning with 10M OMAT replay, OMol25, SPICE, RGD1, MPtrj, MatPES r2SCAN, and OC20 ("2M metal surface slabs and adsorbate complexes") | per head: PBE/PBE+U (omat), PBE (oc20 head per card), r2SCAN, wB97M | ASL ("This model is released under the ASL License", HF card); HF `gated: false` | yes | Self-reported on HF card (MACE-MH-1-OMAT-D3 vs ORB-v3-D3 vs UMA-S-1.1-OMAT-D3): OC20 adsorption MAE 0.138 / 0.159 / 0.172 eV; S24 adsorption MAE 0.095 / 0.174 / 0.329 eV; card advises the OMAT head for surfaces, OC20 head "for specialized applications". Not independently verified | model-card | 10.48550/arXiv.2510.25380 |
| UMA: uma-s-1, uma-s-1p1, uma-m-1p1 (HF also now has uma-s-1p2, uma-s-1p2p1, uma-s-1p2p1-ft-d4rev, -ft-r2scan) | `predictor = pretrained_mlip.get_predict_unit("uma-s-1p1", device="cuda")`; `FAIRChemCalculator(predictor, task_name="oc20")` (or `"omat"`, `"omol"`, `"odac"`, `"omc"`; `"oc22"`, `"oc25"` only in UMA 1.2) | OMat24, OMol25, OC20 (fairchem calls it OC20*), ODAC23, OMC25; UMA 1.2 adds OC22, OC25. About 500M DFT examples (fairchem docs) | per task: omat PBE/PBE+U VASP 54; oc20 RPBE (VASP 5.4 PAWs, no dispersion); omol wB97M-V/def2-TZVPD; odac PBE-D3; omc PBE+D3; oc25 RPBE+D3; oc22 PBE+U (fairchem `docs/core/uma.md` task table) | Code MIT (fairchem LICENSE.md). Weights: FAIR Chemistry License v1 (last updated May 14, 2025), read in the HF gate text exposed by the public HF API: royalty-free license to use, modify and redistribute under the same agreement, plus an Acceptable Use Policy; no non-commercial clause found by keyword search | no: HF repo `facebook/UMA` is `gated: manual`; requires an HF account, name, date of birth, affiliation, accepting the terms, and an HF token (fairchem README) | UMA paper Table 2 (p.6): OC20 adsorption-energy MAE ID / OOD-both 51.5 / 68.8 meV (UMA-S-1.1), 47.9 / 64.5 (UMA-S-1.2), 31.8 / 45.5 (UMA-M-1.1) vs 149.1 / 306.5 for eqV2-OC20. Table 4 (p.10): AdsorbML success 66.80% (S-1.1), 66.19% (S-1.2), 72.25% (M-1.1) vs 60.80% eqV2-OC20; MBD (after fine-tuning on MPtrj+sAlex) F1 0.913 / 0.921 / 0.929, RMSD 0.064 / 0.062 / 0.061 Å, kappa_SRME 0.204 / 0.129 / 0.176 (S-1.1 / S-1.2 / M-1.1). Cleavage: UMA-m-1p1 (omat) had the lowest median APE (2.85%) of the eight models in Mehdizadeh's Fig. 2. Docs: oc20 task "works surprisingly well for transition state searches" but "you should be careful"; oc20 task expects charge 0 and spin 0 and has no oxides. In the SevenNet-Omni paper's metal-surface adsorption test, UMA.omat showed much larger errors than UMA.oc20 (arXiv 2510.11241, p.12). Magnetism (fairchem `uma.md` task table): omat "Spin polarization effects are included, but you can't select the magnetic state", and "OMat24 did not fully sample possible spin states"; `uma-s-1p2p1-ft-r2scan` "is not spin-polarized" and should not be used for magnetic systems | verified-full-text (UMA paper); model-card (license, tasks, gating) | 10.48550/arXiv.2506.23971 |
| eSEN-30M-OAM (also esen_30m_omat, esen_30m_mptrj) | checkpoint `esen_30m_oam.pt` from HF `facebook/OMAT24`; the MBD entry ran it with fairchem-core 1.10.0. fairchem docs list the OMat24 checkpoints under "Legacy OMat pretrained models" and recommend UMA for new projects; loading through fairchem-core 2.x was not verified | OMat24, then MPtrj + sAlex | PBE / PBE+U | OMat24 License (last updated Oct 23, 2024), read in HF gate text: royalty-free use, modification and redistribution under the same agreement, plus FAIR Acceptable Use Policy (MBD YAML labels it "Meta Research") | no (HF `facebook/OMAT24` is `gated: manual`; fairchem docs say access must be requested) | MBD: F1 0.931, kappa_SRME 0.170, RMSD-AUC 0.816; RMSD 0.061 Å (UMA Table 4). Slowest model in the speed tables (section c) | model-card; verified-full-text (UMA Table 4) | 10.48550/arXiv.2502.12147 |
| MatterSim v1 1M / 5M | `MatterSimCalculator(load_path="MatterSim-v1.0.0-5M.pth", device="cuda")` (or `-1M`) | Proprietary MatterSim set: 3M (1M model) or 6M (5M model) structures (model card); 0-5000 K and up to 1000 GPa (as described by Shuang 2025, sec. 2) | PBE (model card: "a specific variant of Density Functional Theory (PBE)") | MIT (LICENSE.txt and MODEL_CARD.md) | yes (GitHub) | MBD (5M): F1 0.867, kappa_SRME 0.574, RMSD-AUC 0.741. MLIP Arena: same architecture as M3GNet but "significantly more stable and performant" in 300-3000 K NVT ramps (p.6); robust NEBs (p.8). Model card: surfaces/interfaces "often qualitatively correct", fine-tune for quantitative results. Cu/Al2O3: 1M model found more stable configurations in some sizes; force RMSE Cu 0.077 eV/Å (1M) (Xu, Table 3) | model-card; verified-full-text | 10.48550/arXiv.2405.04967 |
| SevenNet: 7net-0, 7net-l3i5, 7net-mf-ompa, 7net-omni (and omni-i8/-i12, 7net-nano) | `SevenNetCalculator("7net-0")`, `SevenNetCalculator("7net-l3i5")`, `SevenNetCalculator("7net-mf-ompa", modal="mpa")`, `SevenNetCalculator("7net-omni", modal="mpa")` (or `modal="oc20"`); flags `enable_cueq=`, `enable_flash=` | 7net-0, l3i5: MPtrj. mf-ompa: MPtrj + sAlex + OMat24 (tasks `mpa`, `omat24`). omni: 15 open datasets with tasks `mpa`, `omat24`, `matpes_pbe`, `oc20`, `oc22`, `odac23`, `omol25_low/high`, `spice`, `qcml`, `pet_mad`, `mp_r2scan`, `matpes_r2scan` | per task: PBE(+U); oc20 RPBE; r2SCAN; wB97M-V; PBEsol (pet_mad) (docs `pretrained.md`) | Current main LICENSE is MIT (Copyright 2024 Yutack Park); the LICENSE at commit 8ce2c9d4 (the code version used for the 7net-0/l3i5/mf-ompa MBD entries) is GPL-3.0. So older releases are GPL-3.0 and the current release is MIT | yes (bundled or figshare) | MBD: F1 0.724 / 0.764 / 0.901 / 0.911 (0 / l3i5 / mf-ompa / omni-i12); kappa_SRME 0.762 / 0.550 / 0.317 / 0.192; RMSD 0.064 Å for mf-ompa (UMA Table 4). MLIP Arena: SevenNet less robust in NEB relaxation than MACE-MP(M), MatterSim, ORBv2 (p.8). Cleavage: SevenNet-MF-OMPA 7.1% MAPE at 84 ms per structure (Mehdizadeh, sec. 3.4). SevenNet-Omni paper (arXiv 2510.11241, sec. 2.5, p.12-13): on 120 adsorption energies of *H, *O, *OH, *CO on Au, Ag, Cu, Pd, Pt (111) (PBE reference) 7net-Omni had the lowest MAE, about 0.06 eV; its `oc20` (RPBE) channel did worse than its PBE channel; CO2RR NEB barriers differed from DFT by 0.1-0.2 eV for all models except 7net-Omni and eSEN[oam]; on Co and Ni surfaces (ADS41) most models failed catastrophically for O-containing adsorbates because MPtrj/OMat24 PBE+U settings apply U when Co/Ni coexist with O. These are the authors' own benchmarks | model-card (license, tasks); verified-full-text (Arena, Mehdizadeh, SevenNet-Omni paper) | 10.1021/acs.jctc.4c00190; omni 10.1038/s41467-026-70195-8 (DOI from docs, not read) |
| ORB v3 (orb-v3-conservative-inf-omat, -inf-mpa; direct-20/-inf; conservative-20) | `orbff, atoms_adapter = pretrained.orb_v3_conservative_inf_omat(device="cuda", precision="float32-high")`; `ORBCalculator(orbff, atoms_adapter=atoms_adapter, device="cuda")` | omat: OMat24; mpa: MPtrj + Alexandria. MODELS.md: both "consist of small bulk crystal structures"; slabs and molecules "caution is advised" | PBE / PBE+U | Apache-2.0 (LICENSE and README "Orb models are licensed under the Apache License, Version 2.0") | yes (public S3) | MBD (conservative-inf-mpa): F1 0.911 (unique) / 0.906 (paper), kappa_SRME 0.210, RMSD-AUC 0.769; conservative-inf-omat kappa_SRME 0.216 (ORB v3 paper Table 1, p.6). MODELS.md: ZBL pair repulsion added; "We do not advise using the -mpa models unless they are required for compatibility with benchmarks"; start with `orb-v3-conservative-120-omat` at `float32-highest`. MLIP Arena on the older ORB/ORBv2 (not v3): did not react H2/O2 at 3000 K, wrong-sign enthalpy, large center-of-mass drift for direct-force models (p.21-22). MACE-MH-1 card: ORB-v3-D3 OC20 adsorption MAE 0.159 eV | verified-full-text (ORB paper, Arena); model-card | 10.48550/arXiv.2504.06231 |
| CHGNet 0.3.0 | `CHGNet.load()` (0.3.0 is the default checkpoint); `CHGNetCalculator()` | MPtrj (with magnetic moments) | PBE / PBE+U | LBNL modified BSD license (LICENSE file: "Copyright (c) 2023, The Regents of the University of California"; MBD lists BSD-3-Clause) | yes (ships in the pip package) | MBD: F1 0.613, kappa_SRME 1.717, RMSD-AUC 0.616. Softening scale 0.859 and force MAE 0.190 eV/Å on high-energy states (Deng 2025, p.5). MLIP Arena: did not finish 1 ns H2 combustion (molecules condensed into droplets, slowing MD) (p.21) | verified-full-text; model-card | 10.48550/arXiv.2302.14231 (Nat Mach Intell version 10.1038/s42256-023-00716-3, not read) |
| GRACE (GRACE-1L-OAM, GRACE-2L-OAM, GRACE-2L-OMAT, -OMAT-large/medium, 3L, SMAX) | `from tensorpotential.calculator.foundation_models import grace_fm`; `grace_fm("GRACE-2L-OMAT")` (or `"GRACE-1L-OAM"`, `"GRACE-2L-OAM"`); LAMMPS `grace` / Kokkos pair styles; `grace-runtime` package without TensorFlow | OMAT models: OMat24; OAM models: OMat24 then fine-tuned on sAlex + MPtrj; one checkpoint fine-tuned to MatPES r2SCAN | PBE / PBE+U (r2SCAN for the `-ft-matpes-r2scan` checkpoint) | ASL for code and checkpoints (grace-tensorpotential LICENSE.md; HF card `license_name: academic-software-license`). LICENSE.md: "ASL is not an open-source licence because it does not allow commercial use" | yes (HF `AMS-ICAMS-RUB/grace-foundation-models`, `gated: false`) | MBD: GRACE-2L-OAM F1 0.886, kappa_SRME 0.294, RMSD-AUC 0.769; 1L-OAM F1 0.829, kappa_SRME 0.517; 2L-OAM-L F1 0.888, kappa_SRME 0.169; RMSD 0.067 Å for 2L-OAM (UMA Table 4). Cleavage: median APE 6.9% (OMat24-trained) vs 13.6% (MPtrj-trained); GRACE-2L-OAM 8.3% MAPE at 8 ms per structure (Mehdizadeh, sec. 3.3-3.4). Defects in metals: GRACE-2L-OAM best for energies on the Nb-g and MoNbTaW-H sets (Shuang 2025, sec. 3). Fine-tuning results in section (b) | verified-full-text; model-card | 10.1038/s41524-026-01979-1 (arXiv 2508.17936); original GRACE 10.1103/PhysRevX.14.021036 |
| PET-MAD (1.0) and PET-MAD-1.6; PET-OAM-XL | `UPETCalculator(model="pet-mad-s", version="1.6.0", device="cuda")` (package `upet`; the old `pet-mad` repo is a "historical archive") | MAD dataset (about 100k structures, not counted here); PET-MAD-1.6 adds catalytic surfaces ("better accuracy for surface reactions and adsorption energies", upet README) and covers 102 elements; PET-OAM-XL: OMat24 + sAlex + MPtrj | PET-MAD 1.0: PBEsol, non-magnetic (PET-MAD paper p.11); PET-MAD-1.6: r2SCAN | BSD-3-Clause (upet LICENSE; HF `lab-cosmo/upet` card `bsd-3-clause`) | yes (HF `gated: false`) | PET-OAM-XL MBD: F1 0.930, kappa_SRME 0.119, RMSD-AUC 0.826 (best of the models listed here). PET-MAD speed: faster and more memory-efficient than MACE-MP-0 (M), MatterSim-1M and SevenNet-0 on water, diamond and Al in LAMMPS (Kokkos where available) or ASE on one H100 (Fig. 3, p.6; figure only). upet docs (`docs/src/models.rst`): PET-MAD-1.6 is trained "OMat → MAD-1.6" and covers "materials, surfaces & molecules (102 elements)" at r2SCAN. Note PET-MAD 1.0 is non-magnetic PBEsol, a poor match for ferromagnetic Fe at PBE. MAD-1.6 is also the training set of fairchem's `uma-s-1p2p1-ft-r2scan`, which fairchem says "is not spin-polarized", so PET-MAD-1.6 is probably non-magnetic too (inference, not verified). Whether MAD-1.6's surfaces include Fe or C/H adsorbates was not checked | verified-full-text (PET-MAD paper); model-card | 10.1038/s41467-025-65662-7; PET-MAD-1.6 10.48550/arXiv.2603.02089 |
| DPA-3.1-3M (OpenLAM); also DPA-3.2-5M, DPA-3.3-1M | `DeepPot("DPA-3.1-3M")` or `dp pretrained download DPA-3.1-3M`; choose a branch (`model-branch`/head) such as `OC20M`, `Omat24`, `Domains_Alloy` and freeze it (HF card) | OpenLAM multi-task set; heads include `OC20M`, `OC22`, `Omat24`, `MP_traj_v024_alldata_mixu`, `Domains_Alloy`, `Domains_Transition1x`, `ODAC23`, `SPICE2`, `Organic_Reactions`, `Alex2D` | per head (each head keeps its source's DFT level; OC20M is RPBE as in OC20) | Weights: CC-BY-4.0 (HF card `license: cc-by-4.0`); code LGPL-3.0 (deepmd-kit LICENSE). MBD YAML lists LGPL-3.0 for both | yes (HF `gated: false`; ModelScope mirror) | MBD: DPA-3.1-3M-FT (fine-tuned on MPtrj + sAlex) F1 0.890, kappa_SRME 0.470, RMSD-AUC 0.747; DPA3-v2-OpenLAM F1 0.890, kappa_SRME 0.688. Cu/Al2O3: DPA3-OMAT gives smaller Cu MSD than the DP reference; force RMSE Cu 0.050 eV/Å (Xu, Table 3) | model-card; verified-full-text (Xu) | 10.1038/s41524-026-02146-2 (arXiv 2506.01686; not read) |
| Nequix (nequix-mp-1, -mp-1-pft, -omat-1, -oam-1, -oam-1-pft) | `NequixCalculator("nequix-mp-1", backend="jax")` (or `backend="torch"`; `use_kernel=True` uses OpenEquivariance) | mp-1: MPtrj; omat-1: OMat24; oam-1: OMat24 + sAlex + MPtrj; pft: plus MDR phonons | PBE / PBE+U | Code MIT (LICENSE). Weights CC-BY-4.0 according to the MBD YAML only; the README states no weight license | yes (figshare) | MBD (mp-1): F1 0.754, kappa_SRME 0.446, RMSD-AUC 0.683; 700K parameters, trained in 100 A100 GPU-hours; "about 100x faster than eSEN" in ASE on diamond (paper sec. 3.3, Fig. 3; figure only) | verified-full-text; model-card | 10.48550/arXiv.2508.16067 |

**What this means for Fe-C-H surface chemistry.** OC20 is the only large public set in these models that
has adsorbates on metal and intermetallic slabs ("adsorbates (nitrogen, carbon, and oxygen chemistries)",
OC20 abstract, arXiv 2010.09990; `abstract-only`). The models that carry it are UMA (`task_name="oc20"`,
RPBE), SevenNet-Omni (`modal="oc20"`, RPBE), MACE-MH-1 (`head="oc20_usemppbe"`) and DPA-3.1-3M
(`OC20M` head). PET-MAD-1.6 adds "catalytic surfaces" at r2SCAN (upet docs; content and magnetism not
checked). The models trained on MPtrj, OMat24 and sAlex (MACE-MP-0/MPA-0/OMAT-0, ORB v3, GRACE, eSEN-OAM, Nequix,
CHGNet) were trained on bulk crystal data only. ORB's MODELS.md says omat and mpa "consist of small bulk crystal
structures". MatterSim's proprietary data are described as bulk across temperatures and pressures. OMat24's
rattled and high-temperature non-equilibrium structures help surface energies a lot (cleavage benchmark below).
But none of these sets contains gas-phase C2H4/H2 dissociation or adsorbates on Fe. The OC20 heads are RPBE without dispersion, while the omat heads
are PBE(+U). Energies from different heads cannot be mixed in one simulation, so a choice of head is a choice
of functional. The CatBench leaderboard data (section b) back this up for CHx and H on bimetallic alloy
surfaces. UMA oc20 heads, SevenNet-Omni, MACE-MH-1 and eSEN-30M-OAM are at about 0.1-0.2 eV per adsorbate.
Bulk-only MACE-MPA-0, GRACE-2L-OAM, MatterSim and CHGNet are at 0.35-0.87 eV for CH2/CH3. Nothing read in
this survey benchmarks any foundation model on C or H in bulk or nanoparticle Fe specifically.
One more caveat from the SevenNet-Omni paper (p.13): MPtrj and OMat24 use PBE+U whenever a
partially filled 3d metal coexists with O, which made O-containing adsorbates on Co and Ni fail in most
models. Fe is treated the same way in Materials Project settings (MP documentation; not re-checked in this
session), so Fe/Al2O3 interfaces simulated with an omat/MPtrj head may mix +U and non-+U physics. Test this
before trusting interface energetics.

### 3.2 Notes

#### PES softening (Deng et al. 2025)

- Citation verified: Deng, Choi, Zhong, Riebesell, Anand, Li, Jun, Persson, Ceder, "Systematic softening in
  universal machine learning interatomic potentials", npj Comput. Mater. 11, 9 (2025),
  doi 10.1038/s41524-024-01500-6 (OpenAlex metadata; OA PDF read). The arXiv v1 (2405.07105) was titled
  "Overcoming systematic softening in universal machine learning interatomic potentials by fine-tuning".
  `verified-full-text`.
- What was tested: M3GNet, CHGNet and MACE-MP-0 (2023-12-03 medium, 4.69M parameters). All three
  systematically underpredict energies and forces on 147 surfaces (29 chemical systems), 134 point defects
  (32 systems), Ca(x)Mg(2-x)O2 solid-solution energetics, phonons (PhononDB) and 470 Mg-ion migration paths.
  On 1000 WBM compounds × 10 high-energy states sampled by 1000 K MD, more than 90% of compounds have a
  softening scale (slope of MLIP vs DFT forces) below 1 for all three models. Force MAE
  0.220 / 0.190 / 0.176 eV/Å falls to 0.184 / 0.162 / 0.155 eV/Å if the slope is corrected to 1
  (M3GNet / CHGNet / MACE). Cause: pre-training data biased toward near-equilibrium structures.
- The single-structure claim, exactly: the authors fine-tuned only an added scalar linear layer of CHGNet on
  *one* high-energy configuration (from an AIMD trajectory of Li6Zn2In2(IO3)16, mp-973966). In the paper's
  words, "only one single label (1 force component) is needed for the training". The softening scale
  improved from 0.859 to 0.965 and the force MAE from 0.190 to 0.166 eV/Å (published p.5; Fig. 6 caption
  p.6). Full fine-tuning of all parameters on 10 structures (9 used for gradients) reduced the MAE further to
  0.125 eV/Å (p.5, Methods p.7). A linear correction gives about 15% error reduction on average (p.5). The
  arXiv v1 named a different single structure (Li2B3PO8, mp-1020015); cite the published version.
- Relevance: surface energies, vacancy/interstitial energies and migration barriers are exactly the
  quantities softening biases low. Fe-C dissolution and diffusion barriers from an MPtrj-only model should be
  expected to be underestimated until the model is fine-tuned with some high-energy Fe-C-H DFT data.

#### Fine-tuning results (how many structures, what improved)

- MACE-MP-0 paper (arXiv 2401.00096, `verified-full-text`): five single-point DFT calculations per reaction
  profile were enough to make MACE-MP-0b3 NEBs (CO oxidation on Cu; CH2O2 to CH2+O on In2O3) agree with DFT
  (p.8). For the applications in Fig. 4, "approximately 100 new configurations" per application with the new
  *multi-head replay fine-tuning* (part of the original training data stays in the loss to prevent
  catastrophic forgetting; Appendix C.2, p.137). Force errors decreased in every case. In almost all cases,
  models trained from scratch on the same small sets were significantly worse (sec. 3, p.11).
- Frozen transfer learning (Radova, Stark, Allen, Maurer, Bartók, npj Comput. Mater. 2025,
  doi 10.1038/s41524-025-01727-x; arXiv 2502.15582 v3 read, `verified-full-text`). This is the closest
  analog to H2 on Fe. For H2 dissociative adsorption on Cu (SRP functional: 52% PBE, 48% RPBE), zero-shot
  MACE-MP did not reproduce the CI-NEB minimum-energy paths on any Cu surface and showed spurious minima
  (p.4). A MACE-MP "small" model with frozen lower layers (MACE-MP-f4) fine-tuned on 10-20% of the Cu-H
  database matched a from-scratch MACE trained on all 3,376 configurations (664 configurations at 20%, p.3),
  with better H forces and sticking probabilities close to experiment (p.4-5). Foundation-model size (small,
  medium, large) made little difference after fine-tuning (p.3). Cost: about 6.5x slower than the from-scratch
  model on a CPU core (390.5 vs 60 ms per geometry, p.5). They then distilled it to an ACE surrogate.
- GRACE paper (npj Comput. Mater. 12, 114 (2026); arXiv 2508.17936, `verified-full-text`, p.7-8):
  - Al-Li (3,000 structures; training subsets of 5-75%): fine-tuned 2L-OMAT beat models trained from scratch,
    especially at small data fractions.
  - H2 combustion (H2COMB, wB97X-V, 19 reaction channels): zero-shot GRACE-2L-OAM force MAE is 740.5 meV/Å.
    Naive fine-tuning reached 37 meV/Å but forgot everything else (H/O force error on sAlex rose to 339×10³
    meV/Å). Frozen-weight fine-tuning reached 55 / 47 meV/Å while non-H/O sAlex errors rose only from 25 to
    31 / 35 meV/Å.
  - Lesson for us: a reactive C/H fine-tune must use replay or frozen layers, or the Fe and C bulk physics
    degrades.
- UMA: no published small-data fine-tuning study was read this session. fairchem's own fine-tunes are large:
  - `uma-s-1p2p1-ft-d4rev` used "approximately 4 million structures from the OMol25 dataset" relabeled at
    wB97M-D4rev.
  - `uma-s-1p2p1-ft-r2scan` used MAD-1.6.
  - The docs warn that the base UMA-S-1.2.1 is often more accurate at its own levels of theory
    (`docs/core/uma.md`, `model-card`).

#### Adsorption and barrier benchmarks

- CatBench (Moon, Jeon, Choung, Han, Cell Rep. Phys. Sci. 6, 102968 (2025),
  doi 10.1016/j.xcrp.2025.102968):
  - Abstract (via OpenAlex): benchmarks universal MLIPs on small- and large-molecule adsorption energies.
  - Package README: datasets include MamunHighT2019 (45,130 small-molecule adsorptions on 2,035 bimetallic
    alloys) and FG_dataset (2,651 C1-C10 organics on transition metals), with an anomaly-detection step; a
    Zenodo record says 13 MLIPs were benchmarked.
  - The publisher page returned HTTP 403, so the paper's own numbers were **not read** (`abstract-only`).
  - The live leaderboard data are public JSON (catbench.org `data/datasets/<id>.json`, plain fetch,
    `last_updated` 2026-12-07; `model-card`).
  - MamunHighT2019: 45,130 adsorptions on bimetallic alloy surfaces, adsorbates C, CH, CH2, CH3, H, N, NH, O, OH,
    S, SH, H2O. FG: 2,651 C1-C10 organics on transition metals.
  - "normal %" = share of reactions without an anomaly (failed reproduction, unphysical relaxation, energy
    anomaly). "MAE normal" is over those reactions. "shifted" removes each adsorbate's median signed error
    against the gas reference (catbench README).
  - The DFT functional of the reference datasets was **not checked**, so part of every MAE may be a functional
    offset (RPBE/PBE models vs. the reference).
  - Per-step times are relaxation steps on unknown hardware.

| model (CatBench name) | Mamun normal % | Mamun MAE normal (eV) | Mamun shifted MAE (eV) | Mamun MAE normal C / CH / CH2 / CH3 / H (eV) | Mamun ms/step | FG normal % | FG MAE normal (eV) | FG shifted MAE (eV) |
|---|---|---|---|---|---|---|---|---|
| UMA-s-1p1-OC20 | 87.1 | 0.203 | 0.149 | 0.16 / 0.17 / 0.15 / 0.16 / 0.08 | 49.9 | 80.0 | 0.122 | 0.079 |
| UMA-s-1p1-OMAT | 79.6 | 0.294 | 0.188 | 0.18 / 0.14 / 0.14 / 0.20 / 0.24 | 49.6 | 73.0 | 0.970 | 0.379 |
| UMA-m-1p1-OC20 | 88.0 | 0.224 | 0.157 | 0.16 / 0.17 / 0.15 / 0.17 / 0.07 | 114.1 | 81.9 | 0.125 | 0.081 |
| UMA-m-1p1-OMAT | 83.5 | 0.359 | 0.183 | 0.17 / 0.16 / 0.28 / 0.36 / 0.38 | 114.3 | 85.6 | 0.612 | 0.253 |
| UMA-s-1p2p1-OC20 | 87.0 | 0.189 | 0.142 | 0.16 / 0.16 / 0.15 / 0.17 / 0.08 | 55.0 | n/a | n/a | n/a |
| MACE-MH-1-OC20 | 87.5 | 0.263 | 0.193 | 0.20 / 0.23 / 0.17 / 0.13 / 0.12 | 24.9 | n/a | n/a | n/a |
| MACE-MH-1-OMAT | 84.2 | 0.203 | 0.160 | 0.22 / 0.15 / 0.14 / 0.11 / 0.17 | 25.3 | 82.2 | 0.258 | 0.141 |
| SevenNet-Omni | 83.8 | 0.190 | 0.143 | 0.20 / 0.13 / 0.12 / 0.10 / 0.17 | 25.1 | 84.2 | 0.314 | 0.087 |
| eSEN-30M-OAM | 80.4 | 0.188 | 0.144 | 0.22 / 0.11 / 0.12 / 0.09 / 0.18 | 79.9 | 86.0 | 0.356 | 0.077 |
| DPA-3.1-3M-FT | 82.7 | 0.239 | 0.181 | 0.29 / 0.18 / 0.19 / 0.17 / 0.22 | 80.4 | 83.4 | 0.644 | 0.178 |
| ORB-v3 | 81.1 | 0.267 | 0.218 | 0.26 / 0.25 / 0.30 / 0.25 / 0.21 | 10.6 | 79.2 | 0.512 | 0.373 |
| SevenNet-MF-OMPA | 82.6 | 0.288 | 0.153 | 0.32 / 0.14 / 0.27 / 0.52 / 0.38 | 25.0 | 76.7 | 0.626 | 0.190 |
| GRACE-2L-OAM | 81.9 | 0.302 | 0.201 | 0.36 / 0.52 / 0.59 / 0.56 / 0.19 | 5.8 | 71.0 | 0.687 | 0.195 |
| MACE-MPA-0 | 79.8 | 0.362 | 0.265 | 0.35 / 0.68 / 0.76 / 0.67 / 0.25 | 19.2 | 56.2 | 0.842 | 0.396 |
| MatterSim-v1-5M | 77.7 | 0.399 | 0.310 | 0.44 / 0.23 / 0.35 / 0.36 / 0.42 | 21.7 | 43.8 | 0.639 | 0.319 |
| CHGNet-v0.3.0 | 77.2 | 0.512 | 0.362 | 0.46 / 0.52 / 0.85 / 0.78 / 0.36 | 23.6 | 37.0 | 0.765 | 0.407 |
| Nequix-MP-1 | 76.5 | 0.517 | 0.387 | 0.42 / 0.63 / 0.86 / 0.87 / 0.36 | 21.9 | 43.7 | 0.996 | 0.454 |
| PET-OAM-XL | 79.4 | 0.664 | 0.169 | 1.06 / 0.53 / 0.12 / 0.41 / 0.60 | 35.2 | 85.8 | 0.546 | 0.148 |

  Reading: the OC20-trained heads (UMA oc20) and the multi-task models (SevenNet-Omni, MACE-MH-1, eSEN-30M-OAM)
  are best for CHx and H on alloy surfaces. For C, CH, CH2, CH3 and H they reach about 0.1-0.2 eV, and UMA oc20
  gets H to 0.07-0.08 eV. Bulk-only models (MACE-MPA-0, GRACE-2L-OAM, MatterSim, CHGNet, Nequix) have CH2/CH3
  errors of 0.35-0.87 eV. On FG (larger organics), the UMA omat heads are much worse than the UMA oc20 heads
  (0.61-0.97 vs 0.12 eV). Fe-containing surfaces were not isolated (only dataset-level aggregates were read).
- UMA paper (`verified-full-text`): OC20 S2EF adsorption MAE about 80% lower than eqV2-OC20/GemNet-OC20
  (Table 2, p.6). AdsorbML success rate 72.25% for UMA-M-1.1 vs 60.80% for eqV2-OC20 (Table 4, p.10).
- MACE-MH-1 card (`model-card`, self-reported): OC20 adsorption MAE 0.138 eV (MH-1-OMAT-D3), 0.159 (ORB-v3-D3),
  0.172 (UMA-S-1.1-OMAT-D3).
- Cleavage energies (Mehdizadeh and Schindler, arXiv 2508.21663 v1, `verified-full-text`). 19 uMLIPs on
  36,718 slabs of elemental, binary and ternary metallic compounds:
  - OMat24-trained models reach MAPE below 6% and pick the right most-stable termination in 87% of cases
    (abstract).
  - Median APE: UMA-m-1p1-OMAT24 2.85% (lowest of the eight models in their Fig. 2), MACE-OMAT 6.1% vs MACE-MP
    24.6%, GRACE 6.9% (OMat24) vs 13.6% (MPtrj).
  - EquiformerV2-OC20 fails: 62.7% median APE and R² = -2.562. The authors hypothesize this is because "the
    OC20 dataset contains only surface-adsorbate configurations without any bulk structures" (sec. 3.3).
  - Implication: an OC20-only model cannot be trusted for the Fe nanoparticle interior. A multi-task model
    with both omat and oc20 data, or an OMat24 model fine-tuned on Fe-C-H surface data, is the safer base.
- Reaction barriers:
  - NEB barrier comparisons read this session: the MACE-MP-0 examples, the H2/Cu frozen-TL study, Deng's Mg-ion
    barriers, and the SevenNet-Omni paper's CO2RR NEBs. In the last, forward and backward barriers differed from
    DFT by 0.1-0.2 eV for all models except 7net-Omni and eSEN[oam] (arXiv 2510.11241, p.13).
  - No C2H4 or H2 dissociation barrier benchmark on Fe or Fe3C for any foundation model turned up in the logged
    searches. The search was limited, so this does not prove none exists.

#### Defect and diffusion benchmarks in metals

- Shuang, Wei, Liu, Gao, Dey, "Universal machine learning interatomic potentials poised to supplant DFT in
  modeling general defects in metals and random alloys", Mach. Learn.: Sci. Technol. (2025),
  doi 10.1088/2632-2153/adea2d (arXiv 2502.03578, `verified-full-text`):
  - Sets: grain boundaries and general defects in W, Mo, Nb, Ta and their alloys, HEAs, MoNbTaW with a single
    H atom near a screw dislocation, and solute-defect sets.
  - eqV2-OMat models were best for most sets, with energy RMSE at or below 5 meV/atom and force RMSE at or
    below 70 meV/Å on the best-predicted sets. GRACE-2L-OAM and eqV2-omat were best for some sets
    (sec. 3, Table 2).
  - Fe appears only in the GB-56 set (simple grain boundaries for 56 elements). There Fe, K, Ni and W had
    "slightly higher energy RMSE values". The authors conclude that "for magnetic systems such as Fe, Cr, and
    CrCoNi, our results indicate relatively low accuracy" and that "current uMLIPs still struggle with
    surface-dominated systems" (arXiv v1 p.9 and p.24).
  - The MoNbTaW-H set covers "the diffusion of a single atomic hydrogen around a screw dislocation core"
    (p.6). No Fe-C or Fe-H sets.
- MLIP Arena NEB vacancy migration in FCC/HCP elemental solids (p.8) is qualitative; see below.
- Supported nanoparticles (Xu, Patra, Pathak, Shetty, Hohl, Car, arXiv 2512.05221 v2, `verified-full-text`):
  Cu1-21 and Cu13 on Al2O3, the closest analog to Fe on Al2O3.
  - MACE-OMAT reproduced binding energies about as well as a domain-specific DP model.
  - MatterSim-1M found more stable configurations in some sizes.
  - MD at 800 K was qualitatively right at roughly 100x the cost of the DP model (abstract; p.13).
- No benchmark of foundation-model carbon or hydrogen interstitial diffusion barriers in Fe was found (search
  log in queries.md).

#### MLIP Arena (Chiang et al., NeurIPS 2025 Datasets and Benchmarks; arXiv 2509.20630 v2, `verified-full-text`)

- Models: MACE-MP(M), MACE-MPA, CHGNet, M3GNet, MatterSim, ORB, ORBv2, SevenNet, eSEN, EquiformerV2(OC20) and
  eSCN(OC20). UMA, ORB v3, GRACE and PET-MAD are not in the paper's figures.
- Stability (p.5-6, Fig. 3):
  - Tests: NVT ramps from 300 to 3000 K over 10 ps on random-mixture structures, and NPT ramps from 0 to
    500 GPa; steps/s on one A100 with cuEquivariance disabled.
  - ORBv2 was the fastest, but without a short-range repulsion it could not sustain 500 GPa.
  - MatterSim was "significantly more stable and performant" than M3GNet despite sharing its architecture.
- Reactivity (p.6, App. A.7, p.21-22): H2 combustion test with 128 H2 + 64 O2, a 1 ns anneal (0.5 fs steps)
  from 300 to 3000 K and back.
  - CHGNet, EquiformerV2(OC20), eSCN(OC20) and M3GNet did not finish.
  - ORB/ORBv2 did not react and gave a positive reaction enthalpy.
  - Only MACE-MP(M) and EquiformerV2(OC20) ignited in the experimental flame-temperature window.
  - Direct-force models drifted more than 10² Å in center of mass.
  - "the model reactivity is uncorrelated with the prediction accuracy on bulk crystals" (p.6).
- NEB (p.8): MACE-MP(M), MatterSim and ORBv2 relaxed vacancy-migration NEBs more robustly than M3GNet, CHGNet
  and SevenNet.
- Diatomics: homonuclear curves are part of the suite (sec. 2.1); per-element results were not extracted.
- Matbench Discovery now also scores diatomic curves (task "Predict potential energy curves for diatomic
  molecules"; MBD YAML `metrics.diatomics`; units and the exact dimer set were not checked).
  - `pbe_well_depth_error`, low to high: eSEN-30M-OAM 0.371, ORB v3 0.398, SevenNet-Omni-i12 0.481, DPA-3.1-3M-FT
    0.497, MACE-MPA-0 0.645, MACE-MP-0 0.824, eqV2-M 1.091, MatterSim-5M 1.217, GRACE-2L-OAM-L 1.579, PET-OAM-XL
    2.629, GRACE-2L-OAM 3.262, SevenNet-l3i5 6.607, CHGNet 15.38.
  - `force_jump` (discontinuity), low to high: MACE-MPA-0 2.42, MatterSim 2.41, PET-OAM-XL 2.46, GRACE-2L-OAM 3.11,
    ORB v3 25.5, eSEN 38.0, SevenNet-l3i5 192.5, CHGNet 205.5, DPA-3.1-3M-FT 269.7.
  - These are crude bond-breaking indicators only (`model-card`).
- UMA-S-1.2 was released with diatomic data added to training. Diatomic MAE (OMat task) fell from 128.6 to
  37.8 meV in energy and from 279.6 to 52.5 meV/Å in force (UMA paper, Table 26 and Fig. 9, p.34,
  `verified-full-text`). The same appendix notes leftover artifacts in the OMol task, such as a small spurious
  barrier in N-N dissociation near 1.8-1.9 Å and wrong asymptotics beyond about 5.5 Å.
- Takeaway for us: leaderboard rank does not predict bond-breaking behavior. Any candidate must be tested on
  our own reactive cases: C2H4 and H2 on Fe, a C-saturated Fe nanoparticle at 1000-1200 K, and C2 and H2
  dimer curves.

### 3.3 Additions from the parent survey (fast universal models, growth applications)

| Item | DOI | Finding relevant to us | Tag |
|---|---|---|---|
| NEP89 (Liang et al. 2026) | 10.1038/s43588-026-01009-6 | A universal NEP (GPUMD) covering 89 elements, with a reactive C-H data set in training; claims at least three orders of magnitude more speed than other foundation models (see 4.1). Fe-C-H surface chemistry is not among its published tests; a cheap first fine-tuning target if speed rules | verified-full-text (pp. 1 to 4) |
| Foundation models applied to CNT or graphene growth | - | none found (web search 05:18 UTC and the 129 forward citations of Hedman 2024) | search result |

The cost ratio Xu et al. measured (foundation model about 100 times a DeePMD model at equal size; section 3.2) is
the main reason to use a foundation model as a sampler, labeler-of-candidates or fine-tuning start, and
a distilled small model (DeePMD, NEP, small MACE) for microsecond production runs.

## 4. GPU throughput (question 4)

### 4.1 Foundation models and DeePMD (helper survey)

DeePMD-kit at small system sizes and NEP/GPUMD are in 4.2; the DeePMD rows here are a cross-check.

Conversion: atom-steps/s = atoms × steps/s = 10⁶ / (µs per atom per step). For sizing:
ns/day = (atom-steps/s ÷ N_atoms) × 86,400 × timestep[fs] × 10⁻⁶.
Example: 2×10⁴ atom-steps/s on a 2,000-atom Fe-C nanoparticle system at 1 fs gives about 0.86 ns/day.

| model | system (atoms, element) | GPU | precision | throughput as reported | converted to atom-steps/s | source (DOI/URL, page/section) | tag |
|---|---|---|---|---|---|---|---|
| UMA-S (uma-s-1) | periodic test system, about 50 neighbors within 6 Å; 100 / 1k / 10k / 50k / 100k atoms | H100 80GB | FP32 (TF32-high), torch.compile, excluding graph generation | 44 / 16 / 1.6 / 0.2 / 0.1 steps/s (1k atoms = "1.4 ns-per-day") | 4.4e3 / 1.6e4 / 1.6e4 / 1e4 / 1e4 | 10.48550/arXiv.2506.23971, Table 3 p.8 | verified-full-text |
| UMA-S-1.2 | same | H100 | same | 53 / 24 / 1.3 / 0.2 / 0.1 steps/s | 5.3e3 / 2.4e4 / 1.3e4 / 1e4 / 1e4 | same, Table 3 p.8 | verified-full-text |
| UMA-M | same; 100 / 1k / 10k | H100 | same | 21 / 3 / 0.2 steps/s; OOM at 50k | 2.1e3 / 3e3 / 2e3 | same | verified-full-text |
| eSEN-30M-OAM | same; 100 / 1k | H100 | same | 8 / 1.7 steps/s; OOM at 10k | 8e2 / 1.7e3 | same | verified-full-text |
| ORB v3 conservative-inf-omat | same; 100 / 1k / 10k | H100 | same | 77 / 30 / 3.7 steps/s; OOM at 50k | 7.7e3 / 3e4 / 3.7e4 | same | verified-full-text |
| MACE-MPA-0 | same; 100 / 1k / 10k | H100 | same | 38 / 24 / 2.9 steps/s; OOM at 50k | 3.8e3 / 2.4e4 / 2.9e4 | same | verified-full-text |
| UMA Nitro (uma-s-1p2p1, default mode since Oct 2026) | 1,000 atoms, ASE MD; 150 atoms raw inference | H200 | TF32 matmuls on Hopper | about 6 ns/day for 1,000 atoms and about 33 ns/day for 150 atoms (README wording paraphrased) | about 6.9e4 at 1k atoms (assuming the 1 fs timestep used in the README's speed plot) | fairchem README "Latest news, October 2026"; `docs/core/common_tasks/ase_calculator.md` | model-card |
| ORB v3 conservative-inf (omat or mpa) | dense periodic system, 1,000 atoms | H200 | not stated in table (default float32-high) | 28.1 forward passes/s, excluding graph construction | 2.8e4 | 10.48550/arXiv.2504.06231, Table 1 p.6, Fig. 1 caption p.2 | verified-full-text |
| ORB v3 direct-20 / direct-inf / conservative-20 | same | H200 | same | 216.5 / 125.0 / 41.2 steps/s | 2.2e5 / 1.25e5 / 4.1e4 | same | verified-full-text |
| MACE-MPA-0 (cuEq 0.1.0) / MatterSim v1 5M / SevenNet-MF-ompa / ORB v2 | same | H200 | same | 21.2 / 18.8 / 3.5 / 88.3 steps/s | 2.1e4 / 1.9e4 / 3.5e3 / 8.8e4 | same, Table 1 p.6 and Fig. 2 caption p.5 | verified-full-text |
| GRACE-1L / GRACE-2L / GRACE-2L-L | W BCC supercell, 512 / 1k / 2k atoms, ASE, 10 MD steps | **L40S (40 GB)** | GRACE in FP64 (text) | 82/70/68; 101/92/90; 142/133/140 µs/atom/step | 1L: 1.2e4 / 1.4e4 / 1.5e4; 2L: 9.9e3 / 1.1e4 / 1.1e4 | 10.1038/s41524-026-01979-1 (arXiv 2508.17936), Table II p.7 | verified-full-text |
| ORB v3 fp32 / ORB v3 fp64 | same | **L40S** | FP32 / FP64 | 142/129/125; 2451/2407/2381 µs/atom/step | fp32: 7.0e3 / 7.8e3 / 8.0e3; fp64: about 4.1e2 | same, Table II p.7 | verified-full-text |
| MatterSim / MACE-OMAT-0 (cuEq) | same | **L40S** | not stated | 149/124/151; 177/153/140 µs/atom/step | MatterSim 6.7e3 / 8.1e3 / 6.6e3; MACE-OMAT-0 5.6e3 / 6.5e3 / 7.1e3 | same | verified-full-text |
| SevenNet-MF-OMPA / eSEN-30M-OMat | same | **L40S** | not stated | 1283 / 1289 / OOM (2k); 2120 / OOM / OOM µs/atom/step | 7.8e2 / 7.8e2; 4.7e2 (512 atoms) | same | verified-full-text |
| same models | same, 512 / 1k / 2k | A100 80GB | as above | GRACE-1L 54/51/48; 2L 68/64/62; ORBv3 fp32 208/197/195; MatterSim 288/198/163; MACE-OMAT-0 cuEq 288/202/129; SevenNet-MF-OMPA 700/651/633; eSEN 1937/1897/OOM µs/atom/step | e.g. GRACE-1L 2.1e4, MACE-OMAT-0 7.8e3 at 2k atoms | same | verified-full-text |
| same models | same, 512 / 1k / 2k | H200 | as above | GRACE-1L 53/44/42; 2L 59/50/49; ORBv3 fp32 114/97/89; MatterSim 244/145/92; MACE-OMAT-0 cuEq 296/162/99; SevenNet-MF-OMPA 380/357/334; eSEN 834/779/753 µs/atom/step | e.g. ORBv3 fp32 1.1e4, MACE-OMAT-0 1.0e4 at 2k atoms | same | verified-full-text |
| GRACE 1L / 2L foundation models | Al, FLiBe, H2O and C; LAMMPS | A100 80GB | not stated | 1L 10-28 µs/atom/step; 2L 27-120 µs/atom/step; GRACE-2L-L about 124 µs/atom/step with up to 20,000 C atoms; memory 20k-55k atoms (2L), 78k-215k (1L) | 1L 3.6e4-1e5; 2L 8.3e3-3.7e4; 2L-L carbon 8.1e3 | same, Fig. 7 and text p.6 | verified-full-text |
| DeePMD se_e2_a (proxy for DeepCNT-22) | Cu, LAMMPS, "as many atoms as possible", rc 6 Å | A100 | FP64 / FP32 / FP64 compressed / FP32 compressed | 4.41 / 2.65 / 1.36 / 1.15 µs/step/atom | 2.3e5 / 3.8e5 / 7.4e5 / 8.7e5 | DeePMD-kit v2, J. Chem. Phys. 159, 054801 (2023), 10.1063/5.0155600 (arXiv 2304.09409), Table III p.34 | verified-full-text |
| DeePMD se_e2_a | water, same | A100 | same | 4.37 / 3.01 / 1.56 / 1.42 µs/step/atom | 2.3e5 / 3.3e5 / 6.4e5 / 7.0e5 | same | verified-full-text |
| DPA-1 (L=0) compressed (TF) / DPA-2 (PyTorch) | water, 12,288 atoms (DPA-1 also 98,304), LAMMPS | H100 80GB | FP32 | DPA-1c 12.11 ms/step (12,288), 102.68 ms/step (98,304); DPA-2 479.85 ms/step | DPA-1c 1.0e6 / 9.6e5; DPA-2 2.6e4 | DeePMD-kit v3, 10.48550/arXiv.2502.19161, Table S1 (SI p.S-2) | verified-full-text |
| DeepCNT-22 (DeePMD se_e2_a, Fe-C) | (6,5) SWCNT on Fe55, LAMMPS `deepmd` pair style, nsq neighbor list, 5.0 Å cutoff, 2.0 fs step, 0.852 µs run | not reported | not reported | **no throughput or hardware given** in the paper's methods | not available; the se_e2_a rows above are the nearest documented proxy, with the 5 Å cutoff likely making it faster than the 6 Å benchmarks | 10.1038/s41467-024-47999-7, Methods "Molecular dynamics" | verified-full-text (absence) |
| DP-UniAlCu vs DPA3-OMAT, MACE-OMAT, MACE-UniAlCu, MatterSim-1M | FCC Cu, 2,048 atoms, 100 ps, LAMMPS (MatterSim via ASE) | A100 80GB | not stated | DP "roughly two orders of magnitude faster" than DPA3-OMAT and MACE models, more than 10x faster than MatterSim-1M (absolute values only in Fig. 5d) | ratios only | 10.48550/arXiv.2512.05221, p.13 and Fig. 5d | verified-full-text |
| MACE with cuEquivariance | MACE-MP large | single GPU, type not given | not given | "up to a 5x speed-up in inference and training for large models"; enable with `mace_mp(..., enable_cueq=True)` | n/a | mace-docs `guide/cuda_acceleration.html` | model-card |
| SevenNet with FlashTP / cuEquivariance | not given | not given | not given | FlashTP up to about 4x speedup (docs wording paraphrased); FlashTP (LAMMPS torch) faster below about 10³ atoms, cuEquivariance (LAMMPS ML-IAP) faster above that | n/a | SevenNet docs `user_guide/accelerator.md` (cites sec. 2.7 of the SevenNet-Omni paper, not read) | model-card |
| PET-MAD vs MACE-MP-0 (M), MatterSim-1M, SevenNet-0, Orb-v2 | water, diamond, Al; about 10 to 10⁴ atoms; LAMMPS (Kokkos) or ASE | H100 | not stated | figure only: PET-MAD "faster and more memory efficient than all models" (conservative); non-conservative PET-MAD competitive with Orb-v2 | not extractable | 10.1038/s41467-025-65662-7 (arXiv 2503.14118), Fig. 3, p.6 | verified-full-text |
| Nequix vs eSEN and others | diamond cells, ASE, compiled kernels | not extracted | not stated | figure only: "about 100× faster than eSEN" | not extractable | 10.48550/arXiv.2508.16067, sec. 3.3 | verified-full-text |
| ORB-v2/GRACE, MACE, SevenNet-MF-OMPA, UMA-m-1p1, EqV2-MP-sAlex | single-point energies of slabs (not MD) | not checked | not stated | 6-8, 20-21, 84, 215 and 267 ms per structure | n/a | arXiv 2508.21663, sec. 3.4 | verified-full-text |
| SevenNet-Omni (cuEquivariance 0.7.0, LAMMPS ML-IAP) vs MACE (cuEq 0.7.0, LAMMPS) | diamond Si, 10,000 atoms, 1 fs step | H100 (94 GB) | not stated (ORB float32-high, UMA tf32 in the same test) | 7net-Omni about 0.36 ns/day at 10,000 atoms, "roughly half the speed of MACE, the fastest model in the present benchmark"; cuEq beats FlashTP above about 3,000 atoms; eSEN much slower and more memory-hungry; GRACE efficient at small sizes | 7net-Omni about 4.2e4; MACE about 8e4 (from "roughly half"; approximate) | 10.48550/arXiv.2510.11241, sec. 2.7, p.13-14, Fig. 5 | verified-full-text |
| MLIP Arena models | random-mixture structures, NVT 300-3000 K | A100 | not stated; cuEquivariance off for MACE | figure only: power-law steps/s vs N; ORBv2 fastest and best scaling | not extractable | 10.48550/arXiv.2509.20630, Fig. 3 p.5 | verified-full-text |

**Sizing notes.**

1. **L40S evidence.** The only direct L40S measurements found are GRACE Table II.
   - In that ASE test, ORB v3 (FP32) and MatterSim ran faster on L40S than on A100 at all three sizes, and MACE-OMAT-0
     (cuEq) did at 512 and 1k atoms. GRACE (run in FP64), SevenNet-MF-OMPA and eSEN were faster on A100.
   - ORB v3 in FP64 was 17x slower than its FP32 run on L40S (2451 vs 142 µs/atom/step at 512 atoms), while
     on A100 FP64 cost almost nothing extra (231 vs 208).
   - So production runs on L40S should use FP32/TF32 (`default_dtype="float32"` in MACE; `float32-high` in
     ORB; GRACE fp32 checkpoints, which the GRACE README now ships as default, "about half the memory and
     twice the speed").
   - DeePMD in FP64 is likely penalized the same way; its compressed FP32 path is the fast one.
2. **Order of magnitude.** Conservative foundation models give about 10⁴ to 10⁵ atom-steps/s on one high-end GPU
   in published benchmarks:
   - about 1.6-3.7×10⁴ for UMA-S, MACE-MPA-0 and ORB v3 conservative on H100 at 1k-10k atoms;
   - 0.6-1.5×10⁴ on L40S in ASE for GRACE, ORB v3, MatterSim and MACE-OMAT-0, but under 10³ for SevenNet-MF-OMPA and
     eSEN-30M;
   - about 7×10⁴ with UMA Nitro on H200;
   - in LAMMPS with cuEquivariance on H100 (10,000 Si atoms), about 4×10⁴ for 7net-Omni and about 8×10⁴ for
     MACE (SevenNet-Omni paper, sec. 2.7).
   A DeePMD se_e2_a model (the DeepCNT-22 architecture) in LAMMPS gives about 4-9×10⁵ atom-steps/s on an A100
   in FP32 (uncompressed to compressed), roughly 15-60x more depending on model, GPU and compression. Xu et al. measured a similar gap: DP about 100x faster than MACE-OMAT/DPA3-OMAT on
   2,048 Cu atoms.
   For a 2,000-atom Fe-C-H catalyst-plus-gas system at a 1 fs timestep:
   - a foundation model at 1.5×10⁴ atom-steps/s gives about 0.65 ns/day per GPU;
   - a DeePMD se_e2_a model at 5×10⁵ gives about 22 ns/day, or about 43 ns/day at DeepCNT-22's 2 fs step.
   DeepCNT-22's 0.85 µs growth runs are only practical with the second class. That favors the pattern
   foundation model, then fine-tune, then distill: use a fine-tuned foundation model to label or check, then
   train a fast DeePMD/ACE/GRACE-1L surrogate (as Radova et al. did with an ACE surrogate).
3. Memory: eSEN-30M-OMat ran out of memory at 1k atoms on the L40S in ASE, and SevenNet-MF-OMPA at 2k.
   UMA-S fits more than 100k atoms on 80 GB. GRACE-2L-L fits about 20,000 C atoms on 80 GB. GRACE's table labels the L40S "40Gb"; NVIDIA's product page lists 48 GB GDDR6 (checked by web search, see 4.2).

### 4.2 DeePMD at small system sizes, NEP, and the L40S (parent survey)

| Model / code | System | GPU | Precision | Throughput as reported | Converted | Source | Tag |
|---|---|---|---|---|---|---|---|
| DeepCNT-22 itself | Fe55 plus about 430 C by the end of the 0.85 us run (0.5 C per ns) | not reported | not reported | not reported (0.85 us growth plus 1 to 2 us runs were done) | - | 10.1038/s41467-024-47999-7, Methods and Acknowledgments | verified-full-text |
| DeePMD-kit v3, DPA-1 (L=0) (two-body embedding with type embedding, closest to DeepCNT-22's setup) | water, 768 / 1,536 atoms | H100 80 GB | FP32, TensorFlow backend; compressed in brackets | 2.31 (1.87) / 3.54 (2.41) ms per step | at 2 fs: about 75 (92) / 49 (72) ns/day | Zeng et al. 2025, 10.1021/acs.jctc.5c00340, Table S1 | verified-full-text (arXiv 2502.19161) |
| DeePMD-kit v3, DPA-2 (medium) (the FT2DP architecture) | water, 768 atoms | H100 80 GB | FP32, PyTorch / JAX | 46.4 / 22.3 ms per step | at 1 fs: about 1.9 / 3.9 ns/day | same, Table S1 | verified-full-text |
| NEP (GPUMD), Re-C growth model (Hedman 2026) | SWCNT growth on Re nanoparticles | **NVIDIA T4** | not stated | "up to 150 ns per day of simulated SWCNT growth, depending on system size" at 2 fs | about 870 steps/s | 10.1016/j.carbon.2026.122025 (arXiv 2512.24644 p. 2) | verified-full-text |
| NEP89 (universal NEP, 89 elements, GPUMD) | 20-element high-entropy alloy | RTX 4090 24 GB / H800 80 GB | GPUMD | up to 8 million atoms at 5 million atom-steps/s (4090); 15 million atoms at 7 million atom-steps/s (H800); "at least three orders of magnitude" faster than other foundation models | - | Liang et al. 2026, 10.1038/s43588-026-01009-6 (arXiv 2504.21286 p. 4, Fig. 3) | verified-full-text |

Sizing note (our estimate, not a published number): a DeepCNT-22-type `se_e2_a` model on a
500 to 1,500-atom Fe-C(-H) system is latency bound at 2 to 4 ms per step on one modern GPU, i.e. about 40
to 90 ns/day at 2 fs, or 10 to 25 GPU-days per microsecond. An L40S has more FP32 throughput but less
memory bandwidth than an H100; for systems this small expect similar or somewhat lower speed (not
measured). H atoms usually force a 0.5 to 1 fs timestep, which cuts ns/day by 2 to 4 times. DPA-2-class
fine-tuned models are about 10 to 20 times slower than `se_e2_a` at the same size (Table S1 above).

**L40S precision caveat.** NVIDIA's L40S page lists 48 GB GDDR6, 864 GB/s and 91.6 TFLOPS FP32;
NVIDIA publishes no FP64 rating (partner tables say "N/A"; a third-party estimate is about 1.4 TFLOPS),
so FP64 inference is a poor fit (source: nvidia.com/en-us/data-center/l40s, via web search,
`model-card`). DeePMD-kit's default interface precision is double unless set otherwise, and the
DeepCNT-22 paper does not state the precision used (`not-verified`; the 709-byte `deepmd.zip` training
input that would show it could not be fetched from the runner). Run and benchmark every candidate in
FP32 (DeePMD compressed FP32, MACE `default_dtype="float32"`, UMA/ORB/SevenNet default FP32 paths) on
the L40S before committing GPU-hours.

## 5. Assessment and recommended route (parent synthesis)

This section is our reading of sections 1 to 4, not a published result. Numbers are tagged where they
first appear above; estimates are marked as ours.

### 5.1 Is any existing model adequate for C2H4 + H2 on Fe at 973 to 1173 K?

No. Each candidate covers part of the problem:

| Need | DeepCNT-22 (1.1) | Other growth MLIPs (1.3) | Fe-C-H MLIPs (2.1) | Foundation models (3) |
|---|---|---|---|---|
| Fe particle + dissolved C + graphitic cap and tube, us scale | **yes**, validated at 1200 to 1500 K | Fe NNP (Kohata, not released), Co (Sun), Re and Fe-Co NEPs | no: bulk alpha-Fe and cementite (Meng 2025), or carbide surfaces at FTS conditions (FT2DP, LASP G-NN) | not tested for growth; about 100 times slower than a DeePMD model at equal size (Xu et al., arXiv 2512.05221) |
| C2H4/H2 adsorption, C-H scission, H2 recombination on Fe | no H | no H | Fe carbide surfaces only (FT2DP, G-NN; CO-derived chemistry) | the OC20-trained heads reach about 0.1 to 0.2 eV for C, CH, CH2, CH3 and H on alloy surfaces in CatBench data (3.2), but no Fe-specific or barrier test |
| H and C in bulk Fe (diffusion, trapping) | no H | no | **yes** (Meng 2024/2025: C barrier 0.78 to 0.88 eV vs DFT 0.86 to 0.87; H barrier 0.099 to 0.108 eV vs DFT 0.092) | no Fe-C or Fe-H benchmark found; softening biases barriers low (Deng 2025) |
| Magnetism across the Curie point (1043 K, inside our window) | ferromagnetic-start labels | same | same; Dragoni's GAP is reliable only to about two-thirds of the Curie point | OC20 is non-spin-polarized RPBE; OMat24 starts ferromagnetic; uMLIPs are weaker for magnetic Fe (Shuang 2025) |
| Al2O3 support | no | no | no | MACE-OMAT and MatterSim-5M match PBE binding of Cu on Al2O3 (Xu et al.); PBE+U mixing is a risk for Fe/Al2O3 (SevenNet-Omni paper) |

### 5.2 Which foundation models look most promising for Fe-C-H surface chemistry

Ranked by what the evidence supports, with the license constraint that decides whether this repo's runs can
use them without a person signing in:

1. **SevenNet-Omni** (`SevenNetCalculator("7net-omni", modal=...)`): MIT in the current release (older
   releases were GPL-3.0), no login; multi-task training including OC20 (adsorbates on metal slabs) and OMat24/MPA (bulk);
   CatBench C/CH/CH2/CH3/H errors 0.10 to 0.20 eV; best adsorption MAE (about 0.06 eV) in its authors'
   own metal-surface test. Slower than MACE in LAMMPS (about half), and the `oc20` modal is RPBE without
   spin, so use the `mpa` or `omat24` modal for Fe and fine-tune.
2. **DPA-3.1-3M** (`OC20M`, `Omat24`, `Domains_Alloy` heads): weights CC-BY-4.0, code LGPL-3.0, no
   login; DeePMD-kit fine-tuning and the FT2DP precedent (DPA-2 fine-tuned on 30,656 Fe-C-H-O frames)
   make distillation to a fast `se_e2_a`/DPA-1 model straightforward. CatBench errors 0.17 to 0.29 eV.
3. **MACE-MH-1** (heads `omat_pbe`, `oc20_usemppbe`) and **MACE-OMAT-0**: no login, but the
   **Academic Software License** (non-commercial; fine for BYU research, restricts commercial use and
   redistribution). MACE has the best-documented small-data recipe (multi-head replay fine-tuning with
   about 100 configurations per application; frozen-layer fine-tuning matched a from-scratch model with
   664 of 3,376 H2/Cu configurations). MACE-OMAT, with MatterSim-5M, came closest to the domain model
   for supported Cu nanoparticles on Al2O3.
4. **UMA** (`uma-s-1p1` or `uma-s-1p2`, tasks `omat` and `oc20`): the strongest published adsorption
   numbers (OC20 adsorption MAE 48 to 69 meV for UMA-S in and out of distribution; CatBench H error 0.07
   to 0.08 eV), but the
   weights are **gated** (Hugging Face manual approval with name, date of birth, affiliation; FAIR
   Chemistry License v1, which permits use and modification under its terms and an acceptable-use
   policy). This repo's runs may not sign in, so Sterling would have to request access and stage the
   weights; eSEN-30M-OAM is gated the same way.
5. Open bulk-trained models (ORB v3 Apache-2.0, MatterSim MIT, MACE-MPA-0 MIT, GRACE ASL, PET-MAD BSD-3,
   Nequix): fast and open, but CatBench CH2/CH3 errors of 0.35 to 0.87 eV for the bulk-only ones; useful
   as fast samplers or fine-tuning bases, not as zero-shot surface chemistry.

No foundation model has been benchmarked on C or H in Fe, on C2H4 or H2 dissociation barriers on Fe or
Fe3C, or on CNT growth (sections 3.2 and 3.3). MLIP Arena found reactivity uncorrelated with bulk
accuracy, so every candidate needs our own reactive tests before use.

### 5.3 Recommended route

1. **Carbon-only questions now** (cap nucleation, defect healing, encapsulation vs lift-off, the effect
   of carbon supply rate and temperature): DeepCNT-22 as released (CC BY-SA 4.0; DeePMD-kit 3.x
   TensorFlow backend; FP32 on the L40S). First check it at 973 to 1173 K: Fe55 to Fe300 Lindemann
   index vs size and C content against Kohata et al.'s curve, C diffusion in the particle, and the
   graphene/Fe(111) adhesion curve from its SI.
2. **Hydrocarbon and hydrogen chemistry**: fine-tune a foundation model on new Fe-C-H DFT data, then
   distill it into a fast local model (DeePMD `se_e2_a`/DPA-1 compressed, or NEP) for production. This
   is the pattern the literature supports: the only us-scale growth runs used DeePMD or NEP, foundation
   models run at about 10^4 atom-steps/s against 10^5 to 10^6 for DeePMD/NEP (section 4), and H usually
   needs a 0.5 to 1 fs step (Li et al. 2022 used 0.5 fs with H and 2 fs without; MLIP Arena's H2
   combustion test used 0.5 fs).
3. **Sizing (our estimate from section 4)**: a 1,000-atom Fe-C-H system with a compressed FP32 DeePMD
   model at 0.5 fs is about 15 to 22 ns/day per GPU (H100 timings of 1.9 to 3.5 ms per step at 768 to
   1,536 atoms, compressed or not; the L40S was not measured), so a 1 us trajectory is about 45 to 70 GPU-days; NEP is probably faster still
   (150 ns/day at 2 fs on a T4 for Hedman's Re-C model). A foundation model on the same system is
   about 0.3 to 1.3 ns/day for the faster ones (ORB v3, MACE, GRACE-1L, UMA-S: 0.3 to 0.65 from the
   L40S numbers, up to 1.3 from the H100 numbers, about 3 with UMA Nitro on an H200) and below
   0.05 ns/day for SevenNet-MF-OMPA and eSEN on the L40S (under 10^3 atom-steps/s): use it for short
   reactive runs (tens of ns at most) and for labeling, not for us growth.

### 5.4 Fine-tuning data strategy if no model is adequate (our proposal)

**Reference level.** One level for all new labels: spin-polarized PBE (VASP PAW, no +U on metallic Fe),
with D3 dispersion handled as a separate additive term for graphene and tube adhesion. Reasons: it matches
the PBE heads of the open foundation models (OMat24, MPtrj, MatPES-PBE) so fine-tuning changes the
functional least; it matches the Fe-C and Fe-C-H MLIP data (Meng 2024 and 2025, Kohata, FT2DP) and most
literature barriers. Keep the OC20 (RPBE, non-spin-polarized) heads for comparison only. DeepCNT-22's
labels are optB86b-vdW; relabel a farthest-point subset of them (about 3,000 to 5,000 of the 22,975) at
the new level instead of mixing functionals. (If the team prefers to extend DeepCNT-22 directly, use its
optB86b-vdW settings from `vasp.zip` instead; Chen et al.'s C-H data use the same functional.)

**Stages and sizes** (anchored on what fixed comparable problems in section 3.2: 1 to 10 structures for
softening, about 5 single points per reaction profile, about 100 configurations per application with
replay, 664 configurations for H2 on Cu):

| Stage | New DFT single points (estimate) | What |
|---|---|---|
| 0. Benchmark set (held out) | 150 to 300, plus 8 to 12 NEB paths | C2H4, C2H2, CHx, H adsorption on Fe(110), (100), (111) and on Fe55/Fe147; first C-H scission of C2H4 and H2 dissociation/recombination on Fe(110) and Fe55; C and H migration in bcc and fcc Fe and in a C-rich Fe cluster; Fe3C surface with C and H; C2 and H2 dimer curves; graphene/Fe(111) adhesion; Fe55 to Fe147 melting snapshots at 900 to 1300 K. Use it to rank the candidates of 5.2 zero-shot |
| 1. Fine-tune | 500 to 2,000 | snapshots from 973 to 1173 K MD of the best model on the stage-0 systems with C2H4/H2 dosing, chosen by committee disagreement; multi-head replay or frozen layers (GRACE and MACE results show naive fine-tuning forgets bulk Fe and C) |
| 2. Distill and close the loop | 1,000 to 3,000 | train a DeePMD (or NEP) ensemble on fine-tuned-model labels plus all DFT; run growth-like MD with C2H4/H2 feed; DFT-label frames whose force deviation is above about 0.2 to 0.5 eV/A (DeepCNT-22's production runs peaked near 0.25 eV/A); stop when production runs stay in range |
| 3. Optional: support and magnetism | 500 to 1,500 | Fe/gamma- and alpha-Al2O3 interfaces and Fe diffusion into alumina (deactivation); a spin-sampled subset for particles larger than a few nm above 1043 K (as Gotz et al. 2026 did for the Fe-C melt) |

Total: about 2,000 to 7,000 new spin-polarized single points of 50 to 250 atoms, far fewer than the
22,975 to 62,743 structures of the from-scratch Fe-C and Fe-C-H models in sections 1 and 2. Acceptance
tests are the stage-0 set plus the literature values: C barrier in bcc Fe 0.86 to 0.87 eV, H barrier
about 0.09 eV, Fe nanoparticle melting vs size (Kohata), CNT curvature energy and graphene/Fe(111)
adhesion (DeepCNT-22 SI).
