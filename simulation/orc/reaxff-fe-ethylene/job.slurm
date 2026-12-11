#!/bin/bash
# BYU ORC: ReaxFF MD of ethylene and hydrogen on an Fe nanoparticle (run 8 of the simulation wave).
# One array task per line of cases.csv (make_cases.py): 84 runs of 1 ns each, Islam et al. 2016 C/H/Fe.
#   P1 (tasks 0-39): 973 to 1173 K in 50 K steps x 8 seeds, Fe65 in 28 C2H4 + 20 H2 (the runner's case)
#   P2 (40-47): particle radius 7.5 and 9.5 A at 1023 K x 4 seeds (gas at the same density)
#   P3 (48-63): C2H4 x0.5 and x2, H2 x0 and x3 at 1023 K x 4 seeds
#   P4 (64-83): 20 bare C adatoms on Fe65 (no gas), 973 to 1173 K x 4 seeds (carbon dissolution)
#
# Sizing (README.md, "What it needs"): one runner core did the 273-atom case at 50 to 90 katom-steps/s
# (busy to idle), so 1 ns (4,000,000 steps of 0.25 fs) is 3.4 to 6.3 core-hours, and the cost grows
# with the atom count (189 to 857 atoms here). The 9.5 A particle (857 atoms) runs on 4 MPI ranks.
# Each task asks for 16 h: the largest one-core tasks (R 7.5 A, 495 atoms; C2H4 x2, 441 atoms) need
# up to 11 h. Total about 440 core-hours (300 to 560), plus the smoke job; storage under 2 GB.
#
# Before submitting:
#   1. Environment (record which): ORC's LAMMPS module if it has REAXFF and QEQ (`module spider lammps`),
#      or a venv with the runner's wheel: python3.12 -m venv ~/venvs/lammps && pip install
#      lammps==2025.7.22.4.0 numpy scipy, with an MPICH runtime (`module load mpich`).
#   2. bash ../../md/ffields/fetch_ffields.sh "$PWD/ffields"   (pinned, SHA-256 checked)
#   3. sbatch smoke.slurm, then compare smoke/ with the committed smoke/ (README.md lists the checks).
#   4. `sinfo` for the partition, then `sbatch --test-only job.slurm`.
# Submit: sbatch job.slurm (tasks 0-43 and 48-83, one core each), then the four 4-rank tasks:
#   sbatch --array=44-47 --ntasks=4 --mem=8G job.slurm
#SBATCH --job-name=reaxff-fe-c2h4
#SBATCH --partition=m12
#SBATCH --constraint=zen3
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=4G
#SBATCH --time=16:00:00
#SBATCH --array=0-43,48-83
#SBATCH --output=reaxff_%A_%a.out

set -euo pipefail
HERE=${SLURM_SUBMIT_DIR:-$PWD}
LMP=${LMP:-$HOME/venvs/lammps/bin/lmp}
PY=${PY:-$HOME/venvs/lammps/bin/python}
FFIELD=${FFIELD:-$HERE/ffields/ffield.reax.2016X5.CHFe}
DT=${DT:-0.25}
i=${SLURM_ARRAY_TASK_ID:-0}
IFS=, read -r task set tag T seed radius box nc2h4 nh2 ns ranks ncads < <(awk -F, -v i="$i" 'NR==i+2' "$HERE/cases.csv")
[ "$task" = "$i" ] || { echo "cases.csv has no task $i"; exit 1; }
NSTEPS=$("$PY" -c "print(round($ns*1e6/$DT))")
RUN=$HERE/runs/$tag
mkdir -p "$RUN" && cd "$RUN"
"$PY" "$HERE/build_system.py" --radius "$radius" --box "$box" --n-c2h4 "$nc2h4" --n-h2 "$nh2" --seed "$seed" \
      --c-adatoms "${ncads:-0}" --out data.fe_c2h4
export OMP_NUM_THREADS=1
LAUNCH=()
if [ "$ranks" -gt 1 ]; then LAUNCH=(srun --ntasks="$ranks" --cpus-per-task=1); fi
# a task with ranks > 1 needs --ntasks=$ranks: submit those lines separately, for example
#   sbatch --array=44-47 --ntasks=4 --mem=8G job.slurm
"${LAUNCH[@]}" "$LMP" -in "$HERE/in.reaxff" -var FFIELD "$FFIELD" -var T "$T" -var DT "$DT" \
     -var SEED $((4928459 + 1000 * seed + T)) -var NEQ 20000 -var NSTEPS "$NSTEPS" \
     -var DUMPEVERY 4000 -var SPECEVERY 200 -log log.lammps -screen none
grep -E "^Loop time|Performance" log.lammps
# analysis on the node (numpy, scipy); writes timeseries.csv and metrics.json beside the run
"$PY" "$HERE/../../md/runner/analyze.py" --work "$HERE/runs" --tags "$tag" --dt "$DT" --outdir "$RUN/analysis" || true
