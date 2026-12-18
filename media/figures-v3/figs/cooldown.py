"""Substrate cool-down from the 950 °C set point, heater off in Ar (thermal FEA run 1), with the cross-check's
extrapolation and the two pick points (REQ-310's 45 min run, and a 50 °C pick).

Replots charts.py `cooldown` (PR 65, scene 10). Every number is recomputed here from run 1's transient file
and its steady 950 °C case: the tail fit is the cross-check's own (least squares of ln(T - 22 °C) over 18 to
30 min, crosscheck.py), and the allowed cooling time is 45 min less run 5's cycle without its cool step. The
script stops if its numbers drift from the cross-check's crosscheck.json.

    python figs/cooldown.py
"""
import csv
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import style as S  # noqa: E402
from sources import SIM  # noqa: E402

COOL = "simulation/thermal-fea/out/cell/coarse/cooldown_950_ar_dt30.json"
STEADY = "simulation/thermal-fea/out/cell/coarse/h2ar60_950_bare.json"
XCHECK = "simulation/integration/xcheck-thermal-flow-power/out/crosscheck.json"
REQS = "requirements/requirements.yaml"
T_ROOM = 22.0  # °C, run 1's and the cross-check's room
DATA = Path(__file__).resolve().parents[1] / "data" / "cooldown.csv"


def series():
    cool = json.loads(S.git_show(SIM, COOL))
    assert cool["inputs"]["gas"] == "ar" and cool["inputs"]["init_from"] == "h2ar60_950_bare"
    t0 = json.loads(S.git_show(SIM, STEADY))["result"]["substrate"]["center"]
    return [(0.0, t0)] + [(h["t_s"] / 60, h["substrate"]["center"]) for h in cool["history"]]


