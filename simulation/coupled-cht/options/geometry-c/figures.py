#!/usr/bin/env python3
"""Figures for the geometry study, in the Doumont frame (.claude/skills/doumont-figures/SKILL.md, through
media/figures-v3/style.py): one message per figure as a full-sentence title, direct labels and no legends, gray plus
one emphasis color, 1920 x 1080 at display size (title 64 px, every other text at least 48 px), each plot paired with
a to-scale side view of the tube and furnaces it describes, and a SIMULATED tag naming the tools.

    python figures.py               # all
    python figures.py frontier gap  # some

Reads out/*_growth.csv, out/map_ttau_growth.csv, out/*_histories.json and out/downstream.json. Writes
out/figures/<name>.png and .json (sources, every number shown, the style checks).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import tube1d as T1  # noqa: E402

REPO = T1.REPO
sys.path.insert(0, str(REPO / "media" / "figures-v3"))
import style as S  # noqa: E402

S.HERE = HERE
plt = S.plt
OUT = HERE / "out"
FIG = OUT / "figures"
TAG = "SIMULATED  |  1D tube model, Cantera CRECK, PR 89's growth links"
TAG_D = "SIMULATED  |  1D tube model, Cantera CRECK, wall condensation"
QUARTZ = "#A8A8A8"
BODY = "#E4E4E4"
HEAT = "#B4B4B4"
DIR = "simulation/coupled-cht/options/geometry-c/"


def src(path, what):
    return dict(commit="file", path=DIR + path, what=what)


def nb(s: str) -> str:
    """Keep a number and its unit together (no break)."""
    return re.sub(r"(\d) (µm|°C|sccm|K|MPa|s|%|min|W|ppm|mm|mg|Pa)(?=\W|$)", "\\1\u00a0\\2", s)


def layout(title: str, tag: str = TAG, main=(0.13, 0.50, 0.80, 0.26), side=(0.13, 0.08, 0.80, 0.27)):
    """The plot above, the to-scale side view below it."""
    fig, ax = S.frame(nb(title), tag=tag, rect=main)
    ax2 = fig.add_axes(side) if side else None
    return fig, ax, ax2


# ------------------------------------------------------------------ the physical thing: a to-scale side view
def side_view(ax, g: dict, x0=-830.0, x1=470.0, labels=True, trace=False, emph_pre=False, hot_outlet=False,
              ylim=(-70.0, 112.0), insert=False):
    """Furnace bodies (light), heated zones (darker), the tube's wall to scale (quartz gray, bore white), the sled and
    coupon (emphasis), seen from the side; x and z in mm."""
    pre, grow = T1.furnaces(g)
    ax.set_xlim(x0, x1)
    ax.set_ylim(*ylim)
    ax.axis("off")
    if pre.get("body_b") is None or g.get("layout") == "multizone":
        bodies = [(pre["body_a"], grow["body_b"])]
    else:
        bodies = [(pre["body_a"], pre["body_b"]), (grow["body_a"], grow["body_b"])]
    for a, b in bodies:
        ax.add_patch(plt.Rectangle((a, -60), b - a, 120, color=BODY, lw=0, zorder=1))
    for f in (pre, grow):
        col = S.EMPH_LIGHT if (emph_pre and f is pre) else HEAT
        ax.add_patch(plt.Rectangle((f["a"], -60), f["b"] - f["a"], 120, color=col, lw=0, zorder=2))
    if trace and len(bodies) == 2:
        ax.add_patch(plt.Rectangle((pre["body_b"], -34), grow["body_a"] - pre["body_b"], 68, color=S.EMPH_LIGHT,
                                   lw=0, zorder=2))
    if hot_outlet:
        ax.add_patch(plt.Rectangle((grow["body_b"], -34), T1.X_OUT - grow["body_b"], 68, color=S.EMPH_LIGHT, lw=0,
                                   zorder=2))
    xs = np.arange(-800.0, T1.X_OUT + 0.1, 2.5)
    Ro, Ri, _, _ = T1.bores(g, xs)
    Ro, Ri = Ro * 1e3, Ri * 1e3
    if insert:
        # the narrow section drawn as what it would be: an insert (emphasis) inside today's 2 in. tube
        narrow = Ro < 24.0
        ax.fill_between(xs, -25.0, 25.0, color=QUARTZ, lw=0, zorder=3)
        ax.fill_between(xs, -22.0, 22.0, color="white", lw=0, zorder=4)
        ax.fill_between(xs, -Ro, Ro, where=narrow, color=S.EMPH, lw=0, zorder=5)
    else:
        ax.fill_between(xs, -Ro, Ro, color=QUARTZ, lw=0, zorder=3)
        ax.fill_between(xs, -Ri, Ri, color="white", lw=0, zorder=4)
    # the KF50 coupling and tee past the tube's end
    ax.add_patch(plt.Rectangle((T1.X_OUT, -33), 150, 66, color=QUARTZ, lw=0, zorder=3))
    ax.add_patch(plt.Rectangle((T1.X_OUT, -24), 150, 48, color="white", lw=0, zorder=4))
    # the sled with the coupon at the growth zone's center
    ax.add_patch(plt.Rectangle((-60, -19), 120, 4, color=QUARTZ, lw=0, zorder=5))
    ax.add_patch(plt.Rectangle((-8, -15), 16, 3, color=S.EMPH, lw=0, zorder=6))
    if labels:
        if len(bodies) == 2:
            ax.text(0.5 * (pre["body_a"] + pre["body_b"]), 66, "preheat furnace", ha="center", va="bottom",
                    fontsize=S.TEXT, color=S.DARK)
            ax.text(0.5 * (grow["body_a"] + grow["body_b"]), 66, "growth furnace", ha="center", va="bottom",
                    fontsize=S.TEXT, color=S.DARK)
        else:
            ax.text(0.5 * (bodies[0][0] + bodies[0][1]), 66, "one two-zone furnace", ha="center", va="bottom",
                    fontsize=S.TEXT, color=S.DARK)
    return pre, grow


def save(fig, name, sources, numbers, notes=""):
    return S.save(fig, name, sources=sources, numbers=numbers, notes=notes, out=FIG)


# ------------------------------------------------------------------ data
def growth(name):
    d = pd.read_csv(OUT / f"{name}_growth.csv")
    d["Tp"] = pd.to_numeric(d.Tp_C, errors="coerce")
    d["shift"] = d.name.str.extract(r"_s(m50|0|p50)$")[0]
    return d


def off_height(Q=1300.0):
    d = growth("preheat")
    return float(d[(d.group == "off") & (d.Q_sccm == Q)].H_term_M2_p50.iloc[0])


# ------------------------------------------------------------------ 1. equal acetylene, less benzene
def fig_frontier():
    d = growth("preheat")
    Q, L = 1300.0, 100.0
    fig, ax = S.frame(nb("At equal acetylene, a 10 mm preheat tube makes 5 times less benzene than a 2 in. one"),
                      tag=TAG, rect=(0.17, 0.22, 0.50, 0.52))
    nums = {}
    for b, lab, col, tmax in (("D50", "2 in. tube", S.GRAY, 900.0), ("D10", "10 mm tube", S.EMPH, 1000.0)):
        q = d[(d.group == b) & (d.g_pre_heated == L) & (d.Q_sccm == Q) & (d.Tp <= tmax)].sort_values("Tp")
        ax.plot(q.x_C2H2_ppm, q.x_C6H6_ppm, color=col, lw=S.LW, marker="o", ms=11, zorder=3)
        r = q.iloc[-1]
        S.end_label(ax, r.x_C2H2_ppm, r.x_C6H6_ppm, lab, color=S.DARK if b == "D50" else S.EMPH)
        nums[b] = dict(Tp_C=q.Tp.tolist(), C2H2_ppm=q.x_C2H2_ppm.round(0).tolist(),
                       C6H6_ppm=q.x_C6H6_ppm.round(0).tolist())
    e = pd.read_csv(OUT / "preheat_equal_acetylene.csv")
    e = e[(e.Q_sccm == Q) & (e.L_mm == L) & (e.C2H2_ppm == 1000)].set_index("bore")
    b50, b10 = float(e.loc["D50", "C6H6_ppm"]), float(e.loc["D10", "C6H6_ppm"])
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(350, 14000)
    ax.set_ylim(15, 1.5e5)
    # the equal-acetylene line stops above the note at the bottom
    ax.plot([1000.0, 1000.0], [60.0, 1.5e5], color=S.DARK, lw=S.LW_REF, ls=(0, (6, 4)), zorder=1)
    ax.plot([1000, 1000], [b10, b50], "o", color=S.INK, ms=16, zorder=4)
    ax.text(900, b50, f"{b50:,.0f} ppm", ha="right", va="center", fontsize=S.TEXT, color=S.DARK)
    ax.text(1100, b10 * 0.85, f"{b10:,.0f} ppm", ha="left", va="top", fontsize=S.TEXT, color=S.EMPH)
    ax.set_xticks([500, 1000, 3000, 10000])
    ax.set_xticklabels(["500", "1,000", "3,000", "10,000"])
    ax.set_yticks([100, 1000, 10000, 100000])
    ax.set_yticklabels(["100", "1,000", "10,000", "100,000"])
    ax.minorticks_off()
    ax.set_xlabel("Acetylene at the catalyst, ppm", fontsize=S.TEXT, color=S.DARK)
    ax.set_ylabel("Benzene, ppm", fontsize=S.TEXT, color=S.DARK)
    nums.update(at_1000ppm_C2H2={k: dict(Tp_C=round(float(v.Tp_C), 0), C6H6_ppm=round(float(v.C6H6_ppm), 0),
                                         CH4_ppm=round(float(v.CH4_ppm), 0)) for k, v in e.iterrows()},
                ratio=round(b50 / b10, 2), heated_mm=L, Q_sccm=Q)
    # the physical thing: the two preheat tubes' cross-sections to scale
    ax2 = fig.add_axes((0.80, 0.22, 0.17, 0.52))
    ax2.set_xlim(-45, 45)
    ax2.set_ylim(-150, 60)
    ax2.set_aspect("equal")
    ax2.axis("off")
    for cy, od, id_, col, lab in ((20, 50, 44, QUARTZ, "2 in."), (-70, 10, 8, S.EMPH, "10 mm")):
        ax2.add_patch(plt.Circle((0, cy), od / 2, color=col, lw=0))
        ax2.add_patch(plt.Circle((0, cy), id_ / 2, color="white", lw=0))
        ax2.text(0, cy - od / 2 - 8, lab, ha="center", va="top", fontsize=S.TEXT,
                 color=S.DARK if col == QUARTZ else S.EMPH)
    ax.text(13000, 22, nb("both heated 100 mm, 1,300 sccm"), fontsize=S.TEXT, color=S.GRAY, ha="right",
            va="bottom")
    save(fig, "geomc_frontier", [src("out/preheat_growth.csv", "preheat sweep, gas at the catalyst (CRECK)"),
                                  src("out/preheat_equal_acetylene.csv", "log-log interpolation at 1,000 ppm C2H2")],
         nums)
    return nums["ratio"]


# ------------------------------------------------------------------ 2. height against set point, by bore
def fig_height():
    d = growth("preheat")
    Q, L = 1300.0, 100.0
    off = off_height(Q)
    fig, ax, ax2 = layout("No preheat tube grows taller forests than no preheat; a narrow one fails hotter")
    nums = dict(preheat_off_um=round(off, 0), heated_mm=L, Q_sccm=Q)
    for b, lab, col in (("D50", "2 in. tube", S.GRAY), ("D10", "10 mm tube", S.EMPH)):
        q = d[(d.group == b) & (d.g_pre_heated == L) & (d.Q_sccm == Q)].sort_values("Tp")
        ax.plot(q.Tp, q.H_term_M2_p50, color=col, lw=S.LW, zorder=3)
        w = q[q.in_window.astype(bool)]
        ax.plot(w.Tp, w.H_term_M2_p50, "o", color=col, ms=14, zorder=4)
        nums[b] = dict(Tp_C=q.Tp.tolist(), height_um=q.H_term_M2_p50.round(0).tolist(),
                       hottest_in_window_C=float(w.Tp.max()))
    ax.set_xlim(640, 1010)
    ax.set_ylim(0, 420)
    ax.set_yticks([0, 200, 400])
    ax.set_yticklabels(["0", "200", "400 µm"])
    ax.set_xticks([650, 750, 850, 950])
    ax.set_xticklabels(["650", "750", "850", "950 °C"])
    S.ref_line(ax, off, nb(f"no preheat: {off:.0f} µm"), axis="y", label_pos="end", va="bottom")
    ax.text(790, 120, "2 in.", fontsize=S.TEXT, color=S.DARK, ha="right")
    ax.text(962, 150, "10 mm", fontsize=S.TEXT, color=S.EMPH, ha="right", va="bottom")
    ax.text(652, 40, "dots: inside PR 89's limits", fontsize=S.TEXT, color=S.GRAY, ha="left")
    side_view(ax2, T1.geometry(pre_od=10.0, pre_id=8.0, pre_heated=100.0), emph_pre=True)
    save(fig, "geomc_height", [src("out/preheat_growth.csv", "species link, 400 draws, median")], nums)


# ------------------------------------------------------------------ 3. how hot against how long
def fig_map():
    m = pd.read_csv(OUT / "map_ttau_growth.csv")
    d = growth("preheat")
    off = off_height(1300.0)
    taus = np.sort(m.tau_pre_s.unique())
    Ts = np.sort(m.Tp_C.unique())
    Z = m.pivot_table(index="Tp_C", columns="tau_pre_s", values="H_term_M2_p50").loc[Ts, taus].values / off
    fig, ax = S.frame(nb("Each 50 K hotter costs the same height in a third of the time"), tag=TAG,
                      rect=(0.13, 0.20, 0.55, 0.60))
    ax.contourf(taus, Ts, Z, levels=[0, 0.5, 0.8, 0.95, 5.0], colors=["#6E6E6E", S.GRAY, S.LIGHT, "white"])
    ax.contour(taus, Ts, Z, levels=[0.95], colors=[S.EMPH], linewidths=S.LW)
    ax.set_xscale("log")
    ax.set_xlim(taus.min(), taus.max())
    ax.set_ylim(Ts.min(), Ts.max())
    ax.set_xticks([0.01, 0.1, 1, 10])
    ax.set_xticklabels(["0.01", "0.1", "1", "10 s"])
    ax.set_yticks([700, 800, 900, 1000])
    ax.minorticks_off()
    ax.set_ylabel("Preheat gas, °C", fontsize=S.TEXT, color=S.DARK)
    ax.set_xlabel("Time at that temperature", fontsize=S.TEXT, color=S.DARK)
    # real preheats, placed by their Arrhenius-equivalent time at the set point
    nums = dict(off_um=round(off, 0))
    for b, L, tps, col, lab in (("D50", 200.0, (700.0, 750.0), S.INK, "2 in., 200 mm"),
                                ("D10", 100.0, (850.0, 900.0), S.EMPH, "10 mm, 100 mm")):
        q = d[(d.group == b) & (d.g_pre_heated == L) & (d.Q_sccm == 1300.0) & d.Tp.isin(tps)].sort_values("Tp")
        ax.plot(q.preheat_tau_eq_at_setpoint_s, q.Tp, "o", color=col, ms=18, mec="white", mew=2, zorder=5)
        nums[lab] = dict(tau_eq_s=q.preheat_tau_eq_at_setpoint_s.round(3).tolist(), Tp_C=q.Tp.tolist(),
                         height_ratio=(q.H_term_M2_p50 / off).round(2).tolist())
    ax.text(2.0, 765, "today", fontsize=S.TEXT, color=S.INK, ha="right", va="bottom")
    ax.text(0.042, 915, "10 mm", fontsize=S.TEXT, color=S.EMPH, ha="left", va="bottom")
    # the key, as labeled swatches on the right (no legend box)
    ax3 = fig.add_axes((0.72, 0.20, 0.26, 0.60))
    ax3.axis("off")
    ax3.set_xlim(0, 1)
    ax3.set_ylim(0, 1)
    ax3.text(0.0, 0.97, "height, against", fontsize=S.TEXT, color=S.DARK, va="top")
    ax3.text(0.0, 0.87, "no preheat", fontsize=S.TEXT, color=S.DARK, va="top")
    for y, txt, col in ((0.64, "95 % or more", "white"), (0.48, "80 to 95 %", S.LIGHT), (0.32, "50 to 80 %", S.GRAY),
                        (0.16, "under 50 %", "#6E6E6E")):
        ax3.add_patch(plt.Rectangle((0.0, y - 0.05), 0.14, 0.10, facecolor=col, edgecolor=S.GRAY, lw=2))
        ax3.text(0.2, y, nb(txt), fontsize=S.TEXT, color=S.DARK, va="center")
    edge = {}
    for j, t in enumerate(taus):
        ok = Ts[Z[:, j] >= 0.95]
        edge[f"{t:.4g}"] = float(ok.max()) if len(ok) else None
    nums["hottest_within_95pct_by_time_s"] = edge
    save(fig, "geomc_map", [src("out/map_ttau_growth.csv", "ideal preheat, then today's tube from x = -260 mm"),
                            src("out/preheat_growth.csv", "the real preheats' equivalent times")], nums)
    return edge


# ------------------------------------------------------------------ 4. the gap: gas temperature history
def fig_gap_history():
    h = json.loads((OUT / "gap_histories.json").read_text())
    g = growth("gap")
    cases = [("today", "today", S.GRAY), ("multizone", "one furnace", S.EMPH)]
    fig, ax, _ = layout("In one two-zone furnace the gas never cools, and the height falls from 295 to 42 µm",
                        main=(0.13, 0.52, 0.80, 0.24), side=None)
    nums = {}
    for lay, lab, col in cases:
        name = f"gap_{lay}_D10L100_T900_Q1300_s0"
        r = h[name]
        x = np.asarray(r["x_mm"])
        t = np.asarray(r["gas_C"])
        m = (x > -830) & (x <= 0)
        ax.plot(x[m], t[m], color=col, lw=S.LW, zorder=3 if col == S.EMPH else 2)
        row = g[g.name == name].iloc[0]
        nums[lab] = dict(height_um=round(float(row.H_term_M2_p50), 0),
                         t_above_700C_s=round(float(row.time_above_700C_before_coupon_s), 2),
                         gap_min_C=round(float(row.gas_C_gap_min), 0))
    ax.set_xlim(-830, 470)
    ax.set_ylim(0, 1000)
    ax.set_yticks([0, 500, 1000])
    ax.set_yticklabels(["0", "500", "1,000 °C"])
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    ax.text(-120, nums["today"]["gap_min_C"] - 40, nb(f"today: {nums['today']['height_um']:.0f} µm"), ha="left",
            va="top", fontsize=S.TEXT, color=S.DARK)
    ax.text(-90, 900, nb(f"one furnace: {nums['one furnace']['height_um']:.0f} µm"), ha="center", va="bottom",
            fontsize=S.TEXT, color=S.EMPH)
    ax.text(20, 760, "coupon", ha="left", va="center", fontsize=S.TEXT, color=S.DARK)
    ax.text(-820, 820, "10 mm preheat", ha="left", va="center", fontsize=S.TEXT, color=S.GRAY)
    ax.text(-820, 600, nb("at 900 °C"), ha="left", va="center", fontsize=S.TEXT, color=S.GRAY)
    # the two layouts, to scale and aligned with the plot
    a1 = fig.add_axes((0.13, 0.27, 0.80, 0.13))
    side_view(a1, T1.geometry(pre_od=10.0, pre_id=8.0, pre_heated=100.0))
    a2 = fig.add_axes((0.13, 0.08, 0.80, 0.13))
    side_view(a2, T1.geometry(pre_od=10.0, pre_id=8.0, pre_heated=100.0, layout="multizone", transition=40.0),
              emph_pre=True)
    save(fig, "geomc_gap_history", [src("out/gap_histories.json", "gas temperature along the tube"),
                                    src("out/gap_growth.csv", "species link, median")], nums)
    return nums


# ------------------------------------------------------------------ 5. the gap: predicted height by arrangement
def fig_gap_height():
    d = growth("gap")
    Q = 1300.0
    lays = [("today", "today, 280 mm gap"), ("butted", "bodies butted"), ("short", "60 mm vestibules"),
            ("narrowto220", "10 mm through the gap"), ("traced450", "gap at 450 °C"),
            ("multizone", "one two-zone furnace"), ("off", "preheat off")]
    fig, axl = S.frame(nb("Closing or heating the gap lowers the height; today's 280 mm gap costs nothing"),
                       tag=TAG, rect=(0.33, 0.20, 0.28, 0.50))
    axr = fig.add_axes((0.675, 0.20, 0.26, 0.50))
    S.style_axes(axr)
    off = float(d[(d.group == "off") & (d.Q_sccm == Q) & (d["shift"] == "0")].H_term_M2_p50.iloc[0])
    nums = dict(preheat_off_um=round(off, 0))
    for ax, (pre, tp, head) in zip((axl, axr), (("D50", 700.0, "2 in. tube at 700 °C"),
                                                 ("D10L100", 900.0, "10 mm tube at 900 °C"))):
        for i, (lay, lname) in enumerate(lays):
            if lay == "off":
                q = d[(d.group == "off") & (d.Q_sccm == Q)]
            else:
                q = d[(d.group == lay) & d.name.str.contains(f"_{pre}_T{tp:.0f}_Q{Q:.0f}_")]
            if not len(q):
                continue
            mid = float(q[q["shift"] == "0"].H_term_M2_p50.iloc[0])
            lo, hi = float(q.H_term_M2_p50.min()), float(q.H_term_M2_p50.max())
            emph = lay == "today"
            ax.plot([lo, hi], [i, i], color=S.EMPH_LIGHT if emph else S.LIGHT, lw=16, solid_capstyle="butt",
                    zorder=2)
            ax.plot([mid], [i], "o", color=S.EMPH if emph else S.DARK, ms=20, zorder=3)
            nums[f"{head} | {lname}"] = dict(height_um=round(mid, 0), profile_low=round(lo, 0),
                                             profile_high=round(hi, 0))
        ax.axvline(off, color=S.DARK, lw=S.LW_REF, ls=(0, (6, 4)), zorder=1)
        ax.set_ylim(len(lays) - 0.5, -0.5)
        ax.set_xlim(0, 420)
        ax.set_xticks([0, 200, 400])
        ax.set_xticklabels(["0", "200", "400 µm"])
        ax.text(0, -0.75, nb(head), fontsize=S.TEXT, color=S.DARK, ha="left", va="bottom")
        ax.tick_params(axis="y", length=0)
    axl.set_yticks(range(len(lays)))
    axl.set_yticklabels([nb(lab) for _, lab in lays])
    axr.set_yticks([])
    axr.spines["left"].set_visible(False)
    save(fig, "geomc_gap_height", [src("out/gap_growth.csv", "species link, median; bar: each furnace's flat zone "
                                                           "50 mm shorter or longer")], nums)
    return nums


# ------------------------------------------------------------------ 6. the operating window, moved
def fig_window():
    W = pd.read_csv(OUT / "window_table.csv")
    Q = 1500.0
    fig, ax, ax2 = layout("A 10 mm quartz insert would raise the window's preheat limit by 100 to 150 K",
                          main=(0.13, 0.50, 0.62, 0.25))
    nums = dict(Q_sccm=Q)
    Tfs = [float(t) for t in sorted(W.Tf_C.unique())]
    for g, lab, col in (("D50L200", "2 in. (today)", S.GRAY), ("D10L200", "10 mm insert", S.EMPH)):
        q = W[(W.geometry == g) & (W.Q_sccm == Q)].set_index("Tf_C").loc[Tfs]
        ax.plot(Tfs, q.hottest_M2, color=col, lw=S.LW, marker="o", ms=14, zorder=3)
        if "hottest_M2_profile_low" in q:
            b = q.dropna(subset=["hottest_M2_profile_low"])
            ax.vlines(b.index, b.hottest_M2_profile_low, b.hottest_M2_profile_high,
                      color=S.EMPH_LIGHT if col == S.EMPH else S.LIGHT, lw=16, zorder=2)
            nums[lab + " profile bracket"] = {f"{float(t):.0f}": [float(lo), float(hi)] for t, lo, hi in
                                              zip(b.index, b.hottest_M2_profile_low, b.hottest_M2_profile_high)}
        S.end_label(ax, Tfs[-1], float(q.hottest_M2.iloc[-1]), lab, color=S.DARK if col == S.GRAY else S.EMPH)
        nums[lab] = dict(growth_C=Tfs, hottest_preheat_in_window_C=[float(v) for v in q.hottest_M2])
    ax.set_xlim(690, 810)
    ax.set_ylim(600, 1000)
    ax.set_xticks([700, 725, 750, 775, 800])
    ax.set_xticklabels(["700", "725", "750", "775", "800 °C"])
    ax.set_yticks([600, 800, 1000])
    ax.set_yticklabels(["600", "800", "1,000 °C"])
    ax.text(0.0, 1.04, "hottest preheat inside PR 89's limits, 1,500 sccm", transform=ax.transAxes, ha="left",
            va="bottom", fontsize=S.TEXT, color=S.GRAY)
    ax.text(0.5, -0.34, "growth furnace set point", transform=ax.transAxes, ha="center", va="top",
            fontsize=S.TEXT, color=S.GRAY)
    side_view(ax2, T1.geometry(pre_od=10.0, pre_id=8.0, pre_heated=200.0), insert=True)
    save(fig, "geomc_window", [src("out/window_table.csv", "PR 89's limits on the species link; bars: flat zones "
                                                           "50 mm shorter or longer")], nums)
    return nums


# ------------------------------------------------------------------ 7. downstream: where the tar lands
OUTLET_CASE = "2 in. preheat, 200 mm, 700 C (the window's edge)"


def exhaust_parts(ax, y_label=-50.0):
    """The parts past the tube's end, drawn straight (the exhaust branch leaves the tee sideways), named below."""
    for a, b, ro, ri in ((590.0, 720.0, 21.0, 17.4), (720.0, 1330.0, 16.0, 12.7)):
        ax.add_patch(plt.Rectangle((a, -ro), b - a, 2 * ro, color=QUARTZ, lw=0, zorder=3))
        ax.add_patch(plt.Rectangle((a, -ri), b - a, 2 * ri, color="white", lw=0, zorder=4))
    for xc, lab in ((330.0, "outlet end"), (515.0, "tee"), (655.0, "cross"), (1000.0, "bellows")):
        ax.text(xc, y_label, lab, ha="center", va="top", fontsize=S.TEXT, color=S.DARK)


