"""Person-hours: every manual step (data/manual_steps.csv) with the hours the simulated year needed.

Joins the simulation's person-minutes by task (out/results.json, mean over the simulated years) to the
manual-step list, adds the steps the simulation does not model (H21 training, H22 outside users, H23 safety
walk-through) from their stated frequency, and reports hours a year, hours a week and by skill, for each
operating scenario. Writes out/people.json and out/people.md.

    python operations/model/report.py
"""
from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
OUT = HERE.parent / "out"
WEEKS = 366 / 7          # model year 2028

# Steps the simulation does not model: (hours a year, how it was counted)
NOT_SIMULATED = {
    "H21": (4 * 480 / 60, "4 trained people x 8 h a year"),
    "H22": (24 * 120 / 60, "2 outside campaigns a month x 2 h"),
    "H23": (4 * 120 / 60, "4 walk-throughs a year x 2 h"),
}

# planned-maintenance id -> manual step id
MAINT_TO_STEP = {"P01": "H09", "P02": "H10", "P03": "H11", "P04": "H12", "P05": "H13", "P06": "H14",
                 "P07": "H15", "P08": "H15", "P09": "H15", "P10": "H15", "P11": "H15", "P18": "H15", "P19": "H15",
                 "P12": "H16", "P13": "H16", "P14": "H17", "P15": "H20", "P16": "H18", "P17": "H19", "P20": "H24"}


def step_of(task: str, maint: dict, faults: dict) -> str:
    if task.startswith("morning check"):
        return "H01"
    if task.startswith("data review"):
        return "H02"
    if task.startswith("restock the hotel"):
        return "H03"
    if task.startswith("carrier prep"):
        return "H04"
    if task.startswith("coupon making"):
        return "H05"
    if task.startswith("gas cylinder change"):
        return "H06"
    if task.startswith("maintenance: "):
        return MAINT_TO_STEP[maint[task[len("maintenance: "):]]]
    for prefix in ("repair: ", "remote reset: "):
        if task.startswith(prefix):
            return "H08" if faults[task[len(prefix):]] else "H07"
    raise KeyError(task)


def main():
    res = json.loads((OUT / "results.json").read_text())
    steps = list(csv.DictReader(open(DATA / "manual_steps.csv")))
    maint = {r["task"]: r["id"] for r in csv.DictReader(open(DATA / "maintenance.csv"))}
    faults = {r["name"]: r["needs_part"] == "1" for r in csv.DictReader(open(DATA / "failure_modes.csv"))}
    rates = {r["skill"]: r for r in csv.DictReader(open(DATA / "labor_rates.csv"))}
    out = {}
    cases = {k: v for k, v in res["scenarios"].items()}
    cases["hotel " + str(res["design_pockets"]) + ", on-call remote resets"] = \
        res["sensitivities"].get("on-call person resets faults remotely")
    for name, sc in cases.items():
        if not sc:
            continue
        by_step = defaultdict(float)
        for task, h in sc["person_h"].items():
            by_step[step_of(task, maint, faults)] += h
        for sid, (h, _) in NOT_SIMULATED.items():
            by_step[sid] += h
        skill = defaultdict(float)
        for k, v in sc["person_h_skill"].items():
            skill[k] += v
        skill["everyone (training)"] += NOT_SIMULATED["H21"][0]
        skill["researcher"] += NOT_SIMULATED["H22"][0]
        skill["technician"] += NOT_SIMULATED["H23"][0]
        total = sum(by_step.values())
        out[name] = dict(
            forests=sc["forests_tested"]["mean"],
            hours_year=total, hours_week=total / WEEKS,
            by_step={s["id"]: by_step.get(s["id"], 0.0) for s in steps},
            by_skill=dict(sorted(skill.items(), key=lambda kv: -kv[1])),
            minutes_per_forest=60 * total / max(sc["forests_tested"]["mean"], 1),
        )
    (OUT / "people.json").write_text(json.dumps(out, indent=1))

    names = list(out)
    lines = ["# Person-hours by manual step", "",
             "Mean of the simulated years (out/results.json) joined to data/manual_steps.csv. H21 to H23 are not "
             "simulated; they are counted from their stated frequency. People work 8 am to 5 pm, Monday to Friday, "
             "minus BYU holidays; nothing in the simulation is done by a person outside those hours except the "
             "remote resets of the last column.", "",
             "| Step | What | Skill | " + " | ".join(f"{n} (h a year)" for n in names) + " |",
             "|---|---|---|" + "---|" * len(names)]
    for s in steps:
        lines.append(f"| {s['id']} | {s['step']} | {s['skill']} | "
                     + " | ".join(f"{out[n]['by_step'][s['id']]:,.0f}" for n in names) + " |")
    lines.append("| | **Total, hours a year** | | " + " | ".join(f"**{out[n]['hours_year']:,.0f}**" for n in names) + " |")
    lines.append("| | **Hours a week** | | " + " | ".join(f"**{out[n]['hours_week']:.1f}**" for n in names) + " |")
    lines.append("| | Forests a year (mean) | | " + " | ".join(f"{out[n]['forests']:,.0f}" for n in names) + " |")
    lines.append("| | Person-minutes per forest | | " + " | ".join(f"{out[n]['minutes_per_forest']:.1f}" for n in names) + " |")
    lines += ["", "## By skill (hours a year)", "",
              "| Skill | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
    skills = sorted({k for n in names for k in out[n]["by_skill"]}, key=lambda k: -out[names[1]]["by_skill"].get(k, 0))
    for k in skills:
        lines.append(f"| {k} | " + " | ".join(f"{out[n]['by_skill'].get(k, 0):,.0f}" for n in names) + " |")
    lines += ["", "Not simulated: " + "; ".join(f"{k} {h:.0f} h a year ({why})" for k, (h, why) in NOT_SIMULATED.items()), ""]
    (OUT / "people.md").write_text("\n".join(lines))
    print("\n".join(lines[:6]))
    for n in names:
        print(f"{n:45s} {out[n]['hours_year']:7.0f} h a year {out[n]['hours_week']:5.1f} h a week")


if __name__ == "__main__":
    main()
