#!/bin/bash
# Issue 84, ORC session 51214969545: this session's own partial clone (the shared clone ~/autonomous-cnt-growth is
# left alone), a worktree of main at 1014b72 for the session's scripts, and part B's folder in the lab group's
# autodelete scratch (home is near its 2M-file limit and the user's autodelete scratch is over its own), linked from
# the run folder as twin/orc/BRIEF.md step 3 says. Prints no paths.
set -euo pipefail
R=$HOME/cnt_hpc/runs/84-51214969545
cd "$R"
if [ ! -d clone/.git ] && [ ! -f clone/HEAD ]; then
    git clone -q --filter=blob:none --single-branch --branch main --no-checkout \
        https://github.com/vertical-cloud-lab/autonomous-cnt-growth.git clone
fi
git -C clone fetch -q origin main
[ -d repo ] || git -C clone worktree add -q --detach "$R/repo" 1014b724
echo "session worktree at $(git -C repo rev-parse --short HEAD), $(git -C repo ls-files | wc -l) tracked files"
old=$(readlink -f "$HOME/cnt_hpc/runs/84-49981721876/D-transient/work")
root=${old%/84-49981721876/*}
[ "$root" != "$old" ] || { echo "could not find the group scratch root"; exit 2; }
GAD=$root/84-51214969545
mkdir -p "$GAD/B-twin/twin" "$GAD/A-transc1"
[ -L B-twin/twin-ad ] || ln -s "$GAD/B-twin/twin" B-twin/twin-ad
[ -L "$GAD/B-twin/twin/repo" ] || ln -s "$R/repo" "$GAD/B-twin/twin/repo"
[ -L A-transc1/work ] || ln -s "$GAD/A-transc1" A-transc1/work
echo "group scratch folders ready: B-twin/twin-ad and A-transc1/work are links"
ls -1 B-twin/twin-ad/
