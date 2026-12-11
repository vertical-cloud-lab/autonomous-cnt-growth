#!/bin/bash
# J3: melting of Fe55 with 0, 10 and 17 at% carbon (../md/melt.py on the GPU), DeepCNT-22 and the
# chosen foundation potential: 6 tasks. 700 to 1900 K in 50 K steps (25 temperatures), 10 ps each at
# 1.5 fs -> 167,000 steps per task; at 25 steps/s about 1.9 h; about 11 GPU-hours in all. Larger
# particles (Fe147, Fe309) need a builder in md_tools (a follow-up), tripling the task count.
#SBATCH --job-name=mlip-melt
#SBATCH --gpus=l40s:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=06:00:00
#SBATCH --array=0-5
#SBATCH --output=logs/mlip-melt_%A_%a.out
set -euo pipefail
module load miniforge3; eval "$(conda shell.bash hook)"
M=$REPO/simulation/mlip; export DEVICE=cuda DEEPCNT_PB=${MODELS_DIR:-$HOME/cnt_hpc/mlip/models}/deepcnt-22.pb
NCS=(0 6 11); i=$SLURM_ARRAY_TASK_ID; NC=${NCS[$((i % 3))]}
if [ "$i" -lt 3 ]; then conda activate mlip-deepmd; MODEL=deepcnt-22; else conda activate "mlip-${ENV:-mace}"; MODEL=${PICK:-mace-mpa-0-m}; fi
RUN=$HOME/cnt_hpc/mlip/melt/${MODEL}_C${NC}; mkdir -p "$RUN"; cd "$RUN"; cp -r "$M/md" ./md_src
python md_src/melt.py --model "$MODEL" --nc "$NC" --tmin 700 --tmax 1900 --dT 50 --ps 10 --dt 1.5
