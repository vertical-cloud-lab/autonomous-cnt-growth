#!/bin/bash
# J2: Fe55 in C2H4 + H2 with the picked foundation potential (PICK in environment mlip-ENV), 6 array tasks:
# T = 973, 1073, 1173 K x 2 seeds, PS ps each (default 500) at 0.75 fs with H mass 2, Fe55 + 30 C2H4 + 20 H2 in a
# 25 A box (../md/gas.py: census of species every 100 fs, JSON every 0.5 ps, a frame every FRAMEPS = 0.1 ps, so a
# task that hits the time limit keeps what it ran). orc_mlip.sh size gives the hours per task from J0's speed.
# Kept per task (README.md, "Data kept"): md_src/out (census JSON and the 0.1 ps extxyz frames with energies and
# forces), the code it ran (md_src, bench), the Slurm log and PROVENANCE.json with the environment lock. A task
# that finished before is skipped; an unfinished one is rerun from the start, its earlier output moved aside.
#   orc_mlip.sh submit j2 PICK ENV          (sets REPO, PICK, ENV, PS, CAMPAIGN)
#SBATCH --job-name=mlip-j2
#SBATCH --gpus=l40s:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=24G
#SBATCH --time=24:00:00
#SBATCH --array=0-5
#SBATCH --output=logs/%x_%A_%a.out
set -uo pipefail
: "${REPO:?orc_mlip.sh sets REPO}" "${PICK:?orc_mlip.sh sets PICK}" "${ENV:?orc_mlip.sh sets ENV}"
source "$REPO/simulation/mlip/orc/lib.sh"
mlip_paths
conda_on
conda activate "mlip-$ENV" || exit 1
export DEVICE=${DEVICE:-cuda} OMP_NUM_THREADS=4 TF_FORCE_GPU_ALLOW_GROWTH=true TF_CPP_MIN_LOG_LEVEL=2
export NVIDIA_TF32_OVERRIDE=${NVIDIA_TF32_OVERRIDE:-0}   # no TF32, as J0 was checked (results/README.md)
export FRAMEPS=${FRAMEPS:-0.1} MLIP_SCRIPT=$M/orc/fm_gas.sbatch
TEMPS=(973 1073 1173)
i=${SLURM_ARRAY_TASK_ID:-0}
T=${TEMPS[$((i / 2))]}
SEED=$((i % 2))
RUN=$C/j2/${PICK}_T${T}_s${SEED}
mkdir -p "$RUN"
cd "$RUN" || exit 1
if [ -f .prov/done ]; then echo "$PICK T=$T seed=$SEED: done before, skipped"; exit 0; fi
[ -d md_src/out ] && mv md_src/out "earlier-$(date -u +%Y%m%dT%H%M%S)"   # keep an unfinished attempt's output
rm -rf md_src bench && mkdir -p md_src bench && cp "$M"/md/*.py md_src/ && cp "$M"/bench/*.py bench/
prov_begin "$RUN" j2 --seed "$SEED" --input "$M"/md/*.py "$M"/bench/*.py "$M/orc/fm_gas.sbatch" "$M/orc/lib.sh" \
    "$W/models/models.json"
echo "job ${SLURM_JOB_ID:-?} task $i on $(hostname -s): $PICK T=$T seed=$SEED, ${PS:-500} ps, a frame every $FRAMEPS ps"
prov_run "$RUN" python -I md_src/gas.py --model "$PICK" --T "$T" --nfe "${NFE:-55}" --n-c2h4 "${NC2H4:-30}" \
    --n-h2 "${NH2:-20}" --box "${BOX:-25}" --ps "${PS:-500}" --dt 0.75 --seed "$SEED" --frame-ps "$FRAMEPS"
rc=$?
st=finished
[ "$rc" -eq 0 ] || st=failed
prov_end "$RUN" "$rc" "$st"
[ "$rc" -eq 0 ] && touch .prov/done
exit "$rc"
