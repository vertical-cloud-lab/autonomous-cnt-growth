"""Preheat residence: time the gas spends within 25 K of the set point, against flow (CFD run 2).

Replots charts.py `residence` (PR 65, scene 9) from the CFD summary table itself, so the 1 s requirement
reads as a crossing point rather than three unrelated bars.

    python figs/preheat_residence.py
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import style as S  # noqa: E402
from sources import SIM  # noqa: E402

SRC = "simulation/cfd/tube/out/summary.md"


def rows():
    out = []
    for line in S.git_show(SIM, SRC).decode().splitlines():
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(c) < 6 or c[0] != "byuA" or c[3] != "medium, chart 0.5":
            continue
        within = float(c[5].split()[0])
        out.append((float(c[1]), float(c[2]), within, float(c[4])))
    return out


def crossing(q, t, target=1.0):
    """Flow at which the mean time within 25 K falls to the target; 1/t is taken as linear in flow
    between table points (plug flow: time goes as 1/flow), as the CFD README's interpolation does."""
    inv = 1.0 / np.asarray(t)
    for i in range(len(q) - 1):
        if (t[i] - target) * (t[i + 1] - target) <= 0:
            f = (1.0 / target - inv[i]) / (inv[i + 1] - inv[i])
            return float(q[i] + f * (q[i + 1] - q[i]))
    return None


def curve(q, t):
    qq = np.linspace(q.min(), q.max(), 300)
    return qq, 1.0 / np.interp(qq, q, 1.0 / np.asarray(t))


def main():
    data = rows()
    series = {}
    for q, sp, within, zone in data:
        series.setdefault(sp, []).append((q, within, zone))
    t750 = sorted(series[750.0])
    t1000 = sorted(series[1000.0])
    q750, w750 = np.array([r[0] for r in t750]), np.array([r[1] for r in t750])
    q1000, w1000 = np.array([r[0] for r in t1000]), np.array([r[1] for r in t1000])
    q_req = 1200.0
    w_req = dict(zip(q750, w750))[q_req]
    q_cross = crossing(q750, w750)

    fig, ax = S.frame(f"At 1200 sccm the gas spends {w_req:.2f} s near 750 °C; "
                      f"1 s needs about {round(q_cross, -1):.0f} sccm or less",
                      tag="SIMULATED, CFD of the preheat tube (run 2)",
                      rect=(0.17, 0.20, 0.60, 0.57))
    ax.set_xlim(150, 1250)
    ax.set_ylim(0, 5.2)
    ax.plot(*curve(q1000, w1000), color=S.LIGHT, lw=S.LW, solid_capstyle="round")
    ax.plot(q1000, w1000, "o", color=S.LIGHT, ms=16)
    ax.plot(*curve(q750, w750), color=S.EMPH, lw=S.LW, solid_capstyle="round")
    ax.plot(q750, w750, "o", color=S.EMPH, ms=16)
    S.ref_line(ax, 1.0, "", axis="y")
    ax.text(160, 1.12, "REQ-302: 1 s", ha="left", va="bottom", fontsize=S.TEXT, color=S.DARK)
    ax.axvline(q_req, color=S.DARK, ls=(0, (6, 4)), lw=S.LW_REF, ymax=0.93)
    ax.text(q_req, 5.2, "REQ-302's flow", ha="center", va="bottom", fontsize=S.TEXT, color=S.DARK)
    ax.plot([q_cross], [1.0], "o", ms=26, mfc="white", mec=S.EMPH, mew=4, zorder=5)
    ax.text(q_cross + 25, 1.25, f"{round(q_cross, -1):.0f} sccm", ha="left", va="bottom",
            fontsize=S.TEXT, color=S.EMPH)
    S.end_label(ax, q_req, w_req + 0.05, f"750 °C: {w_req:.2f} s", color=S.EMPH, va="bottom", dx_px=60)
    w1000_req = dict(zip(q1000, w1000))[q_req]
    S.end_label(ax, q_req, w1000_req - 0.05, f"1000 °C: {w1000_req:.2f} s", color=S.GRAY, va="top",
                dx_px=60)
    ax.set_xticks([200, 600, 1000])
    ax.set_yticks([0, 1, 2, 3, 4, 5])
    ax.set_xlabel("total gas flow (sccm)", labelpad=12)
    ax.set_ylabel("time within 25 K of set point (s)", labelpad=16)
    S.save(fig, "preheat_residence",
           sources=[dict(commit=SIM, path=SRC, what="18-case CFD summary; rows byuA, medium mesh, chart 0.5")],
           numbers=dict(within_25K_s_750C={f"{q:.0f} sccm": w for q, w in zip(q750, w750)},
                        within_25K_s_1000C={f"{q:.0f} sccm": w for q, w in zip(q1000, w1000)},
                        flow_for_1s_at_750C_sccm=round(q_cross),
                        heated_zone_s_1200sccm_750C=dict(zip(q750, [r[2] for r in t750]))[q_req]),
           replaces="PR 65 charts.py `residence`", scene="9",
           notes="Requirement REQ-302: at least 1 s residence at 1200 sccm (requirements.yaml on SIM). "
                 "Curves join the table's points with 1/t linear in flow (plug flow), as the CFD README "
                 "interpolates; no new CFD.")


if __name__ == "__main__":
    main()
