# Reactive MD (ReaxFF) of ethylene on an Fe catalyst particle (run 8)

Run 8 of the simulation wave on PR 42 (`simulation/WAVE.md`). It covers `simulation/plan.md` model E,
"why one particle dies" for Q-S1, which maps to SQ-01 in `requirements/questions.yaml`. The plan
asks for three things, in order:
- the force field's own test cases first;
- then trends only (rate against temperature, poisoning against carbon supply);
- priors on activation energies, given as ranges.

Everything here is simulation. None of it has been checked against this instrument's measurements.

**Status: RESULTS_STATUS**

## 1. Force-field choice

**Choice: Islam, Zou, van Duin and Raman, PCCP 18, 761 (2016), C/H/Fe**
(`ffield.reax.2016X5.CHFe`, fetched by [`ffields/fetch_ffields.sh`](ffields/fetch_ffields.sh), pinned and
SHA-256 checked).
- It is the only openly available ReaxFF set trained on Fe, C and H together. It merges the Fe/C/H
  set of Zou, van Duin and Sorescu (Top. Catal. 55, 391 (2012)) with the condensed-phase carbon of
  Srinivasan et al. (2015), then refits Fe/C ([`literature/survey.md`](literature/survey.md)).
- The better candidates exist only in the SCM AMS library or not at all: Zou 2012 itself, Lu et al.
  2018 (trained on C diffusion barriers in α-Fe), and Bentria et al. 2020 (separate surface and bulk
  carbon). See [`literature/ffield_availability.md`](literature/ffield_availability.md).

### Screen of five sets

Static LAMMPS calculations: QEq at every step, tolerance 1e-8, CG relaxation to 1e-6 kcal/mol/Å.
Scripts are in [`bench/`](bench/) and outputs in `bench/out/`. Reference values, with DOI and page,
are in [`literature/reference_values.csv`](literature/reference_values.csv).

SCREEN_TABLE

Rejected:
- Shabnam 2019 (`2019X1`) has its Fe-C and Fe-H σ-bond energies set to zero.
- Petucci 2018 (`2018X10`) has no Fe bonds.
- Lu 2018 (`080.COFe`) has no H, and LAMMPS rejects its file format.
- Jongejan 2021 (`2021X24B.CFe`) ran out of bond-list memory in LAMMPS. Its own author says no set
  "performed well enough".
- Aryanpour 2010, LAMMPS's own `Fe_O_C_H`, puts C in bcc Fe 8.6 eV above graphite. It stays a
  negative control only.

### What Islam 2016 gets wrong

These limits bound every MD result below.

| Property | Islam 2016 | Reference | Effect on the MD |
|---|---|---|---|
| C in bcc Fe, octahedral site | unstable: C relaxes 0.29 Å off center | stable minimum (DFT) | The hop path is not DFT's octahedral-tetrahedral-octahedral path |
| C hop barrier in bcc Fe | NEB_SUMMARY | 0.86 eV (DFT), 0.87 eV (expt) | Bulk C diffusion is far too fast: at 0.4 eV, about 150 times too fast at 1073 K; at 0.23 eV, about 900 times |
| Fe3C formation vs bcc Fe + graphite | -0.116 eV/atom | +0.01 (DFT), +0.05 (expt) | A carbide is favored over graphite by about 0.13 to 0.17 eV/atom. This pushes carbon into the particle (Wang 2018 saw FeC3.39 with a sibling set) |
| C2H4 on Fe55, best flat site | -2.12 eV, C-C stretched to 1.62 Å | -1.72 eV (C09-vdW-DF, Orbán & Höltzl 2024) | Adsorption is too strong by about 0.4 eV, so uptake is too fast at low coverage |
| H in bcc Fe (tetrahedral) vs ½ H2 | +0.45 eV | +0.22 to 0.24 eV (DFT, no zero-point energy) | Too little H dissolves in the particle |
| 2 CH4 → C2H4 + 2 H2 | 1.65 eV | 2.10 eV (NIST 298 K enthalpies) | Methane is too weakly bound next to ethylene, which matters only if CH4 forms |
| bcc Fe bulk modulus; surface energies | 147 GPa; 2.19 and 2.32 J/m² | 170 GPa (expt); 2.50 and 2.54 J/m² (DFT PBE) | The particle is a little soft; the surface-energy ratio is right (1.486 against 1.470) |

What it gets right: the lattice constant (2.850 Å), cohesive energy (4.34 against 4.28 eV), the C
solution energy in the relaxed site (0.615 eV against 0.58 to 0.74 eV), C and H on Fe(110) (inside
the spread of the DFT and experimental values), and the hydrogenation and dehydrogenation energies of
C2H4 (within 0.11 eV). So the model can rank surface
chemistry and the temperature dependence of uptake. It cannot give the rate of carbon diffusion
through the particle, or whether carbide or graphite forms, which are the steps that decide when a
particle stops growing a tube (SQ-01). Those need the Fe-C machine-learned potential from run 11.

### Published test cases

Zou et al. 2012 report these values for their own Fe/C/H set, the parent of Islam 2016 (OSTI
accepted manuscript 1081572, pp. 393 to 395). [`bench/published_tests.py`](bench/published_tests.py)
recomputes them with Islam 2016:

ZOU_TABLE

PI_TESTS

## 2. Convergence

[`convergence/run_convergence.py`](convergence/run_convergence.py) starts from a reacting state
(Fe65 in C2H4/H2 after 10 ps at 1173 K) and runs 2 ps of NVE at each setting. The drift is the slope
of a straight-line fit of total energy against time
([`convergence/out/convergence.json`](convergence/out/convergence.json)):

