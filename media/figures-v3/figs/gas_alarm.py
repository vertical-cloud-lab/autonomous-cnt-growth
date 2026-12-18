"""Fault F03 GAS_ALARM on simulated devices: who acts when, in seconds after the gas detector trips
(scene 8).

Replots control/viz/out/gas-alarm-still.png (PR 65, scene 8), a 3-D still with a red fault banner
and inset plots in minutes, as a timing diagram: one lane per device, on one time axis in seconds.
Every value comes from the run's record (control/examples/runs/cnt01-20261209t080000z-002/
documents.jsonl.gz: the baseline recipe with a gas alarm injected 120 s into growth). The process
stream is logged every 1 s while gas flows and for the 30 s the supervisor keeps recording after a
safe stop; the order inside the trip's 1 s scan comes from the code (control/cntctl/devices/sim.py
steps the hard-wired chain, interlocks.chain, inside the world's physics, before the supervisor
reads its inputs; supervisor.py's tick is 1 s).

    python figs/gas_alarm.py
"""
import gzip
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import style as S  # noqa: E402
from sources import MAIN  # noqa: E402

RUN = "control/examples/runs/cnt01-20261209t080000z-002"
SUP = "control/cntctl/supervisor.py"
X0, X1 = -8.0, 36.0  # seconds after the trip


def read_run(commit: str, run: str):
    raw = gzip.decompress(S.git_show(commit, f"{run}/documents.jsonl.gz")).decode()
    return [json.loads(line) for line in raw.splitlines() if line.strip()]


