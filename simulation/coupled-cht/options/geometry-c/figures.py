#!/usr/bin/env python3
"""Figures for the geometry study, in the Doumont frame (.claude/skills/doumont-figures/SKILL.md, through
media/figures-v3/style.py): one message per figure as a full-sentence title, direct labels and no legends, gray plus
one emphasis color, 1920 x 1080 at display size (title 64 px, every other text at least 48 px), each result paired
with a to-scale side view of the tube and furnaces it describes, and a SIMULATED tag naming the tools.

    python figures.py               # all
    python figures.py frontier gap  # some

Reads out/*_growth.csv, out/map_ttau_growth.csv, out/downstream.json. Writes out/figures/<name>.png and .json
(sources, every number shown, the style checks).
"""
from __future__ import annotations

import json
import math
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
TAG = "SIMULATED  |  1D tube model, Cantera CRECK, twin growth truth"
TAG_D = "SIMULATED  |  1D tube model, Cantera CRECK and ABF"
SRC = lambda path, what: dict(commit="file", path=f"simulation/coupled-cht/options/geometry-c/{path}", what=what)  # noqa
QUARTZ = "#B0B0B0"
BODY = "#E2E2E2"
HEAT = "#9A9A9A"


def nb(s: str) -> str:
    return re.sub(r"(\d) (µm|°C|sccm|K|MPa|s|%|min|W|ppm|mm|mg)(?=\W|$)", "\\1\u00a0\\2", s)


def frame(title, **kw):
    return S.frame(nb(title), **kw)


# ------------------------------------------------------------------ the physical thing: a to-scale side view
def side_view(ax, g: dict, x0=-820.0, x1=460.0, label=True, trace=None, trap=False, hot_outlet=False,
              emph_pre=False):
    """Furnace bodies (light), heated zones (darker), the tube's bore to scale (quartz gray), the coupon (emphasis),
    seen from the side; x in mm along the tube, z in mm."""
    pre, grow = T1.furnaces(g)
    ax.set_xlim(x0, x1)
    ax.set_ylim(-75, 75)
    ax.set_aspect("auto")
    ax.axis("off")
    for f in (pre, grow):
        A = f["body_a"]
        B = f["body_b"] if f["body_b"] is not None else grow["body_b"]
        if f is grow and pre["body_b"] is None:
            continue
        if f is pre and f["body_b"] is None:
            B = grow["body_b"]
        ax.add_patch(plt.Rectangle((A, -60), B - A, 120, color=BODY, lw=0, zorder=1))
    for f in (pre, grow):
        ax.add_patch(plt.Rectangle((f["a"], -60), f["b"] - f["a"], 120, color=HEAT if not (emph_pre and f is pre)
                                   else S.EMPH_LIGHT, lw=0, zorder=2))
    if trace is not None:
        ax.add_patch(plt.Rectangle((pre["body_b"], -32), grow["body_a"] - pre["body_b"], 64, color=S.EMPH_LIGHT,
                                   lw=0, zorder=2))
    # the tube: outer wall as a band, bore white
    xs = np.arange(T1.X_IN - 0 if pre["body_a"] - 100 > T1.X_IN else pre["body_a"] - 100, T1.X_OUT + 1, 5.0)
    Ro, Ri, up, xr = T1.bores(g, xs)
    Ro, Ri = Ro * 1e3, Ri * 1e3
    ax.fill_between(xs, -Ro, Ro, color=QUARTZ, lw=0, zorder=3, step="mid")
    ax.fill_between(xs, -Ri, Ri, color="white", lw=0, zorder=4, step="mid")
    if hot_outlet:
        ax.add_patch(plt.Rectangle((220, -32), T1.X_OUT - 220, 64, color=S.EMPH_LIGHT, lw=0, zorder=2))
    # sled and coupon at the growth zone's center
    ax.add_patch(plt.Rectangle((-55, -16), 110, 3, color=QUARTZ, lw=0, zorder=5))
    ax.add_patch(plt.Rectangle((-7.5, -13), 15, 3, color=S.EMPH, lw=0, zorder=6))
    if trap:
        ax.add_patch(plt.Rectangle((T1.X_OUT + 10, -60), 18, 120, color=S.EMPH, lw=0, zorder=5))
    return dict(pre=pre, grow=grow, x_reducer=xr)


