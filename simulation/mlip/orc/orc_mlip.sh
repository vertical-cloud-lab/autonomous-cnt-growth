#!/bin/bash
# Run 11 (MLIPs) on BYU's supercomputer (ORC): the login-node entry point, after byu-vcl's hpc/byu_rc/orc.sh. The
# gated ORC session calls it over its open SSH connection,
#   ssh orc 'bash -lc "bash ~/autonomous-cnt-growth/simulation/mlip/orc/orc_mlip.sh status"'
# BRIEF.md says what to run, in which order, what to check and what to bring back; README.md has the sizing, the
# gate and what each job keeps.
#
#   orc_mlip.sh setup [FAMILY ...]       login node (compute nodes have no internet): the partial clone at BRANCH's tip
#                                        (or REF), the conda environments (setup_env.sh), DeepCNT-22 (fetch_models.sh,
#                                        sha256-checked), every foundation model's weights (prefetch_models.py) and
#                                        models.json (sha256 of every model file, an input of every job)
#   orc_mlip.sh smoke                    J0, one L40S for at most 1.5 h (smoke_gpu.sbatch)
#   orc_mlip.sh size [PICK]              the GPU-hour table for J1 to J3 from J0's measured speeds (size_jobs.py)
#   orc_mlip.sh submit production [PICK ENV]
#                                        all six jobs of the campaign with the gate (README.md, "The gate"): j1a, j3
#                                        and j1x (XPICKS) now; j1check after j1a (CHECK_DEP, default afterany); j1b,
#                                        j1c segment 1 and j2 afterok on j1check; j1c segment 2 aftercorr on segment 1
#                                        (task i continues run i from its restart file). PICK ENV default
#                                        grace-2l-omat grace, J0's pick for J2 and J3.
#   orc_mlip.sh submit gated [PICK ENV]  j1check, j1b, j1c and j2 only (after j1a ran, or to rerun a failed gate
#                                        with J1CHECK_ARGS)
#   orc_mlip.sh submit j1a|j1b|j1c|j1check | j2|j3|j1x PICK ENV
#                                        one job; DEP (a Slurm dependency such as afterok:123) chains it
#   orc_mlip.sh tree [CAMPAIGN]          the campaign's jobs as a dependency tree, with Slurm states and reasons
#   orc_mlip.sh status [CAMPAIGN]        the tree, each J1 run's progress and the quota
#   orc_mlip.sh pack [CAMPAIGN] [--all]  finished runs into scrubbed tar.zst bundles of at most 4.5 GB, bundles.csv
#                                        and the campaign's MANIFEST.csv (pack.py); prints work-relative paths only
#   orc_mlip.sh fetch [CAMPAIGN [OPTS]]  ON THE RUNNER, in this repo's checkout: pack over the open connection, then
#                                        pack.py fetch (bundles that fit the runner's disk, sha256-checked; small
#                                        files into results/CAMPAIGN/files; artifact slots encrypted to the ORC-data
#                                        and transcript keys, with MANIFEST.csv.age; plain Box and OneDrive copies
#                                        when their links are set; DATA.md). Installs the pinned age and, when a
#                                        link is set, Playwright (UPLOAD_PYTHON) if the runner lacks them. OPTS go
#                                        to pack.py fetch (--max-bundles N: at most N bundles this time).
#   orc_mlip.sh pack smoke | fetch smoke J0's results, the same way (its directories under smoke/ are the runs)
#   orc_mlip.sh upload-test              ON THE RUNNER: one small file, ORC_upload-test_<UTC>.txt, to Box and to
#                                        OneDrive through each link that is set (request_upload.py; Box's Terms of
#                                        Service box ticked); exit 1 unless every page confirmed
#
# Campaign: CAMPAIGN (default prod1) is one round of production jobs, in $MLIP_WORK/campaigns/CAMPAIGN with
# logs/ (Slurm output), jobs.csv (every submission: job id, dependency, commit, command line) and a directory
# per job type. submit is safe to repeat: a job with the same name queued or running is not submitted again, a
# finished run is skipped and an unfinished J1 run continues from its newest restart file.
# Settings from the environment: REPO (default ~/autonomous-cnt-growth), BRANCH (default claude/simulation-wave),
# MLIP_WORK (default ~/cnt_hpc/mlip), GPUS (default l40s:1), PACK (J1 runs per GPU, default 1), PS (J2 ps, 500),
# XPICKS (J1x potentials, default "orb-v3-c-inf-mpa:orb grace-2l-omat:grace"), CHECK_DEP (afterany or afterok),
# KILL_INVALID (yes: Slurm cancels a job whose dependency can never be met, so a failed gate leaves no pending
# jobs), J1CHECK_ARGS (check_j1.py options), TIME_<JOB> (Slurm --time per job, for example TIME_J1B=12:00:00),
# REF (setup: a commit on BRANCH instead of its tip).
# No QOS is set: ORC picks one (the L40S partition accepts gpu, gstandby and standby).
set -eo pipefail
ACTION="${1:-}"
WHAT="${2:-}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export REPO="${REPO:-$HOME/autonomous-cnt-growth}"
BRANCH="${BRANCH:-claude/simulation-wave}"
export MLIP_WORK="${MLIP_WORK:-$HOME/cnt_hpc/mlip}"
W="$MLIP_WORK"
M="$REPO/simulation/mlip"
GPUS="${GPUS:-l40s:1}"
ORC_REPO_PATH="${ORC_REPO_PATH:-~/autonomous-cnt-growth}"   # fetch: the clone on ORC, as the remote shell sees it
export CAMPAIGN="${CAMPAIGN:-prod1}"
case "$ACTION" in tree | status | pack | fetch) [ -n "$WHAT" ] && [ "${WHAT#-}" = "$WHAT" ] && CAMPAIGN="$WHAT" ;; esac
C="$W/campaigns/$CAMPAIGN"
# Slurm time limits: about 4 times J0's hours per run for the short jobs, 24 h for j1c's first segment (README.md)
TIME_J1A="${TIME_J1A:-06:00:00}" TIME_J1B="${TIME_J1B:-16:00:00}" TIME_J1C="${TIME_J1C:-24:00:00}"
TIME_J1C2="${TIME_J1C2:-24:00:00}" TIME_J2="${TIME_J2:-10:00:00}" TIME_J3="${TIME_J3:-08:00:00}"
TIME_J1X="${TIME_J1X:-04:00:00}" TIME_J1CHECK="${TIME_J1CHECK:-01:00:00}"
XPICKS="${XPICKS:-orb-v3-c-inf-mpa:orb grace-2l-omat:grace}"

