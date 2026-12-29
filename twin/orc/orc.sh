#!/bin/bash
# The CNT twin on BYU's supercomputer (ORC): the login-node entry point, and fetch on the runner. Ported from byu-vcl's
# hpc/byu_rc/orc.sh (its twin path, on byu-vcl main). An approval-gated ORC session (the ORC handle, named in words in
# CLAUDE.md) calls it over its open connection:
#   ssh orc 'bash -lc "bash ~/cnt_hpc/runs/<thread>-<run id>/repo/twin/orc/orc.sh status"'
# twin/orc/BRIEF.md is the order to run things in.
#
#   bash orc.sh setup [BRANCH]           the conda environment cnt-twin (Python 3.14.4, torch 2.15.0 CPU,
#                                        twin/requirements.txt), on a login node (compute nodes have no internet)
#   bash orc.sh submit PLAN [BRANCH]     a plan's jobs with runs left, as one job array (PLAN relative to the repo's
#                                        root, e.g. twin/out/bench/plans/full-orc.json; BRANCH claude/twin-repro)
#   bash orc.sh status [PLAN]            the queue, then what each of the plan's jobs has left
#   bash orc.sh pack PLAN                what fetch brings back: the staged rows, GP checks, manifests and
#                                        PROVENANCE.json files, MANIFEST.csv, scrubbed, as one tarball
#   bash orc.sh fetch PLAN               ON THE RUNNER, in this repo's checkout: pack over the open connection, copy,
#                                        unpack, fold the rows in with twin/ci/twin_slices.py fold (needs ORC_RUN_DIR,
#                                        the session folder as the remote shell sees it, e.g. ~/cnt_hpc/runs/72-123)
#   bash orc.sh rerun PLAN RUN_ID ...    on a compute node (the plan's CONSTRAINT), rerun rows the plan made and
#                                        compare them bit for bit with what was staged (twin_rerun.sbatch): the check
#                                        of BRIEF.md step 6 when ORC's CPU is not the runner's
#   bash orc.sh chain PLAN               a chained plan: each plan job's chain so far, its core-hours, each row's day
#   bash orc.sh pack-ckpt PLAN           every kept checkpoint (ckpt/<run id>/keep/, DONE.json), CHECKPOINTS.csv, the
#                                        chain ledgers and settings.env as one zstd tarball for the lab's archive
#                                        (CLAUDE.md, ORC data retention); prints its path, sha256 and size
#   bash orc.sh chain-next PLAN_DIR JOB  (a chained job calls it as it starts) queue the plan job's next job, to start
#                                        once this one has ended (--dependency=afterany)
#
# Chained plans (issue 72, 2026-12-23; rows that checkpoint, twin/checkpoint.py): a plan cut with twin/orc/chain_plan.py
# ("chain": true), or any plan submitted with CHAIN=1. Each row saves its state into PLAN_DIR/ckpt/<run id>/ every
# TWIN_CKPT_EVERY_S seconds (1800) and keeps every checkpoint it writes (keep/call<N>.bin, hard links); it stops
# cleanly before the job's limit, on Slurm's warning (--signal=B:USR1@CHAIN_WARN_S, default 1800 s) or the deadline
# the job works out from its own time left less STAGE_MARGIN_S (600 s). Each job holds a lock (one job a plan job at a
# time), asks twin_orc.py chain-gate whether its chain goes on, and queues its successor at once with the first
# submit's settings (PLAN_DIR/settings.env), so a job killed before its end still has one. At its end twin_orc.py
# chain lists every new checkpoint with its sha256 (PLAN_DIR/CHECKPOINTS.csv; PROVENANCE.json lists them too), adds
# the job and its core-hours (elapsed times CPUs) to PLAN_DIR/chain/job-<k>.csv and writes the verdict the
# successor's gate reads: continue (a row advanced), done, or stop (no row advanced in a job of at least CHAIN_MIN_S,
# 2 x TWIN_CKPT_EVERY_S + 1800 s; shorter jobs without progress, cut by preemption or a node problem, may repeat
# CHAIN_SHORT_MAX=3 times; at most CHAIN_MAX=40 jobs). A successor whose gate says stop or done leaves at once.
# Chained plans need CONSTRAINT (a row resumes only on the CPU model that started it) and run with --no-requeue.
# twin/orc/CHAINS.md has the commands, the costs and what standby needs.
#
# Where things live (CLAUDE.md, BYU supercomputer): the shared partial clone ~/autonomous-cnt-growth (never check a
# branch out in it); this session's folder RUN_DIR = ~/cnt_hpc/runs/<thread>-<run id> with its own worktree at
# RUN_DIR/repo (this script's checkout); a plan's jobs under RUN_DIR/twin/<plan>/jobs/job-<k>, one worktree each, at
# the commit the plan was first submitted from; logs in RUN_DIR/logs. The environment cnt-twin is a shared install.
# Settings from the environment: TIME (24:00:00), CPUS (4), MEM (16G), QOS (none: ORC chooses), CONSTRAINT (e.g.
# zen3 for m12's AMD nodes), THROTTLE (most array tasks at once), HOURS (else TIME less the longest row on ORC and
# 15 min), ORC_FACTOR (an ORC core's time over the runner's, 1.5; the smoke job's GP check measures it), TWIN_CROSS_CPU
# (1: accept a node of another CPU model where only torch's arithmetic differs; BRIEF.md step 2),
# REPO (~/autonomous-cnt-growth), RUN_DIR, TWIN_ENV (cnt-twin), TIERS (only those tiers' jobs, for a plan whose jobs
# carry one: submitted, and given worktrees), JOBS (only those plan jobs, e.g. a smoke job: JOBS=30), TWIN_SPARSE (1 or a patterns file: sparse job worktrees, add_worktree).
# submit is safe to repeat and is how a task that failed, was cancelled or hit its limit gets its runs done.

