# MLIP literature survey for simulation run 11 (CNT nucleation, growth and Fe catalyst deactivation)

Date: 2026-12-11. Scope: which machine-learned interatomic potential (MLIP) to use for production MD
of CNT growth from C2H4 + H2 on Fe/Al2O3 at 700 to 900 C (973 to 1173 K), on BYU L40S GPUs.
Query log and full-text log: [`sources-survey.md`](sources-survey.md). BibTeX:
[`references-survey.bib`](references-survey.bib).

**Evidence tags.** `verified-full-text`: read in the open-access full text or SI (section or page given).
`model-card`: read in the code repository, model card or LICENSE file. `abstract-only`: from the
abstract or metadata only (OpenAlex, Semantic Scholar, Crossref); details not checked.
`not-verified`: recalled or inferred and not checked this run; treat as a lead, not a fact.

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
3.x with the TensorFlow backend (Otsuka et al. 2026 used 3.1.2). Whether `dp convert-backend` can turn
it into a PyTorch model was not checked (`not-verified`). Because the data set ships with energies,
forces and stresses at the optB86b-vdW level, it can seed a fine-tuning or retraining set that adds H
(the labels would have to be recomputed for any other functional, e.g. PBE, before mixing with
OC20/OMat-type data).

