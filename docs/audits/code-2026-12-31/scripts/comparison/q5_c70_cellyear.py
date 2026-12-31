#!/usr/bin/env python3
"""c70 one-year rows: (1) do the runner rows and the ORC reruns of the old-list log-EI year agree; (2) what the
published year-end numbers are at ONE YEAR OF CELL TIME on the engine's own clock (years_from_minutes), instead of
at 5,854 runs."""
import json
from pathlib import Path
import numpy as np

REPO = __import__("pathlib").Path(str(next(p for p in __import__("pathlib").Path(__file__).resolve().parents if (p / "twin").is_dir() and (p / "simulation").is_dir())))
D = REPO / "twin/out/bench/runs"
def rows(p):
    return [json.loads(l) for l in p.read_text().splitlines() if l.strip()]

runner = {(r["cfg"]["arm"], r["cfg"]["seed"]): r for r in rows(D / "initial.jsonl") if r["cfg"]["engine"] == "campaign70"}
orc = {}
for p in sorted(D.glob("initial.slice-c70-ei-1y-orc-*.jsonl")):
    for r in rows(p):
        orc[(r["cfg"]["arm"], r["cfg"]["seed"])] = r
same = 0
for k, r in sorted(orc.items()):
    a, b = runner[k], r
    eq = (a["reports"] == b["reports"] and a["result"]["rec_curve"] == b["result"]["rec_curve"]
          and a["within_years"] == b["within_years"])
    same += eq
    if not eq:
        print("  differs:", k, a["reports"]["1y"]["rec_frac"], b["reports"]["1y"]["rec_frac"])
print(f"(1) ORC reruns equal to the runner rows (reports, kept curve, within_years): {same} of {len(orc)}; "
      f"runner commit {sorted({r['code']['commit'][:7] for r in runner.values()})}, "
      f"ORC commit {sorted({r['code']['commit'][:7] for r in orc.values()})}")

opt = {}
for p in sorted(D.glob("engine_opt_1y.*.jsonl")):
    for r in rows(p):
        opt.setdefault((r["cfg"]["arm"], r["cfg"]["seed"]), []).append(r)
dup = {k: v for k, v in opt.items() if len(v) > 1}
print("    engine_opt_1y duplicates (runner and ORC rows of the same id):",
      {k: [x['reports']['1y']['rec_frac'] for x in v] for k, v in dup.items()})

MIN_PER_YEAR = None
print("\n(2) at 5,854 runs (published) against at 1.0 year of cell time (the engine's own clock):")
for arm, src in (("ei", runner), ("ucb", runner), ("qnipv", runner), ("ei~opt", {k: v[-1] for k, v in opt.items()})):
    at_runs, at_year, runs_at_year, err_runs, err_year, cross_year, cross_runs, hold_year, hold_runs = [], [], [], [], [], 0, 0, 0, 0
    for s in range(12):
        r = src[(arm, s)]
        cps = r["result"]["checkpoints"]
        last = cps[-1]
        mpy = last["cell_min"] / last["years_5854"]            # cell minutes in a year on the engine's clock
        curve = r["result"]["rec_curve"]
        c1 = [(n, cm / mpy, f) for n, cm, f in curve if cm / mpy <= 1.0 + 1e-9]
        at_year.append(100 * c1[-1][2]); runs_at_year.append(c1[-1][0])
        at_runs.append(100 * r["reports"]["1y"]["rec_frac"])
        cy = [c for c in cps if c["years_5854"] <= 1.0 + 1e-9]
        err_year.append(100 * (np.exp(cy[-1]["rmse_logH"]) - 1)); err_runs.append(100 * (np.exp(last["rmse_logH"]) - 1))
        cross_year += any(f >= 0.95 for _, _, f in c1)
        cross_runs += any(f >= 0.95 for _, _, f in curve)
        hold_year += c1[-1][2] >= 0.95
        hold_runs += r["reports"]["1y"]["rec_frac"] >= 0.95
    q = lambda v: f"{np.median(v):.0f} ({np.quantile(v, .25):.0f} to {np.quantile(v, .75):.0f})"
    print(f"  {arm:7s} best recipe %: at 5,854 runs {q(at_runs)}; at 1.0 cell-year {q(at_year)} "
          f"(median {np.median(runs_at_year):.0f} runs; last kept curve point)")
    print(f"          model error %, all inputs: at 5,854 runs {q(err_runs)}; at the last checkpoint within 1.0 cell-year {q(err_year)}")
    print(f"          first crossing of 95 %: within 5,854 runs {cross_runs} of 12; within 1.0 cell-year {cross_year} of 12; "
          f"at or above 95 % at the end: 5,854 runs {hold_runs} of 12; 1.0 cell-year {hold_year} of 12")