def main():
    cd = series()
    t = np.array([a for a, _ in cd])
    T = np.array([b for _, b in cd])
    late = t >= 18.0
    slope, icpt = np.polyfit(t[late], np.log(T[late] - T_ROOM), 1)
    tau = -1 / slope
    t50 = (math.log(50.0 - T_ROOM) - icpt) / slope

    x = json.loads(S.git_show(SIM, XCHECK))["hand_calculations"]
    ext, cyc = x["run1_cooldown_extrapolation"], x["req310_cycle_corrected"]
    t_allow = 45.0 - (cyc["run5_cycle_min"] - cyc["run5_cool_step_min"])
    T_pick = float(np.interp(t_allow, t, T))
    assert abs(tau - ext["tau_min"]) < 1e-6 and abs(t50 - ext["t_to_50C_min"]) < 1e-6
    assert abs(t_allow - cyc["cool_step_allowed_for_45min_min"]) < 1e-9
    assert abs(T_pick - cyc["run1_substrate_at_that_time_C"]) < 0.01
    req = S.git_show(SIM, REQS).decode()
    assert "in 45 min\n    or less" in req.split("- id: REQ-310", 1)[1].split("- id: REQ-311", 1)[0]

    tx = np.arange(30.5, 50.01, 0.5)
    Tx = T_ROOM + np.exp(icpt + slope * tx)

    title = (f"A 45 min run leaves {t_allow:.0f} min to cool, so the robot must pick "
             f"at {T_pick:.0f} °C")
    fig, ax = S.frame(title, tag="SIMULATED, thermal FEA run 1 in Ar, tail extrapolated, not validated",
                      rect=(0.13, 0.20, 0.80, 0.57))
    ax.set_xlim(0, 50)
    ax.set_ylim(0, 800)
    ax.plot(t, T, color=S.EMPH, lw=S.LW, solid_capstyle="round", zorder=3)
    ax.plot(np.r_[t[-1], tx], np.r_[T[-1], Tx], color=S.EMPH, lw=S.LW, ls=(0, (1.2, 1.0)), zorder=3)
    ax.text(3.0, 560, "simulated", ha="left", va="center", fontsize=S.TEXT, color=S.EMPH)
    ax.text(30.5, 165, f"extrapolated, τ = {tau:.1f} min", ha="left", va="bottom", fontsize=S.TEXT,
            color=S.EMPH)

    # REQ-310: the cooling a 45 min run allows, and the temperature at that time
    ax.axvline(t_allow, color=S.DARK, ls=(0, (6, 4)), lw=S.LW_REF, ymax=0.90, zorder=1)
    ax.text(t_allow + 0.6, 735, f"REQ-310's 45 min run allows {t_allow:.1f} min", ha="left",
            va="center", fontsize=S.TEXT, color=S.DARK)
    ax.plot([t_allow], [T_pick], "o", ms=26, mfc="white", mec=S.EMPH, mew=4, zorder=5)
    ax.text(t_allow + 1.2, T_pick + 45, f"{T_pick:.0f} °C", ha="left", va="bottom", fontsize=S.TEXT,
            color=S.INK)

    # a 50 °C pick, from the extrapolated tail
    ax.plot([0, t50], [50.0, 50.0], color=S.DARK, ls=(0, (6, 4)), lw=S.LW_REF, zorder=1)
    ax.text(0.8, 58, "a 50 °C pick", ha="left", va="bottom", fontsize=S.TEXT, color=S.DARK)
    ax.plot([t50], [50.0], "o", ms=26, mfc="white", mec=S.EMPH, mew=4, zorder=5)
    ax.text(t50, 85, f"{t50:.1f} min", ha="center", va="bottom", fontsize=S.TEXT, color=S.DARK)
    ax.text(0.8, T[0] - 30, f"{T[0]:.0f} °C at heater-off", ha="left", va="top", fontsize=S.TEXT,
            color=S.DARK)

    ax.set_xticks([0, 10, 20, 30, 40, 50])
    ax.set_yticks([0, 200, 400, 600, 800])
    ax.set_xlabel("time after the heater turns off (min)", labelpad=12)
    ax.set_ylabel("substrate center (°C)", labelpad=16)

    DATA.parent.mkdir(parents=True, exist_ok=True)
    with DATA.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["time_min", "substrate_center_C", "kind"])
        for a, b in zip(t, T):
            w.writerow([f"{a:.1f}", f"{b:.1f}", "simulated"])
        for a, b in zip(tx, Tx):
            w.writerow([f"{a:.1f}", f"{b:.1f}", "extrapolated"])

    S.save(fig, "cooldown",
           sources=[dict(commit=SIM, path=COOL, what="run 1 cool-down, heater off in Ar from the 950 C set "
                         "point: history[].substrate.center every 60 s to 30 min"),
                    dict(commit=SIM, path=STEADY, what="the starting state (init_from): substrate center at t = 0"),
                    dict(commit=SIM, path=XCHECK, what="hand_calculations run1_cooldown_extrapolation and "
                         "req310_cycle_corrected, checked against the recount"),
                    dict(commit=SIM, path="simulation/integration/README.md", what="row T1"),
                    dict(commit=SIM, path=REQS, what="REQ-310: a standard run in 45 min or less")],
           numbers=dict(start_C=T[0], at_30min_C=T[-1], tau_min=round(tau, 2), t_to_50C_min=round(t50, 2),
                        cooling_allowed_for_45min_run_min=round(t_allow, 2), substrate_then_C=round(T_pick, 1),
                        run5_cycle_min=round(cyc["run5_cycle_min"], 2),
                        run5_cool_step_min=cyc["run5_cool_step_min"]),
           replaces="PR 65 charts.py `cooldown`", scene="10",
           notes="Simulated to 30 min; the dotted tail is the cross-check's fit T = 22 C + A exp(-t/tau) over "
                 "18 to 30 min (0.5 C below the simulated 77.8 C at 30 min). The allowed cooling is 45 min less "
                 "run 5's 41.9 min cycle without its 14.1 min cool step. Run 1 leaves out natural convection in "
                 "Ar, so its tail is slow by an amount no run computed. Data: data/cooldown.csv.")


if __name__ == "__main__":
    main()