set -eo pipefail

ACTION="${1:-}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TOP="$(git -C "$HERE" rev-parse --show-toplevel 2>/dev/null || (cd "$HERE/../.." && pwd))"
export REPO="${REPO:-$HOME/autonomous-cnt-growth}"
if [ -z "${RUN_DIR:-}" ] && [ "$(basename "$TOP")" = "repo" ]; then
    RUN_DIR="$(dirname "$TOP")"
fi
export RUN_DIR
export TWIN_ENV="${TWIN_ENV:-cnt-twin}"
TWIN_BRANCH="claude/twin-repro"

die() { echo "$*" >&2; exit 1; }

# Home paths, the username and the numeric user id out of anything shown in a public thread.
scrub() {
    local uid; uid="$(id -u)"
    sed -e "s#$HOME#~#g" -e "s#\b${USER:-__no_user__}\b#<user>#g" -e "s#\b$uid\b#<uid>#g"
}

ensure_repo() {  # a partial clone: every branch's history, file contents fetched when a checkout needs them
    [ -d "$REPO/.git" ] || git clone -q --filter=blob:none \
        https://github.com/vertical-cloud-lab/autonomous-cnt-growth.git "$REPO"
}

add_worktree() {  # PATH COMMIT: a detached worktree of REPO at COMMIT. TWIN_SPARSE=1 checks out everything but the
    # folders the twin never reads (twin/orc/sparse-worktree.txt: CAD, media, the shop, the other simulations' cases),
    # about a third of the repo's files, for the file-count limits of home and scratch (issue 72, 2026-12-29); or
    # TWIN_SPARSE=<patterns file, relative to this checkout's root> (twin/orc/sparse-c70-rerun.txt also leaves out
    # rows files, so twin.bench makes those run ids again). Git sees a sparse worktree as clean, so the code-tree
    # check and the rows' seed records are the same.
    local pat="${TWIN_SPARSE:-0}"
    if [ "$pat" != 0 ]; then
        [ "$pat" = 1 ] && pat="twin/orc/sparse-worktree.txt"
        [ -f "$TOP/$pat" ] || die "TWIN_SPARSE: no patterns file $pat in this checkout"
        git -C "$REPO" worktree add -q --no-checkout --detach "$1" "$2"
        git -C "$1" sparse-checkout set --no-cone --stdin <"$TOP/$pat"
        git -C "$1" read-tree -mu HEAD
    else
        git -C "$REPO" worktree add -q --detach "$1" "$2"
    fi
}