def fig_outlet():
    D = json.loads((OUT / "downstream.json").read_text())
    c = D["cases"][OUTLET_CASE]
    v = c["variants"]["as drawn (no heating, no trap)"]
    burn = D["meta"]["burnout"]
    reach = float(burn["wall_above_400C_to_x_mm"])
    fig, ax, ax2 = layout("Tar condenses past the growth furnace, where the 800 °C burn-out never reaches",
                          tag=TAG_D)
    nums = dict(case=OUTLET_CASE, burnout_wall_above_400C_to_x_mm=reach)
    for sp, lab, col, lx in (("tar as pyrene", "heavy tar", S.EMPH, None), ("naphthalene", "light tar", S.GRAY, None)):
        e = v["species"][sp]["creck"]
        pr = e["deposit_profile"]
        m = np.asarray(pr["mg_per_run_per_bin"])
        xb = pr["x_from_mm"] + pr["bin_mm"] * (np.arange(len(m)) + 0.5)
        # mg a run per cm of path (the bins are 10 mm)
        ax.plot(np.concatenate([[-200.0], xb]), np.concatenate([[0.0], m]), color=col, lw=S.LW,
                drawstyle="steps-mid")
        k = int(np.argmax(m))
        ax.text(xb[k] + 30, m[k], lab, color=S.DARK if col == S.GRAY else S.EMPH, fontsize=S.TEXT, va="center")
        nums[lab] = dict(peak_mg_per_cm_per_run=round(float(m[k]), 3), peak_x_mm=float(xb[k]),
                         mg_per_run_to_x590=round(float(m[xb <= 590].sum()), 2),
                         mg_per_run_entering=round(e["mg_per_run_entering"], 2), dew_C=round(e["dew_point_C"], 1))
    ax.axvline(reach, color=S.DARK, lw=S.LW_REF, ls=(0, (6, 4)), zorder=1)
    ax.text(reach - 14, 0.62, "burn-out" + chr(10) + "above 400\u00a0°C", ha="right", va="center",
            fontsize=S.TEXT, color=S.DARK)
    ax.set_xlim(-200, 1300)
    ax.set_ylim(0, 0.85)
    ax.set_xticks([0, 400, 800, 1200])
    ax.set_xticklabels(["0", "400", "800", "1,200 mm"])
    ax.set_yticks([0, 0.4, 0.8])
    ax.set_yticklabels(["0", "0.4", "0.8 mg"])
    ax.text(0.0, 1.06, "tar on the wall per cm of path, one 10\u00a0min run", transform=ax.transAxes, ha="left",
            va="bottom", fontsize=S.TEXT, color=S.GRAY)
    side_view(ax2, T1.geometry(), x0=-200, x1=1300, labels=False, ylim=(-95, 70))
    exhaust_parts(ax2)
    ax2.text(10.0, 64.0, "growth furnace", ha="center", va="bottom", fontsize=S.TEXT, color=S.DARK)
    save(fig, "geomc_outlet", [src("out/downstream.json", "wall condensation of CRECK's lumped tar (2 in. preheat at "
                                                          "700 C, 1,300 sccm, the window's edge); burn-out wall at "
                                                          "800 C in air")],
         nums, notes="x runs along the gas path; past the tee the exhaust branch is drawn straight. Heavy tar: CRECK's "
                     "lump with pyrene's vapor pressure; light: with naphthalene's.")
    return nums


