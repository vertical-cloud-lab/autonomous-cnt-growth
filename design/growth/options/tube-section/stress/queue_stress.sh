#!/bin/bash
# stress of each section once its window-center heat-flow case has finished (needs its tube temperatures)
cd "$(dirname "$0")"
CHTOUT=../cht/out
for s in rrect round_slots sq_fused dflat rect; do
  name=ts_${s}_Tf750_Q1500_r1.4_poff
  while [ ! -f $CHTOUT/$name.json ]; do sleep 30; done
  echo "$(date -u +%H:%M:%S) start $s" >> out/queue_stress.log
  /tmp/cadvenv/bin/python ts_stress.py $s --thermal-case $name > out/log_$s.txt 2>&1
  echo "$(date -u +%H:%M:%S) done $s rc=$?" >> out/queue_stress.log
done
