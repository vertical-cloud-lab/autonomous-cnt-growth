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
    "two_cells_hotel144/random/5y": "Two cells, 144 pockets",
    "two_cells/random/5y": "Two cells, 72 pockets",
    "evaporator/random/5y": "Evaporator coupons",
    "proposed/random/5y": "Proposed",
    "hotel24/random/5y": "24-pocket hotel",
    "weeknights/random/5y": "Weeknights only",
    "attended/random/5y": "Staffed hours only",
    "envelope/random/5y": "Most requests signed off",
    "conventional/random_mixed/5y": "Conventional lab",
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
    conv = m.get("conventional/random_mixed/5y", {}).get("mean")
    ratio = prop / conv if conv else float("nan")
    title = (f"One unattended cell tests about {r100(prop):,} forests a year, "
             f"{ratio:.0f} times the conventional lab" if conv else
             f"One unattended cell tests about {r100(prop):,} forests a year")
    fig, ax = S.frame(title, tag="SIMULATED, twin facility, 16 seeds", rect=(0.33, 0.22, 0.57, 0.57))
    y = np.arange(len(rows))
    for i, k in enumerate(rows):
        c = S.EMPH if k == "proposed/random/5y" else S.GRAY
        ax.plot([m[k]["p5"], m[k]["p95"]], [i, i], color=c if c == S.EMPH else S.LIGHT, lw=S.LW * 1.6,
                solid_capstyle="round", zorder=2)
        ax.plot(m[k]["mean"], i, "o", ms=18, color=c, zorder=3)
        S.end_label(ax, max(m[k]["p95"], m[k]["mean"]), i, f"{r100(m[k]['mean']):,}", color=c if c == S.EMPH else S.DARK,
                    dx_px=22)
    ax.axvspan(OPS_REF["p5"], OPS_REF["p95"], color=S.FAINT, zorder=0)
    ax.text(OPS_REF["p95"] + 200, 0, "operations model", ha="left", va="center", fontsize=S.TEXT, color=S.GRAY)
    ax.set_yticks(y)
    ax.set_yticklabels([LABELS[k] for k in rows])
    ax.set_ylim(-0.6, len(rows) - 0.4)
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
         notes="Per operating year: from the ready day (day 60 to 100) to the end of 5 years; dot the mean of 16 "
               "seeds, bar P5 to P95. Band: the operations model's P5 to P95 for the same cell and its fixed recipe. "
               "Stub policy: random recipes over the whole box, every forest indented. Conventional lab: a person runs "
               "a hot-wall furnace in staffed hours (3 runs a workday) and half the forests are indented on a shared "
               "instrument (child 3's CONV values; twin/facility.py CONVENTIONAL). 'Most requests signed off': about "
               "70 % of the stub's requests fall outside an illustrative approved envelope and wait for the 8:30 "
               "review. The evaporator case with a benchtop SEM on every forest matches the evaporator case and is "
               "in summary.json.")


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
    fig, ax = S.frame(title, tag="SIMULATED, twin facility, proposed case, 16 seeds", rect=(0.36, 0.25, 0.52, 0.52))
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
    st = [k for k in ("growth", "indenter", "robot", "metrology") if k in a]
    title = (f"The growth cell is the bottleneck: busy {a['growth'] * 100:.0f} % of the year, against "
             f"{a['indenter'] * 100:.0f} % for the indenter")
    fig, ax = S.frame(title, tag="SIMULATED, twin facility, proposed case, 16 seeds", rect=(0.30, 0.25, 0.55, 0.52))
    y = np.arange(len(st))[::-1]
    for yi, k in zip(y, st):
        v = a[k] * 100
        c = S.EMPH if k == "growth" else S.LIGHT
        ax.barh(yi, v, color=c, height=0.62)
        S.end_label(ax, v, yi, f"{v:.0f} %", color=S.EMPH if k == "growth" else S.DARK, dx_px=16)
    ax.set_yticks(y)
    ax.set_yticklabels([STATION_LABEL[k] for k in st])
    ax.set_xlim(0, 100)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xlabel("Share of the operating year busy (%)", fontsize=S.TEXT, color=S.DARK)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    nums = {"proposed": {STATION_LABEL[k]: round(a[k] * 100, 1) for k in st}}
    for key, name in (("evaporator_sem/random_sem/5y", "evaporator and SEM"), ("two_cells/random/5y", "two cells")):
        if key in SUM:
            nums[name] = {STATION_LABEL.get(k, k): round(v * 100, 1) for k, v in SUM[key]["utilization"].items()}
    save(fig, "utilization", SRC, nums,
         notes="Busy time per station over the operating years (ready day to year 5), mean of 16 seeds; the other "
               "cases' numbers are in the JSON. The growth cell's busy time is its runs (purge to cool), self-tests, leak "
               "tests and planned maintenance; the rest of its year goes to faults, waits for a person or a part, and "
               "an empty hotel.")


