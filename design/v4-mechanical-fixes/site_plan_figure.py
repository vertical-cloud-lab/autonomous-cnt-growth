#!/usr/bin/env python3
"""The 4:26 still for the v5 re-cut, part 1: the lab plan with the dimensions and services Facilities must confirm
before the instrument's room can be named (Sterling's note: "would be great if we could get the dimensions of the
potential installation locations").

    python design/v4-mechanical-fixes/site_plan_figure.py      # writes out/site_plan.png (1920 x 1080)

The plan is ping F's lab plan (design/lab-layout/layout.py, out/plan_lab.json), drawn as figures.py draws it. Every
orange item is a row of design/lab-layout/site-requirements.md that a walk-through or Facilities must answer; the
numbers beside them (room size, the chiller's gap) are read from the plan and the checklist, not typed in.
doumont-figures: one message as the title, direct labels, one emphasis color, text at 48 px or more, a RENDER tag.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LAB = ROOT / "design" / "lab-layout"
sys.path.insert(0, str(LAB))
import figures as FG  # noqa: E402
import layout as LY  # noqa: E402

OUT = HERE / "out"
EMPH, GRAY, DARK = FG.EMPH, FG.GRAY, FG.DARK
T_TITLE, T_TEXT = FG.T_TITLE, FG.T_TEXT
CHILLER_W, CHILLER_SIDE = 413.0, 250.0      # Laird NRC400 width and its side clearance each side (site-requirements.md)


def main() -> None:
    plan = json.loads((LAB / "out" / "plan_lab.json").read_text())
    pl = LY.build()
    F = pl.fixtures
    L, W = plan["L"], plan["W"]
    hood, grow = F["hood"].poly.bounds, F["growth_enclosure"].poly.bounds
    gap = grow[0] - hood[2]
    need = CHILLER_W + 2 * CHILLER_SIDE
    ceiling_m = 3.0                               # the plan's assumption (site-requirements.md, "Ceiling")

    fig = plt.figure(figsize=(19.2, 10.8), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1920)
    ax.set_ylim(0, 1080)
    ax.axis("off")
    ax.text(60, 1045, f"The plan assumes a {L / 1000:.1f} × {W / 1000:.2f} m room:\n"
                      "Facilities must confirm each orange item", fontsize=T_TITLE, va="top", ha="left",
            color="black", linespacing=1.15)
    s = 0.105                                      # px per mm
    x0, y0 = 250, 170
    FG.draw_plan(ax, plan, x0, y0, s)
    for patch in ax.patches:                       # the robot's docks in gray: orange is kept for the open items
        if patch.get_zorder() == 6:
            patch.set_edgecolor(GRAY)

    def P(x, y):
        return x0 + x * s, y0 + y * s

    for name, text in (("hood", "Hood"), ("growth_enclosure", "Growth"), ("gas_cabinet", "Gas"),
                       ("bench_s1", "Hotel"), ("bench_s2", "At-line")):
        b = F[name].poly.bounds
        ax.text(*P((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), text, fontsize=T_TEXT, ha="center", va="center",
                color=DARK, zorder=8)
    arrow = dict(arrowstyle="<->", color=EMPH, lw=2.5, shrinkA=0, shrinkB=0)
    # room size: dimension lines below and left of the plan, the ceiling inside it
    yb = y0 - 45
    ax.annotate("", xy=(P(0, 0)[0], yb), xytext=(P(L, 0)[0], yb), arrowprops=arrow)
    ax.text(P(L / 2, 0)[0], yb - 12, f"{L / 1000:.1f} m?", fontsize=T_TEXT, ha="center", va="top", color=EMPH)
    xl = x0 - 45
    ax.annotate("", xy=(xl, P(0, 0)[1]), xytext=(xl, P(0, W)[1]), arrowprops=arrow)
    ax.text(xl - 14, P(0, W / 2)[1], f"{W / 1000:.2f} m?", fontsize=T_TEXT, ha="right", va="center", color=EMPH,
            rotation=90)
    ax.text(*P(L * 0.30, W * 0.52), f"Ceiling {ceiling_m:.1f} m?", fontsize=T_TEXT, ha="center", va="center",
            color=EMPH, zorder=8)
    # the chiller's gap between the hood and the growth enclosure
    yg = (hood[1] + W) / 2 - 150
    ax.annotate("", xy=P(hood[2], yg), xytext=P(grow[0], yg), arrowprops=arrow, zorder=9)
    # callouts right of the plan; each leader runs level from its label, then straight to its place, so no leader
    # crosses a fixture
    xr = P(L, 0)[0] + 70
    top = P(0, W)[1]
    d0, d1 = plan["door"]
    gas = F["gas_cabinet"].poly.bounds
    panel = F["panel"].poly.bounds
    cons = F["consumables"].poly.bounds
    y_gas = P(0, cons[1] - 100)[1]                 # under the consumables cabinet in the north-east corner
    rows = [
        (top + 175, "Hood airflow?", [P((hood[0] + hood[2]) / 2, W)]),
        (top + 90, f"Chiller gap {gap:.0f} mm, needs {need:.0f} mm", [P((hood[2] + grow[0]) / 2, yg)]),
        (y_gas, "Outside wall for\nthe gas cabinet?", [P((gas[0] + gas[2]) / 2, gas[1])]),
        (y0 + 210, "Seven 20 A circuits\nat the panel?", [P(L, (panel[1] + panel[3]) / 2)]),
        (y0 - 25, "Door width and\nthe way in?", [P((d0 + d1) / 2, 0)]),
    ]
    for y, text, (target,) in rows:
        ax.text(xr, y, text, fontsize=T_TEXT, va="center", ha="left", color=EMPH, linespacing=1.05)
        if abs(target[1] - y) < 1 or target[0] >= P(L, 0)[0] - 1:
            ax.plot([xr - 10, target[0]], [y, target[1]], color=EMPH, lw=1.5, zorder=7)
        else:
            ax.plot([xr - 10, target[0], target[0]], [y, y, target[1]], color=EMPH, lw=1.5, zorder=7)
    ax.text(60, 25, "RENDER  ·  lab plan from design/lab-layout/layout.py; items from site-requirements.md",
            fontsize=T_TEXT * 0.55, color=GRAY, va="bottom", ha="left")
    OUT.mkdir(exist_ok=True)
    p = OUT / "site_plan.png"
    fig.savefig(p, dpi=100)
    print(p, f"room {L:.0f} x {W:.0f} mm; chiller gap {gap:.0f} mm against {need:.0f} mm")


if __name__ == "__main__":
    main()