need_run_dir() {
    [ -n "${RUN_DIR:-}" ] || die "set RUN_DIR to this session's folder (~/cnt_hpc/runs/<thread>-<run id>)"
    mkdir -p "$RUN_DIR/logs" "$RUN_DIR/twin"
}

setup() {  # the pinned environment of twin-slices.yml
    local branch="${1:-$TWIN_BRANCH}" req
    ensure_repo
    git -C "$REPO" fetch -q origin "$branch"
    req="$(mktemp)"
    git -C "$REPO" show FETCH_HEAD:twin/requirements.txt > "$req"
    module load miniforge3
    eval "$(conda shell.bash hook)"
    if conda env list | awk '{print $1}' | grep -qx "$TWIN_ENV"; then
        echo "environment $TWIN_ENV exists; to rebuild: conda env remove -n $TWIN_ENV"
    else
        mamba create -y -q -n "$TWIN_ENV" -c conda-forge python=3.14.4
        conda activate "$TWIN_ENV"
        export PIP_TIMEOUT=600 PIP_RETRIES=2 PIP_DISABLE_PIP_VERSION_CHECK=1
        python -m pip install -q --index-url https://download.pytorch.org/whl/cpu torch==2.15.0
        grep -v '^torch==' "$req" > "$req.notorch"
        python -m pip install -q -r "$req.notorch"
        conda deactivate
    fi
    conda activate "$TWIN_ENV"
    python -c 'import sys, numpy, scipy, torch, botorch, gpytorch; print("python", "%d.%d.%d" % sys.version_info[:3], "numpy", numpy.__version__, "scipy", scipy.__version__, "torch", torch.__version__, "botorch", botorch.__version__, "gpytorch", gpytorch.__version__); sys.exit(sys.version_info[:3] != (3, 14, 4))'
    rm -f "$req" "$req.notorch"
}

hours_for() {  # TIME PLAN -> twin.bench --hours: the limit less the plan's longest row on ORC (its runner hours times
    # ORC_FACTOR, the measured one committed with the plan or 1.5 before any is, with 20 % to spare) and 15 min: a row
    # started later can't finish
    python3 - "$1" "$2" <<'PY'
import json, os, sys
t, plan = sys.argv[1], json.load(open(sys.argv[2]))
f = float(os.environ.get("ORC_FACTOR", "1.5"))
if "-" in t:
    dd, rest = t.split("-", 1)
    p = [int(x) for x in rest.split(":")] + [0, 0]
    secs = int(dd) * 86400 + p[0] * 3600 + p[1] * 60 + p[2]
else:
    p = [int(x) for x in t.split(":")]
    secs = p[0] * 60 if len(p) == 1 else p[0] * 60 + p[1] if len(p) == 2 else p[0] * 3600 + p[1] * 60 + p[2]
longest = max([j.get("max_row_h", 0.0) for j in plan["jobs"]] + [0.0])
print(f"{max(0.25, secs / 3600 - 1.2 * f * longest - 0.25):.2f}")
PY
}

plan_dir() {  # PLAN -> its folder under RUN_DIR/twin (after the first submit)
    local file; file="$(basename "$1")"
    [ -f "$RUN_DIR/twin/.plans/$file" ] || die "no plan $file submitted from this session folder yet"
    echo "$RUN_DIR/twin/$(cat "$RUN_DIR/twin/.plans/$file")"
}

save_settings() {  # PLAN_DIR: what a chained plan's later jobs are submitted with (chain-next sources it)
    local d="$1" v
    : > "$d/settings.env"
    for v in TIME CPUS MEM QOS CONSTRAINT THROTTLE ORC_FACTOR TWIN_CROSS_CPU TWIN_ENV HOURS CHAIN_WARN_S \
        TWIN_CKPT_EVERY_S CHAIN_MAX CHAIN_SHORT_MAX CHAIN_MIN_S STAGE_MARGIN_S; do
        printf '%s=%q\n' "$v" "${!v:-}" >> "$d/settings.env"
    done
}

chain_exports() {  # the --export list of a chained plan's job (the plan's own settings are added by the caller)
    echo "TWIN_CHAIN=1,TWIN_TIME=$TIME,TWIN_CKPT_EVERY_S=${TWIN_CKPT_EVERY_S:-1800},CHAIN_MAX=${CHAIN_MAX:-40},CHAIN_SHORT_MAX=${CHAIN_SHORT_MAX:-3},CHAIN_MIN_S=${CHAIN_MIN_S:-},STAGE_MARGIN_S=${STAGE_MARGIN_S:-600},CPUS=$CPUS"
}

