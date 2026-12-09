#!/bin/bash
# BYU ORC: the in-silico closed-loop benchmark (simulation/growth-kinetics/closed_loop.py) at more
# seeds and settings than the runner can afford. Array of 12 tasks: 3 noise scales x 2 cliff
# sharpnesses x 2 sensor noise levels, 64 seeds each, 40 runs per campaign, 28 cores per task.
# Sizing from the runner (2026-12-09): about 15 s per 30-run in-situ campaign per core; a task is
# 5 strategies x 64 seeds x ~25 s / 28 cores = about 5 min; 1 h requested. Total under 50
# core-hours: this could also run on a workstation; ORC only makes it quick.
#SBATCH --job-name=closed-loop-sweep
#SBATCH --partition=m9
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=28
#SBATCH --mem=16G
#SBATCH --time=01:00:00
#SBATCH --array=0-11
#SBATCH --output=closed_loop_%A_%a.out

set -euo pipefail
# Environment: Python 3.12 venv with numpy, scipy, scikit-learn, matplotlib (versions in
# simulation/growth-kinetics/out/closed_loop.json).
PY=${PY:-$HOME/venvs/cnt-sim/bin/python}
REPO=${REPO:?set REPO to a checkout of autonomous-cnt-growth at the hand-off commit}
NOISES=(1.0 0.5 0.25)
CLIFFS=(fitted 8)
SIGMAS=(0.05 0.5)
i=$SLURM_ARRAY_TASK_ID
NS=${NOISES[$((i / 4))]}
CL=${CLIFFS[$(((i / 2) % 2))]}
SH=${SIGMAS[$((i % 2))]}
EXTRA=()
[ "$CL" = fitted ] || EXTRA=(--cliff-n "$CL")
"$PY" "$REPO/simulation/growth-kinetics/closed_loop.py" --seeds 64 --runs 40 --noise-scale "$NS" \
      --sigma-h "$SH" --workers "$SLURM_CPUS_PER_TASK" "${EXTRA[@]}" \
      --out "out_sweep" --tag "sweep_n${NS}_c${CL}_s${SH}"
