#!/usr/bin/env python3
"""The compact comparison table of the recommendation study (issue 72): per arm at year one, the recommended
recipe's true height, seeds within 5 %, the best recipe tested, paired changes against one factor at a time (with and
without the rule) and the fix as kept, and how often the pick changes in the last quarter, from
``summarize.py``'s ``online_s<seeds>.json`` (one or more, pooled by seed).

    python twin/report/rec/compare.py twin/report/out_rec/online_s4-15.json [more.json] --out compare_s4-15.md
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
import importlib.util  # noqa: E402

_spec = importlib.util.spec_from_file_location("stall_summarize", HERE.parent / "stall" / "summarize.py")
SS = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(SS)

WORDS = {"s30_sweep_rp": "the fix as kept", "rp_c8_top2": "the fix with the rule and confirmation runs",
         "ofat": "one factor at a time", "ofat_c8_top2": "one factor at a time with the rule and confirmation runs",
         "random": "random search", "random_c8_top2": "random search with the rule and confirmation runs"}
YEAR = "365.25"


def pooled(paths):
    """{arm: {seed: (rec, best_tested, late_changes)}} over the files (a later file adds seeds)."""
    out = {}
    for p in paths:
        tab = json.loads(Path(p).read_text())[YEAR]
        for arm, e in tab.items():
            lc = e.get("late_changes") or [None] * len(e["seeds"])
            for s, r, b, c in zip(e["seeds"], e["rec"], e["best_tested"], lc):
                out.setdefault(arm, {})[int(s)] = (float(r), float(b), c)
    return out


def table(rows, order, vs=("ofat", "ofat_c8_top2", "s30_sweep_rp")):
    L = ["| Arm | Seeds | Recommended recipe, median (IQR) | Within 5 % | Best recipe tested, median (within 5 %) | "
         + " | ".join(f"Paired change vs {WORDS[v]}, points (95 % interval), seeds better / worse" for v in vs)
         + " | Pick changes in the last quarter, median |", "|---|---|---|---|---|" + "---|" * len(vs) + "---|"]
    res = {}
    for arm in order:
        if arm not in rows:
            continue
        S = sorted(rows[arm])
        rec = np.array([rows[arm][s][0] for s in S])
        bt = np.array([rows[arm][s][1] for s in S])
        lc = [rows[arm][s][2] for s in S if rows[arm][s][2] is not None]
        cells, pv = [], {}
        for v in vs:
            if v == arm or v not in rows:
                cells.append("")
                continue
            common = [s for s in S if s in rows[v]]
            d = np.array([rows[arm][s][0] - rows[v][s][0] for s in common])
            ci = SS.boot(d)
            pv[v] = dict(n=len(d), mean_points=float(100 * d.mean()), ci95_points=[100 * x for x in ci],
                         better=int((d > 1e-9).sum()), worse=int((d < -1e-9).sum()))
            cells.append(f"{100 * d.mean():+.1f} ({100 * ci[0]:+.1f} to {100 * ci[1]:+.1f}), "
                         f"{pv[v]['better']} / {pv[v]['worse']}")
        res[arm] = dict(seeds=S, rec=rec.round(5).tolist(), best_tested=bt.round(5).tolist(),
                        rec_median=float(np.median(rec)), within5=int((rec >= 0.95).sum()),
                        best_tested_median=float(np.median(bt)), tested5=int((bt >= 0.95).sum()), paired=pv,
                        late_changes_median=float(np.median(lc)) if lc else None)
        L.append(f"| {WORDS.get(arm, arm)} (`{arm}`) | {len(S)} | {100 * np.median(rec):.1f} % "
                 f"({100 * np.quantile(rec, 0.25):.1f} to {100 * np.quantile(rec, 0.75):.1f}) | "
                 f"{int((rec >= 0.95).sum())} of {len(S)} | {100 * np.median(bt):.1f} % ({int((bt >= 0.95).sum())}) | "
                 + " | ".join(cells) + f" | {'' if not lc else format(np.median(lc), 'g')} |")
    return "\n".join(L), res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("online", nargs="+")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    rows = pooled(a.online)
    md, res = table(rows, list(WORDS))
    Path(a.out).write_text(md + "\n")
    Path(a.out).with_suffix(".json").write_text(json.dumps(res, indent=1) + "\n")
    print(md)


if __name__ == "__main__":
    main()
