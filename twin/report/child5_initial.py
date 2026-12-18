"""Child 5's initial grid, as far as it has run: one-year campaigns of the autonomous lab on the campaign engine.

The grid (``twin/out/bench/runs/initial.jsonl`` on ``claude/twin-repro``) runs PR 70's campaign engine and virtual lab
with seven policies, 12 seeds each, for one year from day 0 at the operations model's rate. It has no hand-run lab, so
it can't replace this report's arms; it is the cross-check on the autonomous lab's policy. Only arms with at least 12
seeds are reported (the twin standard); the others are listed as missing.

    python twin/report/child5_initial.py --rows /path/to/initial.jsonl --code <child 5 commit>
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
MIN_SEEDS = 12


def _rel(v):
    """RMSE of log height as a typical factor, in percent (as the figures)."""
    return 100 * (math.exp(v) - 1)


def summarize(path: Path, code: str | None = None) -> dict:
    raw = path.read_bytes()
    rows = [json.loads(line) for line in raw.decode().splitlines() if line.strip()]
    arms: dict[str, list[dict]] = {}
    for r in rows:
        arms.setdefault(r["cfg"]["arm"], []).append(r)
    out = dict(source="claude/twin-repro twin/out/bench/runs/initial.jsonl", code=code,
               sha256=hashlib.sha256(raw).hexdigest(), n_rows=len(rows), min_seeds=MIN_SEEDS, arms={}, too_few={})
    for arm, rs in sorted(arms.items()):
        seeds = sorted({r["cfg"]["seed"] for r in rs})
        if len(seeds) < MIN_SEEDS:
            out["too_few"][arm] = len(seeds)
            continue
        rep = [r["reports"]["1y"] for r in rs if "1y" in r.get("reports", {})]
        q = lambda k: np.percentile([x[k] for x in rep if x.get(k) is not None], [25, 50, 75]).tolist()
        hit5 = sum(1 for r in rs if (r.get("within_years") or {}).get("5pct") is not None)
        out["arms"][arm] = dict(
            seeds=seeds, engine=rs[0]["cfg"]["engine"], years=rs[0]["cfg"]["years"],
            H_max_um=rs[0]["result"]["H_max_um"], n_runs=q("n_runs")[1],
            err_pct=[_rel(v) for v in q("rmse_logH")], cover90=q("cover90"), best_frac=q("rec_frac"),
            within5_of=(hit5, len(rs)))
    return out


def table(s: dict) -> str:
    name = dict(qnipv="qNIPV (map first)", ei="log EI", ucb="UCB", hybrid="qNIPV, then log EI (this report's policy)",
                sobol="Sobol (no model)", grid="3-level factorial (no model)", qnipv_cost="qNIPV per minute of cell time",
                random="random", nipv_then_lognei="qNIPV, then log NEI")
    lines = ["| Policy (autonomous lab, one year, 12 seeds) | Runs | Model error, all inputs | Truths inside 90 % "
             "interval | Best recipe, share of the maximum | Seeds within 5 % |", "|---|---|---|---|---|---|"]
    for arm, a in sorted(s["arms"].items(), key=lambda kv: -kv[1]["best_frac"][1]):
        e, c, b = a["err_pct"], a["cover90"], a["best_frac"]
        lines.append(f"| {name.get(arm, arm)} | {a['n_runs']:,.0f} | {e[1]:.0f} % ({e[0]:.0f} to {e[2]:.0f}) | "
                     f"{100 * c[1]:.0f} % | {100 * b[1]:.0f} % ({100 * b[0]:.0f} to {100 * b[2]:.0f}) | "
                     f"{a['within5_of'][0]} of {a['within5_of'][1]} |")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", required=True)
    ap.add_argument("--code", default=None, help="child 5's commit the rows came from")
    a = ap.parse_args()
    s = summarize(Path(a.rows), a.code)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "child5_initial.json").write_text(json.dumps(s, indent=1) + "\n")
    md = table(s) + "\n"
    if s["too_few"]:
        md += "\nNot yet at 12 seeds: " + ", ".join(f"{k} ({v})" for k, v in sorted(s["too_few"].items())) + ".\n"
    (OUT / "child5_initial.md").write_text(md)
    print(md)


if __name__ == "__main__":
    main()