| Time step (fs) | QEq tolerance | Drift (meV/atom/ps) | RMS fluctuation (meV/atom) |
|---|---|---|---|
| 0.10 | 1e-6 | +0.20 | 0.13 |
| 0.20 | 1e-6 | +0.01 | 0.09 |
| **0.25** | **1e-6** | **+0.37** | **0.22** |
| 0.40 | 1e-6 | +1.88 | 0.60 |
| 0.50 | 1e-6 | +4.70 | 0.81 |
| 0.25 | 1e-4 | +0.04 | 0.33 |
| 0.25 | 1e-5 | +0.08 | 0.30 |
| 0.25 | 1e-8 | -0.02 | 0.23 |

- **Time step.** At 0.25 fs and below, the drift is at a floor of 0.1 ± 0.15 meV/atom/ps (mean and SD of
  the six runs at 0.25 fs or less). That floor comes from the bond-order cutoffs and reactions during
  the 2 ps, not from the integrator. At 0.4 fs the drift is ten times the floor's spread. Production
  uses 0.25 fs, the largest step on the floor. Both thermostats remove the remaining drift, which
  adds 0.4 meV/atom/ps against a thermal energy of about 140 meV/atom at 1073 K.
- **QEq tolerance.** From 1e-4 to 1e-8 there is no trend in the drift. Production uses 1e-6, the
  LAMMPS default for ReaxFF.
- **System size.** The 34 Å box leaves 22 Å of gas between periodic images of the particle, more
  than twice the 10 Å interaction cutoff, so images do not interact directly. The finite-size effect
  that remains is the gas reservoir: 28 C2H4 drain as they react. Section 3 compares a larger
  particle (Fe169, R 7.5 Å, 40 Å box) with the gas scaled to the same density. Both have 15 to 16 Å²
  of particle surface per C2H4, so the fraction of gas used up and the uptake per area are directly
  comparable. Particle size itself changes the physics (melting and curvature), so this is a check
  of size dependence, not a convergence test that has to pass.

## 3. Runner MD: an Fe65 particle in C2H4/H2

RUNNER_MD

## 4. Supercomputer production

See [`../orc/reaxff-fe-ethylene/README.md`](../orc/reaxff-fe-ethylene/README.md).

## 5. What it means for the instrument

MEANING

## 6. How to rerun

Python 3.12.16 venv with `lammps==2025.7.22.4.0` (the unofficial PyPI wheel of LAMMPS 22 Jul 2025
update 4: REAXFF, QEQ, OPENMP, REPLICA), `ase==3.30.0`, `numpy==2.5.5`, `scipy==1.18.1`,
`matplotlib==3.11.2`, an MPICH runtime (`apt install libmpich12`, MPICH 4.3.2), and ffmpeg 8.0 for
the movie.

```bash
export PIP_TIMEOUT=600 PIP_RETRIES=2
python3.12 -m venv ~/venv-md && ~/venv-md/bin/pip install lammps==2025.7.22.4.0 ase==3.30.0 numpy scipy matplotlib
bash simulation/md/ffields/fetch_ffields.sh                     # -> simulation/md/ffields/files/
cd simulation/md/bench
FF=../ffields/files
python screen_ffields.py  --ffield $FF/ffield.reax.2016X5.CHFe --label islam2016 --out out/islam2016.json   # 13 min
python extra_checks.py    --ffield $FF/ffield.reax.2016X5.CHFe --label islam2016 --a0 2.8498 --out out/islam2016_extra.json
python migration_path.py  --ffield $FF/ffield.reax.2016X5.CHFe --label islam2016 --a0 2.8498 --out out/islam2016_migration.json
python neb_c_bcc.py       --ffield $FF/ffield.reax.2016X5.CHFe --a0 2.8498 --out out/islam2016_neb.json
python published_tests.py --ffield $FF/ffield.reax.2016X5.CHFe --label islam2016 --a0 2.8498 --out out/islam2016_zou2012_tests.json
cd ../convergence && python run_convergence.py --lmp ~/venv-md/bin/lmp --py ~/venv-md/bin/python \
    --ffield ../ffields/files/ffield.reax.2016X5.CHFe                       # 15 min
cd ../runner
python run_matrix.py --lmp ~/venv-md/bin/lmp --py ~/venv-md/bin/python \
    --ffield ../ffields/files/ffield.reax.2016X5.CHFe --work /tmp/md_runs --workers 4   # about 2 h on 4 cores
python analyze.py --work /tmp/md_runs && python summarize.py
python animate.py --run /tmp/md_runs/A_T1173_s1 --out out/anim_A_T1173_s1.mp4 --T "1173 K"
```

The other screened sets run the same way with their file names (see `fetch_ffields.sh`).

## 7. Files

| Path | What |
|---|---|
| `literature/` | Survey, 96 reference values, file availability, references, query log; Edison queries (key refused, 403) |
| `ffields/fetch_ffields.sh` | Where each parameter file comes from (pinned commit, SHA-256); the files are not committed (no license stated) |
| `bench/` | Screening, second pass, C migration path and NEB, Zou 2012 test cases; outputs in `bench/out/` |
| `convergence/` | Time step and QEq tolerance (NVE drift on a reacting state) |
| `runner/` | Production queue, analysis, summary and figures, movie; per-run outputs in `runner/out/<case>/` |
| `HANDOFF.md` | Changes for other folders (plan, ORC hand-off, risks, overview) |
| `../orc/reaxff-fe-ethylene/` | Supercomputer jobs (64 tasks of 1 ns), smoke case, README with what ORC needs |