def save(fig, name, sources, numbers, notes=""):
    return S.save(fig, name, sources=sources, numbers=numbers, notes=notes, out=FIG)


# ------------------------------------------------------------------ data
def preheat():
    d = pd.read_csv(OUT / "preheat_growth.csv")
    d["Tp"] = pd.to_numeric(d.Tp_C, errors="coerce")
    return d


def gap():
    d = pd.read_csv(OUT / "gap_growth.csv")
    d["Tp"] = pd.to_numeric(d.Tp_C, errors="coerce")
    d["shift"] = d.name.str.extract(r"_s(m50|0|p50)$")[0]
    return d


# ------------------------------------------------------------------ 1. equal acetylene, less benzene
def fig_frontier():
    d = preheat()
    Q, L = 1300.0, 100.0
    fig, ax = frame("At equal acetylene, a 10 mm preheat tube makes 5 times less benzene than a 2 in. one",
                    tag=TAG, rect=(0.12, 0.36, 0.58, 0.42))
    nums = {}
    order = [("D50", "2 in. tube", S.GRAY), ("D25", "25 mm", S.LIGHT), ("D16", "16 mm", S.LIGHT),
             ("D10", "10 mm tube", S.EMPH)]
    for b, lab, col in order:
        q = d[(d.group == b) & (d.g_pre_heated == L) & (d.Q_sccm == Q)].sort_values("Tp")
        q = q[q.x_C2H2_ppm < 12000]
        ax.plot(q.x_C2H2_ppm, q.x_C6H6_ppm, color=col, lw=S.LW, marker="o", ms=12, zorder=3 if b == "D10" else 2)
        nums[b] = dict(Tp=q.Tp.tolist(), C2H2=q.x_C2H2_ppm.round(0).tolist(), C6H6=q.x_C6H6_ppm.round(0).tolist())
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(380, 12000)
    ax.set_ylim(15, 60000)
    ax.set_xticks([500, 1000, 2000, 5000, 10000])
    ax.set_xticklabels(["500", "1,000", "2,000", "5,000", "10,000"])
    ax.set_yticks([100, 1000, 10000])
    ax.set_yticklabels(["100", "1,000", "10,000"])
    ax.minorticks_off()
    ax.set_xlabel("Acetylene at the catalyst, ppm", fontsize=S.TEXT, color=S.DARK)
    ax.set_ylabel("Benzene, ppm", fontsize=S.TEXT, color=S.DARK)
    # direct labels at the line ends
    for b, lab, col in order:
        if b in ("D25", "D16"):
            continue
        q = d[(d.group == b) & (d.g_pre_heated == L) & (d.Q_sccm == Q)].sort_values("Tp")
        q = q[q.x_C2H2_ppm < 12000]
        r = q.iloc[-1]
        S.end_label(ax, r.x_C2H2_ppm, r.x_C6H6_ppm, lab, color=col if b == "D10" else S.DARK)
    e = pd.read_csv(OUT / "preheat_equal_acetylene.csv")
    e = e[(e.Q_sccm == Q) & (e.L_mm == L) & (e.C2H2_ppm == 1000)].set_index("bore")
    ratio = float(e.loc["D50", "C6H6_ppm"] / e.loc["D10", "C6H6_ppm"])
    nums["at_1000ppm_C2H2"] = e[["Tp_C", "C6H6_ppm", "CH4_ppm"]].round(1).to_dict(orient="index")
    nums["benzene_ratio_D50_over_D10_at_1000ppm"] = round(ratio, 2)
    ax.text(1000, 40, "100 mm heated, 1,300 sccm", fontsize=S.TEXT, color=S.GRAY, ha="left")
    # the physical thing: the two preheat tubes' bores to scale, on the right
    ax2 = fig.add_axes((0.74, 0.30, 0.22, 0.48))
    ax2.set_xlim(-40, 40)
    ax2.set_ylim(-95, 60)
    ax2.set_aspect("equal")
    ax2.axis("off")
    for cy, (od, id_, col, lab) in zip((25, -55), ((50, 44, QUARTZ, "2 in."), (10, 8, S.EMPH, "10 mm"))):
        ax2.add_patch(plt.Circle((0, cy), od / 2, color=QUARTZ if col == QUARTZ else S.EMPH, lw=0))
        ax2.add_patch(plt.Circle((0, cy), id_ / 2, color="white", lw=0))
    ax2.text(0, -82, "bores to scale", fontsize=S.TEXT, color=S.GRAY, ha="center", va="top")
    save(fig, "geomc_frontier", [SRC("out/preheat_growth.csv", "preheat sweep, CRECK at the catalyst"),
                                  SRC("out/preheat_equal_acetylene.csv", "log-log interpolation at fixed C2H2")],
         nums)
    return ratio