submit() {  # PLAN [BRANCH]
    local plan_rel="$1" branch="${2:-$TWIN_BRANCH}" file name d commit tree want queued todo hours k chained
    [ -n "$plan_rel" ] || die "usage: orc.sh submit twin/out/bench/plans/<plan>.json [branch]"
    need_run_dir
    TIME="${TIME:-24:00:00}" MEM="${MEM:-16G}" CPUS="${CPUS:-4}" QOS="${QOS:-}"
    ensure_repo
    file="$(basename "$plan_rel")"
    mkdir -p "$RUN_DIR/twin/.plans"
    if [ -f "$RUN_DIR/twin/.plans/$file" ]; then
        name="$(cat "$RUN_DIR/twin/.plans/$file")"
    else  # first submit: fix the commit, copy the plan, check the code
        git -C "$REPO" fetch -q origin "$branch"
        commit="$(git -C "$REPO" rev-parse FETCH_HEAD)"
        local tmp; tmp="$(mktemp -d)"
        git -C "$REPO" show "$commit:$plan_rel" > "$tmp/$file"
        name="$(python3 "$HERE/twin_orc.py" name "$tmp/$file")"
        want="$(python3 "$HERE/twin_orc.py" tree "$tmp/$file")"
        tree="$(python3 -c 'import pathlib, sys
sys.path.insert(0, sys.argv[2])
import twin_slices as T
T.ROOT = pathlib.Path(sys.argv[3])
print(T.code_tree(sys.argv[1]))' "$commit" "$TOP/twin/ci" "$REPO")"
        [ "$tree" = "$want" ] || die "$branch's code is $tree, and $file was made for $want: re-cut the plan on this code first"
        d="$RUN_DIR/twin/$name"
        [ ! -e "$d" ] || die "${d/#"$HOME"/\~} exists for another plan file; move it first"
        mkdir -p "$d/jobs" "$d/stage"
        mv "$tmp/$file" "$d/$file"
        rmdir "$tmp"
        echo "$commit" > "$d/commit"
        echo "$branch" > "$d/branch"
        echo "$plan_rel" > "$d/plan_rel"
        echo "$name" > "$RUN_DIR/twin/.plans/$file"
        echo "$name: plan fixed at $branch ${commit:0:7} (code tree $tree)"
    fi
    d="$RUN_DIR/twin/$name"
    commit="$(cat "$d/commit")"
    # one worktree a job (only the TIERS asked for), made here on the login node: a compute node can't fetch the
    # files a checkout needs; TWIN_SPARSE=1 makes them sparse (add_worktree)
    for k in $(python3 "$HERE/twin_orc.py" jobs "$d/$file"); do
        [ -d "$d/jobs/job-$k" ] || add_worktree "$d/jobs/job-$k" "$commit"
    done
    queued="$(squeue --me -h -r -o "%j %K" | awk -v n="cnt-twin-$name" '$1 == n && $2 ~ /^[0-9]+$/ {print $2}' |
        paste -sd, -)"
    todo="$(python3 "$HERE/twin_orc.py" todo "$d" --exclude "$queued")"
    if [ -z "$todo" ]; then
        echo "$name: nothing to submit (queued: ${queued:-none}); bash orc.sh status $plan_rel"
        return 0
    fi
    if [ -z "${ORC_FACTOR:-}" ]; then  # ORC's factor as committed with the plan (twin/out/bench/orc_factor.json)
        ORC_FACTOR="$(git -C "$REPO" show "$commit:twin/out/bench/orc_factor.json" 2>/dev/null |
            python3 -c 'import json, sys; print(json.load(sys.stdin)["factor"])' 2>/dev/null)" || true
        export ORC_FACTOR="${ORC_FACTOR:-1.5}"
    fi
    chained="${CHAIN:-$(python3 -c 'import json, sys; print(1 if json.load(open(sys.argv[1])).get("chain") else 0)' "$d/$file")}"
    if [ "$chained" = 1 ]; then
        # rows checkpoint and every row starts at once (the deadline stops it, the next job resumes it); one CPU model
        [ -n "${CONSTRAINT:-}" ] || die "a chained plan needs CONSTRAINT (e.g. zen3): a row resumes only on the CPU model that started it"
        hours="${HOURS:-$(python3 -c 'import sys; print(f"{max(0.25, int(sys.argv[1]) / 3600 - 0.5):.2f}")' "$(python3 "$HERE/twin_orc.py" seconds "$TIME")")}"
        CHAIN_WARN_S="${CHAIN_WARN_S:-1800}"
        HOURS="$hours"
        save_settings "$d"
        cd "$RUN_DIR"
        echo "$name: submitting chained jobs $todo (TIME=$TIME a job, checkpoints every ${TWIN_CKPT_EVERY_S:-1800} s, warning at $CHAIN_WARN_S s, CPUS=$CPUS, MEM=$MEM, QOS=${QOS:-none, ORC chooses}, CONSTRAINT=$CONSTRAINT)"
        sbatch --job-name="cnt-twin-$name" --array="$todo${THROTTLE:+%$THROTTLE}" --time="$TIME" --cpus-per-task="$CPUS" \
            --mem="$MEM" ${QOS:+--qos="$QOS"} --constraint="$CONSTRAINT" --signal="B:USR1@$CHAIN_WARN_S" --no-requeue \
            --export="ALL,PLAN_FILE=$d/$file,PLAN_NAME=$name,PLAN_DIR=$d,TWIN_HOURS=$hours,TWIN_ENV=$TWIN_ENV,ORC_HERE=$HERE,CONSTRAINT=$CONSTRAINT,$(chain_exports)" \
            "$HERE/twin_slices.sbatch" | scrub
        return 0
    fi
    hours="${HOURS:-$(hours_for "$TIME" "$d/$file")}"
    cd "$RUN_DIR"
    echo "$name: submitting jobs $todo (TIME=$TIME, --hours $hours at ORC_FACTOR=$ORC_FACTOR, CPUS=$CPUS, MEM=$MEM, QOS=${QOS:-none, ORC chooses}${CONSTRAINT:+, CONSTRAINT=$CONSTRAINT})"
    sbatch --job-name="cnt-twin-$name" --array="$todo${THROTTLE:+%$THROTTLE}" --time="$TIME" --cpus-per-task="$CPUS" \
        --mem="$MEM" ${QOS:+--qos="$QOS"} ${CONSTRAINT:+--constraint="$CONSTRAINT"} \
        --export="ALL,PLAN_FILE=$d/$file,PLAN_NAME=$name,PLAN_DIR=$d,TWIN_HOURS=$hours,TWIN_ENV=$TWIN_ENV,ORC_HERE=$HERE,CONSTRAINT=${CONSTRAINT:-}" \
        "$HERE/twin_slices.sbatch" | scrub
}

