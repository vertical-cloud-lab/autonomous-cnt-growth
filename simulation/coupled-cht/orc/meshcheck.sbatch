#!/bin/bash
#SBATCH --job-name=cht-meshcheck
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=48G
#SBATCH --time=06:00:00
#SBATCH --output=%x-%j.out
# checkMesh on the gas region of the mesh list's meshes before the list goes in (BRIEF.md, step 6; orc/meshcheck.py):
#   RUN_DIR=~/cnt_hpc/runs/<thread>-<run id> sbatch --chdir=$RUN_DIR/work --export=ALL,RUN_DIR=$RUN_DIR \
#       $RUN_DIR/repo/simulation/coupled-cht/orc/meshcheck.sbatch [MESH ...]
# The meshes it builds land in out/mesh/, where the mesh list's tasks find them.
. "$RUN_DIR/repo/simulation/coupled-cht/orc/lib.sh"
cd "$CC_DIR"
mkdir -p "$WORK/meshcheck"
lock="$WORK/meshcheck/env_lock.txt"; env_lock > "$lock"
echo "meshcheck on partition ${SLURM_JOB_PARTITION:-?}, $(grep -m1 "model name" /proc/cpuinfo | cut -d: -f2), $(stamp)"
"$PY" orc/meshcheck.py "$@"
rc=$?
echo "meshcheck exit $rc $(stamp)"
exit $rc