die() { echo "$*" >&2; exit 1; }

# Home paths, the username and the numeric user id out of anything shown in a public thread.
scrub() {
    local uid; uid="$(id -u)"
    if [ -n "${USER:-}" ]; then
        sed -e "s#$HOME#~#g" -e "s#/home/[^/[:space:]]*#~#g" -e "s#\b$USER\b#<user>#g" -e "s#/run/user/$uid#/run/user/<uid>#g"
    else
        sed -e "s#$HOME#~#g" -e "s#/home/[^/[:space:]]*#~#g" -e "s#/run/user/$uid#/run/user/<uid>#g"
    fi
}
conda_on() { module load miniforge3 > /dev/null 2>&1 || true; eval "$(conda shell.bash hook)"; }
queued() { squeue --me -h -n "$1" -o %i 2> /dev/null | grep -q .; }
commit() { git -C "$REPO" rev-parse HEAD 2> /dev/null || echo unknown; }

# sbatch with the campaign's settings; records the submission in $C/jobs.csv and prints the job id.
#   sb WHAT NAME DEPENDENCY ARRAY TIME GPU(yes/no) SCRIPT [VAR=VALUE ...]
sb() {
    local what=$1 name=$2 dep=$3 array=$4 time=$5 gpu=$6 script=$7 jid
    shift 7
    local -a args=(--parsable --job-name="$name" --time="$time" --output="$C/logs/%x_%A_%a.out")
    [ -n "$array" ] && args+=(--array="$array") || args[3]="--output=$C/logs/%x_%j.out"
    [ "$gpu" = yes ] && args+=(--gpus="$GPUS")
    [ -n "$dep" ] && args+=(--dependency="$dep" --kill-on-invalid-dep="${KILL_INVALID:-yes}")
    mkdir -p "$C/logs"
    [ -f "$C/jobs.csv" ] || echo "submitted_utc,campaign,what,job_id,name,dependency,array,time,commit,script,settings" \
        > "$C/jobs.csv"
    # the settings go through the environment (--export=ALL), never through --export's comma list
    export MLIP_SUBMIT_CMD="orc_mlip.sh $ACTION ${WHAT} | sbatch ${args[*]} $script | $*"
    jid="$(cd "$C" && env "$@" REPO="$REPO" MLIP_WORK="$W" CAMPAIGN="$CAMPAIGN" sbatch "${args[@]}" --export=ALL "$M/orc/$script")"
    jid="${jid%%;*}"
    [ -n "$jid" ] || die "sbatch gave no job id for $what"
    echo "$(date -u +%Y-%m-%dT%H:%M:%SZ),$CAMPAIGN,$what,$jid,$name,${dep:-none},${array:-none},$time,$(commit),$script,$(echo "$*" | tr ',' ';')" \
        >> "$C/jobs.csv"
    echo "$jid"
}

