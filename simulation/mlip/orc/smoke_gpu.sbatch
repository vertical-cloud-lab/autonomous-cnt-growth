#!/bin/bash
# J0, run first (about 0.5 GPU-hours): on one L40S,
#   1. the GPU, driver and partition (gpu.json);
#   2. every potential's energy and forces on three fixed structures against the runner's values
#      (energy_check.py: 1e-3 eV/atom, 0.05 eV/A; energy_<model>.json);
#   3. DeepCNT-22 in LAMMPS on Fe55 with 20 C added over 20,000 steps, with 1, 2, 4 and 8 copies sharing the card
#      (steps/s per copy; lammps_p<P>_<copy>.log);
#   4. each foundation potential's MD speed on the J2 system, Fe55 + 30 C2H4 + 20 H2 (275 atoms), 400 steps
#      (gas_<model>.log).
# throughput.json collects 3 and 4; orc_mlip.sh size turns it into the GPU-hour table for J1 to J3. Every step runs
# even if one before it failed, and the job fails if any did. PROVENANCE.json records the job (lib.sh), with one
# environment lock per conda environment it used (env_lock-<hash>.txt).
#   orc_mlip.sh smoke        (sets REPO and OUT)
#SBATCH --job-name=mlip-smoke
#SBATCH --gpus=l40s:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=01:30:00
#SBATCH --output=logs/%x_%j.out
set -uo pipefail
: "${REPO:?orc_mlip.sh sets REPO}" "${OUT:?orc_mlip.sh sets OUT}"
source "$REPO/simulation/mlip/orc/lib.sh"
export CAMPAIGN=smoke
mlip_paths
export MLIP_SCRIPT=$M/orc/smoke_gpu.sbatch MLIP_TIME_LIMIT
MLIP_TIME_LIMIT=$(hms "$(time_left_s)")
export DEVICE=cuda DEEPCNT_PB=$W/models/deepcnt-22.pb TF_FORCE_GPU_ALLOW_GROWTH=true TF_CPP_MIN_LOG_LEVEL=2 \
       OMP_NUM_THREADS=1 DP_INTRA_OP_PARALLELISM_THREADS=1 DP_INTER_OP_PARALLELISM_THREADS=1
