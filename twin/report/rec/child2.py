#!/usr/bin/env python3
"""Child 2's truth: the recommendation rule with confirmation runs on the twin's sparse arm (tag ``s30sweeprpc8``)
beside the stall study's rows of the fix alone (``s30sweeprp``) and ORC's tier-2 rows of the unchanged arm
(twin/report/out_stall/child2.json), proposed cell, a year.

    python twin/report/rec/child2.py --rows twin/report/out_rec/rows/twin --out twin/report/out_rec/child2.json
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
STALL = ROOT / "twin" / "report" / "out_stall"


def facts(row):
    rep = row["reports"]["1y"]
    return dict(rec=rep["model_rec_frac"], tested=rep["best_tested_frac"], rmse=rep["model_rmse_logH"],
                cover90=rep["model_cover90"], results=rep["results"], within=row.get("within_years"),
                fits=(row.get("timing") or {}).get("n_fits"), cpu_s=(row.get("timing") or {}).get("cpu_s"),
                policy_extra=row.get("policy_extra"), code=(row.get("code") or {}).get("commit", "")[:7],
                dirty=(row.get("code") or {}).get("dirty"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--tag", default="s30sweeprpc8")
    a = ap.parse_args()
    old = {e["seed"]: e for e in json.loads((STALL / "child2.json").read_text())}
    res = []
    for p in sorted(Path(a.rows).glob(f"*~{a.tag}_s*.json")):
        if p.name.endswith(".first_port.json"):     # the first port's rows (no repeat matched), shown on one line
            continue
        s = int(re.search(r"_s(\d+)(_1y)?\.json$", p.name).group(1))
        f = facts(json.loads(p.read_text()))
        o = old.get(s)
        fp = p.with_name(p.name[:-len(".json")] + ".first_port.json")
        res.append(dict(seed=s, rule=f, first_port=facts(json.loads(fp.read_text())) if fp.exists() else None,
                        fix_alone=None if o is None else {k: o[k][0] for k in ("rec", "tested", "rmse",
                                                                                              "cover90", "results")},
                        unchanged=None if o is None else {k: o[k][1] for k in ("rec", "tested", "rmse", "cover90",
                                                                               "results")}))
    Path(a.out).write_text(json.dumps(res, indent=1) + "\n")
    L = ["| Child 2's truth, proposed cell, year one | " + " | ".join(
        f"Seed {e['seed']}: rule / fix alone / unchanged" for e in res) + " |", "|---|" + "---|" * len(res)]
    rows = [("The bench's pick (an exact GP refitted on the data), share of the tallest", "rec",
             lambda v: f"{100 * v:.1f} %"),
            ("Best recipe tested", "tested", lambda v: f"{100 * v:.1f} %"),
            ("The bench's exact GP: error, ln height (RMSE)", "rmse", lambda v: f"{v:.2f}"),
            ("The bench's exact GP: 90 % interval coverage", "cover90", lambda v: f"{v:.2f}"),
            ("Forests tested in the year", "results", lambda v: f"{v:,}")]
    for lab, k, fmt in rows:
        L.append(f"| {lab} | " + " | ".join(
            f"{fmt(e['rule'][k])} / {fmt(e['fix_alone'][k]) if e['fix_alone'] else '-'} / "
            f"{fmt(e['unchanged'][k]) if e['unchanged'] else '-'}" for e in res) + " |")
    L.append("| Confirmation runs (matched to a leader) | " + " | ".join(
        f"{(e['rule']['policy_extra'] or {}).get('n_confirm', '-')} ({(e['rule']['policy_extra'] or {}).get('n_confirm_matched', '-')})"
        " / 0 / 0" for e in res) + " |")
    if any((e["rule"]["policy_extra"] or {}).get("final") for e in res):
        # the policy's own pick (twin/bench.py policy_extra["final"]); the rows above are the bench's scorer's pick
        def own(e, k):
            fin = (e["rule"]["policy_extra"] or {}).get("final")
            return f"{100 * fin[k + '_frac']:.1f} % ({fin[k + '_reads']} readings) / - / -" if fin else "- / - / -"
        L.append("| The rule's own pick, scored on the truth | " + " | ".join(own(e, "rec") for e in res) + " |")
        L.append("| The highest sparse-GP mean on the same data | " + " | ".join(own(e, "def") for e in res) + " |")
    if any(e["first_port"] for e in res):
        L.append("| The bench's pick, the first port (no repeat matched) | " + " | ".join(
            (f"{100 * e['first_port']['rec']:.1f} % ({(e['first_port']['policy_extra'] or {}).get('n_confirm', '-')} "
             f"confirmation runs, 0 matched)") if e["first_port"] else "-" for e in res) + " |")
    Path(a.out).with_suffix(".md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
