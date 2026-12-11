#!/bin/bash
# Run 11 (MLIPs) on BYU's supercomputer (ORC): the login-node entry point, after byu-vcl's hpc/byu_rc/orc.sh. The
# gated ORC session calls it over its open SSH connection,
#   ssh orc 'bash -lc "bash ~/autonomous-cnt-growth/simulation/mlip/orc/orc_mlip.sh status"'
# BRIEF.md says what to run, in which order, what to check and what to bring back; README.md has the sizing.
#
#   orc_mlip.sh setup [FAMILY ...]     login node (compute nodes have no internet): the partial clone at BRANCH's tip,
#                                      the conda environments (setup_env.sh; default deepmd orb grace sevenn mace),
#                                      DeepCNT-22 (fetch_models.sh, sha256-checked) and every foundation model's
#                                      weights (prefetch_models.py, one CPU energy each)
#   orc_mlip.sh smoke                  J0, one L40S for at most 1.5 h (smoke_gpu.sbatch)
#   orc_mlip.sh size [PICK]            the GPU-hour table for J1 to J3 from J0's measured speeds (size_jobs.py)
#   orc_mlip.sh submit j1a|j1b|j1c     a J1 set: DeepCNT-22 carbon supply in LAMMPS, PACK runs per GPU (csupply.sbatch)
#   orc_mlip.sh submit j2 PICK ENV     J2: Fe55 in C2H4 + H2 with the picked foundation potential (fm_gas.sbatch)
#   orc_mlip.sh submit j3 PICK ENV     J3: melting of Fe55 with carbon, DeepCNT-22 and the pick (melt.sbatch)
#   orc_mlip.sh submit j1x PICK ENV    J1x: the runner's carbon-supply conditions with a second potential (xsupply.sbatch)
#   orc_mlip.sh status                 the queue, this work's jobs (sacct), each J1 run's progress, the quota
#   orc_mlip.sh pack smoke|j1|j1x|j2|j3  the small results as one tarball with home paths, the username and the user
#                                      id scrubbed; prints its path under the home directory (TRAJ=1 adds frames)
#   orc_mlip.sh fetch smoke|j1|j1x|j2|j3  ON THE RUNNER, in this repo's checkout: pack over the open connection, copy,
#                                      unpack into simulation/mlip/orc/results/<what>/<stamp>/ for review and commit
#
# submit is safe to repeat: a set with a job queued or running is not submitted again, a J1 run with final.data is
# skipped and an unfinished one continues from its newest restart file, so resubmitting a set is how a run that hit
# the time limit goes on. Settings from the environment: REPO (default ~/autonomous-cnt-growth), BRANCH (default
# claude/simulation-wave), MLIP_WORK (default ~/cnt_hpc/mlip), PACK (J1 runs per GPU, default from J0 or 4), TIME
# (Slurm --time), GPUS (default l40s:1), PS (J2 picoseconds, default 500), TRAJ (pack: 1 to add trajectories), REF
# (setup: a commit on BRANCH instead of its tip).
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

die() { echo "$*" >&2; exit 1; }

# Home paths, the username and the numeric user id out of anything shown in a public thread.
scrub() {
    local uid; uid="$(id -u)"
    if [ -n "${USER:-}" ]; then
        sed -e "s#$HOME#~#g" -e "s#/home/[^/[:space:]]*#~#g" -e "s#\b$USER\b#<user>#g" -e "s#\b$uid\b#<uid>#g"
    else
        sed -e "s#$HOME#~#g" -e "s#/home/[^/[:space:]]*#~#g" -e "s#\b$uid\b#<uid>#g"
    fi
}
scrub_tree() {  # every text file under DIR, in place (grep -I skips binary files)
    local f
    find "$1" -type f -size -50M -print0 | while IFS= read -r -d '' f; do
        grep -Iq . "$f" 2> /dev/null || continue
        scrub < "$f" > "$f.s" && mv "$f.s" "$f"
    done
}
conda_on() { module load miniforge3; eval "$(conda shell.bash hook)"; }
record() { echo "$1 $2 $(date -u +%Y-%m-%dT%H:%M:%SZ) $(git -C "$REPO" rev-parse --short HEAD)" >> "$W/jobs.txt"; }
queued() { squeue --me -h -n "$1" -o %i 2> /dev/null | grep -q .; }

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
    [ "$bad" -eq 0 ] && echo "setup done" || die "setup: a family failed (above)"
}

