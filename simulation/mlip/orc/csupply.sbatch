#!/bin/bash
# J1: DeepCNT-22 carbon supply against uptake on Fe55 (LAMMPS + DeePMD plugin), PACK runs at once on one L40S.
# A 55 to 135 atom DeePMD system leaves the GPU idle for most of a step, so several runs share one card
# (TF_FORCE_GPU_ALLOW_GROWTH keeps each TensorFlow process from taking the whole memory). J0 measures the
# throughput at 1, 2, 4 and 8 runs per card and orc_mlip.sh size picks PACK from it.
#
# The runs are the rows of j1_runs.csv for one SET (j1a: k = 10 per ns, j1b: 2 per ns, j1c: 0.5 per ns, Hedman et
# al.'s rate); array task i runs rows i*PACK to i*PACK+PACK-1. Each run adds NADD = 80 carbon atoms, one every
# EVERY = 5e5/k steps (2 fs), so a run is 80/k ns: 4e6, 2e7 or 8e7 steps. A run that reaches the time limit
# continues from its newer restart file the next time the same set is submitted (orc_mlip.sh submit is safe to
# repeat); a run with final.data is done and is skipped.
#
#   orc_mlip.sh submit j1a        (sets REPO, SET, PACK and the array range)
#SBATCH --job-name=mlip-j1
#SBATCH --gpus=l40s:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=24:00:00
#SBATCH --output=logs/%x_%A_%a.out
set -uo pipefail
: "${REPO:?orc_mlip.sh sets REPO}" "${SET:?orc_mlip.sh sets SET}"
PACK=${PACK:-4}
module load miniforge3; eval "$(conda shell.bash hook)"; conda activate mlip-deepmd
M=$REPO/simulation/mlip; W=${MLIP_WORK:-$HOME/cnt_hpc/mlip}; MODEL=$W/models/deepcnt-22.pb
export OMP_NUM_THREADS=1 TF_FORCE_GPU_ALLOW_GROWTH=true DP_INTRA_OP_PARALLELISM_THREADS=1 \
       DP_INTER_OP_PARALLELISM_THREADS=1 TF_CPP_MIN_LOG_LEVEL=2
# no TF32 for the float32 DeepCNT-22: J0 matches the runner only with it off, at the same speed (results/README.md);
# a run continued from a restart must keep the setting it started with
export NVIDIA_TF32_OVERRIDE=${NVIDIA_TF32_OVERRIDE:-0}
mapfile -t ROWS < <(awk -F, -v s="$SET" 'NR > 1 && $1 == s' "$M/orc/j1_runs.csv")
i=${SLURM_ARRAY_TASK_ID:-0}
echo "job ${SLURM_JOB_ID:-?} task $i on $(hostname -s): set $SET, rows $((i * PACK)) to $((i * PACK + PACK - 1))"
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader
for r in "${ROWS[@]:$((i * PACK)):$PACK}"; do
  IFS=, read -r _set T K SEED NADD <<< "$r"
  EVERY=$(python -c "print(int(round(5e5 / $K)))")
  RUN=$W/j1/T${T}_k${K}_s${SEED}; mkdir -p "$RUN"
  (
    cd "$RUN" || exit 1
    if [ -f final.data ]; then echo "T=$T k=$K seed=$SEED: done before, skipped"; exit 0; fi
    [ -f data.fe55 ] || python "$M/orc/make_data.py" --nc 0 --box 40 --out data.fe55 > /dev/null
    RES=(); newest=$(ls -t restart.a restart.b 2> /dev/null | head -1)
    [ -n "$newest" ] && RES=(-var RESUME 1 -var RESTART "$newest")
    lmp -in "$M/orc/in.csupply.lmp" -var MODEL "$MODEL" -var DATA data.fe55 -var T "$T" -var EVERY "$EVERY" \
        -var NADD "$NADD" -var SEED "$SEED" -var CX 20 -var CY 20 -var CZ 20 "${RES[@]}" \
        -log "log.lammps.$(date -u +%Y%m%dT%H%M%S)" > lmp.out 2>&1
    if [ -f final.data ]; then
      python "$M/orc/analyze_csupply.py" traj.lammpstrj --T "$T" --k "$K" --out summary.json > analyze.out 2>&1
      echo "T=$T k=$K seed=$SEED: finished; $(tail -1 analyze.out | cut -c1-160)"
    else
      echo "T=$T k=$K seed=$SEED: stopped before the end (time limit or error); resubmit the set to continue"
    fi
  ) &
done
wait
