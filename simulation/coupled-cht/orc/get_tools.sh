#!/bin/bash
# Extract run 11's provenance and packing tools (CLAUDE.md, "ORC provenance and data retention") at a pinned commit
# of claude/simulation-wave into orc/run11/ (gitignored), in whichever checkout this runs: the ORC worktree or the
# runner's. They are standard-library Python; this folder uses them unchanged through environment variables.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
top=$(git -C "$here" rev-parse --show-toplevel)
pin=${RUN11_COMMIT:-f041611ea1cf4bdccae1c277b2e7eb7fde15d648}
if ! git -C "$top" cat-file -e "$pin^{commit}" 2>/dev/null; then
    git -C "$top" fetch -q origin claude/simulation-wave || git -C "$top" fetch -q origin main
fi
mkdir -p "$here/run11"
for f in provenance.py pack.py request_upload.py; do
    git -C "$top" show "$pin:simulation/mlip/orc/$f" > "$here/run11/$f"
done
echo "run 11 tools at ${pin:0:7}: $(ls "$here/run11" | tr '\n' ' ')"
