#!/usr/bin/env python3
"""Cut the ORC plan for what the stall study (issue 72, 2026-12-31) left undone on the runner. Nothing is submitted.

    python twin/orc/stall_plan.py --variants s30_sweep_rp,switch30,repel --twin-tag s30sweeprp \
        --screen-variants nei,tr,ind_top,sweep,sweep_m,s30_sweep,s30_sweep_rl [--name stall]

Two parts:

1. The stand-in cell (twin/report/standin.py) with the fixes of twin/report/stall/run_fix.py, run from day 0 with
   the fix on (``run_fix.py --declog -``), 16 seeds to ten years: each chosen fix, the unchanged cell on the new code
   (``default``: it should give ORC's committed ``auto`` rows exactly; a check that the Cholesky fix leaves the arm
   alone) and one factor at a time to ten years (``ofat``: ORC ran it to five only), plus one factor at a time with
   the local recommendation when a chosen fix uses it (``ofat_rl``), so the comparison stays fair; and, for a year
   only (``--screen-variants``), each single fix the runner screened on four seeds, so every arm gets 16 paired
   seeds. A Slurm array, one row a task (twin/orc/stall_standin.sbatch): ``<name>-standin.json``.
2. Twin bench rows for twin/orc/orc.sh (``<name>-twin.json``): the four tier-2 rows that failed at the sparse GP's
   Cholesky (``twin_proposed+sparse_hybrid`` s1 and s15, ``twin_conventional+sparse_hybrid`` s4 and s13), now
   finishing through ``engine.build_sparse`` (the fit redone with ``LS_FLOOR`` only where the factorization fails),
   and the chosen fix ported to the twin's sparse arm
   on child 2's truth (``proposed+sparse_hybrid~<tag>``, twin/policies.py MODE_TAGS), 16 seeds, a year, beside
   tier 2's rows of the unchanged arm.

Estimates are m12 hours: the stand-in rows from ORC's own rows of the same arms (``rows_orc``'s timings; a fix with
the sweep or the local recommendation is costed at the measured runner ratio of that fix over the unchanged arm, times
ORC's factor), the twin rows from tier 2's measured rows. Cut it once the code is committed: a job refuses another
code tree.
"""
from __future__ import annotations

import argparse
import json
import statistics as st
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT))
from twin import repro as R  # noqa: E402

ROWS_ORC = ROOT / "twin" / "report" / "out_engine_fix" / "rows_orc"
TIER2 = sorted((ROOT / "twin" / "out" / "bench" / "runs").glob("fix_child6.slice-twin-fix-chain-*.jsonl"))
PLANS = ROOT / "twin" / "out" / "bench" / "plans"
FAILED = ["twin_proposed+sparse_hybrid_s1_1y", "twin_proposed+sparse_hybrid_s15_1y",
          "twin_conventional+sparse_hybrid_s4_1y", "twin_conventional+sparse_hybrid_s13_1y"]


def orc_hours(arm, years):
    t = []
    for p in ROWS_ORC.glob(f"{arm}_y*_s*.json"):
        d = json.loads(p.read_text())
        t.append(float(d["timing"]["total_s"]) * years / float(d["years"]))
    return st.median(t) / 3600.0