j1_tasks() {  # the array range for a J1 set: one task per PACK rows of j1_runs.csv (or J1_RUNS)
    local n pack
    n="$(awk -F, -v s="$1" 'NR > 1 && $1 == s' "${J1_RUNS:-$M/orc/j1_runs.csv}" | wc -l)"
    pack="${PACK:-1}"
    [ "$n" -gt 0 ] || die "no rows for $1 in j1_runs.csv"
    echo "0-$(( (n + pack - 1) / pack - 1 ))"
}

setup() {
    [ -d "$REPO/.git" ] || git clone -q --filter=blob:none --no-checkout \
        https://github.com/vertical-cloud-lab/autonomous-cnt-growth.git "$REPO"
    git -C "$REPO" fetch -q origin "$BRANCH"
    git -C "$REPO" checkout -q --detach "${REF:-FETCH_HEAD}"   # REF: a commit on BRANCH, to pin the brief's version
    echo "repo at $(git -C "$REPO" rev-parse --short HEAD) ($BRANCH)"
    mkdir -p "$W/logs" "$W/models" "$W/env"
    bash "$M/orc/setup_env.sh" "${@:2}"
    bash "$M/orc/fetch_models.sh" "$W/models"
    conda_on
    local fam bad=0
    for fam in $( [ $# -gt 1 ] && echo "${@:2}" || echo deepmd orb grace sevenn mace ); do
        conda activate "mlip-$fam" || { bad=1; continue; }
        DEEPCNT_PB="$W/models/deepcnt-22.pb" python -I "$M/orc/prefetch_models.py" --family "$fam" 2>&1 | scrub || bad=1
        conda deactivate
    done
    # sha256 of every model file the jobs load (DeepCNT-22 and the foundation-model caches): an input of every job
    python3 -I "$M/orc/provenance.py" models "$W/models" ~/.cache/orb ~/.cache/grace ~/.cache/mace \
        ~/.cache/sevenn ~/.cache/torch/hub --out "$W/models/models.json.new" && mv "$W/models/models.json.new" "$W/models/models.json"
    [ "$bad" -eq 0 ] && echo "setup done" || die "setup: a family failed (above)"
}

smoke() {
    local stamp out jid
    stamp="$(date -u +%Y%m%dT%H%M%SZ)"
    out="$W/smoke/$stamp"
    mkdir -p "$out" "$W/smoke/logs"
    echo "$stamp" > "$out/stamp.txt"
    git -C "$REPO" rev-parse HEAD > "$out/commit.txt"
    export MLIP_SUBMIT_CMD="orc_mlip.sh smoke | sbatch --gpus=$GPUS ${TIME:+--time=$TIME} smoke_gpu.sbatch"
    jid="$(cd "$W" && env REPO="$REPO" OUT="$out" MLIP_WORK="$W" sbatch --parsable --gpus="$GPUS" ${TIME:+--time=$TIME} \
        --output="$W/smoke/logs/%x_%j.out" --export=ALL "$M/orc/smoke_gpu.sbatch")"
    echo "$jid" > "$out/jobs.txt"
    ln -sfn "$out" "$W/smoke/latest"
    echo "J0 submitted as job $jid; results in ${out/#$HOME/\~}"
}

size() {
    conda_on
    python3 "$M/orc/size_jobs.py" "$W/smoke/latest/throughput.json" ${WHAT:+--pick "$WHAT"} --json "$W/sizing.json"
}

submit_one() {  # WHAT [PICK ENV]; DEP from the environment
    local what=$1 pick=${2:-} env=${3:-} name script
    case "$what" in
    j1a | j1b | j1c)
        [ -f "${DEEPCNT_PB:-$W/models/deepcnt-22.pb}" ] || die "no DeepCNT-22: orc_mlip.sh setup"
        name="mlip-$what"
        queued "$name" && { echo "$name is queued or running; not submitted again" >&2; return 0; }
        local tv="TIME_${what^^}"
        sb "$what" "$name" "${DEP:-}" "$(j1_tasks "$what")" "${!tv}" yes csupply.sbatch SET="$what" PACK="${PACK:-1}"
        ;;
    j1check)
        name="mlip-j1check"
        queued "$name" && { echo "$name is queued or running; not submitted again" >&2; return 0; }
        sb j1check "$name" "${DEP:-}" "" "$TIME_J1CHECK" no j1check.sbatch SET=j1a "J1CHECK_ARGS=${J1CHECK_ARGS:-}"
        ;;
    j2 | j3 | j1x)
        [ -n "$pick" ] && [ -n "$env" ] || die "usage: orc_mlip.sh submit $what PICK ENV (for example grace-2l-omat grace)"
        name="mlip-$what-$pick"   # one job per job type and potential (J1x runs for two potentials)
        queued "$name" && { echo "$name is queued or running; not submitted again" >&2; return 0; }
        case "$what" in
        j2) sb j2 "$name" "${DEP:-}" "${ARRAY_J2:-0-5}" "$TIME_J2" yes fm_gas.sbatch PICK="$pick" ENV="$env" PS="${PS:-500}" ;;
        j3) sb j3 "$name" "${DEP:-}" "${ARRAY_J3:-0-5}" "$TIME_J3" yes melt.sbatch PICK="$pick" ENV="$env" ;;
        j1x) sb "j1x-$pick" "$name" "${DEP:-}" "${ARRAY_J1X:-0-3}" "$TIME_J1X" yes xsupply.sbatch PICK="$pick" ENV="$env" ;;
        esac
        ;;
    *) die "usage: orc_mlip.sh submit production|gated [PICK ENV] | j1a|j1b|j1c|j1check | j2|j3|j1x PICK ENV" ;;
    esac
}

