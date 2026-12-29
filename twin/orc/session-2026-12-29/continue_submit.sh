#!/bin/bash
# Issue 72, ORC session 52413025014: finishes submit_A_C.sh if the runner's ssh session running it is cut off.
# Started detached on the login node (setsid nohup) with the PID of the shell running submit_A_C.sh. It waits for that
# shell to end, however it ends, then (1) repairs any job worktree the cut left half-made (no index yet, or its files not
# all checked out; nothing is deleted: a folder with no git link is moved aside and made again) and (2) re-runs the
# submits after tier 1 with the same settings. orc.sh submit skips worktrees that exist and array tasks that are
# queued or done, so after a clean finish every submit prints "nothing to submit". Log: $GAD/logs/continue-submit.log.
set -uo pipefail
orig="$1"
R=$HOME/cnt_hpc/runs/72-52413025014
GAD=$(readlink -f "$R/gad")
exec >>"$GAD/logs/continue-submit.log" 2>&1
echo "$(date -u +%FT%TZ) waiting for the submit shell to end"
while kill -0 "$orig" 2>/dev/null; do sleep 15; done
while pgrep -u "$USER" -f "orc.sh submit" >/dev/null; do sleep 15; done
echo "$(date -u +%FT%TZ) submit shell ended"
A_COMMIT=$(git -C "$GAD/clone" rev-parse 5efdedbc)
C_COMMIT=$(cat "$GAD/twin/c70-ei-1y-orc/commit")
repair() {  # PLAN_DIR PATTERNS COMMIT: every job worktree checked out. Half-made = no sentinel file or a short index
    # (git worktree add --no-checkout leaves no index; read-tree writes it last). Worktrees of running jobs hold
    # their outputs and decision logs, so nothing here runs git status on them or touches a complete one.
    local wt git_dir
    for wt in "$1"/jobs/job-*; do
        [ -d "$wt" ] || continue
        case "$wt" in *.broken-*) continue ;; esac
        if [ ! -e "$wt/.git" ]; then
            echo "  ${wt#"$GAD"/}: no git link; moved aside and made again"
            mv "$wt" "$wt.broken-$(date -u +%H%M%S)"
            git -C "$GAD/clone" worktree add -f -q --no-checkout --detach "$wt" "$3" &&
                git -C "$wt" sparse-checkout set --no-cone --stdin <"$2" && git -C "$wt" read-tree -mu HEAD
            continue
        fi
        if [ -f "$wt/twin/orc/twin_slices.sbatch" ] && [ "$(git -C "$wt" ls-files | wc -l)" -ge 1000 ]; then
            continue
        fi
        git_dir=$(git -C "$wt" rev-parse --absolute-git-dir)
        if [ -e "$git_dir/index.lock" ]; then
            echo "  ${wt#"$GAD"/}: stale index.lock moved aside"
            mv "$git_dir/index.lock" "$git_dir/index.lock.stale-$(date -u +%H%M%S)"
        fi
        echo "  ${wt#"$GAD"/}: half-made; applying the sparse patterns and checking out"
        git -C "$wt" sparse-checkout set --no-cone --stdin <"$2" && git -C "$wt" read-tree -mu HEAD
        echo "  ${wt#"$GAD"/}: index $(git -C "$wt" ls-files | wc -l) entries, $(git -C "$wt" status --porcelain --untracked-files=no | wc -l) changed"
    done
}
echo "repairing worktrees"
repair "$GAD/twin/twin-fix-chain" "$GAD/repo/twin/orc/sparse-worktree.txt" "$A_COMMIT"
[ -d "$GAD/twin/c70-ei-1y-orc/jobs" ] && repair "$GAD/twin/c70-ei-1y-orc" "$GAD/repo/twin/orc/sparse-c70-rerun.txt" "$C_COMMIT"
cd "$GAD/repo"
A=(env REPO="$GAD/clone" RUN_DIR="$GAD" TIME=3-00:00:00 CPUS=1 MEM=8G CONSTRAINT=zen3 TWIN_CROSS_CPU=1 TWIN_SPARSE=1)
echo "== A, tier 2, single-row jobs"
"${A[@]}" TIERS=2 JOBS=29-60 TWIN_DECISION_LOG=declogs bash twin/orc/orc.sh submit twin/out/bench/plans/twin-fix-chain.json "$A_COMMIT"
echo "== A, tier 2, packed jobs"
"${A[@]}" TIERS=2 JOBS=24-28 bash twin/orc/orc.sh submit twin/out/bench/plans/twin-fix-chain.json "$A_COMMIT"
echo "== C"
env REPO="$GAD/clone" RUN_DIR="$GAD" TIME=12:00:00 CPUS=1 MEM=6G CONSTRAINT=zen3 TWIN_CROSS_CPU=1 \
    TWIN_SPARSE=twin/orc/sparse-c70-rerun.txt CAMPAIGN_DECISION_LOG=declogs \
    bash twin/orc/orc.sh submit twin/out/bench/plans/c70-ei-1y-orc.json "$C_COMMIT"
echo "$(date -u +%FT%TZ) done"
squeue --me -h -o "%j %T" | grep cnt- | sort | uniq -c
