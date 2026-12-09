#!/bin/bash
# BYU ORC: ReaxFF MD of ethylene + H2 on an Fe nanoparticle (plan.md, model E).
# Array of 16 tasks: 4 temperatures x 4 seeds, each about 1 ns (5,000,000 steps of 0.2 fs) of a
# ~2,000-atom system (Fe ~200-atom particle, 250 C2H4, 120 H2 in a 60 A box) on 32 cores.
# Sizing from the runner smoke test (run_smoke.sh, 2026-12-09): 12.0 katom-step/s on one core
# (479 atoms) -> 2,000 atoms x 5e6 steps / (12e3 x 32 cores x 0.6 parallel efficiency) = about
# 12 h per task; 24 h requested. Total about 16 x 32 x 12 = 6,100 core-hours.
#
# BEFORE THE PRODUCTION RUN: replace FFIELD with an Fe/C/H ReaxFF set trained for Fe-C chemistry
# (see plan.md, model E). The LAMMPS file used by the smoke case was fitted for Fe/O/water.
# Run the smoke case first (sbatch --array=0 --time=00:30:00 --export=ALL,NSTEPS=2000 job.slurm)
# and compare its "Performance" line and species.out with smoke/log.smoke from the runner.
#
# Check the partition and constraint with `sinfo` first, and the submission with
# `sbatch --test-only job.slurm`. No QOS given: CPU jobs run on `normal`, which is not preempted.
#SBATCH --job-name=reaxff-fe-c2h4
#SBATCH --partition=m12
#SBATCH --constraint=zen3
#SBATCH --nodes=1
#SBATCH --ntasks=32
#SBATCH --cpus-per-task=1
#SBATCH --mem=16G
#SBATCH --time=24:00:00
#SBATCH --array=0-15
#SBATCH --output=reaxff_%A_%a.out

set -euo pipefail
# Environment: a venv with the LAMMPS wheel tested on the runner (pip install lammps==2025.7.22.4.0,
# which needs an MPICH runtime: module load mpich/<version>), or ORC's own LAMMPS module if it has
# REAXFF and QEQ (module spider lammps). Set LMP to the executable.
LMP=${LMP:-$HOME/venvs/lammps/bin/lmp}
FFIELD=${FFIELD:?set FFIELD to the Fe/C/H ReaxFF file to use}
NSTEPS=${NSTEPS:-5000000}
TEMPS=(1000 1100 1200 1300)
T=${TEMPS[$((SLURM_ARRAY_TASK_ID / 4))]}
SEED=$((1000 + SLURM_ARRAY_TASK_ID))
RUN=run_T${T}_s${SEED}
mkdir -p "$RUN" && cd "$RUN"
python ../build_system.py --radius 8.0 --box 60 --n-c2h4 250 --n-h2 120 --seed "$SEED" --out data.fe_c2h4
export OMP_NUM_THREADS=1
srun "$LMP" -in ../in.reaxff -var FFIELD "$FFIELD" -var DATA data.fe_c2h4 -var T "$T" \
     -var NSTEPS "$NSTEPS" -var SEED "$SEED" -var DUMPEVERY 50000 -log log.lammps
grep -E "^Loop time|Performance" log.lammps
