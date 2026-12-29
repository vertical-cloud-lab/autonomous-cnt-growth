#!/bin/bash
# One task of a CNT twin plan on ORC: the plan job whose number is the array task id, in that job's own git worktree
# ($PLAN_DIR/jobs/job-<k>, at the commit the plan was first submitted from). Ported from byu-vcl's
# hpc/byu_rc/twin_slices.sbatch; it takes the steps of twin/ci/twin-slices.yml's slice job:
#   1. the code check (twin_slices.py check-tree: the code is the code the plan was made for) and Python 3.14.4;
#   2. the GP determinism check, python -m twin.gpcheck, which reruns the committed GP rows on this node before any
#      row is made; exit 1 is accepted only under byu-vcl's rule (python -m twin.gpcheck accept); anything else stops;
#   3. the slice, python -m twin.bench ids <its run ids> --slice <plan>-<k> --workers $CPUS --hours $TWIN_HOURS:
#      runs not started by TWIN_HOURS are left for the next submit (rows are atomic);
#   4. on every exit: the manifest (twin_slices.py manifest) and PROVENANCE.json (twin_orc.py provenance), staged to
#      $PLAN_DIR/stage/rows-<plan>-<k>/ in the layout of the workflow's rows-<plan>-<k> artifact, so
#      twin_slices.py fold takes it unchanged.
# Rows go to the worktree's twin/out/bench/runs/<experiment>.slice-<plan>-<k>.jsonl, the same file in every wave.
#
# twin/orc/orc.sh submit is the way to submit it: it makes the worktrees on the login node, works out which jobs have
# runs left, and sets PLAN_FILE, PLAN_NAME, PLAN_DIR, TWIN_HOURS, TWIN_ENV and ORC_HERE. Its TIME, CPUS, MEM, QOS and
# CONSTRAINT override the lines below (no QOS by default: ORC chooses). --requeue is safe: a requeued task starts
# again from step 1 on whatever node it lands, and loses only the rows that were running.
# CPU only: the campaigns' GP work is small dense algebra (384 inducing points, fits on at most 400 points) that a
# GPU would not speed up, and CPU kernels are what the portable pin makes reproducible (twin/orc/BRIEF.md).
#
# Chained plans (TWIN_CHAIN=1, set by orc.sh submit; issue 72, 2026-12-23): rows checkpoint (twin/checkpoint.py) into
# $PLAN_DIR/ckpt/<run id>/ and resume there in the next job. Such a job also
#   - holds a lock, $PLAN_DIR/chain/lock-<k>, so one job a plan job runs at a time (a second leaves at once);
#   - asks twin_orc.py chain-gate whether its plan job's chain goes on (its last job's verdict, rows done);
#   - queues its successor at once (orc.sh chain-next, --dependency=afterany on this job), so a job killed before its
#     end still has one; the successor's gate ends the chain when this job's verdict says so;
#   - gives the rows TWIN_DEADLINE (this job's end, less STAGE_MARGIN_S) and TWIN_STOP_FILE, touched when Slurm
#     warns (--signal=B:USR1@CHAIN_WARN_S reaches this shell; the bench runs in the background so the trap runs at
#     once), and saves every TWIN_CKPT_EVERY_S;
#   - at its end, twin_orc.py chain: every checkpoint kept and listed (CHECKPOINTS.csv), the job's core-hours in the
#     plan job's ledger (chain/job-<k>.csv), and the verdict (continue, done, or stop when no row advanced).

#SBATCH --job-name=cnt-twin
#SBATCH --time=24:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --requeue
#SBATCH --output=logs/%x_%A_%a.out

set -eo pipefail
: "${PLAN_FILE:?}" "${PLAN_NAME:?}" "${PLAN_DIR:?}" "${TWIN_HOURS:?}" "${ORC_HERE:?}"
JOB="$SLURM_ARRAY_TASK_ID"
WORKERS="${SLURM_CPUS_PER_TASK:-4}"
START="$(date +%s)"
OUTD="twin/out/bench/slices/$PLAN_NAME/job-$JOB"
echo "plan $PLAN_NAME, job $JOB: array job $SLURM_ARRAY_JOB_ID on partition ${SLURM_JOB_PARTITION:-?}," \
    "$WORKERS CPUs, --hours $TWIN_HOURS (restart ${SLURM_RESTART_COUNT:-0})"
grep -m1 "model name" /proc/cpuinfo || true