def fig_outlet_options():
    D = json.loads((OUT / "downstream.json").read_text())
    c = D["cases"][OUTLET_CASE]["variants"]
    opts = [("as drawn (no heating, no trap)", "as drawn"),
            ("outlet end and tee held at 150 C", "outlet at 150 °C"),
            ("outlet at 150 C, then a 10 C water-cooled trap", "and a 10 °C trap")]
    fig, ax = S.frame(nb("A 150 °C outlet and a 10 °C trap move the tar off the sled's path into one part"),
                      tag=TAG_D, rect=(0.30, 0.16, 0.56, 0.58))
    nums = dict(case=OUTLET_CASE)
    groups = [("sled's path", S.DARK, "white"), ("exhaust parts", S.LIGHT, S.DARK), ("trap", S.EMPH, "white"),
              ("leaves as vapor", "white", S.GRAY)]
    named = set()
    h = 0.62
    yt = []
    for i, (key, lab) in enumerate(opts):
        y0 = 2.0 * i
        yt.append(y0 + 0.37)
        for j, (sp, bound) in enumerate((("tar as pyrene", "heavy"), ("naphthalene", "light"))):
            y = y0 + 0.74 * j
            e = c[key]["species"][sp]["creck"]
            dep = e["mg_per_run_deposited"]
            parts = {"sled's path": dep.get("quartz tube", 0.0) + dep.get("KF50 coupling and tee", 0.0),
                     "exhaust parts": sum(v for k, v in dep.items() if k in ("KF40 cross and reducer", "KF25 bellows",
                                                                              "line to the bubbler (assumed)")),
                     "trap": sum(v for k, v in dep.items() if k.startswith("trap")),
                     "leaves as vapor": e["mg_per_run_passing"]}
            left = 0.0
            for k, col, tcol in groups:
                w = parts[k]
                if w <= 0.005:
                    continue
                ax.barh(y, w, left=left, color=col, height=h, edgecolor=S.GRAY if k == "leaves as vapor" else col,
                        lw=2)
                if k not in named and w > 4.0:
                    ax.text(left + 0.2, y, k, ha="left", va="center", fontsize=S.TEXT, color=tcol)
                    named.add(k)
                left += w
            ax.text(left + 0.15, y, bound, ha="left", va="center", fontsize=S.TEXT, color=S.GRAY)
            nums[f"{lab}, {bound} tar"] = {k: round(v, 2) for k, v in parts.items()}
    ax.set_yticks(yt)
    ax.set_yticklabels([nb(lab) for _, lab in opts])
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.invert_yaxis()
    ax.set_xlim(0, 10)
    ax.set_xticks([0, 5, 10])
    ax.set_xticklabels(["0", "5", "10 mg"])
    ax.text(0.0, 1.03, nb("one 10 min run's tar, 2 in. preheat at 700 °C"),
            transform=ax.transAxes, ha="left", va="bottom", fontsize=S.TEXT, color=S.GRAY)
    save(fig, "geomc_outlet_options", [src("out/downstream.json", "CRECK's lumped tar with pyrene's (heavy) and "
                                                                  "naphthalene's (light) vapor pressure, 1,300 sccm")],
         nums, notes="Sled's path: the tube's outlet end and the KF50 tee. Exhaust parts: the KF40 cross, the KF25 "
                     "bellows and 2 m of line (assumed), all at 25 C. Trap: a 10 C water-cooled coil after the tee.")
    return nums


FIGS = dict(frontier=fig_frontier, height=fig_height, map=fig_map, gap_history=fig_gap_history,
            gap=fig_gap_height, window=fig_window, outlet=fig_outlet, outlet_options=fig_outlet_options)

if __name__ == "__main__":
    which = sys.argv[1:] or list(FIGS)
    for w in which:
        print(w, FIGS[w]())