chain_next() {  # PLAN_DIR JOB, from inside a chained job: the plan job's next job, once this one has ended
    local d="$1" k="$2" file name
    [ -f "$d/settings.env" ] || die "no settings.env in ${d/#"$HOME"/\~}: was the plan submitted as chained?"
    # shellcheck disable=SC1091
    source "$d/settings.env"
    file="$(basename "$(python3 -c 'import glob, sys; print(glob.glob(sys.argv[1] + "/*.json")[0])' "$d")")"
    name="$(basename "$d")"
    [ -n "$RUN_DIR" ] || RUN_DIR="$(dirname "$(dirname "$d")")"
    cd "$RUN_DIR"
    env -u TWIN_DEADLINE -u TWIN_STOP_FILE -u TWIN_CKPT_DIR -u TWIN_PLAN_ID \
        sbatch --job-name="cnt-twin-$name" --array="$k" --time="$TIME" --cpus-per-task="$CPUS" --mem="$MEM" \
        ${QOS:+--qos="$QOS"} --constraint="$CONSTRAINT" --signal="B:USR1@${CHAIN_WARN_S:-1800}" --no-requeue \
        ${SLURM_JOB_ID:+--dependency=afterany:$SLURM_JOB_ID} \
        --export="ALL,PLAN_FILE=$d/$file,PLAN_NAME=$name,PLAN_DIR=$d,TWIN_HOURS=$HOURS,TWIN_ENV=${TWIN_ENV:-cnt-twin},ORC_HERE=$HERE,CONSTRAINT=$CONSTRAINT,TWIN_CROSS_CPU=${TWIN_CROSS_CPU:-},$(chain_exports)" \
        "$HERE/twin_slices.sbatch" | scrub
}

