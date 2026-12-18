#!/bin/bash
# The chosen section at the operating window's corners (PR 89: growth furnace 725-775 C, 1,000-1,700 sccm at
# recipe A's ratio, preheat off). Waits for queue1.sh's last case, then runs one case at a time.
cd "$(dirname "$0")"
S=${1:-dflat}
export CHT_NP=3
until grep -q "done rect" out/queue1.log 2>/dev/null; do sleep 30; done
for tq in "725 1700" "775 1700" "725 1000" "775 1000"; do
  set -- $tq
  echo "$(date -u +%H:%M:%S) start $S Tf$1 Q$2" >> out/queue2.log
  /tmp/cadvenv/bin/python ts_case.py $S --Tf $1 --Q $2 --Tp off > out/log_${S}_Tf$1_Q$2.txt 2>&1
  echo "$(date -u +%H:%M:%S) done $S Tf$1 Q$2 rc=$?" >> out/queue2.log
done
