#!/bin/bash
# Run the given softfit configs 4 at a time with 1 thread each (foreground: waits for all).
# PY: a Python with torch and OpenCV (default: python). Results go next to each config (<name>.json).
D=$(cd "$(dirname "$0")" && pwd); PY=${PY:-python}
run() { OMP_NUM_THREADS=1 "$PY" -c "
import sys, json, torch; torch.set_num_threads(1); sys.path.insert(0, '$D'); import softfit as S
S.run(json.load(open('$1')), '${1%.cfg.json}')" > "${1%.cfg.json}.log" 2>&1; }
i=0
for c in "$@"; do run "$c" & i=$((i+1)); if [ $((i % 4)) -eq 0 ]; then wait; fi; done; wait