def main():
    docs = read_run(MAIN, RUN)
    t0 = docs[0][1]["time"]
    stop = docs[-1][1]
    names = {d["uid"]: d["name"] for n, d in docs if n == "descriptor"}
    proc, states, faults = [], [], []
    for n, d in docs:
        if n != "event":
            continue
        s, t, x = names[d["descriptor"]], d["time"] - t0, d["data"]
        if s == "process":
            proc.append(dict(t=t, **x))
        elif s == "states":
            states.append((t, x["from_state"], x["to_state"], x["reason"]))
        elif s == "faults":
            faults.append((t, x))
    assert len(faults) == 1 and faults[0][1]["code"] == "F03", faults
    t_trip, fault = faults[0]
    assert t_trip == stop["fault"]["t"]
    p = pd.DataFrame(proc)
    p["s"] = p.t - t_trip
    w = p[(p.s >= X0) & (p.s <= X1)].copy()
    safe = next(t for t, a, b, r in states if b == "SAFE_STOP") - t_trip
    stopped = next(t for t, a, b, r in states if b == "STOPPED") - t_trip
    before, after = w[w.s < 0], w[w.s > 0]
    # the chain's outputs before and after (process stream, hardware inputs and outputs of the I/O node)
    assert before.gas_ok.all() and before.heater_enable.all() and before.flammable_enable.all()
    assert (~after.gas_ok).all() and (~after.heater_enable).all() and (~after.flammable_enable).all()
    assert after.purge_open.all() and (~after.latched_next).all()
    tick = float(next(line.split("=")[1].split("#")[0] for line in S.git_show(MAIN, SUP).decode().splitlines()
                      if line.startswith("TICK_S")))
    sp = before.iloc[-1]
    T_before, T_end = float(sp.furnace_T_C), float(after.iloc[-1].furnace_T_C)
    dT_rate = (T_end - T_before) / (after.iloc[-1].s - sp.s)

    def below(col, lim):
        return float(after[after[col] < lim].s.iloc[0])
    c2h4_1 = below("c2h4_sccm", 1.0)
    h2_2 = below("h2_sccm", 2.0)

    fig, ax = S.frame(f"The safety relay cuts gas and heat at the alarm; the control software follows "
                      f"within {tick:.0f} s",
                      tag="SIMULATED, gas alarm injected into a run on simulated devices",
                      rect=(0.215, 0.20, 0.755, 0.56))
    ax.set_xlim(X0, X1)
    ax.set_ylim(0.25, 6.1)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0, pad=24)
    lane = {"gas detector": 5.55, "safety relay": 4.75, "gas flow (sccm)": 3.45, "furnace": 2.0,
            "software": 0.6}
    ax.set_yticks(list(lane.values()))
    ax.set_yticklabels(list(lane.keys()))
    for lab in ax.get_yticklabels():
        lab.set_color(S.INK)
    ax.axvline(0, color=S.DARK, lw=2.5, zorder=1)
    bar = dict(lw=14, solid_capstyle="butt", zorder=3)
    thin = dict(color=S.LIGHT, lw=4, solid_capstyle="butt", zorder=2)

    def held(col, f):
        """Logged readings, split at the trip: the trip's own second was not logged (the fault ends that
        scan before it is recorded), so the line holds the last reading before the trip until 0 s, when
        the relay's outputs drop, and then joins the first reading after it."""
        pre, post = w[w.s < 0], w[w.s > 0]
        x = np.r_[pre.s, 0.0, post.s]
        y = np.r_[pre[col], pre[col].iloc[-1], post[col]]
        return x, f(y)

    def lane_text(x, y, text, color, **kw):
        kw.setdefault("ha", "left")
        kw.setdefault("va", "bottom")
        ax.text(x, y, text, color=color, fontsize=S.TEXT, **kw)

    # gas detector: alarm from 0
    y = lane["gas detector"]
    ax.plot([X0, 0], [y, y], **thin)
    ax.plot([0, X1], [y, y], color=S.INK, **bar)
    lane_text(0.6, y + 0.12, "alarm", S.INK)

    # safety relay (hard-wired): opens at 0; its outputs drop with it
    y = lane["safety relay"]
    ax.plot([X0, 0], [y, y], **thin)
    ax.plot([0, X1], [y, y], color=S.EMPH, **bar)
    lane_text(0.6, y + 0.12, "opens by itself, no software", S.EMPH)

    # flammable gas flows (mass flow controller readings): the flammable valves lose power at 0
    y0, span = 2.85, 1.25
    fy = lambda v: y0 + span * np.asarray(v) / 200.0  # noqa: E731
    for col in ("h2_sccm", "c2h4_sccm"):
        ax.plot(*held(col, fy), color=S.EMPH, lw=5, solid_joinstyle="round", zorder=3)
    lane_text(X0 + 0.3, fy(sp.h2_sccm) + 0.05, f"H₂ {sp.h2_sp_sccm:.0f}", S.DARK)
    lane_text(X0 + 0.3, fy(sp.c2h4_sccm) + 0.05, f"C₂H₄ {sp.c2h4_sp_sccm:.0f}", S.DARK)
    lane_text(4.0, y0 + 0.12, "flammable valves shut", S.EMPH)

    # furnace: heater power drops at 0
    T_lo, T_hi = 720.0, 755.0
    ty = lambda v: 1.35 + 1.25 * (np.asarray(v) - T_lo) / (T_hi - T_lo)  # noqa: E731
    ax.plot(*held("furnace_T_C", ty), color=S.EMPH, lw=5, solid_joinstyle="round", zorder=3)
    lane_text(X0 + 0.3, ty(T_before) + 0.05, f"{T_before:.0f} °C", S.DARK)
    lane_text(after.iloc[-1].s + 0.6, ty(T_end), f"{T_end:.0f} °C", S.EMPH, va="center")
    lane_text(2.0, 1.32, f"heater off: cools {-dT_rate:.1f} °C/s", S.EMPH)

    # supervisor (software): safe stop on its next scan, then waits for a person
    y = lane["software"]
    ax.plot([X0, safe], [y, y], **thin)
    ax.plot([safe, stopped], [y, y], color=S.DARK, **bar)
    ax.plot([stopped, X1], [y, y], color=S.GRAY, **bar)
    lane_text(safe + 0.6, y + 0.12, f"safe stop; from {stopped:.0f} s, waits for a person", S.DARK)

    ax.set_xticks([0, 10, 20, 30])
    ax.set_xlabel("seconds after the gas detector trips", labelpad=12)
    S.save(fig, "gas_alarm",
           sources=[dict(commit=MAIN, path=f"{RUN}/documents.jsonl.gz",
                         what="the run's record: process stream at 1 s, states, the F03 fault event"),
                    dict(commit=MAIN, path=SUP, what="TICK_S (the supervisor's scan) and safe_stop's 30 s of "
                                                     "recording before STOPPED"),
                    dict(commit=MAIN, path="control/cntctl/devices/sim.py",
                         what="the world applies the injected alarm and the chain in the same physics step"),
                    dict(commit=MAIN, path="control/faults.csv", what="F03 row: detected_by and the hardware action")],
           numbers=dict(trip_s_since_run_start=t_trip, trip_min_since_run_start=round(t_trip / 60, 2),
                        trip_s_into_growth=t_trip - next(t for t, a, b, r in states if b == "GROW"),
                        supervisor_scan_s=tick, safe_stop_at_s=safe, stopped_at_s=stopped,
                        h2_setpoint_sccm=float(sp.h2_sp_sccm), c2h4_setpoint_sccm=float(sp.c2h4_sp_sccm),
                        c2h4_below_1_sccm_at_s=c2h4_1, h2_below_2_sccm_at_s=h2_2,
                        flow_readings_after={f"+{r.s:.0f} s": dict(h2=round(r.h2_sccm, 1), c2h4=round(r.c2h4_sccm, 1),
                                                                    ar=round(r.ar_sccm, 1))
                                             for r in after.head(5).itertuples()},
                        furnace_before_C=round(T_before, 2), furnace_at_end_C=round(T_end, 2),
                        furnace_rate_C_per_s=round(dT_rate, 2),
                        detected_by=fault["detected_by"], hardware_action=fault["hardware_action"]),
           replaces="09c3963:control/viz/out/gas-alarm-still.png", scene="8",
           notes="Lines join the logged 1 s readings; the trip's own second was not logged (the fault ends that "
                 "scan before it is recorded), so each line holds its last reading before the trip until 0 s and "
                 "then joins the first reading after it. The log's resolution is the 1 s scan: the alarm, the relay's outputs (latched_next, "
                 "heater_enable, flammable_enable false, purge_open true) and the supervisor's SAFE_STOP all carry "
                 "t = 3406 s. In the simulation the chain is evaluated inside the physics step that applies the "
                 "alarm, before the supervisor reads its inputs; on hardware the relay acts in milliseconds and the "
                 "supervisor reads the I/O node once a second. The flows are mass flow controller readings; their "
                 "decay is the simulated controller's 1 s response, and after 4 s they show only reading noise "
                 "(0 to 2.3 sccm). Argon (not drawn) rises from 400 to 1000 sccm as the safe stop asks.")


if __name__ == "__main__":
    main()
