#!/usr/bin/env python3
"""Cut the ORC plan for what the stall study and the recommendation study (issue 72, 2026-12-31) left undone on the
runner. Nothing is submitted.

    python twin/orc/stall_plan.py --variants rp_c8m_top2,s30_sweep_rp,default,ofat,ofat_c8m_top2,random_c8m_top2 \
        --twin-tags s30sweeprpc8m,s30sweeprp --cost-ratio '{"rp_c8m_top2": 1.6}' [--name stall]

Two parts:

1. The stand-in cell (twin/report/standin.py) with the fixes of twin/report/stall/run_fix.py, run from day 0 with
   the fix on (``run_fix.py --declog -``), 16 seeds to ten years, one row per name in ``--variants``: a fix
   (VARIANTS), an arm without one (SCRATCH: ``default``, the unchanged cell on the new code, should give ORC's
   committed ``auto`` rows exactly; ``ofat``) or one factor at a time or random search with a fix that is not about
   the search (SCRATCH_FIX: ``ofat_<rule>``, ``random_<rule>``, the recommendation rule and confirmation runs of
   twin/report/recrules.py); and, for a year only, ``--screen-variants``. A Slurm array, one row a task
   (twin/orc/stall_standin.sbatch, which also writes each row's full data log, STANDIN_FULL_LOG, capped at the
   2,048 stripes any rule could pick per decision, so that recommendation rules can be replayed afterward:
   twin/report/rec/replay.py): ``<name>-standin.json``.
2. Twin bench rows for twin/orc/orc.sh (``<name>-twin.json``): the four tier-2 rows that failed at the sparse GP's
   Cholesky (``twin_proposed+sparse_hybrid`` s1 and s15, ``twin_conventional+sparse_hybrid`` s4 and s13), now
   finishing through ``engine.build_sparse`` (the fit redone with ``LS_FLOOR`` only where the factorization fails),
   and each fix in ``--twin-tags`` ported to the twin's sparse arm on child 2's truth (``proposed+sparse_hybrid~<tag>``,
   twin/policies.py MODE_TAGS), 16 seeds, a year, beside tier 2's rows of the unchanged arm.

Estimates are m12 hours: the stand-in rows from ORC's own rows of the same arms (``rows_orc``'s timings: ``auto`` for
the fixes, ``auto_ofat`` and ``auto_random`` for one factor at a time and random search, with or without the rule; a
fix is costed at the measured runner ratio of that fix over the unchanged arm, ``--cost-ratio``, default 1.5), the
twin rows from tier 2's measured rows. Cut it once the code is committed: a job refuses another code tree.
"""
from __future__ import annotations

