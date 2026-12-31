#!/bin/bash
# One stand-in row of the stall-fix ORC plan (twin/orc/STALL_PLAN.md) a Slurm array task: the cell's optimizer with a
# fix from twin/report/stall/run_fix.py (VARIANTS), run from day 0 with the fix on (``--declog -``), or an arm without
# a fix (SCRATCH names: default, ofat, list, random). Not submitted by any run; Sterling submits it from an
# approval-gated ORC session, from a worktree at the plan's commit:
#
#   sbatch --array=0-<n-1>%32 --export=ALL,REPO_DIR="$PWD",PLAN=twin/out/bench/plans/stall-standin.json,\
#          OUT_DIR=<run folder>/standin twin/orc/stall_standin.sbatch
#
# Each task writes OUT_DIR/rows/<variant>_y<years>_s<seed>.json, every decision's log under OUT_DIR/declogs/, the
# row's full data log under OUT_DIR/full/ (twin/report/recrules.py FullLog, capped at the stripes a rule could pick:
# enough to replay recommendation rules afterward, twin/report/rec/replay.py) and OUT_DIR/prov/task-<k>.json (job,
# node, start and end UTC, commit, command, environment lock hash, outputs' sha256).

#SBATCH --job-name=cnt-standin-stall
#SBATCH --time=12:00:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=4G
#SBATCH --constraint=zen3
#SBATCH --output=logs/%x_%A_%a.out

set -eo pipefail
: "${REPO_DIR:?}" "${PLAN:?}" "${OUT_DIR:?}" "${SLURM_ARRAY_TASK_ID:?}"
module purge
module load miniforge3
eval "$(conda shell.bash hook)"
conda activate "${TWIN_ENV:-cnt-twin}"
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONHASHSEED=0 PYTHONWARNINGS=ignore
export CAMPAIGN_DECISION_LOG="$OUT_DIR/declogs"
export STANDIN_FULL_LOG="$OUT_DIR/full" STANDIN_FULL_LOG_TOP=2048
mkdir -p "$OUT_DIR/rows" "$OUT_DIR/declogs" "$OUT_DIR/full" "$OUT_DIR/prov"
cd "$REPO_DIR"
read -r VARIANT SEED YEARS < <(python -c 'import json, sys
t = json.load(open(sys.argv[1]))["tasks"][int(sys.argv[2])]
print(t["variant"], t["seed"], t["years"])' "$PLAN" "$SLURM_ARRAY_TASK_ID")
START="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
CMD=(python twin/report/stall/run_fix.py --variants "$VARIANT" --seeds "$SEED" --years "$YEARS" --declog -
     --out "$OUT_DIR/rows" --workers 1)
"${CMD[@]}"
END="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
python - "$OUT_DIR" "$SLURM_ARRAY_TASK_ID" "$START" "$END" "$VARIANT" "$SEED" "$YEARS" "${CMD[*]}" <<'EOF'
import hashlib, json, os, platform, subprocess, sys
from pathlib import Path
out, k, start, end, variant, seed, years, cmd = sys.argv[1:9]
out = Path(out)
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()
files = [p for p in (out / "rows").glob(f"{variant}_y*_s{seed}.json")]
files += [p for d in (out / "declogs").glob(f"standin_{variant}_y*_s{seed}") for p in sorted(d.rglob("*"))]
files += sorted((out / "full").glob(f"{variant}_y*_s{seed}.npz"))
lock = subprocess.run([sys.executable, "-m", "pip", "freeze"], capture_output=True, text=True).stdout
cpu = next((l.split(":", 1)[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name")), "")
prov = dict(job_id=os.environ.get("SLURM_ARRAY_JOB_ID"), task=int(k), partition=os.environ.get("SLURM_JOB_PARTITION"),
            cpu=cpu, start_utc=start, end_utc=end, command=cmd,
            commit=subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip(),
            python=platform.python_version(), env_lock_sha256=hashlib.sha256(lock.encode()).hexdigest(),
            outputs=[dict(path=str(p.relative_to(out)), bytes=p.stat().st_size, sha256=sha(p)) for p in files
                     if p.is_file()])
(out / "prov" / f"task-{k}.json").write_text(json.dumps(prov, indent=1) + "\n")
EOF