smoke() {
    local stamp out jid
    stamp="$(date -u +%Y%m%dT%H%M%SZ)"
    out="$W/smoke/$stamp"
    mkdir -p "$out" "$W/logs"
    echo "$stamp" > "$out/stamp.txt"
    git -C "$REPO" rev-parse HEAD > "$out/commit.txt"
    jid="$(cd "$W" && sbatch --parsable --gpus="$GPUS" ${TIME:+--time=$TIME} \
        --export=ALL,REPO="$REPO",OUT="$out",MLIP_WORK="$W" "$M/orc/smoke_gpu.sbatch")"
    echo "$jid" > "$out/jobs.txt"
    ln -sfn "$out" "$W/smoke/latest"
    record smoke "$jid"
    echo "J0 submitted as job $jid; results in ${out/#$HOME/\~}"
}

size() {
    conda_on
    python3 "$M/orc/size_jobs.py" "$W/smoke/latest/throughput.json" ${WHAT:+--pick "$WHAT"} --json "$W/sizing.json"
}

submit() {
    local jid n pack tasks
    mkdir -p "$W/logs"
    case "$WHAT" in
    j1a | j1b | j1c)
        queued "mlip-$WHAT" && { echo "$WHAT has a job queued or running; not submitted again"; return 0; }
        [ -f "$W/models/deepcnt-22.pb" ] || die "no DeepCNT-22: orc_mlip.sh setup"
        n="$(awk -F, -v s="$WHAT" 'NR > 1 && $1 == s' "$M/orc/j1_runs.csv" | wc -l)"
        pack="${PACK:-$(python3 -c "import json; print(json.load(open('$W/sizing.json'))['pack'])" 2> /dev/null || echo 4)}"
        tasks=$(( (n + pack - 1) / pack ))
        jid="$(cd "$W" && sbatch --parsable --job-name="mlip-$WHAT" --gpus="$GPUS" --array=0-$((tasks - 1)) \
            ${TIME:+--time=$TIME} --export=ALL,REPO="$REPO",SET="$WHAT",PACK="$pack",MLIP_WORK="$W" \
            "$M/orc/csupply.sbatch")"
        record "$WHAT" "$jid"
        echo "$WHAT: $n runs, $pack per GPU, job $jid (array 0-$((tasks - 1)))"
        ;;
    j2 | j3 | j1x)
        local pick="${3:-}" env="${4:-}"
        [ -n "$pick" ] && [ -n "$env" ] || die "usage: orc_mlip.sh submit $WHAT PICK ENV (for example orb-v3-c-inf-mpa orb)"
        local name="mlip-$WHAT-$pick"   # one job per job type and potential (J1x may run for two potentials)
        queued "$name" && { echo "$WHAT with $pick has a job queued or running; not submitted again"; return 0; }
        local script=fm_gas.sbatch; [ "$WHAT" = j3 ] && script=melt.sbatch; [ "$WHAT" = j1x ] && script=xsupply.sbatch
        jid="$(cd "$W" && sbatch --parsable --job-name="$name" --gpus="$GPUS" ${TIME:+--time=$TIME} \
            --export=ALL,REPO="$REPO",PICK="$pick",ENV="$env",PS="${PS:-500}",MLIP_WORK="$W" "$M/orc/$script")"
        record "$WHAT" "$jid"
        echo "$WHAT: $pick ($env), job $jid"
        ;;
    *) die "usage: orc_mlip.sh submit j1a|j1b|j1c | j2 PICK ENV | j3 PICK ENV | j1x PICK ENV" ;;
    esac
}

status() {
    squeue --me -o "%.18i %.12j %.8T %.10M %.12l %.10q %R"
    if [ -f "$W/jobs.txt" ]; then
        local ids; ids="$(awk '{print $2}' "$W/jobs.txt" | paste -sd, -)"
        echo "this work's jobs (jobs.txt):"
        sacct -X -j "$ids" --format=JobID%20,JobName%12,Partition,QOS,State,Elapsed,NodeList%10 2> /dev/null | scrub
    fi
    if [ -d "$W/j1" ]; then
        echo "J1 runs:"
        python3 "$M/orc/size_jobs.py" --progress "$W/j1"
    fi
    echo "orcquota:"
    orcquota 2>&1 | scrub || true
}

