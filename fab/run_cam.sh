#!/usr/bin/env bash
# Run fab/cam.py once per piece, three at a time, each with its own time limit (FreeCAD's CAM is single-threaded).
#   bash fab/run_cam.sh [FP-07 FP-02 ...]      (default: every piece the BYU shop mills or turns)
set -u
cd "$(dirname "$0")/.."
FC=${FREECADCMD:-/tmp/setup/squashfs-root/usr/bin/freecadcmd}
LIMIT=${CAM_LIMIT_S:-900}
mkdir -p /tmp/cnt-fab/logs fab/out/cam
if [ $# -gt 0 ]; then ids="$*"; else
  ids=$(python3 -c "import sys; sys.path.insert(0,'fab'); import pieces as P; print(' '.join(p['pid'] for p in P.machined()))")
fi
for id in $ids; do
  echo "$id"
done | xargs -P "${CAM_JOBS:-3}" -I{} sh -c "CNT_CAM_ONLY={} timeout $LIMIT $FC -c \"import runpy; runpy.run_path('fab/cam.py', run_name='__main__')\" > /tmp/cnt-fab/logs/{}.log 2>&1; echo {} exit \$?"
