"""Checks that must pass for run 5's committed outputs. Reads out/*.json and out/inventory_scan.md (it
runs no model), prints one line per check and exits 1 if any check fails.

    python simulation/power-utilities/model/check_outputs.py

The tolerances are the ones stated in the README's "Checks" table. The He/H2 comparison with Hart 2006
is reported, not enforced: the model disagrees with it (README, "Checks").
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "out"


def main() -> int:
    d = json.loads((OUT / "run_model.json").read_text())
    sh = json.loads((OUT / "stage_heater_checks.json").read_text())
    fu = json.loads((OUT / "furnace_checks.json").read_text())["checks"]
    rows: list[tuple[str, bool, str]] = []

    def chk(name: str, ok: bool, detail: str) -> None:
        rows.append((name, bool(ok), detail))

    # inventory: every powered BOM line has a device row (out/inventory_scan.md counts)
    inv = (OUT / "inventory_scan.md").read_text()
    counts = [int(x) for x in re.findall(r"\*\*(\d+)\*\*", inv)]
    chk("inventory scan: no unbudgeted, stale or mismatched rows", len(counts) >= 4 and not any(counts),
        f"counts {counts}")

    # known answers inside the models
    chk("stage: HeatWave vacuum points within 5 %", sh["vacuum_fit"]["max_dev_pct"] <= 5.0,
        f"{sh['vacuum_fit']['max_dev_pct']:.2f} %")
    chk("stage: Kirchhoff conduction vs finite difference within 0.1 %", abs(sh["kirchhoff_vs_fd"]["dev_pct"]) <= 0.1,
        f"{sh['kirchhoff_vs_fd']['dev_pct']:.2e} %")
    chk("stage: fin vs Bessel solution within 0.001 %", abs(sh["fin_vs_analytic"]["dev_pct"]) <= 1e-3,
        f"{sh['fin_vs_analytic']['dev_pct']:.1e} %")
    h = sh["hart_2006_relative"]
    chk("stage: Ar/H2 penalty within 5 points of Hart 2006", abs(h["ArH2_over_Ar_pct"] - h["hart_ArH2_pct"]) <= 5.0,
        f"model +{h['ArH2_over_Ar_pct']:.1f} %, Hart +{h['hart_ArH2_pct']:.0f} % "
        f"(He/H2 reported only: +{h['HeH2_over_Ar_pct']:.0f} % vs +{h['hart_HeH2_pct']:.0f} %)")
    chk("furnace: constant-k analytic case within 0.001 %", abs(fu["analytic_constant_k"]["dev_pct"]) <= 1e-3,
        f"{fu['analytic_constant_k']['dev_pct']:.1e} %")
    chk("furnace: Kirchhoff steady state vs transient within 1 %", abs(fu["kirchhoff_vs_fv"]["dev_pct"]) <= 1.0,
        f"{fu['kirchhoff_vs_fv']['dev_pct']:.3f} %")

    # bookkeeping
    for k in ("run_fast", "run_baseline", "run_infiltration"):
        chk(f"{k}: stage energy balance below 1e-9", abs(d[k]["stage_energy_balance_rel_err"]) <= 1e-9,
            f"{d[k]['stage_energy_balance_rel_err']:.1e}")
    for k in ("day_fast", "day1_fast", "day_baseline"):
        chk(f"{k}: circuit and heat sums balance below 1e-9",
            abs(d[k]["circuit_sum_rel_err"]) <= 1e-9 and abs(d[k]["heat_balance_rel_err"]) <= 1e-9,
            f"{d[k]['circuit_sum_rel_err']:.1e}, {d[k]['heat_balance_rel_err']:.1e}")

    # convergence and sampling
    dt_used = d["settings_nominal"]["dt"]
    row = next(t for t in d["timestep_convergence"] if abs(t["dt_s"] - dt_used) < 1e-9)
    worst = max(abs(v) for v in row["dev_pct"].values())
    chk(f"time step {dt_used:g} s within 2 % of 1 s (cycle, energy, stage peak, cool)", worst <= 2.0,
        f"largest {worst:.2f} %")
    sc = d["surrogate_check"]
    chk("Monte Carlo surrogate within 2 % (stage energy, cycle time)",
        sc["max_abs_dev_pct_energy"] <= 2.0 and sc["max_abs_dev_pct_cycle"] <= 2.0,
        f"{sc['max_abs_dev_pct_energy']:.2f} %, {sc['max_abs_dev_pct_cycle']:.2f} %")
    ss = d["monte_carlo"]["sample_size_check"]
    worst_ss = max(abs(v["p95_quarter"] - v["p95_all"]) / abs(v["p95_all"]) * 100 for v in ss.values())
    chk("Monte Carlo P95 from a quarter of the samples within 5 % of all", worst_ss <= 5.0, f"largest {worst_ss:.1f} %")

    # deciding results the facility table relies on
    circ = d["circuits"]
    chk("every circuit under 16 A (worst case) and NEC 210.23(A)(1)",
        all(c["ok_continuous"] and c["ok_210_23"] for c in circ),
        "peaks " + ", ".join(f"{c['circuit']} {c['sim_peak_a']:.1f} A" for c in circ))
    mc = d["monte_carlo"]["p5_p50_p95"]
    chk("every circuit's Monte Carlo P95 peak under 16 A",
        all(mc[c["circuit"] + "_peak_a"][2] < 16.0 for c in circ), "")
    chk("UPS meets REQ-932's 30 min at end of life (safety loads)", d["ups"]["cases"][0]["meets_30_min"],
        f"{d['ups']['cases'][0]['runtime_end_of_life_with_margin_h']} h")

    w = max(len(r[0]) for r in rows)
    for name, ok, detail in rows:
        print(f"{'ok  ' if ok else 'FAIL'} {name:<{w}}  {detail}")
    bad = [r for r in rows if not r[1]]
    print(f"{len(rows) - len(bad)} of {len(rows)} checks pass")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