def tier2_hours():
    out = {}
    for f in TIER2:
        for line in f.read_text().splitlines():
            r = json.loads(line)
            case = r["cfg"]["arm"].split("+")[0]
            out.setdefault(case, []).append(float(r["timing"]["total_s"]) / 3600.0)
    return {k: max(v) for k, v in out.items()}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--name", default="stall")
    ap.add_argument("--variants", required=True, help="run_fix.py VARIANTS to run to ten years")
    ap.add_argument("--cost-ratio", default="{}", help='JSON {variant: runner seconds over the unchanged arm\'s}')
    ap.add_argument("--twin-tag", default=None, help="twin/policies.py MODE_TAGS tag of the fix on child 2's truth")
    ap.add_argument("--years", type=float, default=10.0)
    ap.add_argument("--screen-variants", default="", help="run_fix.py VARIANTS to run for a year only (16 seeds each): "
                                                          "the single fixes the runner screened on 4 seeds")
    ap.add_argument("--screen-years", type=float, default=1.0)
    a = ap.parse_args(argv)
    made = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    tree, commit = R.code_tree(), R.code()["commit"]
    ratio = json.loads(a.cost_ratio)
    variants = a.variants.split(",")
    base_h = orc_hours("auto", a.years)
    ofat_h = orc_hours("auto_ofat", a.years)
    rows = [(v, base_h * float(ratio.get(v, 1.5)), f"ORC's auto rows ({base_h:.2f} h at {a.years:g} years) x "
             f"{float(ratio.get(v, 1.5)):.2f} (runner ratio of this fix over the unchanged arm)") for v in variants]
    rows.append(("default", base_h, "ORC's auto rows"))
    rows.append(("ofat", ofat_h, f"ORC's auto_ofat rows scaled to {a.years:g} years"))
    if any("rl" in v for v in variants):
        r_ = float(ratio.get("ofat_rl", 3.0))
        rows.append(("ofat_rl", ofat_h * r_, f"ORC's auto_ofat rows x {r_:.1f} (the local recommendation's fits)"))
    tasks = []
    for v, h, basis in rows:
        for s in range(16):
            tasks.append(dict(task=len(tasks), variant=v, seed=s, years=a.years, est_m12_h=round(h, 2), basis=basis))
    base_1y = orc_hours("auto", a.screen_years)
    for v in [x for x in a.screen_variants.split(",") if x]:
        h = base_1y * float(ratio.get(v, 1.5))
        basis = (f"ORC's auto rows ({base_1y:.2f} h at {a.screen_years:g} year) x {float(ratio.get(v, 1.5)):.2f}")
        for s in range(16):
            tasks.append(dict(task=len(tasks), variant=v, seed=s, years=a.screen_years, est_m12_h=round(h, 2),
                              basis=basis))
    sp = dict(name=f"{a.name}-standin", made_utc=made, code_tree=tree, commit=commit,
              script="twin/orc/stall_standin.sbatch", rows_out="twin/report/out_stall/rows_orc",
              est=dict(m12_hours=round(sum(t["est_m12_h"] for t in tasks), 1), orc_factor=1.73,
                       longest_row_m12_h=max(t["est_m12_h"] for t in tasks)),
              tasks=tasks)
    t2 = tier2_hours()
    jobs = []
    for rid in FAILED:
        case = rid.split("_")[1].split("+")[0]
        jobs.append(dict(job=len(jobs), est_core_h=round(t2[case] * 1.2, 2), est_wall_h=round(t2[case] * 1.2, 2),
                         basis=f"the longest tier-2 {case} row that finished ({t2[case]:.2f} h) x 1.2",
                         runs=[rid]))
    if a.twin_tag:
        for s in range(16):
            rid = f"twin_proposed+sparse_hybrid~{a.twin_tag}_s{s}_1y"
            jobs.append(dict(job=len(jobs), est_core_h=round(t2["proposed"] * 1.5, 2),
                             est_wall_h=round(t2["proposed"] * 1.5, 2),
                             basis=f"the longest tier-2 proposed row ({t2['proposed']:.2f} h) x 1.5 (the fix's search)",
                             runs=[rid]))
    bp = dict(name=f"{a.name}-twin", experiments=["fix_child6", "stall_twin"], n_runs=len(jobs), chain=False,
              workers=1, job_time="1-00:00:00", mem="8G", code_tree=tree, commit=commit, made_utc=made,
              est=dict(core_h=round(sum(j["est_core_h"] for j in jobs), 1), orc_factor=1.73), jobs=jobs)
    PLANS.mkdir(parents=True, exist_ok=True)
    (PLANS / f"{sp['name']}.json").write_text(json.dumps(sp, indent=1) + "\n")
    (PLANS / f"{bp['name']}.json").write_text(json.dumps(bp, indent=1) + "\n")
    L = ["<!-- Written by twin/orc/stall_plan.py with its two plan files; rerun it rather than editing. -->",
         "# The ORC plan for the stall fixes (issue 72, 2026-12-31; not submitted)", "",
         f"Plan files: [`{sp['name']}.json`](../out/bench/plans/{sp['name']}.json) (the stand-in rows, a Slurm array, "
         f"`twin/orc/stall_standin.sbatch`) and [`{bp['name']}.json`](../out/bench/plans/{bp['name']}.json) (twin bench "
         f"rows for `orc.sh`), cut at commit `{commit[:7]}` (code tree `{tree}`). Nothing here was submitted. It is "
         "separate from [`FIX_PLAN.md`](FIX_PLAN.md) and [`ENGINE_PLAN.md`](ENGINE_PLAN.md), which are pinned to "
         "their own commits; rows from those plans and from this one are kept apart (`rows_orc` there, "
         "`twin/report/out_stall/rows_orc` here).", "",
         "What the runner did, and why these rows are left: [`twin/report/out_stall/README.md`]"
         "(../report/out_stall/README.md).", "",
         "| Part | What | Rows | Estimated m12 core-hours | Longest row (m12 h) |", "|---|---|---|---|---|"]
    for v, y in dict.fromkeys((t["variant"], t["years"]) for t in tasks):
        tt = [t for t in tasks if t["variant"] == v and t["years"] == y]
        L.append(f"| stand-in | `{v}`, {y:g} year{'s' if y != 1 else ''}, seeds 0 to 15 | {len(tt)} | "
                 f"{sum(t['est_m12_h'] for t in tt):.1f} | {max(t['est_m12_h'] for t in tt):.2f} |")
    L.append(f"| twin | the four tier-2 rows that failed (Cholesky), a year | 4 | "
             f"{sum(j['est_core_h'] for j in jobs[:4]):.1f} | {max(j['est_core_h'] for j in jobs[:4]):.2f} |")
    if a.twin_tag:
        L.append(f"| twin | `proposed+sparse_hybrid~{a.twin_tag}` on child 2's truth, a year, seeds 0 to 15 | 16 | "
                 f"{sum(j['est_core_h'] for j in jobs[4:]):.1f} | {max(j['est_core_h'] for j in jobs[4:]):.2f} |")
    L += ["", f"Total: {sp['est']['m12_hours'] + bp['est']['core_h']:.0f} m12 core-hours.", "",
          "**Commands** (from an approval-gated ORC session, in a worktree at the plan's commit; see "
          "[`BRIEF.md`](BRIEF.md) for the session rules):", "",
          "```",
          f"sbatch --array=0-{len(tasks) - 1}%32 --export=ALL,REPO_DIR=\"$PWD\",PLAN=twin/out/bench/plans/"
          f"{sp['name']}.json,OUT_DIR=<run folder>/standin twin/orc/stall_standin.sbatch",
          f"bash twin/orc/orc.sh submit twin/out/bench/plans/{bp['name']}.json",
          "```", "",
          "The stand-in rows come back to `twin/report/out_stall/rows_orc/` and are compared with ORC's own rows of "
          "the old list, one factor at a time and random search in `twin/report/out_engine_fix/rows_orc/` "
          "(`python twin/report/stall/summarize.py --rows twin/report/out_stall/rows_orc --seeds 0-15 --days "
          "365.25,730.5,1826.25,3652.5 --orc`). `default` must match those `auto` rows bit for bit; if it does not, "
          "say so before comparing anything else. The twin rows go to `twin/out/bench/runs/` as usual.", "",
          "**How the estimates were made:** " + "; ".join(sorted({f"`{t['variant']}`: {t['basis']}" for t in tasks}))
          + "; twin rows: " + "; ".join(sorted({j["basis"] for j in jobs})) + "."]
    (HERE / "STALL_PLAN.md").write_text("\n".join(L) + "\n")
    print(json.dumps(dict(standin=sp["est"], twin=bp["est"], tasks=len(tasks), jobs=len(jobs))))


if __name__ == "__main__":
    main()
