#!/bin/bash
# Fetch transc1's 9 bundles over the session's ssh connection with run 11's pack.py (the fetch side is unchanged by
# the parallel-scan patch): sha256 checks, every member checked and scanned, small files into the repo, two-key age
# copies into this run's artifact slots, plain Box and OneDrive copies through request_upload.py.
cd /home/runner/work/autonomous-cnt-growth/autonomous-cnt-growth
export PATH=$HOME/.local/bin:$PATH UPLOAD_PYTHON=/tmp/upvenv/bin/python
python3 simulation/coupled-cht/orc/run11/pack.py fetch transc1 \
    --remote cnt_hpc/runs/84-49981721876/D-transient/work \
    --results simulation/coupled-cht/options/transient-c/orc/results/transc1 \
    --outbox "$RUNNER_TEMP/orc-artifacts"
echo "fetch exit $? $(date -u +%H:%M:%S)"
