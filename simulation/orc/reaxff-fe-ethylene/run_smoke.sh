#!/usr/bin/env bash
# Smoke case: 2000 steps (0.4 ps) of the small system with the workflow-only force field.
# Measures the cost per atom-step that job.slurm's time request is sized from. Runs on a laptop
# or the GitHub runner (pip install lammps; needs an MPICH runtime, e.g. apt libmpich12).
set -euo pipefail
cd "$(dirname "$0")"
LMP=${LMP:-lmp}
PY=${PY:-python}
mkdir -p smoke && cd smoke
[ -f ffield.reax.Fe_O_C_H ] || curl -sSL -o ffield.reax.Fe_O_C_H \
  https://raw.githubusercontent.com/lammps/lammps/stable_22Jul2025_update4/potentials/ffield.reax.Fe_O_C_H
$PY ../build_system.py --radius 5.5 --box 36 --n-c2h4 60 --n-h2 30 --seed 1 --out data.fe_c2h4
OMP_NUM_THREADS=1 $LMP -in ../in.reaxff -var FFIELD ffield.reax.Fe_O_C_H -var DATA data.fe_c2h4 \
  -var T 1100 -var NSTEPS 2000 -var DUMPEVERY 1000 -log log.smoke > stdout.smoke
grep -E "^Loop time|Performance" log.smoke
