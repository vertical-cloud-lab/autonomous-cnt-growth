#!/bin/bash
# J1x: the carbon-supply cross-check with a second potential (PICK in environment mlip-ENV, through ASE on the
# GPU). Proposed for two potentials, one job each: ORB-v3-c-inf-MPA, the foundation potential with the best
# carbon-on-iron values in run 11's benchmark, and GRACE-2L-OMAT, the J2 pick, so J1x also checks that J2's
# potential gives J1's partition without H.
# The runner grid's condition, 60 C added to Fe55 at 1 C per ps (../md/csupply.py, Nose-Hoover chain, 2 fs, seed
# 11), and a 10 times slower feed, 0.1 C per ps, each at 1100 and 1300 K: 4 array tasks, 3e4 and 3e5 steps. Same
# analysis as the runner's (dissolved, surface monomer, C-C bonded, networks of 5 or more), so the partition
# DeepCNT-22 gives can be set beside a second potential's at the same condition.
# Kept per task (README.md, "Data kept"): md_src/out (the JSON per ps, a frame every 1 ps as J1's trajectory, the
# final structure), the code it ran, the Slurm log and PROVENANCE.json with the environment lock. A task that
# finished before is skipped; an unfinished one is rerun, its earlier output moved aside.
#   orc_mlip.sh submit j1x PICK ENV          (for example orb-v3-c-inf-mpa orb)
#SBATCH --job-name=mlip-j1x
#SBATCH --gpus=l40s:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=24G
#SBATCH --time=12:00:00
#SBATCH --array=0-3
#SBATCH --output=logs/%x_%A_%a.out
set -uo pipefail
: "${REPO:?orc_mlip.sh sets REPO}" "${PICK:?orc_mlip.sh sets PICK}" "${ENV:?orc_mlip.sh sets ENV}"
source "$REPO/simulation/mlip/orc/lib.sh"
mlip_paths
conda_on
conda activate "mlip-$ENV" || exit 1
export DEVICE=${DEVICE:-cuda} OMP_NUM_THREADS=4 TF_FORCE_GPU_ALLOW_GROWTH=true TF_CPP_MIN_LOG_LEVEL=2
export NVIDIA_TF32_OVERRIDE=${NVIDIA_TF32_OVERRIDE:-0}   # no TF32, as J0 was checked (results/README.md)
export MLIP_SCRIPT=$M/orc/xsupply.sbatch
read -r -a TS <<< "${XS_T:-1100 1300}"
read -r -a KS <<< "${XS_K:-1 0.1}"
i=${SLURM_ARRAY_TASK_ID:-0}
T=${TS[$((i % 2))]}
K=${KS[$((i / 2))]}
RUN=$C/j1x/${PICK}_T${T}_k${K}
mkdir -p "$RUN"
cd "$RUN" || exit 1
if [ -f .prov/done ]; then echo "$PICK T=$T k=$K: done before, skipped"; exit 0; fi
[ -d md_src/out ] && mv md_src/out "earlier-$(date -u +%Y%m%dT%H%M%S)"   # keep an unfinished attempt's output
rm -rf md_src bench && mkdir -p md_src bench && cp "$M"/md/*.py md_src/ && cp "$M"/bench/*.py bench/
prov_begin "$RUN" j1x --seed 11 --input "$M"/md/*.py "$M"/bench/*.py "$M/orc/xsupply.sbatch" "$M/orc/lib.sh" \
    "$W/models/models.json"
IV=$(python -c "print(1 / $K)")
echo "job ${SLURM_JOB_ID:-?} task $i on $(hostname -s): $PICK T=$T k=$K per ps"
prov_run "$RUN" python -I md_src/csupply.py --model "$PICK" --T "$T" --interval-ps "$IV" --nadd "${NADD_X:-60}" \
    --seed 11 --frame-ps 1 --equil-ps "${EQUIL_PS:-2}"
rc=$?
st=finished
[ "$rc" -eq 0 ] || st=failed
prov_end "$RUN" "$rc" "$st"
[ "$rc" -eq 0 ] && touch .prov/done
exit "$rc"