running_id() {  # the job id of NAME if it is queued or running
    squeue --me -h -n "$1" -o %i 2> /dev/null | head -n 1 | sed 's/_.*//'
}

submit_gated() {  # PICK ENV J1A_ID: the check and the three big jobs behind it
    local pick=$1 env=$2 j1a=$3 chk j1b j1c1 j1c2 j2
    if [ -n "$j1a" ]; then
        chk="$(DEP="${CHECK_DEP:-afterany}:$j1a" submit_one j1check)"
    else
        chk="$(DEP="" submit_one j1check)"
    fi
    [ -n "$chk" ] || chk="$(running_id mlip-j1check)"
    j1b="$(DEP="afterok:$chk" submit_one j1b)"
    j1c1="$(DEP="afterok:$chk" submit_one j1c)"
    if [ -n "$j1c1" ]; then
        j1c2="$(DEP="aftercorr:$j1c1" TIME_J1C="$TIME_J1C2" sb_seg2)"
    fi
    j2="$(DEP="afterok:$chk" submit_one j2 "$pick" "$env")"
    echo "j1check $chk (${CHECK_DEP:-afterany} on j1a ${j1a:-none}); j1b ${j1b:-not submitted}, j1c ${j1c1:-not submitted}" \
        "then ${j1c2:-none}, j2 ${j2:-not submitted} (afterok on j1check)"
}

