#!/bin/bash
# window-center cases (PR 89: 1,500 sccm at recipe A's ratio, growth furnace 750 C, preheat off), one at a time
cd "$(dirname "$0")"
export CHT_NP=3
for s in rrect round_slots sq_fused dflat round_noslot rect; do
  echo "$(date -u +%H:%M:%S) start $s" >> out/queue1.log
  /tmp/cadvenv/bin/python ts_case.py $s --Tf 750 --Q 1500 --Tp off > out/log_$s.txt 2>&1
  echo "$(date -u +%H:%M:%S) done $s rc=$?" >> out/queue1.log
done
