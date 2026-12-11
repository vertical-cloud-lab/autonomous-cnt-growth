#!/bin/bash
# J2: Fe55 in C2H4 + H2 with the picked foundation potential (PICK in environment mlip-ENV), 6 array tasks:
# T = 973, 1073, 1173 K x 2 seeds, PS ps each (default 500) at 0.75 fs with H mass 2, Fe55 + 30 C2H4 + 20 H2 in a
# 25 A box (../md/gas.py: census of species every 100 fs, JSON and frames every 0.5 ps, so a task that hits the time
# limit keeps what it ran). orc_mlip.sh size gives the hours per task from J0's speed; set PS so a task fits TIME.
#   orc_mlip.sh submit j2 PICK ENV          (sets REPO, PICK, ENV, PS)
#SBATCH --job-name=mlip-j2
#SBATCH --gpus=l40s:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=24G
#SBATCH --time=24:00:00
#SBATCH --array=0-5
#SBATCH --output=logs/%x_%A_%a.out
set -uo pipefail
: "${REPO:?orc_mlip.sh sets REPO}" "${PICK:?orc_mlip.sh sets PICK}" "${ENV:?orc_mlip.sh sets ENV}"
module load miniforge3; eval "$(conda shell.bash hook)"; conda activate "mlip-$ENV" || exit 1
M=$REPO/simulation/mlip; W=${MLIP_WORK:-$HOME/cnt_hpc/mlip}
export DEVICE=cuda OMP_NUM_THREADS=4 TF_FORCE_GPU_ALLOW_GROWTH=true TF_CPP_MIN_LOG_LEVEL=2
export NVIDIA_TF32_OVERRIDE=${NVIDIA_TF32_OVERRIDE:-0}   # no TF32, as J0 was checked (results/README.md)
TEMPS=(973 1073 1173); i=${SLURM_ARRAY_TASK_ID:-0}; T=${TEMPS[$((i / 2))]}; SEED=$((i % 2))
RUN=$W/j2/${PICK}_T${T}_s${SEED}; mkdir -p "$RUN"; cd "$RUN" || exit 1
rm -rf md_src bench && cp -r "$M/md" md_src && rm -rf md_src/out && cp -r "$M/bench" bench   # gas.py writes md_src/out (this task's only) and imports bench/
echo "job ${SLURM_JOB_ID:-?} task $i on $(hostname -s): $PICK T=$T seed=$SEED, ${PS:-500} ps"
python -I md_src/gas.py --model "$PICK" --T "$T" --nfe 55 --n-c2h4 30 --n-h2 20 --box 25 --ps "${PS:-500}" --dt 0.75 \
    --seed "$SEED"
