#!/bin/bash
# J1: DeepCNT-22 carbon supply against uptake on Fe55 (LAMMPS + DeePMD plugin), PACK runs per L40S (default 1: J0
# measured sharing a card cuts the total 3 times, results/README.md).
#
# The runs are the rows of j1_runs.csv for one SET (j1a: k = 10 per ns, j1b: 2 per ns, j1c: 0.5 per ns, Hedman et
# al.'s rate); array task i runs rows i*PACK to i*PACK+PACK-1. Each run adds NADD = 80 carbon atoms, one every
# EVERY = 5e5/k steps (2 fs), so a run is 80/k ns: 4e6, 2e7 or 8e7 steps.
#
# Segments: LAMMPS stops cleanly MARGIN_S (default 15 min) before this job's time limit and writes a restart file,
# so a run longer than one job (j1c, about 29 h) goes on in the next job of the same set from its newest restart.
# orc_mlip.sh submits j1c as two 24 h jobs, the second with aftercorr on the first (task i continues run i). A run
# with final.data is done and is skipped, so resubmitting a set is always safe.
#
# Kept in each run directory (README.md, "Data kept"): every numbered restart file (restart.<step>, one per 0.4 ns),
# log.lammps.<UTC> per segment, lmp.out (all segments), the analysis frames (traj.lammpstrj, two per carbon atom),
# the trajectory at 1 ps (traj_fine.lammpstrj, TRAJEVERY steps; 0 turns it off), data.fe55, final.data,
# summary.json, the input and the model link, and PROVENANCE.json with the environment lock (lib.sh).
# Exit status: 0 when every run in the task finished or stopped cleanly at the time limit, 1 if any failed.
#
#   orc_mlip.sh submit j1a        (sets REPO, SET, PACK, CAMPAIGN and the array range)
#SBATCH --job-name=mlip-j1
#SBATCH --gpus=l40s:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=24:00:00
#SBATCH --output=logs/%x_%A_%a.out
set -uo pipefail
: "${REPO:?orc_mlip.sh sets REPO}" "${SET:?orc_mlip.sh sets SET}"
source "$REPO/simulation/mlip/orc/lib.sh"
mlip_paths
PACK=${PACK:-1}
J1_RUNS=${J1_RUNS:-$M/orc/j1_runs.csv}
MODEL=${DEEPCNT_PB:-$W/models/deepcnt-22.pb}
conda_on
conda activate mlip-deepmd || exit 1
export OMP_NUM_THREADS=1 TF_FORCE_GPU_ALLOW_GROWTH=true DP_INTRA_OP_PARALLELISM_THREADS=1 \
    DP_INTER_OP_PARALLELISM_THREADS=1 TF_CPP_MIN_LOG_LEVEL=2
# no TF32 for the float32 DeepCNT-22: J0 matches the runner only with it off, at the same speed (results/README.md);
# a run continued from a restart keeps the setting it started with (the J1 check reads it from PROVENANCE.json)
export NVIDIA_TF32_OVERRIDE=${NVIDIA_TF32_OVERRIDE:-0}
export TRAJEVERY=${TRAJEVERY:-500} RESTARTEVERY=${RESTARTEVERY:-200000} MARGIN_S=${MARGIN_S:-900}
export MLIP_SCRIPT=$M/orc/csupply.sbatch
LEFT=$(time_left_s)
TMO=$((LEFT - MARGIN_S))
# a short allocation (a test, or a resubmission near a reservation) still stops before its limit: at least 60 s
# of LAMMPS only when the job has more than 2 minutes, else half of what is left
[ "$TMO" -lt 60 ] && TMO=$((LEFT > 120 ? 60 : LEFT / 2))
[ "$TMO" -lt 1 ] && TMO=1
export MLIP_TIME_LIMIT
MLIP_TIME_LIMIT=$(hms "$LEFT")
mapfile -t ROWS < <(awk -F, -v s="$SET" 'NR > 1 && $1 == s' "$J1_RUNS")
i=${SLURM_ARRAY_TASK_ID:-0}
echo "job ${SLURM_JOB_ID:-?} task $i on $(hostname -s): set $SET, rows $((i * PACK)) to $((i * PACK + PACK - 1));" \
    "LAMMPS stops after $(hms "$TMO") ($(hms "$LEFT") left)"
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader 2> /dev/null || echo "no GPU visible"