# ------------------------------------------------------------------ 2. height against set point, by bore
def fig_height():
    d = preheat()
    Q, L = 1300.0, 100.0
    off = float(d[(d.group == "off") & (d.Q_sccm == Q)].H_term_M2_p50.iloc[0])
    fig, ax = frame("No preheat tube grows taller forests than no preheat; narrow ones only fall later",
                    tag=TAG, rect=(0.14, 0.40, 0.62, 0.36))
    nums = dict(preheat_off_um=round(off, 0))
    for b, lab, col in (("D50", "2 in.", S.GRAY), ("D25", "25 mm", S.LIGHT), ("D16", "16 mm", S.LIGHT),
                        ("D10", "10 mm", S.EMPH)):
        q = d[(d.group == b) & (d.g_pre_heated == L) & (d.Q_sccm == Q)].sort_values("Tp")
        ax.plot(q.Tp, q.H_term_M2_p50, color=col, lw=S.LW, zorder=3 if b == "D10" else 2)
        if b == "D10":
            ax.fill_between(q.Tp, q.H_term_M2_p16, q.H_term_M2_p84, color=S.EMPH_LIGHT, alpha=0.5, lw=0, zorder=1)
        nums[b] = dict(Tp=q.Tp.tolist(), H_M2=q.H_term_M2_p50.round(0).tolist(),
                       in_window=q.in_window.astype(bool).tolist())
    S.ref_line(ax, off, f"preheat off: {off:.0f} µm", axis="y", label_pos="start", va="bottom")
    ax.set_xlim(640, 1010)
    ax.set_ylim(0, 470)
    ax.set_xticks([650, 750, 850, 950])
    ax.set_xlabel("Preheat set point, °C", fontsize=S.TEXT, color=S.DARK)
    ax.set_ylabel("Height, µm", fontsize=S.TEXT, color=S.DARK)
    for b, lab, x, col in (("D50", "2 in.", 752, S.DARK), ("D10", "10 mm", 952, S.EMPH)):
        q = d[(d.group == b) & (d.g_pre_heated == L) & (d.Q_sccm == Q)].set_index("Tp")
        ax.text(x + 12, float(q.loc[x - 2 if x - 2 in q.index else min(q.index, key=lambda v: abs(v - x)),
                                    "H_term_M2_p50"]) + 10, lab, color=col, fontsize=S.TEXT, ha="left", va="bottom")
    ax2 = fig.add_axes((0.04, 0.05, 0.92, 0.17))
    side_view(ax2, T1.geometry(pre_od=10.0, pre_id=8.0, pre_heated=100.0), emph_pre=True)
    save(fig, "geomc_height", [SRC("out/preheat_growth.csv", "species link, 400 draws, median and 16-84 %")], nums)


