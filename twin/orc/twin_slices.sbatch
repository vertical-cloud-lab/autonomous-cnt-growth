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
TMPD="$(mktemp -d)"
stage() {
    local st="$PLAN_DIR/stage/rows-$PLAN_NAME-$JOB"
    PLAN_FILE_REL="" SLICE="$PLAN_NAME-$JOB" ORC_SBATCH="$ORC_HERE/twin_slices.sbatch" CONSTRAINT="${CONSTRAINT:-}" \
        python3 "$ORC_HERE/twin_orc.py" provenance "$OUTD/PROVENANCE.json" "$START" \
        "python -m twin.bench ids <job $JOB of $PLAN_NAME> --slice $PLAN_NAME-$JOB --workers $WORKERS --hours $TWIN_HOURS" \
        || echo "PROVENANCE.json failed"
    rm -rf "$st.tmp"
    if python twin/ci/twin_slices.py manifest "$PLAN_FILE" "$JOB" "$OUTD/ids.log" "$st.tmp" "$TMPD/done_before.txt"; then
        rm -rf "$st"
        mv "$st.tmp" "$st"
    fi
    rm -rf "$TMPD"
}
trap stage EXIT
# a time limit or a preemption sends SIGTERM: leave through the EXIT trap, so what this task made is staged
trap 'echo "SIGTERM: staging what this task made"; exit 143' TERM
python twin/ci/twin_slices.py done-ids >"$TMPD/done_before.txt"

set +e
TWIN_WORKERS="$WORKERS" python -m twin.gpcheck --out "$OUTD/gpcheck.json" 2>&1 | grep -v -E "FutureWarning|warnings.warn"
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
python -m twin.bench ids "$TMPD/ids.txt" --slice "$PLAN_NAME-$JOB" --workers "$WORKERS" --hours "$TWIN_HOURS" 2>&1 |
    grep -v -E "FutureWarning|warnings.warn" | tee "$OUTD/ids.log"
rc=${PIPESTATUS[0]}
set -e
if [ "$rc" -ne 0 ]; then
    echo "twin.bench ids exited $rc: a run raised (runs/*.slice-$PLAN_NAME-$JOB.errors.jsonl); the next submit retries it"
fi
exit "$rc"
