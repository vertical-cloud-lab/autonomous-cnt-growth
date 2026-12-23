"""Compare campaigns replayed with policy_loop.py against the committed rows of twin/out/policies (issue 72).

    PYTHONHASHSEED=0 python -m twin.policy_loop --arms qnipv,qlognei,ucb --seeds 0 --runs 140 --batch 7 \
        --lab virtual --workers 1 --out /tmp/replay_virtual
    python -I twin/out/checks/memory/policies_replay.py . DIR [DIR ...] [--before=DIR]

For every replayed campaign in the DIRs, checks that the curve, the decisions, the seeds record, the true maximum and
the run settings equal the committed row's exactly (timing, versions and code are expected to differ). With
--before, a campaign that the code before the fix replayed too (same file name in that folder) is also compared
with it, every field but timing, versions and code. Writes policies_replay.json next to this script; exit 1 if any
campaign differs from its committed row.
"""
import json
import platform
import sys
from pathlib import Path

FIELDS = ("curve", "decisions", "seeds", "H_max_um", "n_runs", "batch", "lab")
repo = Path(sys.argv[1])
before = next((Path(a.split("=", 1)[1]) for a in sys.argv[2:] if a.startswith("--before=")), None)
dirs = [a for a in sys.argv[2:] if not a.startswith("--")]
com = {}
for f in sorted((repo / "twin/out/policies").glob("rows_*_140.jsonl")):
    for line in f.open():
        r = json.loads(line)
        com[(r["policy"], r["seed"], r["lab"])] = r
out, ok_all = [], True
for d in dirs:
    for p in sorted(Path(d).glob("*.json")):
        a = json.loads(p.read_text())
        b = com.get((a["policy"], a["seed"], a["lab"]))
        if b is None:
            out.append(dict(policy=a["policy"], seed=a["seed"], lab=a["lab"], match=False, why="no committed row"))
            ok_all = False
            continue
        a = json.loads(json.dumps(a, default=str, sort_keys=True))
        same = {f: a.get(f) == b.get(f) for f in FIELDS}
        pre = None
        if before is not None and (before / p.name).exists():
            c = json.loads((before / p.name).read_text())
            keys = (set(a) | set(c)) - {"timing", "versions", "code"}
            pre = all(json.dumps(a.get(k), sort_keys=True) == json.dumps(c.get(k), sort_keys=True) for k in keys)
        ok = all(same.values())
        ok_all &= ok
        out.append(dict(policy=a["policy"], seed=a["seed"], lab=a["lab"], match=ok,
                        differ=[f for f, v in same.items() if not v], replay_versions=a.get("versions"),
                        replay_code=a.get("code"), replay_policy_s=round(a["timing"]["policy_s"], 1),
                        committed_versions=b.get("versions"), committed_policy_s=round(b["timing"]["policy_s"], 1),
                        same_as_code_before_fix=pre))
        print(a["policy"], a["seed"], a["lab"], "MATCH" if ok else f"DIFFER {out[-1]['differ']}",
              "" if pre is None else f"| same as the code before the fix: {pre}")
cpu = next((ln.split(":", 1)[1].strip() for ln in open("/proc/cpuinfo") if ln.startswith("model name")), "")
(Path(__file__).resolve().parent / "policies_replay.json").write_text(json.dumps(
    dict(fields_compared=list(FIELDS), cpu=cpu, python=platform.python_version(), all_match=ok_all,
         campaigns=out), indent=1) + "\n")
print("ALL MATCH" if ok_all else "SOME DIFFER")
sys.exit(0 if ok_all else 1)
