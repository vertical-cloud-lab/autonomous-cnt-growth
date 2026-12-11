#!/bin/bash
# J1x: the carbon-supply cross-check with a second potential (PICK in environment mlip-ENV, through ASE on the
# GPU). Proposed for two potentials, one job each: ORB-v3-c-inf-MPA, the foundation potential with the best
# carbon-on-iron values in run 11's benchmark, and GRACE-2L-OMAT, the J2 pick, so J1x also checks that J2's
# potential gives J1's partition without H.
# The runner grid's condition, 60 C added to Fe55 at 1 C per ps (../md/csupply.py, Nose-Hoover chain, 2 fs, seed
# 11), and a 10 times slower feed, 0.1 C per ps, each at 1100 and 1300 K: 4 array tasks, 3e4 and 3e5 steps. Same
# analysis as the runner's (dissolved, surface monomer, C-C bonded, networks of 5 or more), so the partition
# DeepCNT-22 gives can be set beside a second potential's at the same condition.
#   orc_mlip.sh submit j1x PICK ENV          (for example orb-v3-c-inf-mpa orb)
#SBATCH --job-name=mlip-j1x
#SBATCH --gpus=l40s:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=24G
#SBATCH --time=12:00:00
#SBATCH --array=0-3
#SBATCH --output=logs/%x_%A_%a.out
set -uo pipefail
: "${REPO:?orc_mlip.sh sets REPO}" "${PICK:?orc_mlip.sh sets PICK}" "${ENV:?orc_mlip.sh sets ENV}"
module load miniforge3; eval "$(conda shell.bash hook)"; conda activate "mlip-$ENV" || exit 1
M=$REPO/simulation/mlip; W=${MLIP_WORK:-$HOME/cnt_hpc/mlip}
export DEVICE=cuda OMP_NUM_THREADS=4 TF_FORCE_GPU_ALLOW_GROWTH=true TF_CPP_MIN_LOG_LEVEL=2
export NVIDIA_TF32_OVERRIDE=${NVIDIA_TF32_OVERRIDE:-0}   # no TF32, as J0 was checked (results/README.md)
TS=(1100 1300); KS=(1 0.1); i=${SLURM_ARRAY_TASK_ID:-0}; T=${TS[$((i % 2))]}; K=${KS[$((i / 2))]}
RUN=$W/j1x/${PICK}_T${T}_k${K}; mkdir -p "$RUN"; cd "$RUN" || exit 1
rm -rf md_src bench && cp -r "$M/md" md_src && rm -rf md_src/out && cp -r "$M/bench" bench   # csupply.py writes md_src/out (this task's only)
IV=$(python -c "print(1 / $K)")
echo "job ${SLURM_JOB_ID:-?} task $i on $(hostname -s): $PICK T=$T k=$K per ps"
python -I md_src/csupply.py --model "$PICK" --T "$T" --interval-ps "$IV" --nadd 60 --seed 11 --frame-ps 1