module purge
module load miniforge3
eval "$(conda shell.bash hook)"
conda activate "${TWIN_ENV:-cnt-twin}"
# the portable pin, as in twin-slices.yml (twin.bench and twin.gpcheck set it themselves if unset)
export TWIN_PIN=portable PYTHONHASHSEED=0
python -c 'import sys; v = "%d.%d.%d" % sys.version_info[:3]; print("python", v); sys.exit(v != "3.14.4")'

cd "$PLAN_DIR/jobs/job-$JOB"
python twin/ci/twin_slices.py check-tree "$PLAN_FILE"
mkdir -p "$OUTD"
if [ "${TWIN_CHAIN:-0}" = 1 ]; then
    CH="$PLAN_DIR/chain"
    LOCK="$CH/lock-$JOB"
    mkdir -p "$CH"
    if ! mkdir "$LOCK" 2>/dev/null; then
        holder="$(cat "$LOCK/job" 2>/dev/null || true)"
        if [ -n "$holder" ] && [ "$holder" != "$SLURM_JOB_ID" ] &&
            squeue -h -j "$holder" -o %T 2>/dev/null | grep -q -E "RUNNING|COMPLETING|SUSPENDED"; then
            echo "plan job $JOB already runs as Slurm job $holder: this job leaves it alone"
            exit 0
        fi
        echo "plan job $JOB: taking over the lock of ended job ${holder:-?}"
    fi
    echo "$SLURM_JOB_ID" >"$LOCK/job"
    gate="$(python3 "$ORC_HERE/twin_orc.py" chain-gate "$PLAN_DIR" "$JOB" || echo "end: chain-gate failed")"
    echo "chain gate: $gate"
    if [ "$gate" != go ]; then
        rm -rf "$LOCK"
        exit 0
    fi
    python3 "$ORC_HERE/twin_orc.py" ckpt-progress "$PLAN_DIR" "$JOB" >"$CH/.before-$SLURM_JOB_ID.json"
    # the successor, queued now (afterany this job): a job killed before its end still has one
    bash "$ORC_HERE/orc.sh" chain-next "$PLAN_DIR" "$JOB" | tee "$CH/next-$SLURM_JOB_ID.txt" ||
        echo "chain-next failed: the chain stops after this job unless orc.sh submit is run again"
    export TWIN_CKPT_DIR="$PLAN_DIR/ckpt" TWIN_STOP_FILE="$CH/stop-$SLURM_JOB_ID"
    plan_sha="$(sha256sum "$PLAN_FILE" | cut -c1-16)"
    export TWIN_PLAN_ID="$PLAN_NAME:$plan_sha"
    end="${SLURM_JOB_END_TIME:-}"
    if [ -z "$end" ]; then
        left="$(squeue -h -j "$SLURM_JOB_ID" -o %L 2>/dev/null | tail -n 1 || true)"
        s_left="$(python3 "$ORC_HERE/twin_orc.py" seconds "$left" 2>/dev/null || true)"
        [ -n "$s_left" ] && end=$(($(date +%s) + s_left))
    fi
    [ -n "$end" ] || end=$((START + $(python3 "$ORC_HERE/twin_orc.py" seconds "${TWIN_TIME:-24:00:00}")))
    export TWIN_DEADLINE=$((end - ${STAGE_MARGIN_S:-600}))
    echo "chain: checkpoints in ${TWIN_CKPT_DIR/#"$HOME"/\~} every ${TWIN_CKPT_EVERY_S:-1800} s; rows stop by" \
        "$(date -u -d "@$TWIN_DEADLINE" +%Y-%m-%dT%H:%M:%SZ) (this job ends $(date -u -d "@$end" +%H:%M:%SZ))"
    trap 'echo "SIGUSR1: Slurm warns that the limit is near; rows save and stop at their next call"; touch "$TWIN_STOP_FILE"' USR1
