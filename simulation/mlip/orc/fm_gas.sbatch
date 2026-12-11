#!/bin/bash
# J2: Fe55 in C2H4/H2 with the chosen foundation potential (PICK, default from README.md), 6 tasks:
# T = 973, 1073, 1173 K x 2 seeds, 0.5 ns each at 0.75 fs (H mass 2), Fe55 + 30 C2H4 + 20 H2 in 25 A.
# Sizing: 275 atoms x 6.7e5 steps; at 7e3 atom-steps/s (ORB v3 / MatterSim / MACE class on an L40S)
# about 7.3 h per task, 44 GPU-hours in all; SevenNet-MF-ompa is about 10x slower (README.md).
#   sbatch --export=ALL,REPO=$HOME/autonomous-cnt-growth,PICK=mace-mpa-0-m,ENV=mace fm_gas.sbatch
#SBATCH --job-name=mlip-gas
#SBATCH --gpus=l40s:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=24G
#SBATCH --time=24:00:00
#SBATCH --array=0-5
#SBATCH --output=logs/mlip-gas_%A_%a.out
set -euo pipefail
module load miniforge3; eval "$(conda shell.bash hook)"; conda activate "mlip-${ENV:-mace}"
M=$REPO/simulation/mlip; export DEVICE=cuda
TEMPS=(973 1073 1173); T=${TEMPS[$((SLURM_ARRAY_TASK_ID / 2))]}; SEED=$((SLURM_ARRAY_TASK_ID % 2))
RUN=$HOME/cnt_hpc/mlip/gas/${PICK}_T${T}_s${SEED}; mkdir -p "$RUN"; cd "$RUN"
cp -r "$M/md" ./md_src  # gas.py writes to ./md_src/out
python md_src/gas.py --model "${PICK:-mace-mpa-0-m}" --T "$T" --nfe 55 --n-c2h4 30 --n-h2 20 --box 25 \
    --ps ${PS:-500} --dt 0.75 --seed "$SEED"
