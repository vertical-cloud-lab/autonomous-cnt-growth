#!/usr/bin/env python3
"""The recommended layout and sample flow, 1920 x 1080 (doumont-figures skill: one message as the title, direct
labels, one emphasis color, text at 48 px or more, the RENDER tag).

Arrangement 1 of README section 1: the catalyst evaporator (design/substrate/) as its own module, the mobile robot
carrying each coupon through room air to option C's hot-wall tube. The plan is the fit check's
(fit/out/plan_fit.json, from fit/arrangements.py: the lab plan's rules with option C and the evaporator in it); the
robot's paths are that check's drive poses. Step times are from design/substrate/out/throughput.md (a batch of 3 or
4 carriers), design/growth/options/cycle-time.md (option C's run) and REQ-204 (time in air).

    python design/substrate/catalyst-module/figure.py     # -> out/layout_flow.png

Needs matplotlib and shapely. Agent-proposed layout; nothing here is built.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, FancyArrowPatch, Polygon as MPoly  # noqa: E402
from shapely.geometry import Point, Polygon  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
PLAN = HERE / "fit" / "out" / "plan_fit.json"

PX = 1 / 100 * 72          # points per pixel at dpi 100
T_TITLE, T_TEXT = 64 * PX, 48 * PX
EMPH, GRAY, LIGHT, MID, DARK = "#d55e00", "#8c8c8c", "#e6e6e6", "#c4c4c4", "#404040"

# The five steps of one coupon's path: number, name, time (each line short enough for 48 px text)
STEPS = [
    ("Storage rack", "bare coupons"),
    ("E-beam evaporator", "Al₂O₃ + Fe per coupon"),
    ("Room air", "under 2 h, logged"),
    ("Hot-wall tube", "H₂, then growth"),
    ("Indenter", "then back to the rack"),
]


def polys(plan, group):
    return [Polygon(p) for p in plan["groups"].get(group, [])]


def nearest_on(polys_, pt):
    """The point of a group's outline nearest to pt (where the robot's hand meets the station)."""
    best = None
    for p in polys_:
        d = p.exterior.distance(Point(pt))
        if best is None or d < best[0]:
            q = p.exterior.interpolate(p.exterior.project(Point(pt)))
            best = (d, (q.x, q.y))
    return best[1]


def main() -> int:
    plan = json.loads(PLAN.read_text())
    L, W = plan["L"], plan["W"]
    fig = plt.figure(figsize=(19.2, 10.8), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1920)
    ax.set_ylim(0, 1080)
    ax.axis("off")

    ax.text(60, 1050, "The robot carries each coupon from the evaporator\n"
                      "to the hot-wall tube through room air, in under 2 h", fontsize=T_TITLE, va="top", ha="left",
            color="black", linespacing=1.15)

    # plan: x east to the right, y north up; scaled to fit the left part of the frame
    s = min(1150 / L, 700 / W)
    x0, y0 = 70, 120

    def P(x, y):
        return x0 + x * s, y0 + y * s

    station = {"hotel", "evap_hardware", "growth", "atline"}
    for g, pl in plan["groups"].items():
        if g == "markers":
            continue
        for poly in pl:
            ax.add_patch(MPoly([P(x, y) for x, y in poly], closed=True, fc=MID if g in station else LIGHT,
                               ec=DARK if g in station else GRAY, lw=1.6 if g in station else 1.0,
                               zorder=3 if g in station else 2))
    ax.add_patch(MPoly([P(0, 0), P(L, 0), P(L, W), P(0, W)], closed=True, fill=False, ec=DARK, lw=4, zorder=4))
    d0, d1 = plan["door"]
    ax.plot([P(d0, 0)[0], P(d1, 0)[0]], [P(0, 0)[1]] * 2, color="white", lw=6, zorder=5)

    # the coupon's stops: where the robot's hand meets each station (the outline point nearest its dock)
    docks = plan["docks"]
    s1 = nearest_on(polys(plan, "hotel"), docks["hotel"][:2])
    s2 = nearest_on(polys(plan, "evap_hardware"), docks["evaporator"][:2])
    s4 = nearest_on(polys(plan, "growth"), docks["growth"][:2])
    s5 = nearest_on(polys(plan, "atline"), docks["mechanical"][:2])
    s3 = ((s2[0] + s4[0]) / 2, (s2[1] + s4[1]) / 2)
    yc = plan.get("yc", W / 2)

    def leg(pts, color, lw, arrow_at):
        xy = [P(*q) for q in pts]
        ax.plot([q[0] for q in xy], [q[1] for q in xy], color=color, lw=lw, zorder=6, solid_capstyle="round",
                solid_joinstyle="round")
        a, b = xy[arrow_at], xy[arrow_at + 1]
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        ax.add_patch(FancyArrowPatch((m[0] - (b[0] - a[0]) * 0.01, m[1] - (b[1] - a[1]) * 0.01),
                                     (m[0] + (b[0] - a[0]) * 0.01, m[1] + (b[1] - a[1]) * 0.01),
                                     arrowstyle="-|>", mutation_scale=12 + 6 * lw, color=color, lw=0, zorder=7))

    # gray: the legs that carry a bare or a grown coupon; orange: the coated coupon in room air
    leg([s1, (s1[0], 1250), (s2[0] - 120, 1250), (s2[0] - 120, s2[1])], GRAY, 3, 1)
    leg([s4, (s4[0] + 200, yc + 250), (s5[0], yc + 250), s5], GRAY, 3, 1)
    leg([s2, s4], EMPH, 6, 0)

    r = 30
    for i, st in enumerate([s1, s2, s3, s4, s5], 1):
        cx, cy = P(*st)
        ax.add_patch(Circle((cx, cy), r, fc=EMPH if i == 3 else DARK, ec="white", lw=2.5, zorder=9))
        ax.text(cx, cy - 2, str(i), fontsize=T_TEXT, color="white", ha="center", va="center", zorder=10,
                fontweight="bold")

    # a few landmarks, named in gray at their centers
    for g, name in (("hood", "Hood"), ("gas_cabinet", "Gas")):
        pl = polys(plan, g)
        if pl:
            c = pl[0].centroid
            ax.text(*P(c.x, c.y), name, fontsize=T_TEXT, color=GRAY, ha="center", va="center", zorder=8)
    ax.text(P((d0 + d1) / 2, 0)[0], y0 - 14, "Door", fontsize=T_TEXT, color=GRAY, ha="center", va="top")

    # room size, on its edges
    ax.text(P(L * 0.4, 0)[0], y0 - 14, f"{L / 1000:.1f} m", fontsize=T_TEXT, color=GRAY, ha="center", va="top")
    ax.text(x0 - 14, P(0, W / 2)[1], f"{W / 1000:.1f} m", fontsize=T_TEXT, color=GRAY, ha="right", va="center",
            rotation=90)

    # the steps, right of the plan, matching the numbers
    xr = x0 + L * s + 50
    ytop = 790
    dy = (ytop - 140) / (len(STEPS) - 1)
    for i, (name, what) in enumerate(STEPS, 1):
        y = ytop - (i - 1) * dy
        ax.add_patch(Circle((xr + r, y), r, fc=EMPH if i == 3 else DARK, ec="white", lw=2.5, zorder=9))
        ax.text(xr + r, y - 2, str(i), fontsize=T_TEXT, color="white", ha="center", va="center", zorder=10,
                fontweight="bold")
        ax.text(xr + 2 * r + 22, y + 24, name, fontsize=T_TEXT, color=EMPH if i == 3 else "black", ha="left",
                va="center")
        ax.text(xr + 2 * r + 22, y - 34, what, fontsize=T_TEXT, color=DARK, ha="left", va="center")

    ax.text(60, 25, "RENDER", fontsize=T_TEXT, color=GRAY, va="bottom", ha="left")
    OUT.mkdir(exist_ok=True)
    p = OUT / "layout_flow.png"
    fig.savefig(p, dpi=100)
    plt.close(fig)
    print(p, f"room {L / 1000:.3f} x {W / 1000:.3f} m, scale {s:.4f} px/mm")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