chain_status() {  # PLAN
    need_run_dir
    python3 "$HERE/twin_orc.py" chain-status "$(plan_dir "$1")" | scrub
}

pack_ckpt() {  # PLAN -> a zstd tarball of every kept checkpoint, the list and the ledgers; prints its path and sha256
    local d name stamp out list
    need_run_dir
    d="$(plan_dir "$1")"
    name="$(basename "$d")"
    stamp="$(date -u +%Y%m%dT%H%M%SZ)"
    mkdir -p "$RUN_DIR/fetch"
    out="$RUN_DIR/fetch/twin-ckpt-$name-$stamp.tar.zst"
    list="$(mktemp)"
    (
        cd "$d"
        [ -d ckpt ] && find ckpt \( -path "*/keep/call*.bin" -o -name DONE.json \) -type f | sort
        ls -d CHECKPOINTS.csv chain/job-*.csv settings.env 2>/dev/null || true
    ) >"$list"
    [ -s "$list" ] || die "no checkpoints kept under ${d/#"$HOME"/\~}"
    tar --zstd -cf "$out" -C "$d" -T "$list"
    rm -f "$list"
    echo "${out#"$HOME"/} $(sha256sum "$out" | cut -c1-64) $(stat -c %s "$out")"
}

status() {  # [PLAN]
    echo "## queue"
    squeue --me -o "%.12i %.24j %.9P %.10q %.8T %.10M %.10l %.6D %R" 2>/dev/null | scrub || true
    if [ -n "${1:-}" ]; then
        need_run_dir
        echo
        python3 "$HERE/twin_orc.py" status "$(plan_dir "$1")" | scrub
    fi
}

