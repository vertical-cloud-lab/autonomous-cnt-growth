"""Critical path of the parallel setup of the three at-line tests (flat punch, cyclic loading, bending on foil).

Reads data/setup_tasks.csv (durations in weeks of elapsed time, effort in person-weeks, predecessors) and
writes out/schedule.json: early and late start for each task, slack, the critical path, each person's
total effort and peak weekly load, and the same with the shortest quoted lead time. Durations, not dates:
week 0 is whenever the go-ahead comes.

    python proposal/strategy/schedule.py
"""
from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASKS = HERE / "data" / "setup_tasks.csv"


def load(path: Path = TASKS) -> dict[str, dict]:
    tasks = {}
    for r in csv.DictReader(path.open()):
        r["weeks"] = float(r["weeks"])
        r["effort_pw"] = float(r["effort_pw"])
        r["after"] = [a for a in r["after"].split(";") if a]
        tasks[r["id"]] = r
    for t in tasks.values():
        for a in t["after"]:
            if a not in tasks:
                raise SystemExit(f"{t['id']}: unknown predecessor {a}")
    return tasks


def cpm(tasks: dict[str, dict]) -> dict:
    order, seen = [], set()

    def visit(k, stack=()):
        if k in seen:
            return
        if k in stack:
            raise SystemExit(f"cycle through {k}")
        for a in tasks[k]["after"]:
            visit(a, stack + (k,))
        seen.add(k)
        order.append(k)

    for k in tasks:
        visit(k)
    es, ef = {}, {}
    for k in order:
        es[k] = max((ef[a] for a in tasks[k]["after"]), default=0.0)
        ef[k] = es[k] + tasks[k]["weeks"]
    end = max(ef.values())
    succ = defaultdict(list)
    for k, t in tasks.items():
        for a in t["after"]:
            succ[a].append(k)
    ls, lf = {}, {}
    for k in reversed(order):
        lf[k] = min((ls[s] for s in succ[k]), default=end)
        ls[k] = lf[k] - tasks[k]["weeks"]
    slack = {k: round(ls[k] - es[k], 3) for k in tasks}
    # the critical path: walk back from the last task along zero-slack predecessors
    last = max((k for k in tasks if abs(ef[k] - end) < 1e-9 and slack[k] == 0), key=lambda k: ef[k])
    path = [last]
    while tasks[path[-1]]["after"]:
        crit = [a for a in tasks[path[-1]]["after"] if slack[a] == 0 and abs(ef[a] - es[path[-1]]) < 1e-9]
        if not crit:
            break
        path.append(crit[0])
    path.reverse()
    return dict(end=end, es=es, ef=ef, ls=ls, lf=lf, slack=slack, critical=path)


def load_by_person(tasks: dict[str, dict], es: dict) -> dict:
    out = defaultdict(lambda: dict(effort_pw=0.0, weekly=defaultdict(float)))
    for k, t in tasks.items():
        p = out[t["owner"]]
        p["effort_pw"] += t["effort_pw"]
        if t["weeks"]:
            rate = t["effort_pw"] / t["weeks"]
            w = es[k]
            while w < es[k] + t["weeks"] - 1e-9:
                p["weekly"][int(w)] += rate
                w += 1
    return {k: dict(effort_pw=round(v["effort_pw"], 2),
                    peak_fte=round(max(v["weekly"].values(), default=0.0), 2),
                    peak_week=max(v["weekly"], key=v["weekly"].get) if v["weekly"] else None)
            for k, v in sorted(out.items())}


def main() -> None:
    tasks = load()
    base = cpm(tasks)
    short = dict(tasks)
    short["S2"] = dict(tasks["S2"], weeks=2.0)  # KDC101 at its 14-day low
    alt = cpm(short)
    finish = {lane: max(base["ef"][k] for k, t in tasks.items() if t["lane"] == lane)
              for lane in ("flat punch", "cyclic", "bending")}
    out = dict(
        weeks_total=base["end"], critical_path=base["critical"],
        critical_path_text=" -> ".join(f"{k} ({tasks[k]['weeks']:g} wk)" for k in base["critical"]),
        validated_by_week=finish,
        with_14_day_lead_time=dict(weeks_total=alt["end"], critical_path=alt["critical"]),
        tasks={k: dict(lane=t["lane"], task=t["task"], owner=t["owner"], weeks=t["weeks"],
                       effort_pw=t["effort_pw"], after=t["after"], early_start=base["es"][k],
                       early_finish=base["ef"][k], slack=base["slack"][k], basis=t["basis"])
               for k, t in tasks.items()},
        people=load_by_person(tasks, base["es"]),
        effort_total_pw=round(sum(t["effort_pw"] for t in tasks.values()), 2),
    )
    (HERE / "out").mkdir(exist_ok=True)
    (HERE / "out" / "schedule.json").write_text(json.dumps(out, indent=1) + "\n")
    print(f"{out['weeks_total']:g} weeks; critical path: {out['critical_path_text']}")
    print(f"validated by week: {finish}; with a 14-day lead time: {alt['end']:g} weeks via {alt['critical']}")
    print("slack:", {k: v for k, v in base["slack"].items() if v})
    for p, v in out["people"].items():
        print(f"  {p}: {v['effort_pw']} person-weeks, peak {v['peak_fte']} FTE in week {v['peak_week']}")
    print("total effort", out["effort_total_pw"], "person-weeks")


if __name__ == "__main__":
    main()
