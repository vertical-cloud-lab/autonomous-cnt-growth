"""Every run id that has rows in more than one committed rows file, which one bench.rows() returns (first file in
sorted order), and whether their code trees / row hashes differ."""
import json, collections, sys
from pathlib import Path
REPO = next(p for p in __import__("pathlib").Path(__file__).resolve().parents if (p / "twin").is_dir() and (p / "simulation").is_dir())
seen = collections.defaultdict(list)
for p in sorted((REPO / "twin/out/bench/runs").glob("*.jsonl")):
    if p.name.endswith(".errors.jsonl"):
        continue
    for i, line in enumerate(p.read_text().splitlines()):
        if line.strip():
            r = json.loads(line)
            seen[r["run_id"]].append((p.name, (r.get("code") or {}).get("code_tree"), r.get("row_sha256", "")[:12],
                                      (r.get("env") or {}).get("cpu", "")[:28]))
dup = {k: v for k, v in seen.items() if len(v) > 1}
print("run ids:", len(seen), "| with rows in more than one place:", len(dup))
diff_tree = {k: v for k, v in dup.items() if len({x[1] for x in v}) > 1}
diff_hash = {k: v for k, v in dup.items() if len({x[2] for x in v}) > 1}
print("... of which code trees differ:", len(diff_tree), "| row hashes differ:", len(diff_hash))
for k, v in list(diff_hash.items())[:8]:
    print(" ", k, "-> rows() returns", v[0][0], "|", v)
