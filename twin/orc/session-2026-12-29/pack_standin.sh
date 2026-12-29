#!/bin/bash
# Issue 72, ORC session 52413025014: pack one stand-in plan's outputs (plan B or its extra arms) into a bundle in
# the group scratch, for the runner to fetch and archive (CLAUDE.md's ORC data rules).
#   usage: bash pack_standin.sh NAME OUT_SUBDIR PLAN_FILE JOB_ID [JOB_ID ...]
#     NAME        engine-search-standin or engine-search-standin-extra (the bundle is cnt-twin-NAME_<last job>_01)
#     OUT_SUBDIR  the plan's OUT_DIR under $GAD/standin (out or out-extra)
#     PLAN_FILE   the plan as the jobs read it (absolute, or relative to plan B's worktree)
#     JOB_ID      the Slurm jobs whose logs go in (the smoke job's too)
# The bundle holds NAME/rows, prov (PROVENANCE a task), declogs (every decision's log), logs (Slurm), plan.json,
# env-lock.txt (pip freeze of the jobs' conda env, checked against every task's env_lock_sha256), module-list.txt
# and MANIFEST.csv (path, bytes, sha256 of every plain file). It prints counts, sizes and the bundle's sha256, never
# a path under home. Before packing it scans the text files for the ORC username, home paths and e-mail addresses
# and stops if any is found. Group-scratch paths (the jobs' --out and log paths) are kept as written, since
# PROVENANCE hashes the files that hold them.
set -euo pipefail
NAME="$1" SUB="$2" PLAN="$3"
shift 3
GAD=$(readlink -f "$HOME/cnt_hpc/runs/72-52413025014/gad")
SRC="$GAD/standin/$SUB"
WT="$GAD/standin/repo"
[ -d "$SRC/rows" ] || { echo "no rows in standin/$SUB"; exit 2; }
case "$PLAN" in /*) ;; *) PLAN="$WT/$PLAN" ;; esac
[ -f "$PLAN" ] || { echo "no plan file $(basename "$PLAN")"; exit 2; }
LAST="${*: -1}"
BUN="cnt-twin-${NAME}_${LAST}_01.tar.zst"
STAGE="$GAD/bundles/stage-$NAME"
mkdir -p "$GAD/bundles" "$STAGE"
cp "$PLAN" "$STAGE/plan.json"
module purge >/dev/null 2>&1
module load miniforge3 >/dev/null 2>&1
eval "$(conda shell.bash hook)"
conda activate "${TWIN_ENV:-cnt-twin}"
python -m pip freeze >"$STAGE/env-lock.txt"
module list 2>&1 | sed 's/\x1b\[[0-9;]*m//g' >"$STAGE/module-list.txt"
conda deactivate
LOGS=()
for j in "$@"; do
    for f in "$GAD"/logs/cnt-standin-engine_"${j}"_*.out; do [ -f "$f" ] && LOGS+=("logs/$(basename "$f")"); done
done
# every task ran in the same env: its lock's sha256 must match the one PROVENANCE recorded
python3 - "$SRC/prov" "$STAGE/env-lock.txt" <<'EOF'
import hashlib, json, pathlib, sys
want = hashlib.sha256(pathlib.Path(sys.argv[2]).read_bytes()).hexdigest()
got = {json.loads(p.read_text())["env_lock_sha256"] for p in pathlib.Path(sys.argv[1]).glob("task-*.json")}
print(f"env lock {want[:12]}: {'matches all tasks' if got == {want} else 'DIFFERS from ' + ', '.join(sorted(g[:12] for g in got))}")
EOF
# scrub check: no username, home path or e-mail address in any text file that leaves ORC
bad=$(cd "$GAD" && { grep -rlI -E "/home/|/fslhome/|${USER}|[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}" \
    "standin/$SUB/rows" "standin/$SUB/prov" "${LOGS[@]}" 2>/dev/null || true; } | wc -l)
bad_s=$(grep -lI -E "/home/|/fslhome/|${USER}|[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}" "$STAGE"/*.txt "$STAGE/plan.json" 2>/dev/null | wc -l || true)
bad_d=$(find "$SRC/declogs" -name '*.jsonl' -print0 | xargs -0 -r grep -lI -E "/home/|/fslhome/|${USER}" 2>/dev/null | wc -l || true)
echo "scrub scan: $bad rows/prov/log files, $bad_s staged files, $bad_d decision-log files with a home path, username or e-mail"
[ "$bad" = 0 ] && [ "$bad_s" = 0 ] && [ "$bad_d" = 0 ] || { echo "not packing: scrub first"; exit 3; }
# MANIFEST.csv: every plain file, as it will sit in the bundle
python3 - "$STAGE/MANIFEST.csv" "$NAME" "$SRC" "$GAD" "$STAGE" "${LOGS[@]}" <<'EOF'
import csv, hashlib, pathlib, sys
out, name, src, gad, stage = sys.argv[1], sys.argv[2], pathlib.Path(sys.argv[3]), pathlib.Path(sys.argv[4]), pathlib.Path(sys.argv[5])
logs = sys.argv[6:]
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()
items = []
for sub in ("rows", "prov", "declogs"):
    for p in sorted((src / sub).rglob("*")):
        if p.is_file():
            items.append((f"{name}/{p.relative_to(src)}", p))
items += [(f"{name}/{l}", gad / l) for l in logs]
items += [(f"{name}/{n}", stage / n) for n in ("plan.json", "env-lock.txt", "module-list.txt")]
with open(out, "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["path", "bytes", "sha256"])
    for rel, p in items:
        w.writerow([rel, p.stat().st_size, sha(p)])
print(f"manifest: {len(items)} files, {sum(p.stat().st_size for _, p in items) / 1e6:.1f} MB plain")
EOF
tar --zstd -cf "$GAD/bundles/$BUN" --transform "s#^#$NAME/#" \
    -C "$SRC" rows prov declogs -C "$GAD" "${LOGS[@]}" -C "$STAGE" plan.json env-lock.txt module-list.txt MANIFEST.csv
(cd "$GAD/bundles" && sha256sum "$BUN" >"$BUN.sha256")
echo "bundle $BUN: $(stat -c %s "$GAD/bundles/$BUN") bytes, sha256 $(cut -c1-64 "$GAD/bundles/$BUN.sha256"), $(tar --zstd -tf "$GAD/bundles/$BUN" | grep -vc '/$') members, ${#LOGS[@]} logs"
