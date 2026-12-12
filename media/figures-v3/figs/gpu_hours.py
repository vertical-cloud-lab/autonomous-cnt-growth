"""GPU-hours for run 11's production round (prod1) on BYU's supercomputer: planned per job, and used by the
jobs that had finished when the round's first results were fetched (2026-12-12, about 05:55 UTC).

Replots charts.py `gpu_hours` (PR 65, scene 15). Planned hours are the sizing table in
simulation/mlip/orc/README.md (J0's speeds, TF32 off, the table Sterling approved; its rows round to whole
hours, the unrounded total is 210.3 in sizing.json). Used hours are recounted from every task's own Slurm
record in the prod1 folder (`.prov/segment-*.json`: elapsed_s, one L40S per task), so they are wall time of
one-GPU tasks. j1b, j1c and j2 were still running or waiting, so they show the plan only.

    python figs/gpu_hours.py
"""
import collections
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import style as S  # noqa: E402
from sources import SIM  # noqa: E402

PLAN = "simulation/mlip/orc/README.md"
SIZING = "simulation/mlip/orc/results/smoke/20261211T173904Z/smoke/sizing.json"
RESULTS = "simulation/mlip/orc/results/README.md"
PROD1 = "simulation/mlip/orc/results/prod1/files"
DATA = Path(__file__).resolve().parents[1] / "data" / "gpu_hours.csv"
WHAT = {"j1c": "slow carbon feed", "j1b": "medium carbon feed", "j2": "gas on iron",
        "j1a": "fast carbon feed", "j3": "particle melting", "j1x": "cross-checks"}


def planned():
    md = S.git_show(SIM, PLAN).decode().split("## Sizing (L40S GPU-hours)", 1)[1].split("\n## ", 1)[0]
    plan = collections.OrderedDict()
    for ln in md.splitlines():
        c = [x.strip() for x in ln.strip().strip("|").split("|")]
        if len(c) == 8 and c[0] in WHAT:
            plan[c[0]] = plan.get(c[0], 0) + int(c[6])
        if len(c) == 8 and c[0] == "**total**":
            total = int(c[6].strip("*"))
    sz = json.loads(S.git_show(SIM, SIZING))
    assert sum(int(r[6]) for r in sz["rows"]) == sum(plan.values())
    assert abs(sz["total_gpu_hours"] - total) < 0.5, (sz["total_gpu_hours"], total)
    return plan, total, sz["total_gpu_hours"]


def used():
    files = subprocess.run(["git", "ls-tree", "-r", "--full-tree", "--name-only", SIM, PROD1], cwd=S.HERE, capture_output=True,
                           text=True, check=True).stdout.split()
    hours, tasks = collections.Counter(), collections.Counter()
    for f in files:
        if "/.prov/segment-" not in f:
            continue
        d = json.loads(S.git_show(SIM, f))
        if d["slurm"]["partition"] != "m13l":  # the j1 check ran on one CPU core (m8)
            assert d["job"].startswith("check")
            continue
        assert d["state"] == "finished" and d["exit_code"] == 0, f
        assert len(d["node"]["gpus"]) == 1 and "--gpus=l40s:1" in d["submit_command"], f
        hours[d["job"]] += d["elapsed_s"] / 3600
        tasks[d["job"]] += 1
    return hours, tasks


def main():
    plan, total, total_exact = planned()
    hours, tasks = used()
    res = S.git_show(SIM, RESULTS).decode()
    assert "j1b, j1c and j2 were still running" in res
    done = [j for j in plan if j in hours]
    assert set(done) == {"j1a", "j3", "j1x"} and tasks == {"j1a": 8, "j3": 6, "j1x": 8}, (done, tasks)
    used_done = sum(hours[j] for j in done)
    plan_done = sum(plan[j] for j in done)

    title = (f"Three finished jobs used {used_done:.0f} GPU-hours against {plan_done} planned; "
             "the long runs continue")
    fig, ax = S.frame(title, tag="REAL, Slurm records of run 11's prod1 round on BYU's ORC, 2026-12-12",
                      rect=(0.32, 0.20, 0.62, 0.57))
    order = sorted(plan, key=lambda j: plan[j], reverse=True)
    n = len(order)
    for i, j in enumerate(order):
        y = n - 1 - i
        ax.barh(y, plan[j], color=S.LIGHT, height=0.66, zorder=1)
        if j in hours:
            ax.barh(y, hours[j], color=S.EMPH, height=0.36, zorder=2)
            lab, col = f"{plan[j]} planned, {hours[j]:.1f} used", S.EMPH
        else:
            lab, col = f"{plan[j]} planned, running", S.DARK
        if plan[j] > 50:  # long bars carry their label inside
            ax.text(plan[j] - 2, y, lab, va="center", ha="right", fontsize=S.TEXT, color=S.INK, zorder=3)
        else:
            ax.text(max(plan[j], hours.get(j, 0)) + 2, y, lab, va="center", ha="left", fontsize=S.TEXT,
                    color=col)
    ax.set_xlim(0, 125)
    ax.set_ylim(-0.6, n - 0.4)
    ax.set_yticks(range(n - 1, -1, -1), [WHAT[j] for j in order])
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.set_xticks([0, 50, 100])
    ax.set_xlabel("L40S GPU-hours", labelpad=12)

    DATA.parent.mkdir(parents=True, exist_ok=True)
    with DATA.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["job", "what", "planned_gpu_h", "used_gpu_h", "tasks_finished", "state"])
        for j in order:
            w.writerow([j, WHAT[j], plan[j], f"{hours[j]:.2f}" if j in hours else "", tasks.get(j, 0),
                        "finished" if j in hours else "running or waiting"])

    S.save(fig, "gpu_hours",
           sources=[dict(commit=SIM, path=PLAN, what="'Sizing (L40S GPU-hours)' table (approved plan)"),
                    dict(commit=SIM, path=SIZING, what="J0 sizing, TF32 off: total_gpu_hours 210.3"),
                    dict(commit=SIM, path=PROD1 + "/*/*/.prov/segment-*.json",
                         what="per-task Slurm records: elapsed_s, partition, GPUs"),
                    dict(commit=SIM, path=RESULTS, what="'Production round prod1': j1b, j1c and j2 still running")],
           numbers=dict(planned_gpu_h=dict(plan), planned_total_gpu_h=total, planned_total_unrounded=total_exact,
                        used_gpu_h={j: round(hours[j], 2) for j in done}, tasks=dict(tasks),
                        used_total_gpu_h=round(used_done, 2), planned_for_finished_gpu_h=plan_done),
           replaces="PR 65 charts.py `gpu_hours`", scene="15",
           notes="Used = sum of each finished one-GPU task's elapsed wall time (its PROVENANCE segment record), "
                 "not Slurm's accounting. The cross-checks (j1x) used 4.2 GPU-hours against the table's 1 + 1 "
                 "(rounded from about 1.4 and 1.2): ORB-v3 ran 66 to 67 min a slow task against 0.6 h sized. "
                 "j1a ran 61.5 to 63.7 min a task against 1.5 h sized. Data: data/gpu_hours.csv.")


if __name__ == "__main__":
    main()
