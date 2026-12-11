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

FAULTS

### Published test cases

Zou et al. 2012 report these values for their own Fe/C/H set, the parent of Islam 2016 (OSTI
accepted manuscript 1081572, pp. 393 to 395). [`bench/published_tests.py`](bench/published_tests.py)
recomputes them with Islam 2016:

ZOU_TABLE

PI_TESTS

## 2. Convergence

CONVERGENCE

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
