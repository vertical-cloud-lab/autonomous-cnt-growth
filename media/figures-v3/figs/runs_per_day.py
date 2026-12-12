"""Minutes per run (and runs a day) from the design estimate against the cross-checked cool-down, with
REQ-310's 45 min line.

Replots charts.py `runs_per_day` (PR 65, scenes 10 and 20) in minutes per run, since REQ-310 is stated in
minutes. Runs a day are 24 h divided by the minutes per run, as sizing S8 counts its 41. Numbers: sizing S8's
total (design/growth/analysis/out/sizing.md at main), and the cross-check's hand calculation
`req310_cycle_corrected` (crosscheck.json on PR 42's branch), checked against the T1 row of
simulation/integration/README.md.

    python figs/runs_per_day.py
"""
import csv
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import style as S  # noqa: E402
from sources import MAIN, SIM  # noqa: E402

SIZING = "design/growth/analysis/out/sizing.md"
XCHECK = "simulation/integration/xcheck-thermal-flow-power/out/crosscheck.json"
T1 = "simulation/integration/README.md"
REQS = "requirements/requirements.yaml"
DATA = Path(__file__).resolve().parents[1] / "data" / "runs_per_day.csv"
DAY_MIN = 24 * 60


def s8_total():
    md = S.git_show(MAIN, SIZING).decode()
    s8 = md.split("## S8. Runs per day", 1)[1].split("\n## ", 1)[0]
    steps = [int(m) for m in re.findall(r"^\|[^|*]+\| (\d+) \|$", s8, flags=re.M)]
    total = int(re.search(r"\*\*Total\*\* \| \*\*(\d+)\*\*", s8).group(1))
    assert sum(steps) == total, (steps, total)
    assert re.search(r"About (\d+) runs a day", s8).group(1) == f"{DAY_MIN / total:.0f}"
    return total, steps


def main():
    s8, steps = s8_total()
    c = json.loads(S.git_show(SIM, XCHECK))["hand_calculations"]["req310_cycle_corrected"]
    run5, p100, p50 = c["run5_cycle_min"], c["cycle_if_unload_below_100C_min"], c["cycle_if_unload_below_50C_min"]
    t1 = [ln for ln in S.git_show(SIM, T1).decode().splitlines() if ln.startswith("| T1 |")][0]
    assert f"{run5:.1f} min against {p100:.1f}" in t1 and f"to {p50:.1f} min" in t1, t1
    req = S.git_show(SIM, REQS).decode().split("- id: REQ-310", 1)[1].split("- id: REQ-311", 1)[0]
    assert "in 45 min\n    or less" in req

    rows = [  # label, minutes, color, what
        ("design estimate (S8)", float(s8), S.LIGHT, "sizing S8 at main: step times summed"),
        ("utilities model (run 5)", run5, S.LIGHT, "run 5's cycle with its lumped stage"),
        ("thermal model, pick at 100 °C", p100, S.EMPH, "run 5's cycle with run 1's cool-down to 100 C"),
        ("thermal model, pick at 50 °C", p50, S.EMPH, "run 5's cycle with run 1's cool-down to 50 C"),
    ]
    per_day = [DAY_MIN / m for _, m, _, _ in rows]
    title = (f"A run takes {p100:.0f} to {p50:.0f} min: {per_day[3]:.0f} to {per_day[2]:.0f} runs a day, "
             f"not {per_day[0]:.0f}")
    fig, ax = S.frame(title, tag="SIMULATED, sizing S8 and PR 42's cross-check T1, not validated",
                      rect=(0.36, 0.20, 0.56, 0.62))
    n = len(rows)
    for i, (lab, m, col, _) in enumerate(rows):
        y = n - 1 - i
        ax.barh(y, m, color=col, height=0.62, zorder=2)
        ax.text(m - 1.2, y, f"{m:.{0 if m == int(m) else 1}f} min, {DAY_MIN / m:.0f} a day", va="center", ha="right",
                fontsize=S.TEXT, color="white" if col == S.EMPH else S.INK, zorder=3)
    ax.set_xlim(0, 80)
    ax.set_ylim(-0.6, n - 0.25)
    S.ref_line(ax, 45.0, "REQ-310: 45 min", axis="x")
    ax.set_yticks(range(n - 1, -1, -1), [r[0] for r in rows])
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.set_xticks([0, 20, 40, 60, 80])
    ax.set_xlabel("time in the cell per run (min)", labelpad=12)

    DATA.parent.mkdir(parents=True, exist_ok=True)
    with DATA.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["case", "minutes_per_run_min", "runs_per_day_24h", "source"])
        for (lab, m, _, what), d in zip(rows, per_day):
            w.writerow([lab, f"{m:.2f}", f"{d:.1f}", what])
        w.writerow(["REQ-310 limit", "45.00", f"{DAY_MIN / 45:.1f}", "requirements.yaml REQ-310"])

    S.save(fig, "runs_per_day",
           sources=[dict(commit=MAIN, path=SIZING, what="S8 table: steps " + "+".join(map(str, steps))
                         + f" = {s8} min; 'About 41 runs a day'"),
                    dict(commit=SIM, path=XCHECK, what="hand_calculations.req310_cycle_corrected"),
                    dict(commit=SIM, path=T1, what="row T1"),
                    dict(commit=SIM, path=REQS, what="REQ-310: 45 min or less, 'so 25 or more runs a day'")],
           numbers={"minutes_per_run": {r[0]: round(r[1], 2) for r in rows},
                    "runs_per_day_24h": {r[0]: round(d, 1) for r, d in zip(rows, per_day)},
                    "REQ-310_min": 45},
           replaces="PR 65 charts.py `runs_per_day`", scene="10, 20",
           notes="Runs a day = 1440 min / minutes per run, as S8 counts its 41. REQ-310's own text says "
                 "45 min makes '25 or more runs a day' possible (1440/45 would be 32), so its line is drawn in "
                 "minutes only. The thermal-model rows replace run 5's 14.1 min cool step with run 1's "
                 "cool-down; run 1 leaves out natural convection in Ar. Data: data/runs_per_day.csv.")


if __name__ == "__main__":
    main()
