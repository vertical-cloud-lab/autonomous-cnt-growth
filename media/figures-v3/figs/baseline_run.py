"""One recipe run end to end on simulated devices: furnace temperature and forest height against time,
with the recipe's phases labeled along the time axis (scene 2).

Replots the small inset plots of control/viz/out/baseline-contact.png and baseline-still.png (PR 65,
scene 2), which were 3-D stills of the same run. The numbers come from the run's own record, the
controller's single log on one time base (control/examples/runs/cnt01-20261209t080000z-001/
documents.jsonl.gz, Bluesky event-model documents written by cntctl on the simulated instrument,
seed 0): the process stream (furnace thermocouple every 10 s, every 1 s while gas flows), the in-situ
stream (forest height every 1 s during growth) and the state transitions, whose reasons name each
recipe step.

Also writes data/baseline_run.csv (time_min, furnace_C, height_um, phase) for the growth animation
to redraw in sync. height_um is empty where the height sensor did not record (before and after
growth); phase is the recipe step in effect (check, load, purge, heat, reduce, grow, cool, unload,
weigh, transfer, indent, store).

    python figs/baseline_run.py
"""
import gzip
import json
import re
import sys
from pathlib import Path

import matplotlib.transforms as mt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import style as S  # noqa: E402
from sources import MAIN  # noqa: E402

RUN = "control/examples/runs/cnt01-20261209t080000z-001"
DATA = Path(__file__).resolve().parents[1] / "data" / "baseline_run.csv"


def read_run(commit: str, run: str):
    raw = gzip.decompress(S.git_show(commit, f"{run}/documents.jsonl.gz")).decode()
    return [json.loads(line) for line in raw.splitlines() if line.strip()]


def series(docs):
    """One row per logged time, in document order, with the recipe step in effect."""
    t0 = docs[0][1]["time"]
    names = {d["uid"]: d["name"] for n, d in docs if n == "descriptor"}
    step, rows, spans, events = "check", {}, [], []
    for n, d in docs:
        if n != "event":
            continue
        s, t, x = names[d["descriptor"]], d["time"] - t0, d["data"]
        if s == "states":
            m = re.match(r"step \d+: (\w+)", x["reason"])
            if m:
                step = m.group(1)
            elif x["to_state"] == "DONE":
                step = "done"
            if not spans or spans[-1][1] != step:
                spans.append((t, step))
            events.append((t, x["from_state"], x["to_state"], x["reason"]))
        elif s == "process":
            rows.setdefault(t, {}).update(time_s=t, furnace_C=x["furnace_T_C"], phase=step)
        elif s == "insitu":
            rows.setdefault(t, {}).update(time_s=t, height_um=x["height_um"], phase=step)
    df = pd.DataFrame(sorted(rows.values(), key=lambda r: r["time_s"]))
    return df, spans, events, docs[-1][1]