import argparse
import json
import subprocess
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
    ap.add_argument("--twin-tags", default="", help="several such tags, comma-separated (16 seeds each)")
    ap.add_argument("--dropped", default="", help="JSON {arm: why} of arms dropped since the last cut, for the page")
    ap.add_argument("--years", type=float, default=10.0)
    ap.add_argument("--screen-variants", default="", help="run_fix.py VARIANTS to run for a year only (16 seeds each): "
                                                          "the single fixes the runner screened on 4 seeds")
    ap.add_argument("--screen-years", type=float, default=1.0)
    ap.add_argument("--branch", default=None, help="the branch that holds this plan, passed to orc.sh submit (code "
                    "audit 2026-12-31, R6: without one it fetches claude/twin-repro); default: the current branch")
    a = ap.parse_args(argv)
    made = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    tree, commit = R.code_tree(), R.code()["commit"]
    branch = a.branch or subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], capture_output=True, text=True,
                                        cwd=HERE).stdout.strip()
    ratio = json.loads(a.cost_ratio)
    variants = list(dict.fromkeys(v for v in a.variants.split(",") if v))
    base_h = orc_hours("auto", a.years)
    fam_h = dict(ofat=orc_hours("auto_ofat", a.years), random=orc_hours("auto_random", a.years))
    rows = []
    for v in variants:
        if v == "default":
            rows.append((v, base_h, "ORC's auto rows"))
            continue
        fam = "ofat" if v.startswith("ofat") else "random" if v.startswith("random") else None
        r_ = float(ratio.get(v, 1.0 if v in ("ofat", "random") else 1.5))
        if fam:
            rows.append((v, fam_h[fam] * r_, f"ORC's auto_{fam} rows scaled to {a.years:g} years"
                         + (f" x {r_:.2f} (runner ratio with the rule over without)" if r_ != 1.0 else "")))
        else:
            rows.append((v, base_h * r_, f"ORC's auto rows ({base_h:.2f} h at {a.years:g} years) x {r_:.2f} "
                         "(runner ratio of this fix over the unchanged arm)"))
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
    tags = list(dict.fromkeys([t for t in a.twin_tags.split(",") if t] + ([a.twin_tag] if a.twin_tag else [])))
    for tag in tags:
        for s in range(16):
            rid = f"twin_proposed+sparse_hybrid~{tag}_s{s}_1y"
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
         "# The ORC plan for the stall fixes and the recommendation rule (issue 72, 2026-12-31; not submitted)", "",
         f"Plan files: [`{sp['name']}.json`](../out/bench/plans/{sp['name']}.json) (the stand-in rows, a Slurm array, "
         f"`twin/orc/stall_standin.sbatch`) and [`{bp['name']}.json`](../out/bench/plans/{bp['name']}.json) (twin bench "
         f"rows for `orc.sh`), cut at commit `{commit[:7]}` (code tree `{tree}`). Nothing here was submitted. It is "
         "separate from [`FIX_PLAN.md`](FIX_PLAN.md) and [`ENGINE_PLAN.md`](ENGINE_PLAN.md), which are pinned to "
         "their own commits; rows from those plans and from this one are kept apart (`rows_orc` there, "
         "`twin/report/out_stall/rows_orc` here).", "",
         "What the runner did, and why these rows are left: [`twin/report/out_stall/README.md`]"
         "(../report/out_stall/README.md) (the search) and [`twin/report/out_rec/README.md`]"
         "(../report/out_rec/README.md) (the recommendation).", ""]
    dropped = json.loads(a.dropped) if a.dropped else {}
    if dropped:
        L += ["**Dropped since the cut at `9e1d271`:** " + "; ".join(f"`{k}` ({v})" for k, v in dropped.items()) + ".",
              ""]
    L += ["**Logs for replaying recommendation rules.** Every stand-in row writes its decision log "
          "(`CAMPAIGN_DECISION_LOG`) and its full data log (`STANDIN_FULL_LOG`: every reading, every tested stripe "
          "with its run, role and true height, and at every decision the sparse GP's mean, feature variance and "
          "leftover variance at the 2,048 stripes with the highest mean + 2 sd plus the 512 highest means, "
          "`STANDIN_FULL_LOG_TOP=2048`), so that any rule in `twin/report/rec/replay.py` can be replayed on the rows "
          "afterward without new runs. A ten-year row's full log is about 100 MB before compression. The twin rows "
          "keep the twin's own logs; a full data log for the twin is not written yet.", "",
         "| Part | What | Rows | Estimated m12 core-hours | Longest row (m12 h) |", "|---|---|---|---|---|"]
    for v, y in dict.fromkeys((t["variant"], t["years"]) for t in tasks):
        tt = [t for t in tasks if t["variant"] == v and t["years"] == y]
        L.append(f"| stand-in | `{v}`, {y:g} year{'s' if y != 1 else ''}, seeds 0 to 15 | {len(tt)} | "
                 f"{sum(t['est_m12_h'] for t in tt):.1f} | {max(t['est_m12_h'] for t in tt):.2f} |")
    L.append(f"| twin | the four tier-2 rows that failed (Cholesky), a year | 4 | "
             f"{sum(j['est_core_h'] for j in jobs[:4]):.1f} | {max(j['est_core_h'] for j in jobs[:4]):.2f} |")
    for i, tag in enumerate(tags):
        jj = jobs[4 + 16 * i:4 + 16 * (i + 1)]
        L.append(f"| twin | `proposed+sparse_hybrid~{tag}` on child 2's truth, a year, seeds 0 to 15 | 16 | "
                 f"{sum(j['est_core_h'] for j in jj):.1f} | {max(j['est_core_h'] for j in jj):.2f} |")
    L += ["", f"Total: {sp['est']['m12_hours'] + bp['est']['core_h']:.0f} m12 core-hours.", "",
          "**Commands** (from an approval-gated ORC session, in a worktree at the commit that holds this page and "
          f"its two plan files, on branch `{branch}`, whose code tree must be `{tree}`; the plan's `commit` is the "
          "code it was cut at, which predates the plan files (code audit 2026-12-31, R6). See "
          "[`BRIEF.md`](BRIEF.md) for the session rules. The stand-in array asks for the m12 nodes "
          "(`--constraint=zen3` in `stall_standin.sbatch`, R5), and the twin part runs one core a row (`CPUS=1`, R8; "
          "`orc.sh` defaults to 4):", "",
          "```",
          f"sbatch --array=0-{len(tasks) - 1}%32 --export=ALL,REPO_DIR=\"$PWD\",PLAN=twin/out/bench/plans/"
          f"{sp['name']}.json,OUT_DIR=<run folder>/standin twin/orc/stall_standin.sbatch",
          f"CPUS=1 bash twin/orc/orc.sh submit twin/out/bench/plans/{bp['name']}.json {branch}",
          "```", "",
          "The stand-in rows come back to `twin/report/out_stall/rows_orc/` and are compared with ORC's own rows of "
          "the old list, one factor at a time and random search in `twin/report/out_engine_fix/rows_orc/` "
          "(`python twin/report/stall/summarize.py --rows twin/report/out_stall/rows_orc --seeds 0-15 --days "
          "365.25,730.5,1826.25,3652.5 --orc --base default`; with the default `--base base` it prints no paired "
          "changes, R4). `default` must match those `auto` rows bit for bit, compared field by field over the keys "
          "both rows have apart from `timing` (`default` rows carry extra keys, R2); if it does not, say so before "
          "comparing anything else. The rules that spend no runs are replayed on the full logs "
          "afterward (`python twin/report/rec/replay.py --logs <run folder>/standin/full --out replay.json`), and "
          "`python twin/report/rec/diagnose.py` splits each row's gap as the recommendation study did. The full "
          "logs are too large for the repository: bundle them per the ORC data rules (CLAUDE.md). The twin rows go "
          "to `twin/out/bench/runs/` as usual.", "",
          "**How the estimates were made:** " + "; ".join(sorted({f"`{t['variant']}`: {t['basis']}" for t in tasks}))
          + "; twin rows: " + "; ".join(sorted({j["basis"] for j in jobs})) + "."]
    (HERE / "STALL_PLAN.md").write_text("\n".join(L) + "\n")
    print(json.dumps(dict(standin=sp["est"], twin=bp["est"], tasks=len(tasks), jobs=len(jobs))))


if __name__ == "__main__":
    main()