pack() {  # PLAN -> prints the tarball's path under the home directory
    local d stamp tmp out name
    need_run_dir
    d="$(plan_dir "$1")"
    name="$(basename "$d")"
    stamp="$(date -u +%Y%m%dT%H%M%SZ)"
    mkdir -p "$RUN_DIR/fetch"
    python3 "$HERE/twin_orc.py" manifest "$d" >&2
    tmp="$(mktemp -d "$RUN_DIR/fetch/.pack.XXXXXX")"
    mkdir -p "$tmp/rows"
    cp -r "$d/stage/." "$tmp/rows/"
    for f in commit branch plan_rel MANIFEST.csv CHECKPOINTS.csv settings.env; do [ -f "$d/$f" ] && cp "$d/$f" "$tmp/"; done
    [ -d "$d/chain" ] && mkdir -p "$tmp/chain" && cp "$d"/chain/*.csv "$tmp/chain/" 2>/dev/null || true
    cp "$RUN_DIR"/logs/cnt-twin-"$name"_*.out "$tmp/rows/" 2>/dev/null || true
    python3 "$HERE/twin_orc.py" scrub "$tmp" >&2
    out="$RUN_DIR/fetch/twin-$name-$stamp.tar.gz"
    tar -czf "$out" -C "$tmp" .
    rm -rf "$tmp" 2>/dev/null || true
    echo "${out#"$HOME"/}"
}

# pack's answer, the tarball's path, out of what ORC's login shell prints around it (its banner's color codes run
# into the next line)
packed_path() {
    sed 's/\x1b\[[0-9;]*[A-Za-z]//g' | { grep -oE '[A-Za-z0-9._/~-]*fetch/twin-[A-Za-z0-9._-]+\.tar\.gz' || true; } | tail -n1
}

fetch() {  # PLAN, on the runner
    local plan="$1" remote tmp name stamp
    [ -n "${ORC_RUN_DIR:-}" ] || die "set ORC_RUN_DIR to the session folder as ORC sees it ('\$HOME/cnt_hpc/runs/<thread>-<run id>' in single quotes: ORC's shell expands it, and a ~ there is not)"
    ssh -O check orc 2>/dev/null || die "fetch runs on the runner, where the ORC connection is open (ssh -O check orc failed)"
    [ -f "$TOP/$plan" ] || die "usage: orc.sh fetch twin/out/bench/plans/<plan>.json (on the plan's branch)"
    remote="$(ssh orc "bash -lc \"RUN_DIR=$ORC_RUN_DIR bash $ORC_RUN_DIR/repo/twin/orc/orc.sh pack $plan\"" \
        2> >(sed -E 's#/home/[^/[:space:]]+#~#g' >&2) | packed_path)"
    case "$remote" in */fetch/twin-*.tar.gz) ;; *) die "pack failed on ORC" ;; esac
    tmp="$(mktemp -d)"
    scp -q "orc:$remote" "$tmp/fetch.tar.gz"
    mkdir -p "$tmp/x"
    tar -xzf "$tmp/fetch.tar.gz" -C "$tmp/x"
    stamp="$(basename "$remote" .tar.gz)"
    stamp="${stamp##*-}"
    name="$(python3 "$HERE/twin_orc.py" name "$TOP/$plan")"
    (cd "$TOP" && python3 twin/ci/twin_slices.py fold "$tmp/x/rows" "$plan" "ORC fetch $stamp")
    mkdir -p "$TOP/twin/out/bench/orc/$name/$stamp"
    cp "$tmp/x/MANIFEST.csv" "$tmp/x/commit" "$TOP/twin/out/bench/orc/$name/$stamp/" 2>/dev/null || true
    cp "$tmp/x/CHECKPOINTS.csv" "$tmp/x/settings.env" "$TOP/twin/out/bench/orc/$name/$stamp/" 2>/dev/null || true
    [ -d "$tmp/x/chain" ] && cp -r "$tmp/x/chain" "$TOP/twin/out/bench/orc/$name/$stamp/" || true
    find "$tmp/x/rows" -maxdepth 1 -name 'cnt-twin-*.out' -exec cp {} "$TOP/twin/out/bench/orc/$name/$stamp/" \;
    sha256sum "$tmp/fetch.tar.gz" | cut -c1-64 > "$TOP/twin/out/bench/orc/$name/$stamp/bundle.sha256"
    echo "then: git add twin/out/bench/runs/*.slice-$name-*.jsonl twin/out/bench/slices/$name twin/out/bench/orc/$name"
    rm -rf "$tmp"
}

rerun() {  # PLAN RUN_ID ...
    local plan_rel="${1:-}" d
    [ -n "$plan_rel" ] && [ $# -gt 1 ] || die "usage: orc.sh rerun twin/out/bench/plans/<plan>.json RUN_ID [RUN_ID ...]"
    shift
    need_run_dir
    d="$(plan_dir "$plan_rel")"
    [ -d "$d/jobs/job-0" ] || die "no job worktree for this plan yet: submit it first"
    cd "$RUN_DIR"
    echo "rerunning $# rows of $(basename "$d") on a compute node${CONSTRAINT:+ (CONSTRAINT=$CONSTRAINT)}"
    sbatch --time="${TIME:-02:00:00}" ${QOS:+--qos="$QOS"} ${CONSTRAINT:+--constraint="$CONSTRAINT"} \
        --export="ALL,PLAN_DIR=$d,RERUN_IDS=$*,TWIN_ENV=$TWIN_ENV" "$HERE/twin_rerun.sbatch" | scrub
}

case "$ACTION" in
setup) setup "${2:-}" ;;
submit) submit "${2:-}" "${3:-}" ;;
status) status "${2:-}" ;;
pack) pack "${2:?usage: orc.sh pack PLAN}" ;;
fetch) fetch "${2:?usage: orc.sh fetch PLAN}" ;;
rerun) shift; rerun "$@" ;;
chain) chain_status "${2:?usage: orc.sh chain PLAN}" ;;
chain-next) chain_next "${2:?usage: orc.sh chain-next PLAN_DIR JOB}" "${3:?usage: orc.sh chain-next PLAN_DIR JOB}" ;;
pack-ckpt) pack_ckpt "${2:?usage: orc.sh pack-ckpt PLAN}" ;;
*)
    echo "usage: bash orc.sh {setup|submit|status|pack|fetch|rerun|chain|pack-ckpt|chain-next} ...; see the top of this file" >&2
    exit 2
    ;;
esac