# ------------------------------------------------------------------ 3. how hot against how long
def fig_map():
    m = pd.read_csv(OUT / "map_ttau_growth.csv")
    d = preheat()
    off = float(d[(d.group == "off") & (d.Q_sccm == 1300.0)].H_term_M2_p50.iloc[0])
    taus = np.sort(m.tau_pre_s.unique())
    Ts = np.sort(m.Tp_C.unique())
    Z = m.pivot_table(index="Tp_C", columns="tau_pre_s", values="H_term_M2_p50").loc[Ts, taus].values / off
    fig, ax = frame("A preheat's tenth of a second at 775 °C costs as much height as 4 s at 700 °C",
                    tag=TAG, rect=(0.14, 0.20, 0.56, 0.56))
    cs = ax.contourf(taus, Ts, Z, levels=[0, 0.5, 0.8, 0.95, 2.0], colors=["#5A5A5A", S.GRAY, S.LIGHT, "white"])
    ax.contour(taus, Ts, Z, levels=[0.95], colors=[S.EMPH], linewidths=S.LW)
    ax.set_xscale("log")
    ax.set_xlim(taus.min(), taus.max())
    ax.set_ylim(650, 1000)
    ax.set_xticks([0.01, 0.1, 1, 10])
    ax.set_xticklabels(["0.01", "0.1", "1", "10"])
    ax.minorticks_off()
    ax.set_xlabel("Time in the preheat, s", fontsize=S.TEXT, color=S.DARK)
    ax.set_ylabel("Preheat, °C", fontsize=S.TEXT, color=S.DARK)
    ax.text(0.012, 690, "within 5 % of no preheat", fontsize=S.TEXT, color=S.EMPH, ha="left", va="center")
    ax.text(0.5, 900, "under half", fontsize=S.TEXT, color="white", ha="center", va="center")
    # contour levels, labeled on the right
    lab = {0.95: "95 %", 0.8: "80 %", 0.5: "50 %"}
    nums = dict(levels=lab, off_um=off)
    ax2 = fig.add_axes((0.74, 0.20, 0.22, 0.56))
    ax2.axis("off")
    for y, (txt, col) in zip((0.85, 0.62, 0.40, 0.17), (("95 % or more", "white"), ("80 to 95 %", S.LIGHT),
                                                        ("50 to 80 %", S.GRAY), ("under 50 %", "#5A5A5A"))):
        ax2.add_patch(plt.Rectangle((0.0, y - 0.06), 0.16, 0.12, color=col, ec=S.GRAY, lw=2,
                                    transform=ax2.transAxes))
        ax2.text(0.22, y, txt, fontsize=S.TEXT, color=S.DARK, va="center", transform=ax2.transAxes)
    ax2.text(0.0, 1.0, "of the height", fontsize=S.TEXT, color=S.GRAY, va="bottom", transform=ax2.transAxes)
    # numbers along the 95 % line
    edge = {}
    for j, t in enumerate(taus):
        col = Z[:, j]
        ok = Ts[col >= 0.95]
        edge[f"{t:.4g}"] = float(ok.max()) if len(ok) else None
    nums["hottest_within_95pct_by_tau"] = edge
    save(fig, "geomc_map", [SRC("out/map_ttau_growth.csv", "ideal preheat then today's growth side")], nums)
    return edge


# ------------------------------------------------------------------ 4. the gap: gas temperature history
def fig_gap_history():
    h = json.loads((OUT / "gap_histories.json").read_text())
    cases = [("gap_today_D50_T750_Q1300_s0", "today: 280 mm gap", S.GRAY),
             ("gap_multizone_D50_T750_Q1300_s0", "one multi-zone furnace", S.EMPH),
             ("gap_traced450_D50_T750_Q1300_s0", "gap held at 450 °C", S.LIGHT)]
    fig, ax = frame("Closing the gap keeps the gas above 700 °C for 1 s longer before the coupon",
                    tag=TAG, rect=(0.14, 0.42, 0.62, 0.34))
    nums = {}
    for name, lab, col in cases:
        r = h[name]
        x = np.asarray(r["x_mm"])
        g = np.asarray(r["gas_C"])
        m = x < 0
        ax.plot(x[m], g[m], color=col, lw=S.LW, zorder=3 if col == S.EMPH else 2)
        t = np.asarray(r["t_s"])
        dt = np.diff(np.concatenate([[0.0], t]))
        nums[lab] = dict(t_above_700_s=round(float(dt[m & (g > 700)].sum()), 2), gap_min_C=round(float(
            g[(x > -380) & (x < -100)].min()), 0))
    ax.set_xlim(-820, 0)
    ax.set_ylim(0, 820)
    ax.set_yticks([0, 250, 500, 750])
    ax.set_xlabel("Along the tube, mm (coupon at 0)", fontsize=S.TEXT, color=S.DARK)
    ax.set_ylabel("Gas, °C", fontsize=S.TEXT, color=S.DARK)
    ax.text(-300, 120, "today: 213 °C", fontsize=S.TEXT, color=S.DARK, ha="center")
    ax.text(-380, 790, "multi-zone", fontsize=S.TEXT, color=S.EMPH, ha="center", va="top")
    ax2 = fig.add_axes((0.14 - 0.62 * (820 - 820) / 1280, 0.05, 0.62 * 1280 / 820, 0.17))
    ax2.set_position((0.14, 0.06, 0.62, 0.16))
    side_view(ax2, T1.geometry(), x0=-820, x1=0)
    save(fig, "geomc_gap_history", [SRC("out/gap_histories.json", "1D gas temperature, 2 in. preheat at 750 C")],
         nums)
    return nums


