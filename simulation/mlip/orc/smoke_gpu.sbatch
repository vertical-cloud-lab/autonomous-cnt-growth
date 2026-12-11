#!/bin/bash
# J0, run first: measure every candidate's throughput on one L40S on the production systems, so the
# GPU-hour estimates in README.md can be replaced by measured ones. About 1 GPU-hour.
#   cd ~/cnt_hpc/mlip && sbatch --export=ALL,REPO=$HOME/autonomous-cnt-growth ~/autonomous-cnt-growth/simulation/mlip/orc/smoke_gpu.sbatch
#SBATCH --job-name=mlip-smoke
#SBATCH --gpus=l40s:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=01:30:00
#SBATCH --output=logs/mlip-smoke_%j.out
set -uo pipefail
module load miniforge3; eval "$(conda shell.bash hook)"
M=$REPO/simulation/mlip; MODELS=${MODELS_DIR:-$HOME/cnt_hpc/mlip/models}
OUT=$HOME/cnt_hpc/mlip/smoke-$SLURM_JOB_ID; mkdir -p "$OUT"; cd "$OUT"
nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv > gpu.txt
# 1. DeepCNT-22 in LAMMPS: Fe55 + 20 C added over 20,000 steps
conda activate mlip-deepmd
python "$M/orc/make_data.py" --nc 0 --box 40 --out data.fe55
lmp -sf gpu -in "$M/orc/in.csupply.lmp" -var MODEL "$MODELS/deepcnt-22.pb" -var DATA data.fe55 -var T 1100 \
    -var EVERY 1000 -var NADD 20 -var SEED 1 -var CX 20 -var CY 20 -var CZ 20 -log log.deepcnt > /dev/null 2>&1 \
  || lmp -in "$M/orc/in.csupply.lmp" -var MODEL "$MODELS/deepcnt-22.pb" -var DATA data.fe55 -var T 1100 \
    -var EVERY 1000 -var NADD 20 -var SEED 1 -var CX 20 -var CY 20 -var CZ 20 -log log.deepcnt > /dev/null 2>&1
grep -E "Performance|Loop time" log.deepcnt
conda deactivate
# 2. Foundation models through ASE on the GPU: Fe55 in C2H4/H2 (about 275 atoms), 2,000 steps each
export DEVICE=cuda
for pair in mace:mace-mpa-0-m mace:mace-omat-0-m orb:orb-v3-c-inf-omat sevenn:7net-mf-ompa-omat sevenn:7net-0 \
            mattersim:mattersim-5m grace:grace-2l-oam; do
  env=${pair%%:*}; model=${pair#*:}
  conda activate "mlip-$env"
  timeout 900 python "$M/md/gas.py" --model "$model" --T 1073 --nfe 55 --n-c2h4 30 --n-h2 20 --box 25 \
      --ps 1.5 --dt 0.75 > "gas_$model.log" 2>&1
  python -c "import json,sys; d=json.load(open(sys.argv[1])); n=55+30*6+20*2; print(sys.argv[2], round(d['s_per_step'],4), 's/step', int(n/d['s_per_step']), 'atom-steps/s')" \
      "$M/md/out/gas_${model}_T1073_s0.json" "$model" || echo "$model failed (see gas_$model.log)"
  conda deactivate
done | tee throughput.txt
