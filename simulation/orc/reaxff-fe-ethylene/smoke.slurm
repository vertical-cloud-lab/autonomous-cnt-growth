#!/bin/bash
# BYU ORC: smoke case for the ReaxFF jobs (run 8). One core, 30 min. See run_smoke.sh for the checks.
#SBATCH --job-name=reaxff-smoke
#SBATCH --partition=m12
#SBATCH --constraint=zen3
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=2G
#SBATCH --time=00:30:00
#SBATCH --output=reaxff_smoke_%j.out
set -euo pipefail
export LMP=${LMP:-$HOME/venvs/lammps/bin/lmp}
export PY=${PY:-$HOME/venvs/lammps/bin/python}
cd "${SLURM_SUBMIT_DIR:-$PWD}"
export SMOKE_DIR=smoke_orc   # the runner's reference stays in smoke/
bash run_smoke.sh
