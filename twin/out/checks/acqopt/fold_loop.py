"""Write the policy-loop campaigns of bench rows (engine "loop", ORC or the runner) back as twin/policy_loop.py's
files, so twin/figures/policies_regret.py and effect.py read them like the runner's grid (issue 72, 2026-12-25).

    python twin/out/checks/acqopt/fold_loop.py OUT_DIR ROWS.jsonl [ROWS.jsonl ...]

One file per campaign, ``<policy>_s<seed>_<lab>_<runs>.json``: the campaign's record as policy_loop.py writes it,
plus the bench row's run id, code (commit, code tree, dirty), environment (CPU model, versions) and row hash. Rows
of other engines are skipped; a campaign already in OUT_DIR is left as it is unless its row hash differs (then the
script stops: two different rows for one campaign need a person to look).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path


def main(argv):
    out = Path(argv[1])
    out.mkdir(parents=True, exist_ok=True)
    n_new = n_same = 0
    for p in argv[2:]:
        for line in Path(p).read_text().splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get("cfg", {}).get("engine") != "loop" or "loop" not in row:
                continue
            r = dict(row["loop"])
            r.update(bench_run_id=row["run_id"], code=row.get("code"), env=row.get("env"),
                     row_sha256=row.get("row_sha256"), made_utc=row.get("made_utc"))
            f = out / f"{r['policy']}_s{r['seed']}_{r['lab']}_{r['n_runs']}.json"
            if f.exists():
                old = json.loads(f.read_text())
                if old.get("row_sha256") != r["row_sha256"]:
                    raise SystemExit(f"{f.name}: a different row is already there ({old.get('row_sha256')} vs "
                                     f"{r['row_sha256']})")
                n_same += 1
                continue
            f.write_text(json.dumps(r, default=str))
            n_new += 1
    print(f"{n_new} campaigns written, {n_same} already there", flush=True)


if __name__ == "__main__":
    main(sys.argv)
