#!/bin/bash
# Issue 72, ORC session 52413025014: the run folder ~/cnt_hpc/runs/72-52413025014 holds only a link, gad, to this
# session's folder in the lab group's autodelete scratch (home is at 1.89M of its 2M files and the user's autodelete
# scratch is over its limit). There: this session's own partial clone (the shared clone ~/autonomous-cnt-growth is
# left alone), the session worktree repo at this thread's branch (orc.sh, and ORC_HERE for the jobs submitted from
# it: don't move it while plan A's chains run), plan B's worktree at 3a02ccd, logs/, and orc.sh's twin/ and fetch/.
# Worktrees are sparse (twin/orc/sparse-worktree.txt). Prints no paths.
set -euo pipefail
R=$HOME/cnt_hpc/runs/72-52413025014
BR=claude/issue-72-20261229-0110
B_COMMIT=3a02ccdb529606dbd82f3c3446a18d5ec1364135
mkdir -p "$R"
old=$(readlink -f "$HOME/cnt_hpc/runs/84-51214969545/B-twin/twin-ad")
root=${old%/84-51214969545/*}
[ "$root" != "$old" ] || { echo "could not find the group scratch root"; exit 2; }
GAD=$root/72-52413025014
mkdir -p "$GAD/logs" "$GAD/standin"
[ -L "$R/gad" ] || ln -s "$GAD" "$R/gad"
if [ ! -d "$GAD/clone/.git" ]; then
    git clone -q --filter=blob:none --single-branch --branch main --no-checkout \
        https://github.com/vertical-cloud-lab/autonomous-cnt-growth.git "$GAD/clone"
fi
git -C "$GAD/clone" fetch -q origin main "+refs/heads/$BR:refs/remotes/origin/$BR"
git -C "$GAD/clone" show "origin/$BR:twin/orc/sparse-worktree.txt" >"$GAD/sparse-worktree.txt"
sparse_wt() {  # PATH COMMIT
    [ -d "$1" ] && return 0
    git -C "$GAD/clone" worktree add -q --no-checkout --detach "$1" "$2"
    git -C "$1" sparse-checkout set --no-cone --stdin <"$GAD/sparse-worktree.txt"
    git -C "$1" read-tree -mu HEAD
}
sparse_wt "$GAD/repo" "origin/$BR"
sparse_wt "$GAD/standin/repo" "$B_COMMIT"
for w in repo standin/repo; do
    echo "$w at $(git -C "$GAD/$w" rev-parse --short HEAD): $(find "$GAD/$w" -type f -not -path '*/.git' | wc -l) files," \
        "$(git -C "$GAD/$w" status --porcelain | wc -l) changed"
done
echo "group scratch folder ready; the run folder's gad is a link to it"
