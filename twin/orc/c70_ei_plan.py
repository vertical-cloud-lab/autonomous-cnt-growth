"""Part C of issue 72's ORC session of 2026-12-29: a small bench plan with the campaign engine's one-year log-EI rows.

The nine rows of ``engine-search-c70.json`` that the runner did not make (``c70_ei~opt_s{2,4..11}_1y``, the new
search), and, for a comparison made on one machine, the three the runner did make (seeds 0, 1 and 3, new search) and
the old list's twelve (``c70_ei_s{0..11}_1y``). One row a job, so a job's core-hours are its row's. The rest of
``engine-search-c70.json`` is not in this plan.

The plan's code tree is the c70 plan's (``a7fe04c3083fc79d``): the rows are that code's rows. Fifteen of these run ids
already have rows made on the runner (``initial.jsonl``, ``engine_opt_1y.slice-runner-ei-s*.jsonl``), and
``twin.bench ids`` skips a run id it finds in the worktree's rows, so the job worktrees leave those two files out
(``twin/orc/sparse-c70-rerun.txt``, a sparse checkout: ``TWIN_SPARSE=twin/orc/sparse-c70-rerun.txt`` in ``orc.sh
submit``). Rows made on ORC are compared with ORC rows only (``twin/report/search_fix.py --orc``).

    python twin/orc/c70_ei_plan.py            # writes twin/out/bench/plans/c70-ei-1y-orc.json
"""
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "twin" / "ci"))
import twin_slices as T  # noqa: E402

PLANS = ROOT / "twin" / "out" / "bench" / "plans"
SRC = PLANS / "engine-search-c70.json"
NAME = "c70-ei-1y-orc"
MISSING = [2, 4, 5, 6, 7, 8, 9, 10, 11]         # the new search's one-year log-EI seeds the runner did not make
RERUN_NEW = [0, 1, 3]                           # the ones it made, made again on ORC
OLD = list(range(12))                           # the old list, all twelve seeds


def main() -> int:
    src = json.loads(SRC.read_text())
    cal = src["est"]["calibration"]
    f = float(src["est"]["orc_factor"])
    # the new search: the c70 plan's estimate of a one-year log-EI row (its pick-based runner seconds times the
    # calibration's scale), in m12 hours at ORC's factor
    new_h = cal["rows"][0]["estimated_s"] * cal["scale"] * f / 3600.0
    # the old list: the runner's own rows of these run ids (initial.jsonl, timing.total_s), at ORC's factor
    old_s = {}
    for line in (ROOT / "twin" / "out" / "bench" / "runs" / "initial.jsonl").read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            old_s[r["run_id"]] = float(r["timing"]["total_s"])
    src_ids = {r for j in src["jobs"] for r in j["runs"]}
    rows = []
    for s in MISSING:
        rid = f"c70_ei~opt_s{s}_1y"
        assert rid in src_ids, rid
        rows.append((rid, new_h, "missing: new search, in engine-search-c70.json"))
    for s in RERUN_NEW:
        rows.append((f"c70_ei~opt_s{s}_1y", new_h, "comparison: new search, made on the runner, made again here"))
    for s in OLD:
        rid = f"c70_ei_s{s}_1y"
        rows.append((rid, old_s[rid] * f / 3600.0, "comparison: old list, made on the runner, made again here"))
    tree = T.code_tree("HEAD")
    assert tree == src["code_tree"], f"HEAD's code tree is {tree}, the c70 plan's is {src['code_tree']}"
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()
    total = sum(h for _, h, _ in rows)
    p = dict(name=NAME, experiments=["engine_opt_1y", "initial"], source_plan=SRC.name, n_runs=len(rows),
             est_core_h=round(total, 2), workers=1, hours=10.0, code_tree=tree, commit=commit,
             made_utc=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), too_long=[],
             sparse="twin/orc/sparse-c70-rerun.txt", decision_log="CAMPAIGN_DECISION_LOG=declogs",
             est=dict(basis="m12 hours: the new search at the c70 plan's calibrated estimate "
                            f"({cal['rows'][0]['estimated_s']} runner s x {cal['scale']} x {f}); the old list at its "
                            f"runner row's timing.total_s x {f}", orc_factor=f),
             jobs=[dict(job=k, est_core_h=round(h, 2), est_wall_h=round(h, 2), max_row_h=round(h, 3), runs=[rid],
                        why=why) for k, (rid, h, why) in enumerate(rows)])
    out = PLANS / f"{NAME}.json"
    out.write_text(json.dumps(p, indent=1) + "\n")
    print(f"{out.relative_to(ROOT)}: {len(rows)} rows, one a job, about {total:.1f} m12 core-hours "
          f"(missing {len(MISSING)} x {new_h:.2f} h; comparison {len(RERUN_NEW)} x {new_h:.2f} h and "
          f"{len(OLD)} old rows, {sum(h for _, h, w in rows if w.startswith('comparison: old')):.2f} h)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
