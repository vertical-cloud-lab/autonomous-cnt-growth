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
#
# Where things live (CLAUDE.md, BYU supercomputer): the shared partial clone ~/autonomous-cnt-growth (never check a
# branch out in it); this session's folder RUN_DIR = ~/cnt_hpc/runs/<thread>-<run id> with its own worktree at
# RUN_DIR/repo (this script's checkout); a plan's jobs under RUN_DIR/twin/<plan>/jobs/job-<k>, one worktree each, at
# the commit the plan was first submitted from; logs in RUN_DIR/logs. The environment cnt-twin is a shared install.
# Settings from the environment: TIME (24:00:00), CPUS (4), MEM (16G), QOS (none: ORC chooses), CONSTRAINT (e.g.
# zen3 for m12's AMD nodes), THROTTLE (most array tasks at once), HOURS (else TIME less the longest row on ORC and
# 15 min), ORC_FACTOR (an ORC core's time over the runner's, 1.5; the smoke job's GP check measures it), TWIN_CROSS_CPU
# (1: accept a node of another CPU model where only torch's arithmetic differs; BRIEF.md step 2),
# REPO (~/autonomous-cnt-growth), RUN_DIR, TWIN_ENV (cnt-twin).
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

submit() {  # PLAN [BRANCH]
    local plan_rel="$1" branch="${2:-$TWIN_BRANCH}" file name d commit tree want queued todo hours k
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
    # one worktree a job, made here on the login node: a compute node can't fetch the files a checkout needs
    for k in $(python3 "$HERE/twin_orc.py" jobs "$d/$file"); do
        [ -d "$d/jobs/job-$k" ] || git -C "$REPO" worktree add -q --detach "$d/jobs/job-$k" "$commit"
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
    hours="${HOURS:-$(hours_for "$TIME" "$d/$file")}"
    cd "$RUN_DIR"
    echo "$name: submitting jobs $todo (TIME=$TIME, --hours $hours at ORC_FACTOR=$ORC_FACTOR, CPUS=$CPUS, MEM=$MEM, QOS=${QOS:-none, ORC chooses}${CONSTRAINT:+, CONSTRAINT=$CONSTRAINT})"
    sbatch --job-name="cnt-twin-$name" --array="$todo${THROTTLE:+%$THROTTLE}" --time="$TIME" --cpus-per-task="$CPUS" \
        --mem="$MEM" ${QOS:+--qos="$QOS"} ${CONSTRAINT:+--constraint="$CONSTRAINT"} \
        --export="ALL,PLAN_FILE=$d/$file,PLAN_NAME=$name,PLAN_DIR=$d,TWIN_HOURS=$hours,TWIN_ENV=$TWIN_ENV,ORC_HERE=$HERE,CONSTRAINT=${CONSTRAINT:-}" \
        "$HERE/twin_slices.sbatch" | scrub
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
    for f in commit branch plan_rel MANIFEST.csv; do [ -f "$d/$f" ] && cp "$d/$f" "$tmp/"; done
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
*)
    echo "usage: bash orc.sh {setup|submit|status|pack|fetch|rerun} ...; see the top of this file" >&2
    exit 2
    ;;
esac