pack() {
    local stamp tmp out d r
    stamp="$(date -u +%Y%m%dT%H%M%SZ)"
    mkdir -p "$W/fetch"
    tmp="$(mktemp -d "$W/fetch/.pack.XXXXXX")"
    case "$WHAT" in
    smoke)
        [ -e "$W/smoke/latest" ] || die "no J0 yet: orc_mlip.sh smoke"
        d="$(readlink -f "$W/smoke/latest")"
        mkdir -p "$tmp/smoke/logs" "$tmp/smoke/env"
        (cd "$d" && cp -r --parents ./*.json ./*.txt ./*.csv ./*.log md_src/out/*.json "$tmp/smoke/" 2> /dev/null || true)
        cp "$W"/logs/mlip-smoke_"$(cat "$d/jobs.txt")".out "$tmp/smoke/logs/" 2> /dev/null || true
        cp "$W"/env/freeze-*.txt "$tmp/smoke/env/" 2> /dev/null || true
        [ -f "$W/sizing.json" ] && cp "$W/sizing.json" "$tmp/smoke/"
        ;;
    j1)
        for r in "$W"/j1/*/; do
            r="${r%/}"; d="$tmp/j1/$(basename "$r")"; mkdir -p "$d"
            cp "$r"/summary.json "$r"/analyze.out "$r"/final.data "$d/" 2> /dev/null || true
            # the thermo lines only (a 8e7-step run's log is long)
            for f in "$r"/log.lammps.*; do [ -f "$f" ] && grep -E "^\s*[0-9]+ |Performance|ERROR|WARNING" "$f" | tail -2000 > "$d/$(basename "$f")"; done
            [ -f "$r/lmp.out" ] && tail -50 "$r/lmp.out" > "$d/lmp.out.tail"
            [ "${TRAJ:-0}" = 1 ] && cp "$r"/traj.lammpstrj "$d/" 2> /dev/null || true
        done
        mkdir -p "$tmp/logs"; cp "$W"/logs/mlip-j1*.out "$tmp/logs/" 2> /dev/null || true
        ;;
    j2 | j3 | j1x)
        for r in "$W/$WHAT"/*/; do
            r="${r%/}"; d="$tmp/$WHAT/$(basename "$r")"; mkdir -p "$d"
            cp "$r"/md_src/out/*.json "$d/" 2> /dev/null || true
            [ "${TRAJ:-0}" = 1 ] && cp "$r"/md_src/out/*.extxyz "$d/" 2> /dev/null || true
        done
        mkdir -p "$tmp/logs"; cp "$W"/logs/mlip-"$WHAT"[-_]*.out "$tmp/logs/" 2> /dev/null || true
        ;;
    *) die "usage: orc_mlip.sh pack smoke|j1|j1x|j2|j3" ;;
    esac
    cp "$W/jobs.txt" "$tmp/" 2> /dev/null || true
    echo "$stamp" > "$tmp/stamp.txt"
    scrub_tree "$tmp"
    out="$W/fetch/$WHAT-$stamp.tar.gz"
    tar -czf "$out" -C "$tmp" .
    rm -rf "$tmp" 2> /dev/null || true
    echo "${out#"$HOME"/}"
}

# pack's answer, the tarball's path, out of what ORC's login shell prints around it (a banner whose color codes run
# into the next line).
packed_path() {
    sed 's/\x1b\[[0-9;]*[A-Za-z]//g' | { grep -oE '[A-Za-z0-9._/~-]*fetch/[A-Za-z0-9._-]+\.tar\.gz' || true; } | tail -n1
}

fetch() {  # on the runner
    local top remote tmp dest stamp
    ssh -O check orc 2> /dev/null || die "fetch runs on the runner, where the ORC connection is open (ssh -O check orc failed)"
    top="$(git -C "$HERE" rev-parse --show-toplevel)"
    remote="$(ssh orc "bash -lc \"bash $ORC_REPO_PATH/simulation/mlip/orc/orc_mlip.sh pack $WHAT\"" \
        2> >(sed -E 's#/home/[^/[:space:]]+#~#g' >&2) | packed_path)"
    case "$remote" in */fetch/*.tar.gz) ;; *) die "pack failed on ORC" ;; esac
    tmp="$(mktemp -d)"
    scp -q "orc:$remote" "$tmp/f.tar.gz"
    mkdir -p "$tmp/x" && tar -xzf "$tmp/f.tar.gz" -C "$tmp/x"
    stamp="$(cat "$tmp/x/stamp.txt" 2> /dev/null || date -u +%Y%m%dT%H%M%SZ)"
    dest="$top/simulation/mlip/orc/results/$WHAT/$stamp"
    mkdir -p "$dest" && cp -r "$tmp/x/." "$dest/"
    rm -rf "$tmp"
    if grep -rlE '/home/|/run/user/' "$dest" > /dev/null 2>&1; then
        echo "WARNING: a home path is left in $(grep -rlE '/home/|/run/user/' "$dest" | wc -l) file(s); scrub before committing"
    fi
    echo "unpacked into ${dest#"$top"/} ($(find "$dest" -type f | wc -l) files, $(du -sh "$dest" | cut -f1)): review, then commit"
}

case "$ACTION" in
setup) setup "$@" ;;
smoke) smoke ;;
size) size ;;
submit) submit "$@" ;;
status) status ;;
pack) pack ;;
fetch) fetch ;;
*) sed -n '2,30p' "$0"; exit 1 ;;
esac