def fig_cumulative():
    rows = [json.loads(x) for x in (TWIN / "out" / "throughput" / "rows_decade.jsonl").read_text().splitlines()]
    yrs = [1, 2, 5, 10]
    curves = {}
    for case, pol in (("proposed", "random"), ("conventional", "random_mixed")):
        rs = [r for r in rows if r["case"] == case and r["policy"] == pol]
        v = np.array([[r["windows"][f"{y}y"]["forests_tested"] for y in yrs] for r in rs], float)
        curves[case] = dict(n=len(rs), mean=v.mean(0), p5=np.percentile(v, 5, axis=0), p95=np.percentile(v, 95, axis=0))
    a, c = curves["proposed"], curves["conventional"]
    title = (f"In ten years the cell tests about {round(a['mean'][-1] / 1000.0):.0f},000 forests, "
             f"the conventional lab about {r100(c['mean'][-1]):,}")
    fig, ax = S.frame(title, tag=f"SIMULATED, twin facility, {a['n']} seeds a lab", rect=(0.14, 0.22, 0.55, 0.56))
    for name, d, col in (("Proposed cell", a, S.EMPH), ("Conventional lab", c, S.GRAY)):
        ax.fill_between(yrs, d["p5"], d["p95"], color=S.EMPH_LIGHT if col == S.EMPH else S.FAINT, lw=0, zorder=1)
        ax.plot(yrs, d["mean"], color=col, lw=S.LW, marker="o", ms=14, zorder=3)
        S.end_label(ax, yrs[-1], d["mean"][-1], f"{name}, {r100(d['mean'][-1]):,}",
                    color=S.EMPH if col == S.EMPH else S.DARK, dx_px=22)
    ax.set_xlim(0, 10.4)
    ax.set_xticks([0, 1, 2, 5, 10])
    ax.set_ylim(0, 60000)
    ax.set_yticks([0, 20000, 40000, 60000])
    ax.set_yticklabels(["0", "20,000", "40,000", "60,000"])
    ax.set_xlabel("Years from day 0 (ready on day 60 to 100)", fontsize=S.TEXT, color=S.DARK)
    ax.set_ylabel("Forests tested", fontsize=S.TEXT, color=S.DARK)
    nums = {name: {f"{y} y": dict(mean=round(float(d["mean"][i])), p5=round(float(d["p5"][i])),
                                   p95=round(float(d["p95"][i]))) for i, y in enumerate(yrs)}
            for name, d in (("proposed", a), ("conventional", c))}
    save(fig, "cumulative", [dict(commit="file", path="twin/out/throughput/rows_decade.jsonl",
                                  what="16 seeds a lab, 10 years, stub policy")], nums,
         notes="Cumulative forests tested from day 0 at years 1, 2, 5 and 10; line the mean of 16 seeds, band P5 to "
               "P95. Year 1 loses the days before the facility is ready. Conventional lab: child 3's CONV values "
               "(3 runs a workday, half the forests indented).")


def write_sources():
    """figures/out/SOURCES.md (the provenance skill's media record): each file, its tag, what it shows, the commit
    and script that made it, and the data it was drawn from."""
    lines = ["# Sources of the twin facility's figures", "",
             "Written by `python twin/figures/make_figures.py`; do not edit by hand. Every figure is **Simulation**: "
             "the twin's discrete-event engine with the stub truth and the random policy, not a measurement.", "",
             "| File | Tag | What it shows | Made at | Data |", "|---|---|---|---|---|"]
    for j in sorted(OUT.glob("*.json")):
        if j.name == "MANIFEST.json":                # the provenance manifest, not a figure's record
            continue
        m = json.loads(j.read_text())
        data = "; ".join(f"`{x['path']}`" for x in m.get("sources", []))
        lines.append(f"| `{j.stem}.png` | Simulation | {m['title']} | `{m.get('built_at_commit', '?')}`, "
                     f"`twin/figures/make_figures.py` | {data} |")
    (OUT / "SOURCES.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    fig_cases()
    fig_cell_hours()
    fig_utilization()
    fig_cumulative()
    write_sources()
