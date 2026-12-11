#!/bin/bash
# J3: melting of Fe55 with 0, 6 and 11 dissolved carbon atoms (0, 10 and 17 at%; ../md/melt.py), DeepCNT-22
# (tasks 0 to 2) and the picked foundation potential (tasks 3 to 5): 700 to 1900 K in 50 K steps, 10 ps each at
# 1.5 fs, 1.67e5 steps per task. The question is the one Hedman et al. raised for DeepCNT-22: is the particle solid
# or liquid at growth temperatures, and how much does dissolved carbon lower that?
# Kept per task (README.md, "Data kept"): md_src/out (the JSON, the last frame at each temperature and a frame every
# FRAMEPS = 0.1 ps while sampling), the code it ran, the Slurm log and PROVENANCE.json with the environment lock.
# A task that finished before is skipped; an unfinished one is rerun, its earlier output moved aside.
#   orc_mlip.sh submit j3 PICK ENV
#SBATCH --job-name=mlip-j3
#SBATCH --gpus=l40s:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=08:00:00
#SBATCH --array=0-5
#SBATCH --output=logs/%x_%A_%a.out
set -uo pipefail
: "${REPO:?orc_mlip.sh sets REPO}" "${PICK:?orc_mlip.sh sets PICK}" "${ENV:?orc_mlip.sh sets ENV}"
source "$REPO/simulation/mlip/orc/lib.sh"
mlip_paths
conda_on
export DEVICE=${DEVICE:-cuda} DEEPCNT_PB=${DEEPCNT_PB:-$W/models/deepcnt-22.pb} OMP_NUM_THREADS=4 \
    TF_FORCE_GPU_ALLOW_GROWTH=true TF_CPP_MIN_LOG_LEVEL=2
export NVIDIA_TF32_OVERRIDE=${NVIDIA_TF32_OVERRIDE:-0}   # no TF32, as J0 was checked (results/README.md)
export FRAMEPS=${FRAMEPS:-0.1} MLIP_SCRIPT=$M/orc/melt.sbatch
NCS=(0 6 11)
i=${SLURM_ARRAY_TASK_ID:-0}
NC=${NCS[$((i % 3))]}
if [ "$i" -lt 3 ]; then
    conda activate mlip-deepmd || exit 1
    MODEL=deepcnt-22
else
    conda activate "mlip-$ENV" || exit 1
    MODEL=$PICK
fi
RUN=$C/j3/${MODEL}_C${NC}
mkdir -p "$RUN"
cd "$RUN" || exit 1
if [ -f .prov/done ]; then echo "$MODEL C$NC: done before, skipped"; exit 0; fi
[ -d md_src/out ] && mv md_src/out "earlier-$(date -u +%Y%m%dT%H%M%S)"   # keep an unfinished attempt's output
rm -rf md_src bench && mkdir -p md_src bench && cp "$M"/md/*.py md_src/ && cp "$M"/bench/*.py bench/
prov_begin "$RUN" j3 --input "$M"/md/*.py "$M"/bench/*.py "$M/orc/melt.sbatch" "$M/orc/lib.sh" \
    "$W/models/models.json" "$DEEPCNT_PB"
echo "job ${SLURM_JOB_ID:-?} task $i on $(hostname -s): $MODEL, $NC C, a frame every $FRAMEPS ps"
prov_run "$RUN" python -I md_src/melt.py --model "$MODEL" --nc "$NC" --tmin "${MELT_TMIN:-700}" \
    --tmax "${MELT_TMAX:-1900}" --dT "${MELT_DT:-50}" --ps "${MELT_PS:-10}" --dt 1.5 \
    --settle-ps "${MELT_SETTLE:-1.0}" --relax-steps "${MELT_RELAX:-300}" --frame-ps "$FRAMEPS"
rc=$?
st=finished
[ "$rc" -eq 0 ] || st=failed
prov_end "$RUN" "$rc" "$st"
[ "$rc" -eq 0 ] && touch .prov/done
exit "$rc"
