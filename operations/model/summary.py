"""The headline numbers, recounted from out/*.json, for the README, the v4 hand-off and the cards.

    python operations/model/summary.py      # after run_all.py, costs.py and report.py

Writes out/summary.json and prints it.
"""
from __future__ import annotations

import json
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "out"


def r100(x):
    return int(round(x / 100.0) * 100)


def main():
    R = json.loads((OUT / "results.json").read_text())
    C = json.loads((OUT / "costs.json").read_text())
    H = json.loads((OUT / "hotel.json").read_text())
    PE = json.loads((OUT / "people.json").read_text())
    DP = R["design_pockets"]
    s = {"design_pockets": DP, "calendar": {k: v for k, v in R["calendar"].items() if k != "holidays"}}
    s["scenarios"] = {}
    for name, sc in R["scenarios"].items():
        f = sc["forests_tested"]
        st = sc["state_h"]
        faults_person = sum(sc["faults"].values()) - sc["counts"].get("auto_recoveries", 0.0)
        c = C.get(name)
        s["scenarios"][name] = dict(
            forests_mean=round(f["mean"]), p5=round(f["p5"]), p50=round(f["p50"]), p95=round(f["p95"]),
            runs_started=round(sc["runs_started"]["mean"]), runs_aborted=round(sc["runs_aborted"]["mean"], 1),
            untested_backlog=round(sc["untested_backlog"]["mean"], 1),
            growth_h=round(st.get("growth run", 0)),
            waiting_person_h=round(st.get("waiting for a person (fault)", 0)),
            waiting_part_h=round(st.get("waiting for a part", 0)),
            hotel_empty_h=round(st.get("hotel empty, coupons in stock", 0) + st.get("hotel empty, no coupons made", 0)),
            policy_h=round(st.get("not allowed to run (policy)", 0)),
            faults_total=round(sum(sc["faults"].values()), 1),
            faults_needing_person=round(faults_person, 1),
            person_fault_rate_pct=round(100 * faults_person / max(sc["runs_started"]["mean"], 1), 2),
            person_h_year=round(PE[name]["hours_year"]) if name in PE else None,
            person_h_week=round(PE[name]["hours_week"], 1) if name in PE else None,
            cost_year=[round(x) for x in c["total"]] if c else None,
            cost_per_forest=[round(x, 2) for x in c["per_forest"]] if c else None,
            cost_by_cat={k: [round(v[0]), round(v[1])] for k, v in c["totals"].items()} if c else None,
            cylinders={k: round(v, 1) for k, v in sc["cylinders"].items()},
        )
    s["sens_base"] = round(R["sens_base"]["forests_tested"]["mean"])
    s["sensitivities"] = {k: dict(mean=round(v["forests_tested"]["mean"]), p5=round(v["forests_tested"]["p5"]),
                                  p95=round(v["forests_tested"]["p95"]),
                                  delta=round(v["forests_tested"]["mean"] - R["sens_base"]["forests_tested"]["mean"]))
                          for k, v in R["sensitivities"].items()}
    s["hotel_sweep"] = {k: round(v["forests_tested"]["mean"]) for k, v in R["hotel_sweep"].items()}
    s["hotel_sweep_weeknights"] = {k: round(v["forests_tested"]["mean"]) for k, v in R["hotel_sweep_weeknights"].items()}
    s["hotel"] = {k: dict(pockets=v["pockets"], carriers=v["carriers_with_swap_set"]) for k, v in H["recommend"].items()}
    s["hotel"]["design"] = dict(pockets=DP, plates=DP // 24, carriers=2 * DP + 2,
                                carriers_cost_usd=[(2 * DP + 2) * 40, (2 * DP + 2) * 120])
    s["spares_kit"] = [round(C["_spares_kit_one_time"]["low"]), round(C["_spares_kit_one_time"]["high"])]
    (OUT / "summary.json").write_text(json.dumps(s, indent=1))
    print(json.dumps(s, indent=1))


if __name__ == "__main__":
    main()