sb_seg2() {  # j1c's second segment: same runs, continued from their restart files (aftercorr on segment 1)
    sb j1c-2 mlip-j1c-2 "$DEP" "$(j1_tasks j1c)" "$TIME_J1C2" yes csupply.sbatch SET=j1c PACK="${PACK:-1}"
}

submit() {
    mkdir -p "$C/logs"
    local pick="${3:-grace-2l-omat}" env="${4:-grace}" j1a xp
    case "$WHAT" in
    production)
        [ -f "${DEEPCNT_PB:-$W/models/deepcnt-22.pb}" ] || die "no DeepCNT-22: orc_mlip.sh setup"
        j1a="$(DEP="" submit_one j1a)"
        [ -n "$j1a" ] || j1a="$(running_id mlip-j1a)"
        echo "j1a ${j1a:-?}; j3 $(DEP="" submit_one j3 "$pick" "$env" || echo failed)"
        for xp in $XPICKS; do
            echo "j1x ${xp%%:*}: $(DEP="" submit_one j1x "${xp%%:*}" "${xp#*:}" || echo failed)"
        done
        submit_gated "$pick" "$env" "$j1a"
        tree
        ;;
    gated)
        submit_gated "$pick" "$env" "$(running_id mlip-j1a)"
        tree
        ;;
    *) submit_one "$WHAT" "${3:-}" "${4:-}" ;;
    esac
}

tree() {
    [ -f "$C/jobs.csv" ] || { echo "campaign $CAMPAIGN: no jobs yet"; return 0; }
    python3 -I "$M/orc/tree.py" "$C/jobs.csv" | scrub
}

