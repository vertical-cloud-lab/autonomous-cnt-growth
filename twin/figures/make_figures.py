"""Throughput figures for the twin's facility (twin child 1), per .claude/skills/doumont-figures/SKILL.md.

    python twin/figures/make_figures.py          # after python -m twin.throughput run / decade

Uses the repo's shared frame (media/figures-v3/style.py: a one-message title of at most 19 words at 64 px, other text
at least 48 px, no legends, gray plus one blue, a SIMULATED tag) and refuses to write a figure that fails its checks.
Writes twin/figures/out/<name>.png and <name>.json (title, sources, every number shown).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TWIN = HERE.parent
REPO = TWIN.parent
sys.path.insert(0, str(REPO / "media" / "figures-v3"))
import style as S  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

OUT = HERE / "out"
SUM = json.loads((TWIN / "out" / "throughput" / "summary.json").read_text())
OPS_REF = dict(mean=5661, p5=4989, p95=6110, src="operations/out/summary.json on claude/video-v3, 'hotel 72, "
                                                  "unattended' (200 simulated years)")
LABELS = {
    "two_cells/random/5y": "Two cells, evaporator",
    "evaporator/random/5y": "Evaporator coupons",
    "proposed/random/5y": "Proposed: cleanroom coupons",
    "evaporator_sem/random_sem/5y": "Evaporator, SEM on every forest",
    "hotel24/random/5y": "24-pocket hotel as drawn",
    "weeknights/random/5y": "Weeknights only",
    "attended/random/5y": "Staffed hours only",
    "conventional/random/5y": "Conventional lab",
}


def save(fig, name, sources, numbers, notes=""):
    OUT.mkdir(parents=True, exist_ok=True)
    problems = S.check(fig)
    meta = dict(getattr(fig, "_v3", {}))
    meta.update(name=name, sources=sources, numbers=numbers, notes=notes,
                size_px=[int(fig.bbox.width), int(fig.bbox.height)], built_at_commit=S.git_rev(HERE),
                checks="pass" if not problems else problems)
    fig.savefig(OUT / f"{name}.png", dpi=S.DPI)
    plt.close(fig)
    (OUT / f"{name}.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False) + "\n")
    if problems:
        raise SystemExit(f"FAILED {name}: " + "; ".join(problems))
    print("ok", name)


def r100(x):
    return int(round(x / 100.0) * 100)


SRC = [dict(commit="file", path="twin/out/throughput/summary.json",
            what="16 seeds per case, 5 years, stub policy (random recipes, indentation on every forest)"),
       dict(commit="file", path="twin/facility.py", what="the engine; inputs from operations/ on claude/video-v3")]


def fig_cases():
    keys = [k for k in LABELS if k in SUM]
    rows = sorted(keys, key=lambda k: SUM[k]["tested_per_operating_year"]["mean"])
    m = {k: SUM[k]["tested_per_operating_year"] for k in rows}
    prop = m["proposed/random/5y"]["mean"]
    conv = m["conventional/random/5y"]["mean"]
    ratio = prop / conv
    title = (f"One unattended cell tests about {r100(prop):,} forests a year, "
             f"{ratio:.0f} times the conventional lab")
    fig, ax = S.frame(title, tag="SIMULATED, twin facility, 16 seeds", rect=(0.36, 0.17, 0.56, 0.60))
    y = np.arange(len(rows))
    for i, k in enumerate(rows):
        c = S.EMPH if k == "proposed/random/5y" else S.GRAY
        ax.plot([m[k]["p5"], m[k]["p95"]], [i, i], color=c if c == S.EMPH else S.LIGHT, lw=S.LW * 1.6,
                solid_capstyle="round", zorder=2)
        ax.plot(m[k]["mean"], i, "o", ms=18, color=c, zorder=3)
        S.end_label(ax, max(m[k]["p95"], m[k]["mean"]), i, f"{r100(m[k]['mean']):,}", color=c if c == S.EMPH else S.DARK,
                    dx_px=22)
    ax.axvspan(OPS_REF["p5"], OPS_REF["p95"], color=S.FAINT, zorder=0)
    ax.text((OPS_REF["p5"] + OPS_REF["p95"]) / 2, len(rows) - 0.35, "operations model", ha="center", va="bottom",
            fontsize=S.TEXT, color=S.GRAY)
    ax.set_yticks(y)
    ax.set_yticklabels([LABELS[k] for k in rows])
    ax.set_ylim(-0.6, len(rows) - 0.1)
    ax.set_xlim(0, 13500)
    ax.set_xticks([0, 4000, 8000, 12000])
    ax.set_xticklabels(["0", "4,000", "8,000", "12,000"])
    ax.set_xlabel("Tested forests per operating year (mean, P5 to P95)", fontsize=S.TEXT, color=S.DARK)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    nums = {LABELS[k]: dict(mean=round(m[k]["mean"]), p5=round(m[k]["p5"]), p95=round(m[k]["p95"])) for k in rows}
    nums["ratio_proposed_to_conventional"] = round(ratio, 1)
    nums["operations_model"] = OPS_REF
    save(fig, "throughput_cases", SRC, nums,
         notes="Per operating year: from the ready day (day 60 to 100) to the end of 5 years. Band: the operations "
               "model's 9 years in 10 for the same cell. Conventional lab: a person runs a hot-wall furnace in staffed "
               "hours and indents at a weekly shared session (assumptions in twin/facility.py CONVENTIONAL).")


STATE_LABEL = {
    "growth run": "Growing (runs)",
    "waiting for a person (fault)": "Fault, waiting for a person",
    "planned maintenance": "Planned maintenance",
    "unload": "Robot transfers",
    "automated self-test and leak test": "Self-tests and leak tests",
    "hotel empty, coupons in stock": "Hotel empty",
    "gas cylinder change": "Gas cylinder changes",
    "repair by a person": "Repairs",
    "waiting for a part": "Waiting for a part",
    "growth run (aborted by a fault)": "Runs lost to faults",
    "pump-down, bake and leak test after work": "Pump-down after work",
    "automatic recovery": "Automatic recovery",
    "waiting for the robot": "Waiting for the robot",
    "no request from the policy": "No request queued",
}


def fig_cell_hours():
    d = SUM["proposed/random/5y"]
    st = dict(d["cell_state_h_per_year"])
    ready = st.pop("before the facility is ready", 0.0)
    span_h = 5 * 365.25 * 24
    op_frac = (span_h - ready * 5) / span_h       # hours above are per calendar year of the 5
    per_op = {k: v / op_frac for k, v in st.items()}
    items = sorted(((STATE_LABEL.get(k, k), v) for k, v in per_op.items() if v >= 15.0), key=lambda kv: kv[1])
    loss = [kv for kv in items if kv[0] not in ("Growing (runs)", "Robot transfers")]
    worst = max(loss, key=lambda kv: kv[1])
    grow = dict(items)["Growing (runs)"]
    title = (f"Faults left until someone arrives cost the cell {r100(worst[1]):,} h a year, "
             f"against {r100(grow):,} h growing")
    fig, ax = S.frame(title, tag="SIMULATED, twin facility, proposed case, 16 seeds", rect=(0.36, 0.15, 0.52, 0.62))
    y = np.arange(len(items))
    for i, (lab, v) in enumerate(items):
        c = S.EMPH if lab == worst[0] else (S.DARK if lab == "Growing (runs)" else S.LIGHT)
        ax.barh(i, v, color=c, height=0.62)
        S.end_label(ax, v, i, f"{v:,.0f} h", color=S.EMPH if lab == worst[0] else S.DARK, dx_px=16)
    ax.set_yticks(y)
    ax.set_yticklabels([lab for lab, _ in items])
    ax.set_xlim(0, 8800)
    ax.set_xticks([0, 2000, 4000, 6000, 8000])
    ax.set_xticklabels(["0", "2,000", "4,000", "6,000", "8,000"])
    ax.set_xlabel("Growth-cell hours per operating year", fontsize=S.TEXT, color=S.DARK)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    save(fig, "cell_hours", SRC, {lab: round(v) for lab, v in items},
         notes="Mean over 16 seeds of where the proposed cell's hours go, per operating year (after the ready day). "
               "Fault calls follow the operations model: a person answers in 10 to 45 min in staffed hours, else on "
               "the next morning's round.")


STATION_LABEL = {"growth": "Growth cell", "indenter": "At-line indenter", "robot": "UR12e on MiR250",
                 "metrology": "Film metrology", "evaporator": "In-cell evaporator", "sem": "Benchtop SEM"}


def fig_utilization():
    a = SUM["proposed/random/5y"]["utilization"]
    b = SUM["evaporator_sem/random_sem/5y"]["utilization"]
    c = SUM["two_cells/random/5y"]["utilization"]
    st = ["growth", "indenter", "robot", "evaporator", "metrology", "sem"]
    title = (f"The growth cell is the bottleneck: {a['growth'] * 100:.0f} % busy, against "
             f"{a['indenter'] * 100:.0f} % for the indenter")
    fig, ax = S.frame(title, tag="SIMULATED, twin facility, 16 seeds", rect=(0.30, 0.15, 0.50, 0.62))
    y = np.arange(len(st))[::-1]
    h = 0.26
    rows = [("proposed", a, S.EMPH, h), ("evaporator and SEM", b, S.GRAY, 0.0), ("two cells", c, S.LIGHT, -h)]
    for name, u, col, off in rows:
        for yi, k in zip(y, st):
            v = u.get(k, 0.0)
            if v <= 0:
                continue
            ax.barh(yi + off, v * 100, color=col, height=h * 0.9)
    for name, u, col, off in rows:
        v = u.get("growth", 0.0) * 100
        S.end_label(ax, v, y[0] + off, name, color=S.EMPH if col == S.EMPH else S.DARK, dx_px=16)
    ax.set_yticks(y)
    ax.set_yticklabels([STATION_LABEL[k] for k in st])
    ax.set_xlim(0, 100)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xlabel("Share of the operating year busy (%)", fontsize=S.TEXT, color=S.DARK)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    nums = {name: {STATION_LABEL[k]: round(u.get(k, 0.0) * 100, 1) for k in st} for name, u, _, _ in rows}
    save(fig, "utilization", SRC, nums,
         notes="Busy time per station over the operating years (ready day to year 5), mean of 16 seeds. The two-cell "
               "bars are per cell for the growth cells.")


if __name__ == "__main__":
    fig_cases()
    fig_cell_hours()
    fig_utilization()