fi
TMPD="$(mktemp -d)"
stage() {
    local st="$PLAN_DIR/stage/rows-$PLAN_NAME-$JOB" rc_out=$? verdict
    if [ "${TWIN_CHAIN:-0}" = 1 ]; then
        verdict="$(python3 "$ORC_HERE/twin_orc.py" chain "$PLAN_DIR" "$JOB" "$START" "${BENCH_RC:-$rc_out}" \
            "$CH/.before-$SLURM_JOB_ID.json" || echo "stop")"
        echo "chain verdict: $verdict (the next job's gate reads it from chain/job-$JOB.csv)"
    fi
    PLAN_FILE_REL="" SLICE="$PLAN_NAME-$JOB" ORC_SBATCH="$ORC_HERE/twin_slices.sbatch" CONSTRAINT="${CONSTRAINT:-}" \
        CKPT_BEFORE="${CH:+$CH/.before-$SLURM_JOB_ID.json}" \
        python3 "$ORC_HERE/twin_orc.py" provenance "$OUTD/PROVENANCE.json" "$START" \
        "python -m twin.bench ids <job $JOB of $PLAN_NAME> --slice $PLAN_NAME-$JOB --workers $WORKERS --hours $TWIN_HOURS" \
        || echo "PROVENANCE.json failed"
    rm -rf "$st.tmp"
    if python twin/ci/twin_slices.py manifest "$PLAN_FILE" "$JOB" "$OUTD/ids.log" "$st.tmp" "$TMPD/done_before.txt"; then
        rm -rf "$st"
        mv "$st.tmp" "$st"
    fi
    rm -rf "$TMPD"
    if [ "${TWIN_CHAIN:-0}" = 1 ]; then
        rm -f "$TWIN_STOP_FILE"
        rm -rf "$LOCK"
    fi
}
trap stage EXIT
# a time limit or a preemption sends SIGTERM: leave through the EXIT trap, so what this task made is staged (a chained
# job's rows also get it: they stop at their next call if SIGKILL does not come first, else resume from the last save)
trap 'echo "SIGTERM: staging what this task made"; [ -n "${TWIN_STOP_FILE:-}" ] && touch "$TWIN_STOP_FILE"; exit 143' TERM
python twin/ci/twin_slices.py done-ids >"$TMPD/done_before.txt"

set +e
# without the decision logs (CAMPAIGN_DECISION_LOG, TWIN_DECISION_LOG): the check's rows would log into the rows' log
# folder, and its seed-0 engine rows share their folder names with the plan's seed-0 rows (issue 72, 2026-12-29)
TWIN_WORKERS="$WORKERS" env -u CAMPAIGN_DECISION_LOG -u TWIN_DECISION_LOG python -m twin.gpcheck --out "$OUTD/gpcheck.json" 2>&1 |
    grep -v -E "FutureWarning|warnings.warn"
rc=${PIPESTATUS[0]}
set -e
# TWIN_CROSS_CPU=1 (exported by the session after the smoke job, twin/orc/BRIEF.md step 2): also accept a node of
# another CPU model whose only differences are torch's arithmetic; its rows then replay on that CPU model only
if [ "$rc" -eq 1 ] && python -m twin.gpcheck accept "$OUTD/gpcheck.json" ${TWIN_CROSS_CPU:+--cross-cpu}; then
    rc=0
fi
if [ "$rc" -ne 0 ]; then
    echo "GP check exit $rc on this node: no rows made here ($OUTD/gpcheck.json)"
    exit "$rc"
fi

python twin/ci/twin_slices.py ids "$PLAN_FILE" "$JOB" >"$TMPD/ids.txt"
set +e
if [ "${TWIN_CHAIN:-0}" = 1 ]; then
    # in the background, so this shell's USR1 trap runs as soon as Slurm's warning comes (a foreground command
    # would hold it until the rows end); wait returns early on a trapped signal, so wait again while it runs. The
    # job's raw log is ids-<Slurm job>.log (live); ids.log, which the manifest reads, is this job's, filtered
    python -m twin.bench ids "$TMPD/ids.txt" --slice "$PLAN_NAME-$JOB" --workers "$WORKERS" --hours "$TWIN_HOURS" \
        >"$OUTD/ids-$SLURM_JOB_ID.log" 2>&1 &
    bench=$!
    while :; do
        wait "$bench"
        rc=$?
        if [ "$rc" -gt 128 ] && kill -0 "$bench" 2>/dev/null; then
            continue
        fi
        break
    done
    BENCH_RC=$rc
    grep -v -E "FutureWarning|warnings.warn" "$OUTD/ids-$SLURM_JOB_ID.log" | tee "$OUTD/ids.log" || true
else
    python -m twin.bench ids "$TMPD/ids.txt" --slice "$PLAN_NAME-$JOB" --workers "$WORKERS" --hours "$TWIN_HOURS" 2>&1 |
        grep -v -E "FutureWarning|warnings.warn" | tee "$OUTD/ids.log"
    rc=${PIPESTATUS[0]}
fi
set -e
if [ "$rc" -eq 3 ] && [ "${TWIN_CHAIN:-0}" = 1 ]; then
    echo "twin.bench ids exited 3: rows saved their checkpoints and stopped; the chain's next job resumes them"
    exit 0
fi
if [ "$rc" -ne 0 ]; then
    echo "twin.bench ids exited $rc: a run raised (runs/*.slice-$PLAN_NAME-$JOB.errors.jsonl); the next submit retries it"
fi
exit "$rc"