# ------------------------------------------------------------------ 5. the gap: predicted height by arrangement
def fig_gap_height():
    d = gap()
    Q = 1300.0
    lays = [("today", "today's 280 mm gap"), ("butted", "bodies butted"), ("short", "120 mm gap"),
            ("traced450", "gap at 450 °C"), ("multizone", "multi-zone furnace")]
    pres = [("D50", 700.0, "2 in., 700 °C"), ("D10L100", 900.0, "10 mm, 900 °C")]
    fig, ax = frame("Closing or heating the gap lowers predicted height; today's gap does no harm",
                    tag=TAG, rect=(0.36, 0.20, 0.58, 0.56))
    nums = {}
    y = 0
    yt, yl = [], []
    for li, (lay, lname) in enumerate(lays):
        for pi, (pre, tp, plab) in enumerate(pres):
            q = d[(d.group == lay) & d.name.str.contains(f"_{pre}_T{tp:.0f}_Q{Q:.0f}_")]
            if not len(q):
                continue
            mid = q[q["shift"] == "0"].iloc[0]
            lo, hi = q.H_term_M2_p50.min(), q.H_term_M2_p50.max()
            col = S.EMPH if pre == "D10L100" else S.GRAY
            ax.plot([lo, hi], [y, y], color=S.EMPH_LIGHT if pre == "D10L100" else S.LIGHT, lw=14, solid_capstyle="butt")
            ax.plot([mid.H_term_M2_p50], [y], "o", color=col, ms=18)
            nums[f"{lay} {plab}"] = dict(H_M2=round(float(mid.H_term_M2_p50), 0), profile_lo=round(float(lo), 0),
                                         profile_hi=round(float(hi), 0), H_M1=round(float(mid.H_term_M1_p50), 0))
            y += 1
        yt.append(y - 1.5)
        yl.append(lname)
        y += 0.8
    off = float(d[(d.group == "off") & (d.Q_sccm == Q) & (d["shift"] == "0")].H_term_M2_p50.iloc[0])
    nums["preheat_off"] = round(off, 0)
    ax.set_yticks(yt)
    ax.set_yticklabels(yl)
    ax.invert_yaxis()
    ax.set_xlim(0, 420)
    ax.set_xlabel("Height, µm (bar: wall profile ±50 mm)", fontsize=S.TEXT, color=S.DARK)
    S.ref_line(ax, off, f"no preheat: {off:.0f}", axis="x", label_pos="end")
    ax.text(10, -0.9, "gray: 2 in. at 700 °C   blue: 10 mm at 900 °C", fontsize=S.TEXT, color=S.GRAY, ha="left",
            va="bottom")
    save(fig, "geomc_gap_height", [SRC("out/gap_growth.csv", "species link, median; bar over the wall profile")],
         nums)
    return nums


