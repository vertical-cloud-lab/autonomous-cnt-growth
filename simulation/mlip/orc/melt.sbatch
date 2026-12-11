#!/bin/bash
# J3: melting of Fe55 with 0, 6 and 11 dissolved carbon atoms (0, 10 and 17 at%; ../md/melt.py), DeepCNT-22
# (tasks 0 to 2) and the picked foundation potential (tasks 3 to 5): 700 to 1900 K in 50 K steps, 10 ps each at
# 1.5 fs, 1.67e5 steps per task. The question is the one Hedman et al. raised for DeepCNT-22: is the particle solid
# or liquid at growth temperatures, and how much does dissolved carbon lower that?
#   orc_mlip.sh submit j3 PICK ENV
#SBATCH --job-name=mlip-j3
#SBATCH --gpus=l40s:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=08:00:00
#SBATCH --array=0-5
#SBATCH --output=logs/%x_%A_%a.out
set -uo pipefail
: "${REPO:?orc_mlip.sh sets REPO}" "${PICK:?orc_mlip.sh sets PICK}" "${ENV:?orc_mlip.sh sets ENV}"
module load miniforge3; eval "$(conda shell.bash hook)"
M=$REPO/simulation/mlip; W=${MLIP_WORK:-$HOME/cnt_hpc/mlip}
export DEVICE=cuda DEEPCNT_PB=$W/models/deepcnt-22.pb OMP_NUM_THREADS=4 TF_FORCE_GPU_ALLOW_GROWTH=true TF_CPP_MIN_LOG_LEVEL=2
export NVIDIA_TF32_OVERRIDE=${NVIDIA_TF32_OVERRIDE:-0}   # no TF32, as J0 was checked (results/README.md)
NCS=(0 6 11); i=${SLURM_ARRAY_TASK_ID:-0}; NC=${NCS[$((i % 3))]}
if [ "$i" -lt 3 ]; then conda activate mlip-deepmd; MODEL=deepcnt-22; else conda activate "mlip-$ENV"; MODEL=$PICK; fi
RUN=$W/j3/${MODEL}_C${NC}; mkdir -p "$RUN"; cd "$RUN" || exit 1
rm -rf md_src bench && cp -r "$M/md" md_src && rm -rf md_src/out && cp -r "$M/bench" bench   # out/: this task's only
echo "job ${SLURM_JOB_ID:-?} task $i on $(hostname -s): $MODEL, $NC C"
python -I md_src/melt.py --model "$MODEL" --nc "$NC" --tmin 700 --tmax 1900 --dT 50 --ps 10 --dt 1.5