run_one() {  # T K SEED NADD: one run, in its own directory under the campaign
    local T=$1 K=$2 SEED=$3 NADD=$4 EVERY RUN newest rc state
    local -a RES=()
    EVERY=$(python -c "print(int(round(5e5 / $K)))")
    RUN=$C/j1/T${T}_k${K}_s${SEED}
    mkdir -p "$RUN"
    cd "$RUN" || return 1
    if [ -f final.data ]; then
        echo "T=$T k=$K seed=$SEED: done before, skipped"
        return 0
    fi
    # the input and the model in the run directory, so the logs carry no home paths and the bundle holds the
    # exact input; a continued run keeps the input it started with
    [ -f in.csupply.lmp ] || cp "$M/orc/in.csupply.lmp" in.csupply.lmp
    ln -sfn "$MODEL" deepcnt-22.pb
    newest=$(find . -maxdepth 1 -name 'restart.*' -printf '%f\n' | grep -E '^restart\.[0-9]+$' | sort -t. -k2,2n | tail -n 1)
    [ -n "$newest" ] && RES=(-var RESUME 1 -var RESTART "$newest")
    prov_begin "$RUN" "$SET" --seed "$SEED" ${newest:+--resumed-from "$newest"} \
        --input "$M/orc/in.csupply.lmp" "$MODEL" "$M/orc/make_data.py" "$M/md/md_tools.py" "$J1_RUNS" \
        "$M/orc/analyze_csupply.py" "$M/orc/csupply.sbatch" "$M/orc/lib.sh"
    if [ ! -f data.fe55 ]; then
        prov_run "$RUN" python "$M/orc/make_data.py" --nc 0 --box 40 --out data.fe55 > make_data.out 2>&1
    fi
    echo "=== job ${SLURM_JOB_ID:-local} task $i, $(date -u +%Y-%m-%dT%H:%M:%SZ), ${newest:-fresh start}" >> lmp.out
    prov_run "$RUN" lmp -in in.csupply.lmp -var MODEL deepcnt-22.pb -var DATA data.fe55 -var T "$T" \
        -var EVERY "$EVERY" -var NADD "$NADD" -var SEED "$SEED" -var CX 20 -var CY 20 -var CZ 20 \
        -var TRAJEVERY "$TRAJEVERY" -var RESTARTEVERY "$RESTARTEVERY" -var TIMEOUT "$(hms "$TMO")" \
        -var TIMEOUTEVERY "${TIMEOUTEVERY:-1000}" "${RES[@]}" -log "log.lammps.$(date -u +%Y%m%dT%H%M%S)" >> lmp.out 2>&1
    rc=$?
    if [ "$rc" -eq 0 ] && [ -f final.data ]; then
        prov_run "$RUN" python "$M/orc/analyze_csupply.py" traj.lammpstrj --T "$T" --k "$K" --out summary.json \
            > analyze.out 2>&1
        rc=$?
        state=finished
        [ "$rc" -eq 0 ] || state=failed
    elif [ "$rc" -eq 0 ] && tail -n 20 lmp.out | grep -q "J1 STOPPED"; then
        state=stopped   # at the time limit, with a restart: the next job of the set continues it
    else
        state=failed
    fi
    prov_end "$RUN" "$rc" "$state"
    echo "T=$T k=$K seed=$SEED: $state$([ "$state" = finished ] && echo "; $(tail -n 1 analyze.out | cut -c1-160)")"
    [ "$state" != failed ]
}

pids=()
for r in "${ROWS[@]:$((i * PACK)):$PACK}"; do
    IFS=, read -r _set T K SEED NADD <<< "$r"
    run_one "$T" "$K" "$SEED" "$NADD" &
    pids+=($!)
done
fail=0
for p in "${pids[@]}"; do wait "$p" || fail=1; done
[ "${#pids[@]}" -gt 0 ] || { echo "no rows for set $SET, task $i"; fail=1; }
exit "$fail"