# No TF32: DeepCNT-22 is a float32 TensorFlow model, and TensorFlow's default TF32 matmuls on the L40S moved its
# energy 6 meV/atom and a force 0.42 eV/A from the runner's (job 16288276); with this, at most 0.0005 meV/atom and
# 0.0001 eV/A, at the same speed (job 16289912; results/README.md)
export NVIDIA_TF32_OVERRIDE=${NVIDIA_TF32_OVERRIDE:-0}
mkdir -p "$OUT"; cd "$OUT" || exit 1
module load miniforge3; eval "$(conda shell.bash hook)"
fail=0
prov_begin "$OUT" smoke --input "$M/orc/energy_check.py" "$M/orc/ref_energies.json" "$M/orc/ref_structures.extxyz" \
    "$M/orc/in.csupply.lmp" "$M/orc/make_data.py" "$M"/md/*.py "$M"/bench/*.py "$M/orc/smoke_gpu.sbatch" \
    "$M/orc/lib.sh" "$W/models/models.json" "$DEEPCNT_PB"
declare -A LOCKED=()
lock_env() { [ -n "${LOCKED[$1]:-}" ] || { prov_lock "$OUT" "mlip-$1"; LOCKED[$1]=1; }; }
echo "job $SLURM_JOB_ID on $(hostname -s)"

echo "== 1. GPU"
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader | head -1 > nvidia_smi.csv || fail=1
python3 -c "import json,os,sys; p=[x.strip() for x in open('nvidia_smi.csv').read().split(',')]+['','','']; \
json.dump(dict(node=os.uname().nodename.split('.')[0], gpu=p[0], memory=p[1], driver=p[2], \
partition=os.environ.get('SLURM_JOB_PARTITION'), qos=os.environ.get('SLURM_JOB_QOS')), open('gpu.json','w'), indent=1)"
cat gpu.json

echo "== 2. energy check against the runner"
# the candidates for the pick (../README.md, section 2) and DeepCNT-22; every family here is one setup_env.sh builds
for pair in ${MODELS_J0:-deepmd:deepcnt-22 orb:orb-v3-c-inf-mpa orb:orb-v3-c-inf-omat grace:grace-2l-omat grace:grace-2l-oam \
            sevenn:7net-mf-ompa-omat sevenn:7net-omni-mpa mace:mace-matpes-pbe-0 mace:mace-mpa-0-m}; do
  env=${pair%%:*}; model=${pair#*:}
  if conda activate "mlip-$env"; then
    lock_env "$env"
    prov_run "$OUT" python -I "$M/orc/energy_check.py" --model "$model" --check "energy_$model.json" 2>&1 | grep -E "PASS|FAIL|Error" \
      || { echo "$model: energy check did not run"; fail=1; }
    # a FAIL fails the step too (job 16288276 printed "all steps passed" over DeepCNT-22's FAIL)
    python3 -c "import json, sys; sys.exit(0 if json.load(open(sys.argv[1]))['pass'] else 1)" "energy_$model.json" \
      2> /dev/null || { echo "$model: energy check did not pass"; fail=1; }
    conda deactivate
  else
    echo "no environment mlip-$env: orc_mlip.sh setup"; fail=1
  fi
done

echo "== 3. DeepCNT-22 in LAMMPS, 1 to 8 copies per GPU"
conda activate mlip-deepmd
python "$M/orc/make_data.py" --nc 0 --box 40 --out data.fe55 > /dev/null
for P in 1 2 4 8; do
  for c in $(seq 1 "$P"); do
    mkdir -p "p$P/c$c"
    (cd "p$P/c$c" && lmp -in "$M/orc/in.csupply.lmp" -var MODEL "$DEEPCNT_PB" -var DATA ../../data.fe55 -var T 1100 \
        -var EVERY 1000 -var NADD 20 -var SEED "$c" -var CX 20 -var CY 20 -var CZ 20 -var RESTARTEVERY 1000000 \
        -log "../../lammps_p${P}_c$c.log" > /dev/null 2>&1) &
  done
  wait
  grep -h "Performance" lammps_p${P}_c*.log | head -2 || fail=1
done
conda deactivate

echo "== 4. foundation potentials on the J2 system (275 atoms, 400 steps of 0.75 fs)"
mkdir -p md_src && cp -r "$M/md/." md_src/ && rm -rf md_src/out && cp -r "$M/bench" ./bench   # out/: this job's only
for pair in ${MODELS_J2:-orb:orb-v3-c-inf-mpa orb:orb-v3-c-inf-omat grace:grace-2l-omat grace:grace-2l-oam \
            sevenn:7net-mf-ompa-omat sevenn:7net-omni-mpa mace:mace-matpes-pbe-0 mace:mace-mpa-0-m}; do
  env=${pair%%:*}; model=${pair#*:}
  conda activate "mlip-$env" || { fail=1; continue; }
  lock_env "$env"
  prov_run "$OUT" timeout 1200 python md_src/gas.py --model "$model" --T 1073 --nfe 55 --n-c2h4 30 --n-h2 20 --box 25 --ps 0.3 --dt 0.75 \
      > "gas_$model.log" 2>&1 || { echo "$model: gas MD failed (gas_$model.log)"; fail=1; }
  conda deactivate
done

python3 - "$OUT" <<'PY'
import glob, json, re, sys
from pathlib import Path
d = Path(sys.argv[1]); out = {"lammps_deepcnt22": {}, "gas_models": {}}
for P in (1, 2, 4, 8):
    rates = []
    for f in sorted(glob.glob(str(d / f"lammps_p{P}_c*.log"))):
        m = re.search(r"([0-9.]+) timesteps/s", Path(f).read_text())
        if m:
            rates.append(float(m.group(1)))
    if rates:
        out["lammps_deepcnt22"][str(P)] = {"copies": len(rates), "steps_per_s_each": rates,
                                          "steps_per_s_total": sum(rates)}
for f in sorted(glob.glob(str(d / "md_src/out/gas_*.json"))):
    r = json.loads(Path(f).read_text())
    if r.get("s_per_step"):
        n = 55 + 30 * 6 + 20 * 2
        model = r.get("model") or Path(f).stem.split("_T")[0].removeprefix("gas_")
        last = r.get("s_per_step_last_block") or r["s_per_step"]   # without the first block's start-up
        out["gas_models"][model] = {"s_per_step": r["s_per_step"], "s_per_step_last_block": last, "atoms": n,
                                    "atom_steps_per_s": n / last}
(d / "throughput.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
PY
echo "J0: $([ "$fail" -eq 0 ] && echo all steps passed || echo a step failed)"
prov_end "$OUT" "$fail" "$([ "$fail" -eq 0 ] && echo pass || echo fail)"
exit "$fail"
