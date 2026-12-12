"""Before/after floor plan of the robot cell, 1920 x 1080 (doumont-figures skill: one message as the title, direct labels,
one emphasis color, text at 48 px or more, the RENDER tag).

    python design/lab-layout/dump_plan.py && CNT_CELL_LAYOUT=lab python design/lab-layout/dump_plan.py
    python design/lab-layout/figures.py      # -> out/floor_area_before_after.png

The plans are the footprints ping A's routes check sees (dump_plan.py); the lab plan's binding clearances come from
layout.py (the same numbers check_layout.py checks).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, Polygon as MPoly, Rectangle  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import layout as LY  # noqa: E402

OUT = HERE / "out"
PX = 1 / 100 * 72          # points per pixel at dpi 100
T_TITLE, T_TEXT = 64 * PX, 48 * PX
EMPH, GRAY, LIGHT, DARK = "#d55e00", "#8c8c8c", "#dcdcdc", "#404040"


def draw_plan(ax, plan, x0_px, y0_px, s, lab=None):
    """Draw a plan with its south-west corner at figure pixel (x0_px, y0_px), s px per mm."""
    L, W = plan["L"], plan["W"]

    def P(x, y):
        return (x0_px + x * s, y0_px + y * s)

    for g, polys in plan["groups"].items():
        if g in ("floor", "travel_lane_tape"):
            continue
        for coords in polys:
            ax.add_patch(MPoly([P(x, y) for x, y in coords], closed=True, fc=LIGHT, ec=GRAY, lw=1.2, zorder=2))
    ax.add_patch(Rectangle(P(0, 0), L * s, W * s, fill=False, ec=DARK, lw=4, zorder=4))
    d0, d1 = plan["door"]
    ax.add_patch(Rectangle(P(d0, -60), (d1 - d0) * s, 120 * s, fc="white", ec="white", zorder=5))
    for name, (x, y, h) in plan["docks"].items():
        fp = LY.footprint(x, y, h)
        ax.add_patch(MPoly([P(px, py) for px, py in fp.exterior.coords], closed=True, fill=False, ec=EMPH, lw=2.5,
                           zorder=6))
    if lab is not None:
        pl = lab
        yc = pl.yc
        # MiR's 1,450 mm corridor along every open-floor leg (entry -> turn spots -> entry), as check_layout.py tests
        # it: the travel line, and the diagonal to the charger's docking line 400 mm south of it
        from shapely.geometry import LineString
        from shapely.ops import unary_union
        hw = LY.R["mir_corridor"] / 2
        legs = []
        for a, b, hub, poses in pl.trips:
            ea, eb = pl.entries[a][:2], pl.entries[b][:2]
            pts = [ea] + [q for q in LY.hub_points(hub) if abs(q[0] - ea[0]) + abs(q[1] - ea[1]) > 1
                          and abs(q[0] - eb[0]) + abs(q[1] - eb[1]) > 1] + [eb]
            legs += [LineString([p0, p1]).buffer(hw, cap_style=2) for p0, p1 in zip(pts[:-1], pts[1:])
                     if abs(p0[0] - p1[0]) + abs(p0[1] - p1[1]) > 1]
        corr = unary_union(legs)
        for g in getattr(corr, "geoms", [corr]):
            ax.add_patch(MPoly([P(x, y) for x, y in g.exterior.coords], closed=True, fill=False, ec=EMPH, lw=2.5,
                               ls="--", zorder=6))
        seen = []
        for a, b, hub, poses in pl.trips:
            for c in LY.pivots(poses):
                if any(abs(c[0] - q[0]) < 1 and abs(c[1] - q[1]) < 1 for q in seen):
                    continue
                seen.append(c)
                ax.add_patch(Circle(P(*c), LY.R["mir_pivot"] / 2 * s, fill=False, ec=EMPH, lw=2.0, ls=":",
                                    zorder=6))
        hz = pl.zones["hood_face"].bounds
        ax.add_patch(Rectangle(P(hz[0], hz[1]), (hz[2] - hz[0]) * s, (hz[3] - hz[1]) * s, fc=EMPH, alpha=0.18,
                               ec=EMPH, lw=2.0, zorder=3))
        return seen, hz
    return None, None


def main():
    pa = json.loads((OUT / "plan_pingA.json").read_text())
    pb = json.loads((OUT / "plan_lab.json").read_text())
    pl = LY.build()
    LY.plan_trips(pl)
    fig = plt.figure(figsize=(19.2, 10.8), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1920)
    ax.set_ylim(0, 1080)
    ax.axis("off")
    area_a, area_b = pa["L"] * pa["W"] / 1e6, pb["L"] * pb["W"] / 1e6
    cut = 100 * (1 - area_b / area_a)
    ax.text(60, 1045, f"Two benches and a hood fit the robot cell in {area_b:.1f} m²,\n"
                      f"{cut:.0f} % less floor than the {area_a:.1f} m² plan", fontsize=T_TITLE, va="top",
            ha="left", color="black", linespacing=1.15)
    s = 0.11           # px per mm, same scale for both plans
    xa, ya = 60, 250
    draw_plan(ax, pa, xa, ya, s)
    xb = xa + pa["L"] * s + 80
    pivots, hz = draw_plan(ax, pb, xb, ya, s, lab=pl)
    ax.text(xa, ya - 30, f"Before: {pa['L'] / 1000:.1f} × {pa['W'] / 1000:.1f} m\n= {area_a:.1f} m²",
            fontsize=T_TEXT, va="top", color=DARK, linespacing=1.1)
    ax.text(xb, ya - 30, f"Lab: {pb['L'] / 1000:.1f} × {pb['W'] / 1000:.2f} m\n= {area_b:.1f} m²",
            fontsize=T_TEXT, va="top", color=DARK, linespacing=1.1)
    # names of the main parts on the lab plan (direct labels, white boxes over the plan)
    F = pl.fixtures

    def ctr(name, dy=0.0):
        b = F[name].poly.bounds
        return xb + (b[0] + b[2]) / 2 * s, ya + ((b[1] + b[3]) / 2 + dy) * s

    for name, text, dy in (("hood", "Hood", 0.0), ("growth_enclosure", "Growth", 0.0), ("gas_cabinet", "Gas", 0.0),
                           ("bench_s1", "Hotel", 0.0), ("bench_s2", "At-line", 0.0)):
        x, y = ctr(name, dy)
        ax.text(x, y, text, fontsize=T_TEXT, ha="center", va="center", color=DARK, zorder=8)
    # what sets the minimum: orange callouts right of the lab plan, with leader lines
    xr = xb + pb["L"] * s + 40
    yc = pl.yc
    piv = sorted(pivots, key=lambda c: -c[0])[0]
    rows = [(ya + 330, "MiR turn\ncircle 1.8 m", (xb + (piv[0] + LY.R["mir_pivot"] / 2 * 0.71) * s,
                                                ya + (piv[1] + LY.R["mir_pivot"] / 2 * 0.71) * s)),
            (ya + 110, "MiR corridor\n1.45 m", (xb + 4600.0 * s, ya + (yc - LY.R["mir_corridor"] / 2) * s))]
    # the hood's clear zone, labeled above the plan (its leader stays outside the plan)
    ytop = ya + pb["W"] * s + 22
    ax.text(xb, ytop, "Hood face 1.0 m clear", fontsize=T_TEXT, va="bottom", ha="left", color=EMPH)
    yz = ya + (hz[1] + hz[3]) / 2 * s
    ax.plot([xb + 4, xb - 22, xb - 22, xb + 4], [ytop + 24, ytop + 24, yz, yz], color=EMPH, lw=1.5, zorder=7)
    # the robot's docks, named once on the old plan
    d = pa["docks"]["balance"]
    ax.text(xa + 3700 * s, ya + 2600 * s, "Robot docks", fontsize=T_TEXT, va="center", ha="center", color=EMPH)
    ax.plot([xa + 5250 * s, xa + (d[0] - 300) * s], [ya + 2600 * s, ya + d[1] * s], color=EMPH, lw=1.5)
    for y, text, anchor in rows:
        ax.text(xr, y, text, fontsize=T_TEXT, va="center", ha="left", color=EMPH, linespacing=1.05)
        ax.plot([xr - 8, anchor[0]], [y, anchor[1]], color=EMPH, lw=1.5, zorder=7)
    ax.text(60, 25, "RENDER", fontsize=T_TEXT, color=GRAY, va="bottom", ha="left")
    OUT.mkdir(exist_ok=True)
    p = OUT / "floor_area_before_after.png"
    fig.savefig(p, dpi=100)
    print(p, f"{area_a:.1f} -> {area_b:.1f} m2 ({cut:.0f} % less)")


if __name__ == "__main__":
    main()