# ------------------------------------------------------------------ 6. downstream: where the tar lands
def fig_outlet():
    D = json.loads((OUT / "downstream.json").read_text())
    case = "2 in. preheat, 200 mm, 750 C (PR 87's setting)"
    c = D["cases"][case]
    v = c["variants"]["as drawn (no heating, no trap)"]["species"]
    prof = c["downstream_profile"]
    fig, ax = frame("Tar condenses in the tube's last 100 mm and the tee, inside the sled's path",
                    tag=TAG_D, rect=(0.12, 0.42, 0.80, 0.34))
    x = np.asarray(prof["x_mm"])
    ax.plot(x, prof["wall_C"], color=S.GRAY, lw=S.LW)
    ax.set_xlim(0, 700)
    ax.set_ylim(0, 800)
    ax.set_yticks([0, 250, 500, 750])
    ax.set_xlabel("Along the tube and exhaust, mm (coupon at 0)", fontsize=S.TEXT, color=S.DARK)
    ax.set_ylabel("Wall, °C", fontsize=S.TEXT, color=S.DARK)
    nums = {}
    for sp, lab, yy in (("naphthalene", "as naphthalene", 250), ("tar as pyrene", "as pyrene", 450)):
        e = v[sp]["creck"]
        x10, x50, x90 = e["deposit_x_mm_10_50_90"]
        ax.plot([x10, x90], [yy, yy], color=S.EMPH, lw=14, solid_capstyle="butt")
        ax.text(x90 + 12, yy, f"tar {lab}", color=S.EMPH, fontsize=S.TEXT, va="center")
        nums[sp] = dict(x10=x10, x50=x50, x90=x90, dew_C=e["dew_point_C"], mg_run=e["mg_per_run_entering"])
    ax.axvline(440, color=S.DARK, lw=S.LW_REF, ls=(0, (6, 4)))
    ax.text(445, 790, "tube ends", color=S.DARK, fontsize=S.TEXT, va="top")
    ax2 = fig.add_axes((0.12, 0.06, 0.80 * 820 / 700, 0.16))
    ax2.set_position((0.12, 0.06, 0.80, 0.16))
    side_view(ax2, T1.geometry(), x0=0, x1=700)
    save(fig, "geomc_outlet", [SRC("out/downstream.json", "wall condensation, CRECK lumped tar")], nums)
    return nums


def fig_outlet_options():
    D = json.loads((OUT / "downstream.json").read_text())
    case = "2 in. preheat, 200 mm, 750 C (PR 87's setting)"
    c = D["cases"][case]["variants"]
    labels = [("as drawn (no heating, no trap)", "as drawn"),
              ("outlet end and tee held at 150 C", "outlet at 150 °C"),
              ("outlet at 150 C, then a 10 C water-cooled trap", "150 °C, 10 °C trap")]
    fig, ax = frame("A 150 °C outlet and a 10 °C trap catch nearly all the tar in one removable part",
                    tag=TAG_D, rect=(0.30, 0.22, 0.64, 0.52))
    groups = [("quartz tube", "tube"), ("KF50 coupling and tee", "tee"), ("trap", "trap"),
              ("rest", "rest of line"), ("passing", "passes")]
    nums = {}
    for i, (key, lab) in enumerate(labels):
        e = c[key]["species"]["naphthalene"]["creck"]
        dep = e["mg_per_run_deposited"]
        parts = {"quartz tube": dep.get("quartz tube", 0.0), "KF50 coupling and tee": dep.get("KF50 coupling and tee",
                                                                                                 0.0),
                 "trap": sum(v for k, v in dep.items() if k.startswith("trap")),
                 "rest": sum(v for k, v in dep.items() if k in ("KF40 cross and reducer", "KF25 bellows",
                                                                "line to the bubbler (assumed)")),
                 "passing": e["mg_per_run_passing"]}
        left = 0.0
        for k, glab in groups:
            w = parts[k]
            col = S.EMPH if k == "trap" else (S.GRAY if k in ("quartz tube", "KF50 coupling and tee") else S.LIGHT)
            ax.barh(i, w, left=left, color=col, height=0.6)
            left += w
        nums[lab] = {k: round(v, 1) for k, v in parts.items()}
    ax.set_yticks(range(len(labels)))
    ax.set_yticklabels([lab for _, lab in labels])
    ax.invert_yaxis()
    ax.set_xlabel("Tar per 10 min run, mg", fontsize=S.TEXT, color=S.DARK)
    ax.set_xlim(0, 60)
    ax.text(2, -0.55, "dark: in the sled's path", color=S.DARK, fontsize=S.TEXT, va="bottom")
    ax.text(30, 2.45, "blue: trap", color=S.EMPH, fontsize=S.TEXT, va="top")
    save(fig, "geomc_outlet_options", [SRC("out/downstream.json", "CRECK lumped tar as naphthalene, 1,300 sccm")],
         nums)
    return nums


FIGS = dict(frontier=fig_frontier, height=fig_height, map=fig_map, gap_history=fig_gap_history,
            gap=fig_gap_height, outlet=fig_outlet, outlet_options=fig_outlet_options)

if __name__ == "__main__":
    which = sys.argv[1:] or list(FIGS)
    for w in which:
        print(w, FIGS[w]())
