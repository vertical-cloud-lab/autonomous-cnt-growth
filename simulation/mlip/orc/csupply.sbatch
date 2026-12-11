#!/bin/bash
# J1: DeepCNT-22 carbon supply against uptake on Fe55 (LAMMPS + DeePMD plugin, one L40S per task).
# 18 tasks: T = 1000, 1100, 1200, 1300 K x k = 10, 2 per ns x 2 seeds (tasks 0-15), plus k = 0.5 per ns
# (Hedman et al.'s rate) at 1100 and 1300 K (tasks 16-17). 80 carbon atoms added per run.
# Steps per task = 80 / k at 2 fs: k = 10 -> 4e6, k = 2 -> 2e7, k = 0.5 -> 8e7.
# Sizing (README.md): about 2.5 ms/step assumed until J0 measures it -> 2.8 h, 14 h, 56 h per task;
# about 250 GPU-hours in all. Tasks 16-17 exceed a 48 h limit: they write restart files every 1e6
# steps; resubmit with RESTART=restart.a (or .b, whichever is newer) to continue.
#   sbatch --export=ALL,REPO=$HOME/autonomous-cnt-growth --array=0-15 csupply.sbatch
#SBATCH --job-name=mlip-csupply
#SBATCH --gpus=l40s:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=48:00:00
#SBATCH --array=0-17
#SBATCH --output=logs/mlip-csupply_%A_%a.out
set -euo pipefail
module load miniforge3; eval "$(conda shell.bash hook)"; conda activate mlip-deepmd
M=$REPO/simulation/mlip; MODELS=${MODELS_DIR:-$HOME/cnt_hpc/mlip/models}
i=$SLURM_ARRAY_TASK_ID
TEMPS=(1000 1100 1200 1300); KS=(10 2)
if [ "$i" -lt 16 ]; then T=${TEMPS[$((i / 4))]}; K=${KS[$(((i / 2) % 2))]}; SEED=$((101 + i % 2));
else T=$([ "$i" = 16 ] && echo 1100 || echo 1300); K=0.5; SEED=101; fi
EVERY=$(python -c "print(int(round(1 / ($K * 1e-3) / 0.002)))")  # steps between additions: (1/k ps) / 2 fs
RUN=$HOME/cnt_hpc/mlip/csupply/T${T}_k${K}_s${SEED}; mkdir -p "$RUN"; cd "$RUN"
[ -f data.fe55 ] || python "$M/orc/make_data.py" --nc 0 --box 40 --out data.fe55
export OMP_NUM_THREADS=$SLURM_CPUS_PER_TASK
lmp -in "$M/orc/in.csupply.lmp" -var MODEL "$MODELS/deepcnt-22.pb" -var DATA data.fe55 -var T "$T" \
    -var EVERY "$EVERY" -var NADD 80 -var SEED "$SEED" -var CX 20 -var CY 20 -var CZ 20 -var DUMPEVERY 25000 \
    -log log.lammps
python "$M/orc/analyze_csupply.py" traj.lammpstrj --T "$T" --k "$K" --out summary.json