status() {
    tree
    if [ -d "$C/j1" ]; then
        echo "J1 runs:"
        python3 "$M/orc/size_jobs.py" --progress "$C/j1" ${J1_RUNS:+--runs "$J1_RUNS"}
    fi
    for f in "$C"/check/*/check_*.md; do [ -f "$f" ] && { echo "J1 check ($(basename "$f")):"; head -n 40 "$f"; }; done
    echo "orcquota:"
    orcquota 2>&1 | scrub || true
}

pack() {
    local camp_dir=$C out=$W/fetch/$CAMPAIGN
    [ "$CAMPAIGN" = smoke ] && camp_dir=$W/smoke
    [ -d "$camp_dir" ] || die "no campaign $CAMPAIGN"
    conda_on 2> /dev/null || true
    echo "=== pack $CAMPAIGN"
    MLIP_COMMIT="$(commit)" python3 -I "$M/orc/pack.py" pack "$camp_dir" --out "$out" "${@:3}" 2>&1 | scrub
    echo "packed: fetch/$CAMPAIGN/bundles.csv"
}

# On the runner: the tools fetch and upload-test need, installed into $RUNNER_TEMP when the image lacks them.
AGE_VERSION=1.3.2   # the version and checksum claude.yml pins for its execution logs
AGE_SHA256=cbe24006683f8eb669266162894b9a522a1af52f2665fbc63a4bb032ed26ac10
PLAYWRIGHT_VERSION="${PLAYWRIGHT_VERSION:-1.66.0}"   # tested on the runner with its Chromium 158 (2026-12-12)
TOOLS="${RUNNER_TEMP:-/tmp}/orc-tools"
ensure_age() {
    command -v age > /dev/null && return 0
    if [ ! -x "$TOOLS/age/age" ]; then
        mkdir -p "$TOOLS"
        if curl -sSfL --retry 3 -o "$TOOLS/age.tgz" \
            "https://github.com/FiloSottile/age/releases/download/v$AGE_VERSION/age-v$AGE_VERSION-linux-amd64.tar.gz" &&
            echo "$AGE_SHA256  $TOOLS/age.tgz" | sha256sum -c - > /dev/null && tar -xzf "$TOOLS/age.tgz" -C "$TOOLS"; then
            echo "installed age $AGE_VERSION (checksum-verified) for the artifact copies"
        else
            echo "could not install age $AGE_VERSION; the artifact copies need it"
            return 0
        fi
    fi
    export PATH="$TOOLS/age:$PATH"
}
ensure_uploader() {  # UPLOAD_PYTHON: a Python with Playwright, for request_upload.py (the runner's own Chromium)
    if [ -n "${UPLOAD_PYTHON:-}" ] && "$UPLOAD_PYTHON" -c "import playwright" 2> /dev/null; then return 0; fi
    if ! "$TOOLS/pw/bin/python" -c "import playwright" 2> /dev/null; then
        echo "installing Playwright $PLAYWRIGHT_VERSION for the Box and OneDrive copies"
        mkdir -p "$TOOLS"
        python3 -m venv "$TOOLS/pw" && PIP_TIMEOUT=600 PIP_RETRIES=2 "$TOOLS/pw/bin/pip" install -q \
            "playwright==$PLAYWRIGHT_VERSION" || { echo "could not install Playwright; the uploads will say so"; return 0; }
    fi
    export UPLOAD_PYTHON="$TOOLS/pw/bin/python"
}

upload_test() {  # on the runner
    local stamp f s v rc=0 tried=0
    stamp="$(date -u +%Y%m%dT%H%M%SZ)"
    f="$TOOLS/ORC_upload-test_$stamp.txt"
    mkdir -p "$TOOLS"
    printf 'Upload test for the ORC data copies of vertical-cloud-lab/autonomous-cnt-growth (run 11, MLIPs),\n%s\n%s\n' \
        "sent $stamp by simulation/mlip/orc/request_upload.py from GitHub Actions run ${GITHUB_RUN_ID:-local}." \
        "It holds no data and can be deleted." > "$f"
    ensure_uploader
    for s in box onedrive; do
        v=BOX_ORC_UPLOAD_LINK
        [ "$s" = onedrive ] && v=ONEDRIVE_ORC_UPLOAD_LINK
        if [ -z "${!v:-}" ]; then
            echo "$s: $v is not set in this run; not tested"
            continue
        fi
        tried=1
        "${UPLOAD_PYTHON:-python3}" -I "$HERE/request_upload.py" "$f" --service "$s" \
            --timeout-min "${UPLOAD_TEST_TIMEOUT_MIN:-3}" || rc=1   # a small file: 3 min, not a bundle's 15
    done
    rm -f "$f"
    [ "$tried" = 1 ] || { echo "neither upload link is set in this run: nothing was tested"; return 1; }
    return "$rc"
}

fetch() {  # on the runner
    ssh -O check orc 2> /dev/null || die "fetch runs on the runner, where the ORC connection is open (ssh -O check orc failed)"
    ensure_age
    [ -z "${BOX_ORC_UPLOAD_LINK:-}${ONEDRIVE_ORC_UPLOAD_LINK:-}" ] || ensure_uploader
    ssh orc "bash -lc \"CAMPAIGN=$CAMPAIGN bash $ORC_REPO_PATH/simulation/mlip/orc/orc_mlip.sh pack $CAMPAIGN\"" \
        2> >(sed -E 's#/home/[^/[:space:]]+#~#g' >&2) | sed 's/\x1b\[[0-9;]*[A-Za-z]//g' | sed -n '/^=== pack/,$p'
    python3 -I "$HERE/pack.py" fetch "$CAMPAIGN" --remote "${ORC_WORK_REL:-cnt_hpc/mlip}" "$@"
}

case "$ACTION" in
setup) setup "$@" ;;
smoke) smoke ;;
size) size ;;
submit) submit "$@" ;;
tree) tree ;;
status) status ;;
pack) pack "$@" ;;
fetch) fetch "${@:3}" ;;
upload-test) upload_test ;;
*) sed -n '2,/^# No QOS/p' "$0"; exit 1 ;;
esac
