#!/usr/bin/env python3
"""Figures for the option C sweep, in the Doumont frame (.claude/skills/doumont-figures/SKILL.md, through
media/figures-v3/style.py): one message per figure as a full-sentence title, direct labels and no legends, gray plus
one emphasis color, 1920 x 1080 at display size (title 64 px, every other text at least 48 px), each response paired
with a close-up of the tube and coupon cut from the 3D model, and a SIMULATED tag naming the tools.

    python options/sweep-c/figures.py            # all
    python options/sweep-c/figures.py height preheat

Reads out/cases_runner_1d.csv, out/growth/*_growth.csv, out/c3d_table.csv, out/3d/ and out/viz/ (the y = 0 section
of a 3D case, cut by ../../viz/section.py). Writes out/figures/<name>.png and .json (sources, every number shown,
the style checks).
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402

sys.path.insert(0, str(C.ROOT / "viz"))
import figures as F  # noqa: E402  (viz/figures.py: style S, color map, sample_section)

S = F.S
plt = F.plt
mcolors = plt.matplotlib.colors
OUT = C.OUT / "figures"
REF = "c3_00_Tf750_Q1200_r1.4_d0.00none_w0_p750"
SRC = lambda path, what: dict(commit="file", path=f"simulation/coupled-cht/options/sweep-c/{path}", what=what)  # noqa
TAG_G = "SIMULATED  |  OpenFOAM v2412, Cantera CRECK, twin growth truth"
TAG_3 = "SIMULATED  |  OpenFOAM v2412 coarse mesh, CalculiX"
GRAYS = mcolors.LinearSegmentedColormap.from_list("grays", ["#FAFAFA", S.LIGHT, S.GRAY, "#3A3A3A"])
PART = "#B0B0B0"     # quartz parts in the close-up


def nb(s: str) -> str:
    """Keep each number with its unit when the title wraps (textwrap does not break at a no-break space)."""
    return re.sub(r"(\d) (µm|°C|sccm|K|MPa|s|%|min|W|ppm)(?=\W|$)", "\\1\u00a0\\2", s)


def frame(title, **kw):
    return S.frame(nb(title), **kw)


# ------------------------------------------------------------------ data
def cases() -> pd.DataFrame:
    import analysis as A
    return A.load()


def recipe(df, **kw):
    base = dict(Q_sccm=1200.0, r=1.4, dil=0.0, water_ppm=0.0, Tf_C=750.0)
    base.update({k: v for k, v in kw.items() if k not in ("Tp_C", "inert")})
    m = np.ones(len(df), bool)
    for k, v in base.items():
        m &= np.isclose(df[k], v)
    tp = kw.get("Tp_C")
    m &= df.Tp_num.isna() if tp is None else np.isclose(df.Tp_num.fillna(-1), tp)
    if "inert" in kw:
        m &= df.inert == kw["inert"]
    d = df[m]
    return d.iloc[0] if len(d) else None


# ------------------------------------------------------------------ the close-up: y = 0 section at the coupon
def closeup(ax, case=REF, xlim=(-48.0, 48.0), zlim=(-27.0, 31.0), vmin=700.0, vmax=750.0, labels=True,
            far_mm=3.0):
    """The tube, sled, carrier and coupon cut through the middle (y = 0) from a converged 3D case: gas gray by
    temperature, quartz parts flat gray, the coupon in the emphasis color. Returns the numbers shown."""
    z = np.load(C.OUT / "viz" / f"{case}_section.npz")
    sm = F.sample_section(z, h=0.2, xlim=xlim, zlim=zlim, far_mm=far_mm)
    gi, ci = sm["regs"].index("gas"), sm["regs"].index("coupon")
    gas = (sm["reg"] == gi) & ~sm["far"]
    cpn = (sm["reg"] == ci) & ~sm["far"]
    solid = ~gas & ~cpn & ~sm["far"]
    ext = (sm["xs"][0], sm["xs"][-1], sm["zs"][0], sm["zs"][-1])
    ax.imshow(np.ma.masked_where(~gas, np.clip(sm["T"], vmin, vmax)), origin="lower", extent=ext, cmap=GRAYS,
              vmin=vmin, vmax=vmax, interpolation="nearest", zorder=2)
    ax.imshow(np.ma.masked_where(~solid, np.ones(sm["T"].shape)), origin="lower", extent=ext,
              cmap=mcolors.ListedColormap([PART]), interpolation="nearest", zorder=2)
    ax.imshow(np.ma.masked_where(~cpn, np.ones(sm["T"].shape)), origin="lower", extent=ext,
              cmap=mcolors.ListedColormap([S.EMPH]), interpolation="nearest", zorder=3)
    edge = np.zeros(sm["reg"].shape, bool)
    edge[1:, :] |= sm["reg"][1:, :] != sm["reg"][:-1, :]
    edge[:, 1:] |= sm["reg"][:, 1:] != sm["reg"][:, :-1]
    edge &= ~sm["far"]
    ax.contour(sm["X"], sm["Z"], edge.astype(float), levels=[0.5], colors=[S.DARK], linewidths=1.2, zorder=3)
    ax.set_xlim(*xlim)
    ax.set_ylim(*zlim)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    js = json.loads((C.OUT / "3d" / f"{case}.json").read_text())
    tc = js["coupon_top"]["center_C"]
    tg = js["gas"]["just_above_coupon_C"] if "just_above_coupon_C" in js["gas"] else None
    if labels:
        lab = dict(fontsize=S.TEXT, zorder=6)
        ax.annotate(f"coupon {tc:.0f} °C", xy=(2.0, -5.4), xytext=(6.0, 9.0), color=S.EMPH, ha="center",
                    va="bottom", arrowprops=dict(arrowstyle="-", color=S.EMPH, lw=3), **lab)
        ax.annotate("quartz sled", xy=(-33.0, -8.6), xytext=(-24.0, -17.0), color=S.INK, ha="center", va="center",
                    arrowprops=dict(arrowstyle="-", color=S.INK, lw=2.5), **lab)
        ax.text(0.0, 27.0, "2 in. quartz tube", color=S.INK, ha="center", va="bottom", **lab)
        ax.annotate("", xy=(-30, 0.5), xytext=(-46, 0.5), arrowprops=dict(arrowstyle="-|>", color=S.INK, lw=3,
                                                                           mutation_scale=30), zorder=6)
        ax.text(-46, 3.0, "gas", color=S.INK, ha="left", va="bottom", **lab)
    return dict(case=case, coupon_center_C=tc, gas_just_above_coupon_C=tg, gas_gray_scale_C=[vmin, vmax])


def scale_bar(fig, rect, vmin, vmax, label="°C gas"):
    cax = fig.add_axes(rect)
    cb = fig.colorbar(plt.cm.ScalarMappable(norm=plt.Normalize(vmin, vmax), cmap=GRAYS), cax=cax,
                      orientation="horizontal")
    cb.set_ticks([vmin, vmax])
    cb.set_ticklabels([f"{vmin:.0f}", f"{vmax:.0f} {label}"])
    cb.ax.tick_params(labelsize=S.TEXT, colors=S.GRAY, labelcolor=S.DARK, length=0, pad=8)
    cb.outline.set_visible(False)
    return cax


# ------------------------------------------------------------------ 1: terminal height over furnace and flow
def height(df, name="sweepc_height_map"):
    d = df[df.plane == "Tf_Q_preoff"]
    piv = d.pivot_table(index="Q_sccm", columns="Tf_C", values="H_term_M2_p50")
    win = d.pivot_table(index="Q_sccm", columns="Tf_C", values="in_window")
    Qs, Ts = piv.index.values, piv.columns.values
    H = piv.values
    i, j = np.unravel_index(np.nanargmax(H), H.shape)
    a = recipe(df, Tp_C=None)
    best = d[np.isclose(d.Q_sccm, Qs[i]) & np.isclose(d.Tf_C, Ts[j])].iloc[0]
    title = (f"Without preheat, the tallest forests grow at high flow: {best.H_term_M2_p50:.0f} µm at "
             f"{Qs[i]:,.0f} sccm, {Ts[j]:.0f} °C")
    fig, ax = frame(title, tag=TAG_G, rect=(0.155, 0.20, 0.37, 0.56))
    lv = np.arange(0, np.nanmax(H) + 50, 50.0)
    X, Y = np.meshgrid(Ts, Qs)
    ax.contourf(X, Y, H, levels=lv, cmap=F.CMAP, zorder=1)
    cs = ax.contour(X, Y, H, levels=[v for v in (100, 200, 300, 400, 500) if v < np.nanmax(H)], colors=[S.INK],
                    linewidths=2.5, zorder=2)
    # labels placed by hand along a diagonal (auto placement crowds 100 and 200 µm at low flow)
    spots = {100.0: (778.0, 335.0), 200.0: (742.0, 380.0), 300.0: (735.0, 860.0), 400.0: (772.0, 1550.0)}
    lab = [v for v in cs.levels if v in spots]
    ax.clabel(cs, levels=lab, fmt=lambda v: f"{v:.0f} µm", fontsize=S.TEXT, inline=True, inline_spacing=12,
              manual=[spots[v] for v in lab])
    if np.nanmin(win.values) < 0.5 < np.nanmax(win.values):
        ax.contour(X, Y, win.values.astype(float), levels=[0.5], colors=["white"], linewidths=6,
                   linestyles=[(0, (5, 3))], zorder=3)
        ax.text(720, 1750, "within limits", fontsize=S.TEXT, color=S.INK, ha="left", va="center", zorder=6)
    ax.plot([750], [1200], "o", ms=18, mfc="white", mec=S.INK, mew=4, zorder=5)
    ax.text(745, 1200, "recipe A", fontsize=S.TEXT, color="white", ha="right", va="center", zorder=6)
    ax.set_yscale("log")
    ax.set_yticks([300, 500, 1000, 2000])
    ax.set_yticklabels(["300", "500", "1,000", "2,000"])
    ax.minorticks_off()
    ax.set_xticks([700, 750, 800])
    ax.set_xlabel("growth furnace, °C", fontsize=S.TEXT, color=S.DARK)
    ax.set_ylabel("total flow, sccm", fontsize=S.TEXT, color=S.DARK)
    ax2 = fig.add_axes((0.57, 0.27, 0.41, 0.47))
    nums = closeup(ax2)
    scale_bar(fig, (0.64, 0.19, 0.20, 0.022), 700, 750)
    nums.update(best=dict(Q=float(Qs[i]), Tf=float(Ts[j]), H_um=float(best.H_term_M2_p50),
                          H_p16=float(best.H_term_M2_p16), H_p84=float(best.H_term_M2_p84)),
                recipeA=dict(H_um=float(a.H_term_M2_p50), H_p16=float(a.H_term_M2_p16),
                             H_p84=float(a.H_term_M2_p84)),
                contours_um=[float(v) for v in cs.levels])
    S.save(fig, name, out=OUT, numbers=nums,
           notes="Median terminal height (species-matched link) over 400 draws of the twin's constants, recipe A "
                 "mixture, preheat off; white dashed line: the operating window's edge (analysis.py limits). "
                 "Close-up: y = 0 section of 3D case c3_00 (recipe A with the 750 C preheat), gas gray by "
                 "temperature.",
           sources=[SRC("out/cases_runner_1d.csv", "1D cases with the coupon surrogate"),
                    SRC("out/growth/cases_runner_1d_growth.csv", "growth predictions"),
                    SRC(f"out/viz/{REF}_section.npz", "3D section")])


# ------------------------------------------------------------------ 2: preheat, gas history and the two links
def preheat(df, name="sweepc_preheat"):
    hist = json.loads((C.OUT / "1d" / "histories.json").read_text())
    off = recipe(df, Tp_C=None)
    on = recipe(df, Tp_C=750.0)
    rows = [("off", off)] + [(f"{tp:.0f}", recipe(df, Tp_C=tp)) for tp in (400.0, 500.0, 600.0, 650.0, 700.0,
                                                                              725.0, 750.0)]
    rows = [(k, r) for k, r in rows if r is not None]
    drop = 1 - on.H_term_M2_p50 / off.H_term_M2_p50
    ratio = on.time_above_700C_before_coupon_s / off.time_above_700C_before_coupon_s
    title = (f"A 750 °C preheat holds the gas above 700 °C {ratio:.0f} times longer, cutting predicted "
             f"height {100 * drop:.0f} %")
    fig, ax = frame(title, tag=TAG_G, rect=(0.12, 0.22, 0.37, 0.48))
    for key, col, lw in (("Tf750_Q1200_r1.4_d0.00none_w0_poff", S.GRAY, S.LW * 0.7),
                         ("Tf750_Q1200_r1.4_d0.00none_w0_p750", S.EMPH, S.LW)):
        h = hist[key]
        x = np.array(h["x_mm"])
        m = x <= 5
        ax.plot(x[m], np.array(h["gas_C"])[m], color=col, lw=lw, zorder=3)
    ax.axvspan(-580, -380, color=S.FAINT, zorder=0)
    ax.axvspan(-100, 100, color=S.FAINT, zorder=0)
    ax.axhline(700, color=S.DARK, lw=S.LW_REF, ls=(0, (6, 4)), zorder=1)
    ax.text(-790, 688, "700 °C", fontsize=S.TEXT, color=S.DARK, ha="left", va="top")
    ax.text(-480, 1005, "preheater", fontsize=S.TEXT, color=S.DARK, ha="center", va="bottom")
    ax.text(10, 1005, "growth\nfurnace", fontsize=S.TEXT, color=S.DARK, ha="right", va="bottom")
    ax.text(-790, 770, f"preheat 750 °C: {on.time_above_700C_before_coupon_s:.1f} s\nabove 700 °C", fontsize=S.TEXT,
            color=S.EMPH, ha="left", va="bottom")
    ax.text(-470, 110, f"off: {off.time_above_700C_before_coupon_s:.1f} s", fontsize=S.TEXT, color=S.DARK,
            ha="left", va="bottom")
    ax.set_xlim(-800, 10)
    ax.set_ylim(0, 1000)
    ax.set_xticks([-800, -400, 0])
    ax.set_yticks([0, 250, 500, 750])
    ax.set_xlabel("mm along the tube to the coupon", fontsize=S.TEXT, color=S.DARK)
    ax.set_ylabel("gas, °C", fontsize=S.TEXT, color=S.DARK)
    # right: terminal height against the preheat set point, both links
    ax2 = fig.add_axes((0.61, 0.22, 0.24, 0.48))
    S.style_axes(ax2)
    xs = np.array([300.0 if k == "off" else float(k) for k, _ in rows])
    for m_, col, fill in (("M2", S.INK, S.LIGHT), ("M1", S.GRAY, S.FAINT)):
        lo = np.array([r[f"H_term_{m_}_p16"] for _, r in rows])
        md = np.array([r[f"H_term_{m_}_p50"] for _, r in rows])
        hi = np.array([r[f"H_term_{m_}_p84"] for _, r in rows])
        ax2.fill_between(xs, lo, hi, color=fill, alpha=0.7, lw=0, zorder=1)
        ax2.plot(xs, md, color=col, lw=S.LW * 0.8 if m_ == "M2" else S.LW * 0.6, zorder=3, marker="o", ms=10)
        ax2.plot(xs[-1:], md[-1:], "o", ms=22, color=S.EMPH, zorder=4)     # the 750 C preheat, as on the left
    ymax = 1.08 * max(max(r.H_term_M2_p84, r.H_term_M1_p84) for _, r in rows)
    ax2.set_ylim(0, ymax)
    ax2.text(xs[-1] + 18, rows[-1][1].H_term_M2_p50, "species\nlink", fontsize=S.TEXT, color=S.INK,
             ha="left", va="center")
    ax2.text(xs[-1] + 18, max(rows[-1][1].H_term_M1_p50, 0.03 * ymax), "twin's law", fontsize=S.TEXT,
             color=S.DARK, ha="left", va="bottom")          # beside its own line's end, on one line
    ax2.set_xticks([300, 500, 750])
    ax2.set_xticklabels(["off", "500", "750"])
    ax2.set_xlim(280, 760)
    ax2.set_xlabel("preheat, °C", fontsize=S.TEXT, color=S.DARK)
    ax2.set_ylabel("height, µm", fontsize=S.TEXT, color=S.DARK)
    nums = dict(time_above_700_s=dict(off=float(off.time_above_700C_before_coupon_s),
                                      on=float(on.time_above_700C_before_coupon_s)),
                H_M2={k: [float(r.H_term_M2_p16), float(r.H_term_M2_p50), float(r.H_term_M2_p84)] for k, r in rows},
                H_M1={k: [float(r.H_term_M1_p16), float(r.H_term_M1_p50), float(r.H_term_M1_p84)] for k, r in rows},
                drop_M2=float(drop), time_ratio=float(ratio))
    S.save(fig, name, out=OUT, numbers=nums,
           notes="Recipe A, 1,200 sccm, growth furnace 750 C. Height is the terminal forest height. Bands: 16 to "
                 "84 % over the twin's constants, the coupon temperature (6 K) and the hidden field. Species link: "
                 "CRECK's alkyne and tar shares matched on Meshot 2009's preheat series; twin's law: its own "
                 "first-order conversion over the computed history.",
           sources=[SRC("out/1d/histories.json", "gas along the tube"),
                    SRC("out/growth/cases_runner_1d_growth.csv", "growth predictions")])


# ------------------------------------------------------------------ 3: carbon at the catalyst
def species(df, name="sweepc_species"):
    rows = [("preheat off", recipe(df, Tp_C=None)), ("preheat 600 °C", recipe(df, Tp_C=600.0)),
            ("preheat 700 °C", recipe(df, Tp_C=700.0)), ("preheat 750 °C", recipe(df, Tp_C=750.0)),
            ("300 sccm, off", recipe(df, Q_sccm=300.0, Tp_C=None)),
            ("300 sccm, 750 °C", recipe(df, Q_sccm=300.0, Tp_C=750.0))]
    rows = [(k, r) for k, r in rows if r is not None]
    on = dict(rows)["preheat 750 °C"]
    gone = 1 - on.cshare_C2H4
    sat_share = on.cshare_saturated / gone
    c_tot = 2 * on.x_C2H4_ppm / on.cshare_C2H4          # all carbon, ppm of C atoms
    eth, meth = 2 * on.x_C2H6_ppm / c_tot / gone, on.x_CH4_ppm / c_tot / gone
    title = (f"A 750 °C preheat breaks down {100 * gone:.0f} % of the ethylene, {100 * sat_share:.0f} % of it "
             f"into alkanes")
    fig, ax = frame(title, tag="SIMULATED  |  1D tube model, Cantera 3.2 CRECK C1-C3",
                    rect=(0.24, 0.22, 0.46, 0.50))
    parts = [("ethylene", "cshare_C2H4", S.LIGHT), ("alkanes", "cshare_saturated", S.GRAY),
             ("C₂H₂ and unsaturates", "cshare_active", S.DARK), ("tar", "cshare_tar", S.EMPH)]
    for i, (lab, r) in enumerate(rows):
        x0 = 0.0
        for plab, col, color in parts:
            v = 100 * float(r[col])
            ax.barh(i, v, left=x0, color=color, height=0.62, zorder=2)
            x0 += v
        ax.text(104, i, f"{100 * r.cshare_active:.1f}", fontsize=S.TEXT, color=S.DARK, va="center", ha="left")
        ax.text(138, i, f"{100 * r.cshare_tar:.1f}", fontsize=S.TEXT, color=S.EMPH, va="center", ha="left")
    ax.text(104, -0.55, "C₂H₂ and\nunsaturates", fontsize=S.TEXT, color=S.DARK, ha="left", va="bottom")
    ax.text(138, -0.55, "tar", fontsize=S.TEXT, color=S.EMPH, ha="left", va="bottom")
    # direct labels for the two big parts, above the first bar
    x0 = 0.0
    r0 = rows[0][1]
    for plab, col, color in parts[:2]:
        v = 100 * float(r0[col])
        xc = 25.0 if plab == "ethylene" else min(x0 + v / 2, 88.0)
        ax.text(xc if plab == "ethylene" else 99.0, -0.55, plab, fontsize=S.TEXT, color=S.INK,
                ha="center" if plab == "ethylene" else "right", va="bottom")
        x0 += v
    ax.set_ylim(len(rows) - 0.5, -1.9)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([k for k, _ in rows])
    ax.set_xlim(0, 100)
    ax.set_xticks([0, 50, 100])
    ax.set_xlabel("% of the carbon at the coupon", fontsize=S.TEXT, color=S.DARK)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    nums = {k: dict(C2H4=float(r.cshare_C2H4), saturated=float(r.cshare_saturated), active=float(r.cshare_active),
                    tar=float(r.cshare_tar), C2H2_ppm=float(r.x_C2H2_ppm), C6H6_ppm=float(r.x_C6H6_ppm))
            for k, r in rows}
    S.save(fig, name, out=OUT, numbers=nums,
           notes="Carbon shares at the coupon's position from the 1D plug-flow march (each 5 mm ring a constant-"
                 "pressure reactor, CRECK C1-C3 HT, 114 species); recipe A at 1,200 sccm unless named; growth "
                 "furnace 750 C. Gray: alkanes (methane, ethane, propane, butanes; with the 750 C preheat, ethane takes "
                 f"{100 * eth:.0f} % of the converted carbon and methane {100 * meth:.0f} %); dark gray: C2H2 and the "
                 "dienes and alkynes that speed growth; blue: tar (benzene, naphthalene, cyclopentadiene and kin).",
           sources=[SRC("out/1d/runner_1d.csv", "1D cases")])


# ------------------------------------------------------------------ 4: coupon temperature across the 3D cases
LAB3 = {"c3_00": "recipe A, preheat 750", "c3_01": "700 °C", "c3_02": "800 °C", "c3_03": "300 sccm",
        "c3_04": "2,000 sccm", "c3_05": "2,000 sccm, preheat", "c3_06": "60 % Ar", "c3_07": "60 % He",
        "c3_08": "800 °C, 2,000, He", "c3_09": "700 °C, 300, Ar, preheat", "c3_10": "20 % C₂H₄",
        "c3_11": "80 % C₂H₄"}


def coupon(name="sweepc_coupon"):
    D = pd.read_csv(C.OUT / "c3d_table.csv")
    D["offset"] = D.Tf_C - D.coupon_C
    D["label"] = [LAB3.get(n[:5], n[:5]) for n in D.name]
    title = (f"In {len(D)} runs the coupon sits {D.offset.min():.0f} to {D.offset.max():.0f} K below the "
             f"furnace and stays uniform within {D.spread_K.max():.1f} K")
    fig, ax = frame(title, tag=TAG_3, rect=(0.37, 0.22, 0.28, 0.52))
    y = np.arange(len(D))
    ax.barh(y, D.offset, color=S.LIGHT, height=0.6, zorder=2)
    ax.barh(y, D.spread_K, left=D.offset - D.spread_K, color=S.EMPH, height=0.6, zorder=3)
    ax.set_yticks(y)
    ax.set_yticklabels(D.label)
    ax.invert_yaxis()
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.set_xlabel("K below the furnace", fontsize=S.TEXT, color=S.DARK)
    ax.text(D.offset.iloc[0] + 0.4, 0, "spread", fontsize=S.TEXT, color=S.EMPH, ha="left", va="center")
    ax.set_xlim(0, max(20.0, D.offset.max() + 6))
    # the coupon's top face, recipe A
    z = np.load(C.OUT / "3d" / f"{REF}_coupon.npz")
    T = z["T"] - 273.15 if np.nanmax(z["T"]) > 673 else z["T"]
    ax2 = fig.add_axes((0.72, 0.33, 0.22, 0.22 * 16 / 9))
    ct = json.loads((C.OUT / "3d" / f"{REF}.json").read_text())["coupon_top"]
    # darker is hotter, as in the close-up's gas scale
    ax2.pcolormesh(z["gx"] * 1e3, z["gy"] * 1e3, T - ct["center_C"], cmap=GRAYS, shading="auto",
                   vmin=-2.0, vmax=0.0)
    ax2.set_aspect("equal")
    ax2.set_xticks([])
    ax2.set_yticks([])
    for s in ax2.spines.values():
        s.set_visible(False)
    ax2.text(0, 8.5, "15 mm coupon", fontsize=S.TEXT, color=S.INK, ha="center", va="bottom")
    ax2.text(0, -8.5, f"center {ct['center_C']:.0f} °C", fontsize=S.TEXT, color=S.DARK, ha="center", va="top")
    ax2.text(0, -12.5, f"side edges {ct['range_K']:.1f} K cooler", fontsize=S.TEXT, color=S.EMPH, ha="center",
             va="top")
    ax2.annotate("", xy=(-8.6, 0.0), xytext=(-13.0, 0.0), annotation_clip=False,
                 arrowprops=dict(arrowstyle="-|>", color=S.INK, lw=3, mutation_scale=30))
    ax2.text(-10.8, 0.8, "gas", fontsize=S.TEXT, color=S.INK, ha="center", va="bottom")
    nums = {r.label: dict(offset_K=float(r.offset), spread_K=float(r.spread_K), coupon_C=float(r.coupon_C))
            for _, r in D.iterrows()}
    S.save(fig, name, out=OUT, numbers=nums,
           notes="Gray bar: coupon center below the growth furnace set point; blue: the spread across the 15 mm "
                 "top face. Map: recipe A's coupon (c3_00) over a 2 K span, darker is hotter (as in the close-up).",
           sources=[SRC("out/c3d_table.csv", "3D cases"), SRC(f"out/3d/{REF}_coupon.npz", "coupon map")])


# ------------------------------------------------------------------ 5: window tension and seals
def window(df, name="sweepc_window"):
    D = pd.read_csv(C.OUT / "c3d_table.csv")
    D = D[np.isfinite(D.window_tension_MPa)]
    seal = float(max(df.seal_inlet_C.max(), df.seal_outlet_C.max()))
    title = (f"The window's peak tension stays at {D.window_tension_MPa.max():.1f} MPa or less, under half of "
             f"fused quartz's 7 MPa")
    fig, ax = frame(title, tag=TAG_3, rect=(0.12, 0.22, 0.48, 0.50))
    dx = D.Tf_C - D.window_out_min_C
    ax.scatter(dx, D.window_tension_MPa, s=260, color=S.EMPH, zorder=3)
    x0, x1 = 10 * np.floor(dx.min() / 10 - 1), 10 * np.ceil(dx.max() / 10 + 1)
    ax.set_xlim(x0, x1)
    ax.axhline(7.0, color=S.INK, lw=S.LW_REF, ls=(0, (6, 4)))
    ax.axhline(3.5, color=S.DARK, lw=S.LW_REF, ls=(0, (2, 3)))
    ax.text(x0, 7.15, "fused quartz design tension, 7 MPa", fontsize=S.TEXT, color=S.INK, ha="left", va="bottom")
    ax.text(x0, 3.65, "this study's limit, half of it", fontsize=S.TEXT, color=S.DARK, ha="left", va="bottom")
    ax.set_ylim(0, 8.5)
    ax.set_yticks([0, 3.5, 7])
    ax.set_xlabel("window's coldest point, K below the furnace", fontsize=S.TEXT, color=S.DARK)
    ax.set_ylabel("peak tension, MPa", fontsize=S.TEXT, color=S.DARK)
    ax2 = fig.add_axes((0.67, 0.30, 0.30, 0.40))
    ax2.axis("off")
    for yy, txt, col in ((1.0, "KF50 O-ring seals", S.INK), (0.80, f"at most {seal:.0f} °C", S.EMPH),
                         (0.60, "FKM rated 204 °C", S.DARK), (0.40, f"in all {len(df):,} cases", S.DARK)):
        ax2.text(0.0, yy, txt, fontsize=S.TEXT, color=col, ha="left", va="top", transform=ax2.transAxes)
    nums = dict(tension_MPa={r["name"][:5]: float(r.window_tension_MPa) for _, r in D.iterrows()}, seal_max_C=seal)
    S.save(fig, name, out=OUT, numbers=nums,
           notes="CalculiX static thermal stress of the window section from each 3D case's tube temperatures; "
                 "seals: the KF50 couplings' wall temperature in the 1D model.",
           sources=[SRC("out/c3d_table.csv", "3D cases"), SRC("out/cases_runner_1d.csv", "1D cases")])


# ------------------------------------------------------------------ 6: the operating window
LIMIT_WORDS = dict(ok_tar="tar shortens\ncatalyst life", ok_crack="ethylene\nover-cracked",
                   ok_rate="rate under\n10 µm/min", ok_unif="coupon\nspread", ok_window="window\ntension",
                   ok_seal="seals")


def window_map(df, name="sweepc_operating_window"):
    planes = (("preheat off", "Tf_Q_preoff"), ("preheat 750 °C", "Tf_Q_pre750"))
    w = json.loads((C.OUT / "window.json").read_text())
    d0 = df[(df.plane == "Tf_Q_preoff") & df.in_window]
    q_lo = d0.groupby("Tf_C").Q_sccm.min()
    title = (f"Without preheat, the minimum flow rises from {q_lo.iloc[0]:,.0f} sccm at {q_lo.index[0]:.0f} °C to "
             f"{q_lo.iloc[-1]:,.0f} at {q_lo.index[-1]:.0f} °C")
    fig, ax = frame(title, tag=TAG_G, rect=(0.13, 0.22, 0.35, 0.48))
    axes = [ax, fig.add_axes((0.58, 0.22, 0.35, 0.48))]
    nums = {}
    for a_, (lab, pl) in zip(axes, planes):
        S.style_axes(a_)
        d = df[df.plane == pl]
        Qs = np.sort(d.Q_sccm.unique())
        Ts = np.sort(d.Tf_C.unique())
        grid = np.zeros((len(Qs), len(Ts)))
        first = np.empty((len(Qs), len(Ts)), dtype=object)
        for _, r in d.iterrows():
            i, j = np.searchsorted(Qs, r.Q_sccm), np.searchsorted(Ts, r.Tf_C)
            grid[i, j] = 1.0 if r.in_window else 0.0
            fails = [k for k in ("ok_crack", "ok_tar", "ok_rate", "ok_unif", "ok_window", "ok_seal") if not r[k]]
            first[i, j] = fails[0] if fails else ""
        dT = Ts[1] - Ts[0]
        a_.pcolormesh(np.r_[Ts - dT / 2, Ts[-1] + dT / 2], np.arange(len(Qs) + 1) - 0.5, grid,
                      cmap=mcolors.ListedColormap([S.FAINT, S.EMPH_LIGHT]), vmin=0, vmax=1, shading="flat")
        a_.set_yticks(range(len(Qs)))
        a_.set_yticklabels([f"{q:,.0f}" if q in (300, 1000, 2000) else "" for q in Qs])
        a_.set_xticks([700, 750, 800])
        a_.set_xlabel("growth furnace, °C", fontsize=S.TEXT, color=S.DARK)
        a_.text(750, len(Qs) - 0.3, lab, fontsize=S.TEXT, color=S.INK, ha="center", va="bottom")
        regs = {}
        for k in ("ok_crack", "ok_tar", "ok_rate", "ok_unif", "ok_window", "ok_seal"):
            m = first == k
            if m.sum() >= 2:
                ii, jj = np.nonzero(m)
                regs[k] = (int(m.sum()), float(Ts[0] + dT * jj.mean()), float(ii.mean()))
        if len(regs) == 2:
            (k1, r1), (k2, r2) = regs.items()
            if abs(r1[2] - r2[2]) < 2.6:                 # too close to label apart: one label for both
                n = r1[0] + r2[0]
                regs = {"both": (n, (r1[1] * r1[0] + r2[1] * r2[0]) / n, (r1[2] * r1[0] + r2[2] * r2[0]) / n)}
        ia = int(np.searchsorted(Qs, 1200.0))
        for k, (n, tx, qy) in regs.items():
            txt = "over-cracked\nor tar" if k == "both" else LIMIT_WORDS[k]
            tx = min(max(tx, Ts[0] + 3.2 * dT), Ts[-1] - 3.2 * dT)
            if abs(qy - ia) < 1.3 and abs(tx - 750.0) < 4 * dT:     # keep clear of recipe A's dot
                qy = ia - 1.6 if qy <= ia else ia + 1.6
            a_.text(tx, qy, txt, fontsize=S.TEXT, color=S.DARK, ha="center", va="center")
        if grid.sum() >= 3:
            # the label goes in the highest block of the window two cells tall and three wide that keeps clear of
            # recipe A's dot (2.5 cells), centered on that block
            best, key = None, None
            for i in range(len(Qs) - 1):
                for j in range(len(Ts) - 2):
                    if grid[i:i + 2, j:j + 3].min() > 0.5:
                        dd = np.hypot((Ts[j + 1] - 750.0) / dT, i + 0.5 - ia)
                        if dd >= 2.5 and (key is None or (i, dd) > key):
                            best, key = (Ts[j + 1], i + 0.5), (i, dd)
            if best is None:
                ii, jj = np.nonzero(grid > 0.5)
                best = (Ts[0] + dT * max(jj.mean(), 1.6), ii.mean())
            a_.text(best[0], best[1], "within\nlimits", fontsize=S.TEXT, color=S.EMPH, ha="center", va="center")
        a_.plot([750], [ia], "o", ms=18, mfc="white", mec=S.INK, mew=4, zorder=5)
        nums[lab] = dict(in_window=int(grid.sum()), cases=int(grid.size),
                         failing={k: int(v[0]) for k, v in regs.items()},
                         recipeA_in_window=bool(grid[ia, int(np.searchsorted(Ts, 750.0))] > 0.5))
    axes[0].text(753, int(np.searchsorted(np.sort(df[df.plane == "Tf_Q_preoff"].Q_sccm.unique()), 1200.0)) - 0.45,
                 "recipe A", fontsize=S.TEXT, color=S.INK, ha="left", va="top", zorder=6)
    axes[0].set_ylabel("total flow, sccm", fontsize=S.TEXT, color=S.DARK)
    axes[1].set_yticklabels([])
    nums["limits"] = w["limits"]
    nums["min_flow_in_window_preheat_off"] = {f"{k:.1f}": float(v) for k, v in q_lo.items()}
    S.save(fig, name, out=OUT, numbers=nums,
           notes="Limits (analysis.py): tar takes at most 20 % of catalyst life (species-matched link), at least "
                 "half the carbon still ethylene at the catalyst, median initial rate at least 10 um/min, coupon "
                 "spread at most 5 K, window tension at most 3.5 MPa, seals under 150 C. Region labels name the "
                 "first limit each failing case breaks. Recipe A mixture, dry.",
           sources=[SRC("out/window.json", "operating window"), SRC("out/cases_runner_1d.csv", "1D cases")])


# ------------------------------------------------------------------ 7: against BYU's history and the literature
def literature(df, name="sweepc_literature"):
    import growth as GR
    lit = GR.TWIN_ROOT / "twin" / "data" / "literature"
    byu = pd.read_csv(lit / "growth__byu_baseline_growth.csv", comment="#")
    byu = byu[(byu.T_C >= 740) & (byu.T_C <= 760) & byu.height_um.notna() & byu.growth_time_s.notna()]
    same = np.isclose(byu.H2_sccm, 311, atol=3) & np.isclose(byu.C2H4_sccm, 338, atol=3)
    cb = pd.read_csv(C.OUT / "cases_byu_1d.csv")
    d = cb[np.isclose(cb.Tf_C, 750) & np.isclose(cb.water_ppm, 10) & (cb.Tp_C.astype(str) == "off")]
    t = np.geomspace(0.1, 60, 90)
    r = GR.height_curves(d, d.T_coupon_C.values, t)
    hc, hb = r["cases"][0], r["byu_tube"]
    i55 = np.argmin(np.abs(t - 5.5))
    h55 = float(np.interp(5.5, t, hc[1]))
    m55 = byu[same & np.isclose(byu.growth_time_s, 330)].height_um
    title = (f"At BYU's recipe, option C should grow {h55:.0f} µm in 5.5 min; BYU measured {m55.min():.0f} to "
             f"{m55.max():.0f} µm")
    fig, ax = frame(title, tag="SIMULATED: blue, dashed  |  REAL: published heights, gray",
                    rect=(0.14, 0.21, 0.56, 0.52))
    ax.set_xscale("log")
    ax.set_yscale("log")
    # in-situ curves from the literature (cold-wall and decoupled reactors): context
    hart = pd.read_csv(lit / "growth__hart2006_insitu_kinetics.csv", comment="#")
    for _, g in hart.groupby("run_id"):
        ax.plot(g.time_min, 1e3 * g.thickness_mm, color=S.LIGHT, lw=2, zorder=1)
    me = pd.read_csv(lit / "growth__meshot2008_fig2_insitu_height.csv", comment="#")
    for _, g in me.groupby(["preheat_T_C", "substrate_T_C"]):
        ax.plot(g.time_s / 60, 1e3 * g.height_mm, color=S.LIGHT, lw=2, zorder=1)
    be = pd.read_csv(lit / "growth__bedewy2009_fig2b_insitu_height.csv", comment="#")
    for _, g in be.groupby("curve"):
        ax.plot(g.time_min, 1e3 * g.height_mm, color=S.LIGHT, lw=2, zorder=1)
    pl = pd.read_csv(lit / "growth__plata2009_preheat_kinetics.csv", comment="#")
    pl = pl[pl.height_mm > 0]
    for _, g in pl.groupby("preheater_current_A"):
        ax.plot(g.time_min, 1e3 * g.height_mm, color=S.LIGHT, lw=2, zorder=1)
    box = dict(boxstyle="square,pad=0.15", fc="white", ec="none", alpha=0.85)
    ax.text(0.125, 2900, "in-situ curves, other\nreactors (Hart, Meshot,\nBedewy, Plata)", fontsize=S.TEXT,
            color=S.GRAY, ha="left", va="top", bbox=box, zorder=6)
    # de Villoria 2009's hot-wall tube (through the Edison synthesis): 1 to 3 mm at 30 min
    ax.plot([30, 30], [1000, 3000], color=S.GRAY, lw=12, solid_capstyle="butt", zorder=2)
    ax.text(26, 2400, "de Villoria\n2009, tube", fontsize=S.TEXT, color=S.DARK, ha="right", va="center")
    # BYU's runs at 750 C
    ax.scatter(byu.growth_time_s[~same] / 60, byu.height_um[~same], s=110, color=S.GRAY, zorder=3, lw=0)
    ax.scatter(byu.growth_time_s[same] / 60, byu.height_um[same], s=260, color=S.INK, zorder=4, lw=0)
    ax.text(1.5, 200, "BYU runs,\n750 °C", fontsize=S.TEXT, color=S.INK, ha="right", va="center", bbox=box,
            zorder=6)
    # predictions
    ax.fill_between(t, hb[0], hb[2], color=S.FAINT, lw=0, zorder=2)
    ax.plot(t, hb[1], color=S.DARK, lw=S.LW * 0.6, ls=(0, (5, 3)), zorder=3)
    ax.fill_between(t, hc[0], hc[2], color=S.EMPH_LIGHT, alpha=0.6, lw=0, zorder=3)
    ax.plot(t, hc[1], color=S.EMPH, lw=S.LW, zorder=5)
    ax.text(62, hc[1][-1], "option C,\nBYU's recipe", fontsize=S.TEXT, color=S.EMPH, ha="left", va="top")
    ax.text(62, hb[1][-1], "twin, BYU's\nown tube", fontsize=S.TEXT, color=S.DARK, ha="left", va="bottom")
    ax.set_xlim(0.1, 60)
    ax.set_ylim(5, 3000)
    ax.set_xticks([0.1, 1, 10, 60])
    ax.set_xticklabels(["0.1", "1", "10", "60"])
    ax.set_yticks([10, 100, 1000])
    ax.set_yticklabels(["10", "100", "1,000"])
    ax.minorticks_off()
    ax.set_xlabel("growth time, min", fontsize=S.TEXT, color=S.DARK)
    ax.set_ylabel("forest height, µm", fontsize=S.TEXT, color=S.DARK)
    nums = dict(option_c_byu_recipe=dict(case=d.name.iloc[0], coupon_C=float(d.T_coupon_C.iloc[0]),
                                         H_5p5min=[float(np.interp(5.5, t, hc[k])) for k in range(3)],
                                         H_60min=[float(hc[k][-1]) for k in range(3)]),
                twin_byu_tube=dict(H_5p5min=[float(np.interp(5.5, t, hb[k])) for k in range(3)],
                                   H_60min=[float(hb[k][-1]) for k in range(3)]),
                byu_5p5min_um=sorted(float(v) for v in m55),
                byu_same_recipe=[dict(src=r_.source_key, t_min=float(r_.growth_time_s / 60), H_um=float(r_.height_um))
                                 for _, r_ in byu[same].iterrows()],
                de_villoria_30min_um=[1000, 3000])
    S.save(fig, name, out=OUT, numbers=nums,
           notes="Option C at BYU's recipe (311/338 sccm H2/C2H4, 649 sccm, growth furnace 750 C so the coupon is "
                 "at 738 C, preheat off, 10 ppm water), species link, 16 to 84 % band; twin: its calibrated BYU "
                 "baseline in BYU's 1 in. tube at 750 C. Dark dots: BYU runs at that recipe (Kane 2018, Sypherd "
                 "2019, Fagergren 2018, Syme 2019, Olsen 2024); gray: BYU runs at other recipes near 750 C. Gray "
                 "lines: in-situ height records from cold-wall or decoupled reactors at their own conditions. de "
                 "Villoria 2009 (DOI 10.1088/0957-4484/20/40/405611) through the Edison synthesis of 2026-12-15.",
           sources=[dict(commit="787867a", path="twin/data/literature/growth__byu_baseline_growth.csv",
                         what="BYU runs (PR 76 branch)"),
                    dict(commit="787867a", path="twin/data/literature/", what="Hart, Meshot, Bedewy, Plata"),
                    SRC("out/cases_byu_1d.csv", "option C at BYU's recipe"),
                    dict(commit="file", path="research/edison/2026-12-15-cold-vs-hot-wall/", what="de Villoria")])


# ------------------------------------------------------------------ 8: rate and soot risk over furnace and flow
def rate_tar(df, name="sweepc_rate_tar"):
    d0 = df[df.plane == "Tf_Q_preoff"]
    d1 = df[df.plane == "Tf_Q_pre750"]
    rate = d0.pivot_table(index="Q_sccm", columns="Tf_C", values="v0_M2_p50")
    tar = d1.pivot_table(index="Q_sccm", columns="Tf_C", values="cshare_tar") * 100
    tar0 = d0.pivot_table(index="Q_sccm", columns="Tf_C", values="cshare_tar") * 100
    r_lo = float(rate.loc[1200.0, 700.0])
    r_hi = float(rate.loc[1200.0, 800.0])
    title = (f"Growth rate climbs {r_hi / r_lo:.0f} times from 700 to 800 °C; tar builds where the gas "
             f"lingers hot")
    fig, ax = frame(title, tag=TAG_G, rect=(0.12, 0.21, 0.34, 0.50))
    ax2 = fig.add_axes((0.60, 0.21, 0.34, 0.50))
    S.style_axes(ax2)
    # labels placed by hand (auto placement crowds the steep rate contours); numbers only, the unit in the title
    for a_, piv, lv, cmap, lab, spots in (
            (ax, rate, [15, 20, 30, 45, 60], F.CMAP, "growth rate, µm/min, preheat off",
             {15.0: (712.0, 1300.0), 20.0: (725.0, 1300.0), 30.0: (748.0, 1300.0), 45.0: (774.0, 1300.0)}),
            (ax2, tar, [2, 5, 10, 20], GRAYS, "carbon in tar, %, preheat 750 °C",
             {2.0: (740.0, 1500.0), 5.0: (740.0, 950.0), 10.0: (740.0, 580.0), 20.0: (780.0, 340.0)})):
        X, Y = np.meshgrid(piv.columns.values, piv.index.values)
        Z = piv.values
        a_.contourf(X, Y, Z, levels=[0] + [v for v in lv if v < np.nanmax(Z)] + [np.nanmax(Z) + 1e-6], cmap=cmap,
                    zorder=1)
        cs = a_.contour(X, Y, Z, levels=[v for v in lv if np.nanmin(Z) < v < np.nanmax(Z)], colors=[S.INK],
                        linewidths=2.5, zorder=2)
        keep = [v for v in cs.levels if v in spots]
        a_.clabel(cs, levels=keep, fmt=lambda v: f"{v:g}", fontsize=S.TEXT, inline=True, inline_spacing=10,
                  manual=[spots[v] for v in keep])
        a_.set_yscale("log")
        a_.set_yticks([300, 1000, 2000])
        a_.set_yticklabels(["300", "1,000", "2,000"])
        a_.minorticks_off()
        a_.set_xticks([700, 750, 800])
        a_.set_xlabel("growth furnace, °C", fontsize=S.TEXT, color=S.DARK)
        a_.text(750, 2150, lab, fontsize=S.TEXT, color=S.INK, ha="center", va="bottom")
    ax.set_ylabel("total flow, sccm", fontsize=S.TEXT, color=S.DARK)
    ax2.set_yticklabels([])
    nums = dict(rate_um_min_1200sccm={f"{t:.1f}": float(rate.loc[1200.0, t]) for t in rate.columns},
                tar_pct_pre750_corners={"300 sccm, 800 C": float(tar.loc[300.0, 800.0]),
                                        "2000 sccm, 700 C": float(tar.loc[2000.0, 700.0])},
                tar_pct_preoff_max=float(np.nanmax(tar0.values)))
    S.save(fig, name, out=OUT, numbers=nums,
           notes="Left: median initial growth rate (species link), recipe A mixture, preheat off. Right: carbon in "
                 "tar (benzene, naphthalene, cyclopentadiene and kin) at the coupon with the 750 C preheat; without "
                 "the preheat the tar share stays at or under the number in tar_pct_preoff_max.",
           sources=[SRC("out/cases_runner_1d.csv", "1D cases"), SRC("out/growth/cases_runner_1d_growth.csv",
                                                                   "growth predictions")])


# ------------------------------------------------------------------ 0: the close-up on its own (the clip's first frame)
def closeup_fig(name="sweepc_closeup"):
    js = json.loads((C.OUT / "3d" / f"{REF}.json").read_text())
    ct = js["coupon_top"]
    sc = js["sweep_case"]
    off = sc["Tf_C"] - ct["center_C"]
    title = (f"In option C the coupon rides a quartz sled mid-tube, {off:.0f} K below the "
             f"{sc['Tf_C']:.0f} °C furnace")
    fig, ax = frame(title, tag="SIMULATED  |  OpenFOAM v2412, coarse mesh, section through the coupon",
                    rect=(0.03, 0.25, 0.58, 0.50))
    nums = closeup(ax, xlim=(-60.0, 60.0), far_mm=3.0)
    z = np.load(C.OUT / "viz" / f"{REF}_section.npz")
    sm = F.sample_section(z, h=0.5, xlim=(-60.0, 60.0), zlim=(-27.0, 31.0), far_mm=3.0)
    ax.streamplot(sm["X"], sm["Z"], np.nan_to_num(sm["U"], nan=0.0), np.nan_to_num(sm["W"], nan=0.0),
                  color=S.GRAY, linewidth=1.4, density=0.9, arrowsize=1.4, zorder=4, broken_streamlines=True)
    scale_bar(fig, (0.14, 0.17, 0.22, 0.022), 700, 750)
    zc = np.load(C.OUT / "3d" / f"{REF}_coupon.npz")
    T = zc["T"] - 273.15 if np.nanmax(zc["T"]) > 673 else zc["T"]
    ax2 = fig.add_axes((0.70, 0.30, 0.22, 0.22 * 16 / 9))
    # same direction as the gas's scale (darker is hotter), over a 2 K span
    ax2.pcolormesh(zc["gx"] * 1e3, zc["gy"] * 1e3, T - ct["center_C"], cmap=GRAYS, shading="auto",
                   vmin=-2.0, vmax=0.0)
    ax2.set_aspect("equal")
    ax2.set_xticks([])
    ax2.set_yticks([])
    for sp in ax2.spines.values():
        sp.set_visible(False)
    ax2.text(0, 8.5, "coupon, from above", fontsize=S.TEXT, color=S.INK, ha="center", va="bottom")
    ax2.text(0, -8.5, f"15 mm, {ct['center_C']:.0f} °C", fontsize=S.TEXT, color=S.DARK, ha="center", va="top")
    ax2.text(0, -12.5, f"side edges {ct['range_K']:.1f} K cooler", fontsize=S.TEXT, color=S.EMPH, ha="center",
             va="top")
    ax2.annotate("", xy=(-8.6, 0.0), xytext=(-13.0, 0.0), annotation_clip=False,
                 arrowprops=dict(arrowstyle="-|>", color=S.INK, lw=3, mutation_scale=30))
    ax2.text(-10.8, 0.8, "gas", fontsize=S.TEXT, color=S.INK, ha="center", va="bottom")
    nums.update(offset_K=float(off), spread_K=float(ct["range_K"]), case=REF)
    S.save(fig, name, out=OUT, numbers=nums,
           notes="y = 0 section of 3D case c3_00 (recipe A at 1,200 sccm, preheat 750 C, growth furnace 750 C): gas "
                 "gray by temperature with its streamlines, quartz parts flat gray, the coupon blue; right, the "
                 "coupon's top face over a 2 K span, darker is hotter as in the gas's scale.",
           sources=[SRC(f"out/viz/{REF}_section.npz", "3D section"), SRC(f"out/3d/{REF}_coupon.npz", "coupon map")])


FIGS = dict(closeup=lambda df: closeup_fig(), height=height, preheat=preheat, species=species, coupon=coupon,
            window=window, window_map=window_map, literature=literature, rate_tar=rate_tar)


def main(names):
    if os.environ.get("SWEEPC_FIG_LAX"):
        _save = S.save
        S.save = lambda *a, **k: _save(*a, **dict(k, strict=False))
    if names == ["readme"]:
        readme_table()
        return
    df = cases()
    for n in names or FIGS:
        if n == "coupon":
            FIGS[n]()
        else:
            FIGS[n](df)
    readme_table()


# the README's figure table, from each figure's own title (so the two cannot drift)
ORDER = ["closeup", "height_map", "rate_tar", "preheat", "species", "operating_window", "coupon", "window",
         "literature"]


def readme_table():
    import analysis as A
    rows = ["| Figure | Its message |", "|---|---|"]
    for k in ORDER:
        js = OUT / f"sweepc_{k}.json"
        if js.exists():
            t = json.loads(js.read_text()).get("title", "").replace("\u00a0", " ")
            rows.append(f"| [`sweepc_{k}`](out/figures/sweepc_{k}.png) | {t} |")
    A.splice_readme({"figures": "\n".join(rows)})
    sources_md()


def sources_md():
    """out/figures/SOURCES.md (provenance skill, media): each file, its tag, what it shows, what made it."""
    rows = ["# Sources of the figures", "",
            "Every figure here is **Simulation** (one also plots published, **Real** heights): made by",
            "[`figures.py`](../../figures.py) from this folder's model outputs, never a photo. Each PNG's JSON lists its",
            "input files and every number it shows; `MANIFEST.json` holds the hashes and versions.", "",
            "| File | Tag | What it shows | Made by (HEAD when run) |", "|---|---|---|---|"]
    for k in ORDER:
        js = OUT / f"sweepc_{k}.json"
        if js.exists():
            m = json.loads(js.read_text())
            t = m.get("title", "").replace("\u00a0", " ")
            parts = [s.strip() for s in m.get("tag", "").split("|")]
            if parts[0] == "SIMULATED":
                tag = "Simulation (" + "; ".join(parts[1:]) + ")"
            else:   # a mixed figure: model lines beside published data
                tag = "; ".join(parts).replace("SIMULATED:", "Simulation:").replace("REAL:", "Real:")
            rows.append(f"| `sweepc_{k}.png` | {tag} | {t} | `figures.py` at "
                        f"{m.get('built_at_commit', '?')} |")
    (OUT / "SOURCES.md").write_text("\n".join(rows) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
