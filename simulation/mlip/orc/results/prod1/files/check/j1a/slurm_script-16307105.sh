#!/bin/bash
# The gate between j1a and the big jobs: check_j1.py on SET's runs (default j1a), on one CPU core. orc_mlip.sh
# submit production starts it after j1a (afterany, so it also runs, and says why, when a j1a task failed) and
# submits j1b, j1c and j2 with afterok on this job: they start only if it exits 0.
# Writes $C/check/<SET>/check_<SET>.json and .md, and PROVENANCE.json.
#   orc_mlip.sh submit production     (sets REPO, SET, CAMPAIGN and the dependency)
#SBATCH --job-name=mlip-j1check
#SBATCH --cpus-per-task=1
#SBATCH --mem=4G
#SBATCH --time=01:00:00
#SBATCH --output=logs/%x_%j.out
set -uo pipefail
: "${REPO:?orc_mlip.sh sets REPO}"
source "$REPO/simulation/mlip/orc/lib.sh"
mlip_paths
SET=${SET:-j1a}
conda_on
conda activate mlip-deepmd || exit 1
export MLIP_SCRIPT=$M/orc/j1check.sbatch
RUN=$C/check/$SET
mkdir -p "$RUN"
cd "$RUN" || exit 1
prov_begin "$RUN" "check-$SET" --input "$M/orc/check_j1.py" "${J1_RUNS:-$M/orc/j1_runs.csv}" "$M/orc/j1check.sbatch" \
    "$M/orc/lib.sh" "$M"/md/out/csupply_deepcnt-22_T*_s1[12]*.json
echo "job ${SLURM_JOB_ID:-?} on $(hostname -s): J1 check of $SET in campaign $CAMPAIGN"
# J1CHECK_ARGS: Sterling's overrides, for example "--soft partition" (README.md, "The gate")
# shellcheck disable=SC2086
prov_run "$RUN" python3 -I "$M/orc/check_j1.py" --campaign-dir "$C" --set "$SET" \
    --runs "${J1_RUNS:-$M/orc/j1_runs.csv}" --out-dir "$RUN" ${J1CHECK_ARGS:-}
rc=$?
st=pass
[ "$rc" -eq 0 ] || st=fail
prov_end "$RUN" "$rc" "$st"
echo "J1 check of $SET: $st"
exit "$rc"