def main():
    docs = read_run(MAIN, RUN)
    start = docs[0][1]
    df, spans, events, stop = series(docs)
    assert stop["exit_status"] == "success", stop
    out = pd.DataFrame({"time_min": (df.time_s / 60).round(4), "furnace_C": df.furnace_C.round(2),
                        "height_um": df.height_um.round(2), "phase": df.phase})
    DATA.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(DATA, index=False)

    # phase spans in minutes, from the state transitions
    t_end = stop["time"] - start["time"]
    bounds = [(t / 60, (spans[i + 1][0] if i + 1 < len(spans) else t_end) / 60, k)
              for i, (t, k) in enumerate(spans)]
    span = {k: (a, b) for a, b, k in bounds if k != "done"}
    dur = {k: b - a for k, (a, b) in span.items()}
    recipe = start["recipe"]
    heat = next(s for s in recipe["steps"] if s["kind"] == "heat")
    cool = next(s for s in recipe["steps"] if s["kind"] == "cool")
    grow = df[df.phase == "grow"].dropna(subset=["height_um"])
    h_final = float(grow.height_um.tail(10).mean())          # as cntctl's results do (last 10 readings)
    total_min = t_end / 60

    title = (f"One simulated run takes {total_min:.0f} min from load to indent; "
             f"growth is {dur['grow']:.0f} min of it")
    fig, ax_t = S.frame(title, tag="SIMULATED, control software on simulated devices",
                        rect=(0.125, 1 - 545 / 1080, 0.73, 230 / 1080))
    ax_h = fig.add_axes((0.125, 1 - 820 / 1080, 0.73, 235 / 1080), sharex=ax_t)
    S.style_axes(ax_h)
    t_max = 126.0
    ax_t.set_xlim(0, t_max)

    # phase bands behind both panels: alternate faint gray, growth tinted with the emphasis color
    shade = {"purge": S.FAINT, "reduce": S.FAINT, "grow": S.EMPH_LIGHT}
    end_a, end_b = span["unload"][0], span["store"][1]
    for ax in (ax_t, ax_h):
        for k, c in shade.items():
            ax.axvspan(*span[k], color=c, alpha=0.45 if k == "grow" else 1.0, lw=0, zorder=0)
        ax.axvspan(end_a, end_b, color=S.FAINT, lw=0, zorder=0)

    # furnace temperature (process stream)
    ax_t.plot(df.time_s / 60, df.furnace_C, color=S.DARK, lw=5, solid_capstyle="round", zorder=3)
    ax_t.set_ylim(0, 800)
    ax_t.set_yticks([0, heat["setpoint_C"]])
    ax_t.set_yticklabels(["0 °C", f"{heat['setpoint_C']:.0f} °C"])
    ax_t.tick_params(axis="x", which="both", bottom=False, labelbottom=False)
    last = df.dropna(subset=["furnace_C"]).iloc[-1]
    S.end_label(ax_t, t_max, last.furnace_C + 60, "furnace", color=S.DARK, dx_px=12, va="bottom")

    # forest height (in-situ stream, 1 s)
    ax_h.plot(grow.time_s / 60, grow.height_um, color=S.EMPH, lw=5, solid_capstyle="round", zorder=3)
    ax_h.set_ylim(0, 240)
    ax_h.set_yticks([0, 200])
    ax_h.set_yticklabels(["0 µm", "200 µm"])
    t_g1 = grow.time_s.iloc[-1] / 60
    S.end_label(ax_h, t_g1, h_final, f"forest height: {h_final:.0f} µm", color=S.EMPH, dx_px=18)
    ax_h.set_xticks([0, 30, 60, 90, 120])
    ax_h.set_xlabel("time since the run started (min)", labelpad=10)

    # phase names along the time axis, just above the temperature panel
    tr = mt.blended_transform_factory(ax_t.transData, ax_t.transAxes)
    labels = [("purge", np.mean(span["purge"]), S.DARK),
              (f"heat to {heat['setpoint_C']:.0f} °C", np.mean(span["heat"]), S.DARK),
              ("H₂", np.mean(span["reduce"]), S.DARK),
              ("grow", np.mean(span["grow"]), S.EMPH),
              (f"cool to {cool['until']['below_C']:.0f} °C", np.mean(span["cool"]), S.DARK),
              ("weigh, indent", (end_a + end_b) / 2, S.DARK)]
    for text, x, c in labels:
        ax_t.text(x, 1.06, text, transform=tr, ha="center", va="bottom", fontsize=S.TEXT, color=c)

    S.save(fig, "baseline_run",
           sources=[dict(commit=MAIN, path=f"{RUN}/documents.jsonl.gz",
                         what="the run's record: process, insitu and states streams (simulated, seed 0)"),
                    dict(commit=MAIN, path=f"{RUN}/summary.json", what="final_height_um cross-check"),
                    dict(commit="file", path="data/baseline_run.csv", what="the series written for the animation")],
           numbers=dict(run_id=start["run_id"], total_min=round(total_min, 2),
                        phase_min={k: round(v, 2) for k, v in dur.items()},
                        phase_start_min={k: round(a, 2) for k, (a, b) in span.items()},
                        furnace_setpoint_C=heat["setpoint_C"], furnace_max_C=round(float(df.furnace_C.max()), 2),
                        cool_until_below_C=cool["until"]["below_C"],
                        height_readings=len(grow), final_height_um=round(h_final, 2),
                        last_height_reading_um=round(float(grow.height_um.iloc[-1]), 2),
                        state_transitions=[[round(t, 1), a, b, r] for t, a, b, r in events]),
           replaces="09c3963:control/viz/out/baseline-contact.png and 09c3963:control/viz/out/baseline-still.png "
                    "(inset plots)", scene="2",
           notes="Phases from the supervisor's state transitions: heat includes the 1.45 min STABILIZE hold "
                 "(within 3 °C for 60 s); H₂ is the recipe's 'reduce' step (Ar 400 + H₂ 200 sccm, 5 min); "
                 "grow adds C₂H₄ 100 sccm for 15 min; 'weigh, indent' spans the robot's unload to the balance, "
                 "the weighing, the move to the indenter, three flat-punch indents and the store move. Final "
                 "height is the mean of the last 10 readings, as cntctl's summary.json reports (206.12 µm). The "
                 "robot's load move (21 s at the start) is too short to label at this scale.")


if __name__ == "__main__":
    main()
