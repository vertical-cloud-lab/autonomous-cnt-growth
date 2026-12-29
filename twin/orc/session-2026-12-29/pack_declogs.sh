#!/bin/bash
# Issue 72, ORC session 52413025014: pack a twin plan's decision logs (CAMPAIGN_DECISION_LOG or TWIN_DECISION_LOG
# =declogs, which each job writes in its own worktree, jobs/job-<k>/declogs) into one bundle in the group scratch,
# for the runner to fetch and archive. orc.sh pack/fetch bring back the rows and provenance but not these.
#   usage: bash pack_declogs.sh PLAN_NAME TAG [JOB ...]
#     PLAN_NAME  the plan's folder under $GAD/twin (c70-ei-1y-orc, twin-fix-chain)
#     TAG        the bundle's job field: cnt-twin-PLAN_NAME-declogs_TAG_01.tar.zst (the Slurm array id, say)
#     JOB        plan jobs to include (default: every job whose declogs folder has files)
# The bundle holds PLAN_NAME-declogs/job-<k>/declogs/... and MANIFEST.csv (path, bytes, sha256 of every plain file).
# Before packing it scans the logs' JSON lines for the ORC username and home paths and stops if any is found. It
# prints counts, sizes and the bundle's sha256, never a path under home.
set -euo pipefail
PLAN="$1" TAG="$2"
shift 2
GAD=$(readlink -f "$HOME/cnt_hpc/runs/72-52413025014/gad")
P="$GAD/twin/$PLAN"
[ -d "$P/jobs" ] || { echo "no plan folder $PLAN"; exit 2; }
JOBS=()
if [ $# -gt 0 ]; then
    for k in "$@"; do JOBS+=("job-$k/declogs"); done
else
    for d in "$P"/jobs/job-*/declogs; do
        [ -n "$(find "$d" -type f -print -quit 2>/dev/null)" ] && JOBS+=("$(basename "$(dirname "$d")")/declogs")
    done
fi
[ ${#JOBS[@]} -gt 0 ] || { echo "no decision logs in $PLAN"; exit 2; }
NAME="$PLAN-declogs"
BUN="cnt-twin-${NAME}_${TAG}_01.tar.zst"
STAGE="$GAD/bundles/stage-$NAME-$TAG"
mkdir -p "$STAGE"
bad=$(cd "$P/jobs" && find "${JOBS[@]}" -name '*.jsonl' -print0 | xargs -0 -r grep -lI -E "/home/|/fslhome/|${USER}" 2>/dev/null | wc -l || true)
echo "scrub scan: $bad decision-log files with a home path or the username"
[ "$bad" = 0 ] || { echo "not packing: scrub first"; exit 3; }
python3 - "$STAGE/MANIFEST.csv" "$NAME" "$P/jobs" "${JOBS[@]}" <<'EOF'
import csv, hashlib, pathlib, sys
out, name, root = sys.argv[1], sys.argv[2], pathlib.Path(sys.argv[3])
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()
items = [p for j in sys.argv[4:] for p in sorted((root / j).rglob("*")) if p.is_file()]
with open(out, "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["path", "bytes", "sha256"])
    for p in items:
        w.writerow([f"{name}/{p.relative_to(root)}", p.stat().st_size, sha(p)])
print(f"manifest: {len(items)} files in {len(sys.argv) - 4} job folders, {sum(p.stat().st_size for p in items) / 1e6:.1f} MB plain")
EOF
tar --zstd -cf "$GAD/bundles/$BUN" --transform "s#^#$NAME/#" -C "$P/jobs" "${JOBS[@]}" -C "$STAGE" MANIFEST.csv
(cd "$GAD/bundles" && sha256sum "$BUN" >"$BUN.sha256")
echo "bundle $BUN: $(stat -c %s "$GAD/bundles/$BUN") bytes, sha256 $(cut -c1-64 "$GAD/bundles/$BUN.sha256")"
