#!/bin/bash
# Pack the finished cases into scrubbed per-job bundles with run 11's pack.py (tar --zstd, at most 4.5 GB each,
# MANIFEST.csv with sha256 of every file), ready for the runner to fetch over the session's ssh connection:
#   RUN_DIR=... CAMPAIGN=cht1 bash orc/pack.sh
# Then, on the runner (orc/README.md, "Bring back"):
#   bash simulation/coupled-cht/orc/get_tools.sh
#   ORC_WORK_REL=cnt_hpc/runs/<thread>-<run id>/work python simulation/coupled-cht/orc/run11/pack.py fetch cht1 \
#       --results simulation/coupled-cht/orc/results/cht1
. "$(dirname "$0")/lib.sh"
"$PY" "$TOOLS/provenance.py" scan "$CHT_RUNS" > "$WORK/scan_before_pack.txt" 2>&1 || true
"$PY" "$TOOLS/pack.py" pack "$CHT_RUNS" --out "$WORK/fetch/$CAMPAIGN"
tail -3 "$CHT_RUNS/MANIFEST.csv" | cut -c1-160
