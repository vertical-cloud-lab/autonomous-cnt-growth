#!/usr/bin/env python3
"""Figures for option C's transients, in the Doumont frame (.claude/skills/doumont-figures/SKILL.md, through
media/figures-v3/style.py): one message per figure as a full-sentence title, direct labels and no legends, gray plus
one emphasis color, 1920 x 1080 at display size (title 64 px, every other text at least 48 px), each history paired
with a close-up section of the tube and coupon from the two-way run, and a SIMULATED tag naming the tools.

    python options/transient-c/figures_tc.py              # all
    python options/transient-c/figures_tc.py load stress

Reads out/coupled/*.csv and *.json (post_c.py), out/tube1d/ (tube1d_t.py), out/stress/ (stress_c.py), out/unload/
(unload_c.py) and the solid fields in <CHT_RUNS>/<run>/solid/solid.frd (for the close-ups). Writes
out/figures/<name>.png and .json (sources, every number shown, the style checks).
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
OPT = HERE.parent
ROOT = OPT.parent
REPO = ROOT.parent.parent
for p in (str(HERE), str(ROOT / "precice"), str(REPO / "media" / "figures-v3")):
    if p not in sys.path:
        sys.path.insert(0, p)
import style as S  # noqa: E402

S.HERE = HERE           # save() prints paths relative to HERE and reads the commit from it
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.collections import PolyCollection  # noqa: E402
import matplotlib.colors as mcolors  # noqa: E402

RUNS = Path(os.environ.get("CHT_RUNS", "/home/runner/work/cht-runs"))
OUT = HERE / "out" / "figures"
CO = HERE / "out" / "coupled"
TAG2 = "SIMULATED  |  preCICE: OpenFOAM v2412 gas, CalculiX 2.20 solids"
GRAYS = mcolors.LinearSegmentedColormap.from_list("grays", ["#FAFAFA", S.LIGHT, S.GRAY, "#3A3A3A"])
SRC = lambda path, what: dict(commit="file", path=f"simulation/coupled-cht/options/transient-c/{path}", what=what)  # noqa


def frd_temps(run: str, times: list[float]):
    import ccx
    res = ccx.read_frd(RUNS / run / "solid" / "solid.frd", fields=("NDTEMP",))["NDTEMP"]
    tt = np.array([t for t, _ in res])
    out = []
    for t in times:
        i = int(np.argmin(np.abs(tt - t)))
        out.append((float(tt[i]), {n: v[0] for n, v in res[i][1].items()}))
    return out


def section_ax(fig, rect, sec, temps, vmin, vmax, label, xlim=(-58, 58), zlim=(-27, 27)):
    ax = fig.add_axes(rect)
    polys, T, parts = sec.cut(temps)
    pc = PolyCollection(polys, array=np.asarray(T) - 273.15, cmap=GRAYS, edgecolors="face", linewidths=0.2)
    pc.set_clim(vmin, vmax)
    ax.add_collection(pc)
    ax.set_xlim(*xlim)
    ax.set_ylim(*zlim)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.text(0.0, 1.02, label, transform=ax.transAxes, ha="left", va="bottom", fontsize=S.pt(48), color=S.INK)
    return ax, pc


def xsection(fig, rect, sec, temps, vmin=0.0, vmax=750.0, labels=True, when=None, values=None):
    """The cut across the tube through the coupon (x = 0.3 mm): the square quartz window section, the sled on its
    runners, the carrier and the coupon, gray by temperature (light cold, dark hot), labeled at the right."""
    ax = fig.add_axes(rect)
    if values is None:
        polys, T, parts = sec.cut(temps)
        values = np.asarray(T) - 273.15
    else:
        polys = [P for _, P in sec.cuts]
    pc = PolyCollection(polys, array=values, cmap=GRAYS, edgecolors="face", linewidths=0.2)
    pc.set_clim(vmin, vmax)
    ax.add_collection(pc)
    ax.set_xlim(-27, 27)
    ax.set_ylim(-27, 27)
    ax.set_aspect("equal")
    ax.axis("off")
    if when is not None:
        ax.text(0.0, 28.5, when, ha="center", va="bottom", fontsize=S.pt(48), color=S.INK)
    if labels:
        kw = dict(textcoords="axes fraction", fontsize=S.pt(48), va="center", ha="left")
        ax.annotate("window flat", xy=(25.0, 12.0), xytext=(1.06, 0.72), color=S.INK,
                    arrowprops=dict(arrowstyle="-", color=S.INK, lw=2.5), **kw)
        ax.annotate("Si coupon", xy=(4.0, -5.9), xytext=(1.06, 0.50), color=S.EMPH,
                    arrowprops=dict(arrowstyle="-", color=S.EMPH, lw=3), **kw)
        ax.annotate("quartz carrier", xy=(14.0, -7.0), xytext=(1.06, 0.36), color=S.INK,
                    arrowprops=dict(arrowstyle="-", color=S.INK, lw=2.5), **kw)
        ax.annotate("quartz sled", xy=(6.5, -16.0), xytext=(1.06, 0.22), color=S.INK,
                    arrowprops=dict(arrowstyle="-", color=S.INK, lw=2.5), **kw)
    return ax


def scale_bar(fig, rect, vmin=0.0, vmax=750.0):
    cax = fig.add_axes(rect)
    cb = fig.colorbar(plt.cm.ScalarMappable(norm=plt.Normalize(vmin, vmax), cmap=GRAYS), cax=cax,
                      orientation="horizontal")
    cb.set_ticks([vmin, vmax])
    cb.set_ticklabels([f"{vmin:.0f}", f"{vmax:.0f} °C"])
    cb.ax.tick_params(labelsize=S.pt(48), colors=S.GRAY, labelcolor=S.DARK, length=0, pad=8)
    cb.outline.set_visible(False)
    return cax


def fig_load(run="tc_load_center", ref="tc_s_pre_center"):
    from section_c import Section
    d = pd.read_csv(CO / f"{run}.csv")
    js = json.loads((CO / f"{run}.json").read_text())
    T_ref = js["ref"]["coupon_center_C"]
    t2 = js.get("time_within_2K_of_ref_s")
    ow = {}
    for m in ("radiation", "frozen"):
        f = CO / f"{run}_ow_{m}.csv"
        if f.exists():
            ow[m] = pd.read_csv(f)
    t_min = d["t_s"] / 60.0
    title = (f"At the center, a cold carrier comes within 2\u00a0K of its steady temperature {t2 / 60:.1f}\u00a0minutes "
             "after loading" if t2 else "A cold carrier loaded into the hot zone heats up over several minutes")
    fig, ax = S.frame(title, TAG2, rect=(0.12, 0.20, 0.40, 0.52))
    ax.axhspan(T_ref - 2, T_ref + 2, color=S.FAINT, zorder=0)
    nums = dict(T_ref_C=round(T_ref, 1), t_within_2K_s=t2)
    ax.plot(t_min, d["coupon_center_C"], color=S.EMPH, lw=S.LW, zorder=3)
    ax.set_xlim(0, float(t_min.max()) * 1.02)
    ax.set_ylim(0, T_ref + 40)
    ax.set_xlabel("Minutes after the carrier arrives", fontsize=S.pt(48), color=S.DARK)
    ax.set_ylabel("Coupon center (°C)", fontsize=S.pt(48), color=S.DARK)
    i_lab = int(len(d) * 0.30)
    S.end_label(ax, float(t_min.iloc[i_lab]), float(d["coupon_center_C"].iloc[i_lab]) - 70, "coupon center",
                color=S.EMPH)
    x_st = (t2 / 60.0 - 0.15) if t2 else float(t_min.max()) * 0.98
    ax.text(x_st, T_ref + 6, f"steady {T_ref:.0f} °C ± 2 K", ha="right", va="bottom",
            fontsize=S.pt(48), color=S.DARK)
    if t2:
        ax.axvline(t2 / 60.0, color=S.DARK, lw=S.LW_REF, ls=(0, (2, 2)))
    others = {}
    for p in ("high775", "low", "high725"):          # the window's corners, from their own two-way loads
        f = CO / f"tc_load_{p}.json"
        if f.exists() and run == "tc_load_center":
            t2p = json.loads(f.read_text()).get("time_within_2K_of_ref_s")
            if t2p:
                others[p] = t2p
    if others:
        lo, hi = min(others.values()) / 60.0, max(others.values()) / 60.0
        x_note = (t2 / 60.0 - 0.2) if t2 else float(t_min.max()) * 0.98      # left of the settle line
        n_words = {2: "two", 3: "three"}.get(len(others), str(len(others)))
        ax.text(x_note, 40, f"Other {n_words} points:\nwithin 2\u00a0K at\n{lo:.1f} to {hi:.1f} min",
                ha="right", va="bottom", fontsize=S.pt(48), color=S.DARK, linespacing=1.25)
        nums.update(others_within_2K_s=others)
    sec = Section(axis=0, y0=0.3)
    picks = frd_temps(run, [60.0])
    tt, temps = picks[0]
    xsection(fig, (0.55, 0.24, 0.24, 0.48), sec, temps, when=f"{tt:.0f} s after arrival")
    scale_bar(fig, (0.57, 0.13, 0.20, 0.03))
    nums.update(section_time_s=tt)
    S.save(fig, "tc_load", [SRC(f"out/coupled/{run}.csv", "two-way load at the center"),
                            SRC(f"out/coupled/{run}.json", "settle times")]
           + [SRC(f"out/coupled/tc_load_{p}.json", "settle time at a corner") for p in others],
           numbers=nums, out=OUT)


def fig_coupling(run="tc_load_center"):
    """Where two-way coupling changes the answer: the one-way runs minus the two-way run, against time."""
    d = pd.read_csv(CO / f"{run}.csv")
    ow = {m: pd.read_csv(CO / f"{run}_ow_{m}.csv") for m in ("frozen", "radiation")}
    t = d["t_s"].to_numpy()
    diffs, nums = {}, {}
    for m, g in ow.items():
        y = np.interp(t, g["t_s"].to_numpy(), g["coupon_center_C"].to_numpy()) - d["coupon_center_C"].to_numpy()
        ok = t <= float(g["t_s"].max())
        diffs[m] = (t[ok] / 60.0, y[ok])
        i = int(np.argmax(np.abs(y[ok])))
        nums[f"{m}_minus_twoway_peak_K"] = round(float(y[ok][i]), 1)
        nums[f"{m}_minus_twoway_peak_at_s"] = round(float(t[ok][i]), 0)
        wmin = float(g["window_out_min_C"].min())
        nums[f"{m}_window_min_C"] = round(wmin, 1)
    nums["twoway_window_min_C"] = round(float(d["window_out_min_C"].min()), 1)
    fz = nums["frozen_minus_twoway_peak_K"]
    title = (f"Holding the gas at its steady state would overstate the coupon's early heating by up to "
             f"{fz:.0f}\u00a0K")
    fig, ax = S.frame(title, TAG2, rect=(0.12, 0.20, 0.62, 0.56))
    ax.axhline(0.0, color=S.EMPH, lw=S.LW, zorder=3)
    xf, yf = diffs["frozen"]
    xr, yr = diffs["radiation"]
    ax.plot(xf, yf, color=S.GRAY, lw=S.LW, zorder=2)
    ax.plot(xr, yr, color=S.LIGHT, lw=S.LW, zorder=2)
    ax.set_xlim(0, 8.0)
    ax.set_ylim(min(-60.0, float(yr.min()) - 22), max(80.0, float(yf.max()) + 15))
    ax.set_xlabel("Minutes after the carrier arrives", fontsize=S.pt(48), color=S.DARK)
    ax.set_ylabel("One-way minus two-way (K)", fontsize=S.pt(48), color=S.DARK)
    i = int(np.argmax(yf))
    ax.text(xf[i] + 0.25, yf[i] + 4, "gas held at steady (frozen gas field)", ha="left", va="bottom",
            fontsize=S.pt(48), color=S.GRAY)
    j = int(np.argmin(yr))
    ax.text(xr[j] + 0.9, yr[j] - 8, "no gas (radiation only)", ha="left", va="center", fontsize=S.pt(48),
            color=S.GRAY)
    ax.text(0.35, 2.5, "two-way (preCICE)", ha="left", va="bottom", fontsize=S.pt(48), color=S.EMPH)
    S.save(fig, "tc_coupling", [SRC(f"out/coupled/{run}.csv", "two-way load at the center"),
                                SRC(f"out/coupled/{run}_ow_frozen.csv", "one-way, gas frozen at steady"),
                                SRC(f"out/coupled/{run}_ow_radiation.csv", "one-way, radiation only")],
           numbers=nums, out=OUT)


def fig_switch(run="tc_switch_center", chem="chem/out/cat_center_argon_w0.csv"):
    """After the valves switch from the pre-growth gas to the growth gas: the gas at the catalyst (transient chemistry)
    and the coupon's temperature (two-way), on one time axis."""
    d = pd.read_csv(CO / f"{run}.csv")
    g = pd.read_csv(HERE / chem)
    fin = g.iloc[-1]
    t_g = g["t_s"].to_numpy()
    share = {sp: g[f"X_{sp}"].to_numpy() / float(fin[f"X_{sp}"]) for sp in ("C2H4", "C6H6")}
    def first_within(t, y, tol):
        bad = np.abs(y - 1.0) > tol
        idx = np.where(bad)[0]
        return float(t[idx[-1] + 1]) if len(idx) and idx[-1] + 1 < len(t) else float(t[0])
    t1 = first_within(t_g, share["C2H4"], 0.01)
    t5 = first_within(t_g, share["C2H4"], 0.05)
    tb5 = first_within(t_g, share["C6H6"], 0.05)
    tt = np.concatenate([[0.0], d["t_s"].to_numpy()])
    T0 = float(d["coupon_center_C"].iloc[0])
    dT = np.concatenate([[0.0], d["coupon_center_C"].to_numpy() - T0])
    T_end = float(d["coupon_center_C"].iloc[-1])
    ok = np.abs(d["coupon_center_C"].to_numpy() - T_end) <= 1.0
    bad = np.where(~ok)[0]
    tT1 = float(d["t_s"].iloc[bad[-1] + 1]) if len(bad) else float(d["t_s"].iloc[0])
    corners = {}
    if run == "tc_switch_center":                     # the corners' own two-way switches, drawn as context
        for p in ("high775", "low", "high725"):
            f = CO / f"tc_switch_{p}.csv"
            if f.exists():
                dc = pd.read_csv(f)
                corners[p] = (np.concatenate([[0.0], dc["t_s"].to_numpy()]),
                              np.concatenate([[0.0], dc["coupon_center_C"].to_numpy() - float(dc["coupon_center_C"].iloc[0])]))
    title = (f"At the center the catalyst sees steady gas {t1:.0f}\u00a0s after the switch; the coupon cools "
             f"{abs(dT[-1]):.1f}\u00a0K")
    fig, ax = S.frame(title, "SIMULATED  |  Cantera 3.2 CRECK; preCICE: OpenFOAM v2412, CalculiX 2.20",
                      rect=(0.12, 0.555, 0.62, 0.215))
    ax.text(0.0, 1.06, "Gas at the catalyst, % of steady (1D, no layering)", transform=ax.transAxes, ha="left",
            va="bottom", fontsize=S.pt(48), color=S.DARK)
    ax.plot(t_g, 100 * share["C2H4"], color=S.EMPH, lw=S.LW, zorder=3)
    ax.plot(t_g, 100 * share["C6H6"], color=S.GRAY, lw=S.LW * 0.7, zorder=2)
    ax.set_xlim(0, 240)
    ax.set_ylim(0, 115)
    ax.set_yticks([0, 50, 100])
    ax.set_xticklabels([])
    S.end_label(ax, 240, 100, "ethylene", color=S.EMPH, va="bottom")
    ax.text(48, 35, "benzene", color=S.GRAY, fontsize=S.pt(48), ha="left", va="center")
    ax.plot([t1], [99.0], "o", color=S.DARK, ms=12, zorder=4)
    ax.text(t1 + 6, 88, f"within 1 % at {t1:.0f} s", ha="left", va="top", fontsize=S.pt(48), color=S.DARK)
    ax2 = fig.add_axes((0.12, 0.225, 0.62, 0.215))
    ax2.text(0.0, 1.06, "Coupon center, change since the switch (K)" + ("; gray: the corners" if corners else ""),
             transform=ax2.transAxes, ha="left", va="bottom", fontsize=S.pt(48), color=S.DARK)
    S.style_axes(ax2) if hasattr(S, "style_axes") else None
    for sp in ("top", "right"):
        ax2.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax2.spines[sp].set_color(S.GRAY)
    ax2.tick_params(labelsize=S.pt(48), colors=S.GRAY, labelcolor=S.DARK)
    for tc, yc in corners.values():
        ax2.plot(tc, yc, color=S.GRAY, lw=S.LW * 0.6, zorder=2)
    ax2.plot(tt, dT, color=S.EMPH, lw=S.LW, zorder=3)
    ax2.axhline(0.0, color=S.LIGHT, lw=S.LW_REF)
    ax2.set_xlim(0, 240)
    lo = min([float(dT.min())] + [float(yc.min()) for _, yc in corners.values()])
    ax2.set_ylim(min(-2.5, lo - 0.5), 0.5)
    ax2.set_xlabel("Seconds after the valves switch to the growth gas", fontsize=S.pt(48), color=S.DARK)
    S.end_label(ax2, 240, float(dT[-1]), f"{T_end:.1f} °C", color=S.EMPH)
    if "low" in corners:
        S.end_label(ax2, 240, float(corners["low"][1][-1]), "1,000\u00a0sccm, preheat", color=S.GRAY)
    hi = [float(corners[p][1][-1]) for p in ("high725", "high775") if p in corners]
    if hi:
        S.end_label(ax2, 240, min(hi) - 0.12, "1,700\u00a0sccm", color=S.GRAY, va="top")
    S.save(fig, "tc_switch", [SRC(f"out/coupled/{run}.csv", "two-way switch at the center"),
                              SRC(chem, "transient chemistry at the catalyst, center, dry")]
           + [SRC(f"out/coupled/tc_switch_{p}.csv", "two-way switch at a corner (gray)") for p in corners],
           numbers=dict(C2H4_within_1pct_s=t1, C2H4_within_5pct_s=t5, C6H6_within_5pct_s=tb5,
                        coupon_change_K=round(float(dT[-1]), 2), coupon_start_C=round(T0, 2),
                        coupon_end_C=round(T_end, 2), coupon_within_1K_of_end_s=tT1,
                        corners_change_K={p: round(float(yc[-1]), 2) for p, (_, yc) in corners.items()}), out=OUT)


def fig_full_run(point="center", water=0):
    """One whole run at a point: the coupon (two-way), ethylene at the catalyst (transient chemistry) and the forest
    (catalyst model), against the same run with the gas as a step and with PR 89's coupon temperature."""
    FR = HERE / "out" / "full_run"
    tag = f"{point}_w{water:g}"
    tr = pd.read_csv(FR / f"{tag}.csv", comment="#")
    trg = pd.read_csv(FR / f"{tag}_growth.csv")
    ig = pd.read_csv(FR / f"{tag}_instant_gas.csv", comment="#")
    igg = pd.read_csv(FR / f"{tag}_instant_gas_growth.csv")
    ex = pd.read_csv(HERE / "kinetics" / "series" / f"{point}_{water:g}ppm.csv", comment="#")
    exg = pd.read_csv(HERE / "kinetics" / "series" / f"{point}_{water:g}ppm_growth.csv")
    t0_ex = float(ex[ex.T_C > ex.T_C.iloc[0] + 1].t_s.min()) - 5.0      # the example's arrival in the hot zone
    m = lambda t: np.asarray(t) / 60.0
    H_tr, H_ig, H_ex = (float(g.height_um.iloc[-1]) for g in (trg, igg, exg))
    H_lag = float(pd.read_csv(FR / f"{tag}_lag60_growth.csv").height_um.iloc[-1])
    title = (f"In one whole run, the gas's delay costs {100 * (H_ig - H_tr) / H_ig:.0f}\u00a0% of the forest; the "
             f"coupon's level, {100 * (H_ex - H_lag) / H_ex:.0f}\u00a0%")
    fig, ax1 = S.frame(title, "SIMULATED  |  preCICE two-way coupon, Cantera CRECK gas, fitted catalyst model",
                       rect=(0.12, 0.62, 0.50, 0.145))
    steps = [(0.0, "heat"), (3.5, "reduce"), (8.5, "grow"), (18.5, "")]
    axes = [ax1, fig.add_axes((0.12, 0.42, 0.50, 0.135)), fig.add_axes((0.12, 0.17, 0.50, 0.185))]
    heads = ["Coupon center (°C)", "Ethylene at the catalyst (% of steady)", "Forest height (µm)"]
    for ax, h in zip(axes, heads):
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        for sp in ("left", "bottom"):
            ax.spines[sp].set_color(S.GRAY)
        ax.tick_params(labelsize=S.pt(48), colors=S.GRAY, labelcolor=S.DARK)
        ax.text(0.0, 1.05, h, transform=ax.transAxes, ha="left", va="bottom", fontsize=S.pt(48), color=S.DARK)
        for x, _ in steps[1:]:
            ax.axvline(x, color=S.LIGHT, lw=S.LW_REF * 0.8, zorder=0)
        ax.set_xlim(0, 20)
    for ax in axes[:2]:
        ax.set_xticklabels([])
    for (x, name), x2 in zip(steps, [3.5, 8.5, 18.5, 20.0]):
        ax1.text((x + x2) / 2 + (0.35 if name == "heat" else 0.0), 160, name, ha="center", va="center",
                 fontsize=S.pt(48), color=S.GRAY)
    ax1.plot(m(ex.t_s - t0_ex), ex.T_C, color=S.LIGHT, lw=S.LW * 0.7)
    ax1.plot(m(tr.t_s), tr.T_C, color=S.EMPH, lw=S.LW)
    ax1.set_ylim(0, 800)
    ax1.set_yticks([0, 400, 800])
    xs = float(tr.X_C2H4.max())
    axes[1].plot(m(ig.t_s), 100 * ig.X_C2H4 / xs, color=S.GRAY, lw=S.LW * 0.7)
    axes[1].plot(m(tr.t_s), 100 * tr.X_C2H4 / xs, color=S.EMPH, lw=S.LW)
    axes[1].set_ylim(0, 120)
    axes[1].set_yticks([0, 100])
    a3 = axes[2]
    a3.plot(m(exg.t_s - t0_ex), exg.height_um, color=S.LIGHT, lw=S.LW * 0.7)
    a3.plot(m(igg.t_s), igg.height_um, color=S.GRAY, lw=S.LW * 0.7)
    a3.plot(m(trg.t_s), trg.height_um, color=S.EMPH, lw=S.LW)
    top = max(H_ex, H_tr) * 1.1
    a3.set_ylim(0, top)
    a3.set_yticks([200, 400] if top > 400 else [100, 200])
    a3.set_xlabel("Minutes after the carrier arrives in the hot zone", fontsize=S.pt(48), color=S.DARK)
    for H, ylab, txt, col in ((H_ex, H_ex + 0.06 * top, f"{H_ex:.0f} µm, PR 89's coupon", S.GRAY),
                              (H_ig, H_ex - 0.33 * top, f"{H_ig:.0f} µm, gas as a step", S.GRAY),
                              (H_tr, H_ex - 0.66 * top, f"{H_tr:.0f} µm, whole run", S.EMPH)):
        a3.annotate(txt, xy=(20.0, H), xytext=(21.0, ylab), textcoords="data", ha="left", va="center",
                    fontsize=S.pt(48), color=col, annotation_clip=False,
                    arrowprops=dict(arrowstyle="-", color=col, lw=2.5, shrinkA=4, shrinkB=0, relpos=(0.0, 0.5)))
    S.save(fig, f"tc_full_run_{tag}", [SRC(f"out/full_run/{tag}_growth.csv", "whole run, transient"),
                                        SRC(f"out/full_run/{tag}_instant_gas_growth.csv", "gas as a step"),
                                        SRC(f"kinetics/series/{point}_{water:g}ppm_growth.csv", "kinetics example")],
           numbers=dict(H_whole_run_um=round(H_tr), H_gas_step_um=round(H_ig), H_example_um=round(H_ex), H_lag60_um=round(H_lag),
                        coupon_growth_C=round(float(tr.T_C[(tr.t_s > 600) & (tr.t_s < 1100)].mean()), 1),
                        example_coupon_C=round(float(ex.T_C.max()), 1)), out=OUT)


def fig_stress(run="tc_load_center"):
    """Peak tension in each quartz part: left, after a cold load at the center (the window flat behind the camera's
    slot against its limit, and the cold sled); right, the carrier while it cools in the load lock after the unload
    (unload_c.py), after the 58 s stroke out in helium and argon, and straight from the hot zone in helium."""
    f = HERE / "out" / "stress" / f"{run}.json"
    if not f.exists():
        return
    d = pd.DataFrame(json.loads(f.read_text())["rows"])
    d = d[d.t_s <= 300.0]
    parts = {}
    for part in ("TUBE", "SLED", "CARRIER", "COUPON"):
        g = d[d.part == part].sort_values("t_s")
        key = "window_flat_max_principal_MPa" if part == "TUBE" else "max_principal_MPa"
        parts[part] = (g.t_s.to_numpy(), g[key].to_numpy())
    tw, yw = parts["TUBE"]
    un = {}
    for tag in ("HE_stroke379", "AR_stroke379", "HE", "AR"):
        fu = HERE / "out" / "stress" / f"unload_tc_s_pre_center_{tag}.json"
        if fu.exists():
            du = pd.DataFrame(json.loads(fu.read_text())["rows"])
            un[tag] = {pt: du[du.part == pt].sort_values("t_s") for pt in ("SLED", "CARRIER", "COUPON")}
    title = "The quartz stays under its 3.5\u00a0MPa limit when a cold carrier is loaded and when it is unloaded"
    fig, ax = S.frame(title, "SIMULATED  |  preCICE and CalculiX 2.20 temperatures; CalculiX 2.20 static stress",
                      rect=(0.10, 0.20, 0.40, 0.50))
    ax.text(0.0, 1.05, "Cold load into the hot zone (center)", transform=ax.transAxes, ha="left", va="bottom",
            fontsize=S.pt(48), color=S.DARK)
    ax.axhline(3.5, color=S.DARK, lw=S.LW_REF, ls=(0, (2, 2)))
    ax.text(298, 3.58, "limit 3.5 MPa", ha="right", va="bottom", fontsize=S.pt(48), color=S.DARK)
    ax.plot(tw, yw, color=S.EMPH, lw=S.LW, marker="o", ms=12, zorder=3)
    S.end_label(ax, float(tw[-1]), float(yw[-1]) - 0.32, "window flat", color=S.EMPH, ha="right", dx_px=0)
    nums = dict(window_peak_MPa=round(float(yw.max()), 2), window_peak_at_s=float(tw[int(np.argmax(yw))]),
                window_start_MPa=round(float(yw[0]), 2))
    for part in ("SLED", "CARRIER", "COUPON"):
        t, y = parts[part]
        k = int(np.argmax(y))
        nums[f"{part.lower()}_peak_MPa"] = round(float(y[k]), 2)
        nums[f"{part.lower()}_peak_at_s"] = float(t[k])
    t, y = parts["SLED"]
    ax.plot(t, y, color=S.GRAY, lw=S.LW * 0.8, marker="o", ms=10, zorder=2)
    ax.text(75, 1.75, "cold sled", ha="left", va="bottom", fontsize=S.pt(48), color=S.DARK)
    ax.set_xlim(0, 300)
    ax.set_ylim(0, 4.2)
    ax.set_xlabel("Seconds after the carrier arrives", fontsize=S.pt(48), color=S.DARK)
    ax.set_ylabel("Peak tension (MPa)", fontsize=S.pt(48), color=S.DARK)
    srcs = [SRC(f"out/stress/{run}.json", "CalculiX static stress at chosen times, cold load")]
    if un:
        # the unload: each case's highest tension in the carrier or the sled while they cool in the load lock
        ax2 = fig.add_axes((0.62, 0.20, 0.34, 0.50))
        S.style_axes(ax2)
        ax2.spines["left"].set_visible(False)
        ax2.text(0.0, 1.05, "Unload, cooling in the load lock", transform=ax2.transAxes, ha="left", va="bottom",
                 fontsize=S.pt(48), color=S.DARK)
        rows = [("HE_stroke379", "helium, after the stroke", S.EMPH), ("AR_stroke379", "argon, after the stroke", S.DARK),
                ("HE", "helium, from hot zone", S.DARK), ("AR", "argon, from hot zone", S.DARK)]
        rows = [r for r in rows if r[0] in un]
        for i, (tag, lab, col) in enumerate(rows):
            g = un[tag]
            pk = {pt: float(g[pt].max_principal_MPa.max()) for pt in ("SLED", "CARRIER", "COUPON")}
            top = max(pk["SLED"], pk["CARRIER"])
            yrow = len(rows) - 1 - i
            ax2.plot([top], [yrow], "o", color=S.EMPH if col == S.EMPH else S.GRAY, ms=16, zorder=3)
            ax2.text(0.0, yrow + 0.16, lab, ha="left", va="bottom", fontsize=S.pt(48), color=col)
            ax2.text(top - 0.14, yrow, f"{top:.1f}", ha="right", va="center", fontsize=S.pt(48), color=col)
            for pt in ("SLED", "CARRIER", "COUPON"):
                nums[f"unload_{tag}_{pt.lower()}_peak_MPa"] = round(pk[pt], 2)
                kk = int(np.argmax(g[pt].max_principal_MPa.to_numpy()))
                nums[f"unload_{tag}_{pt.lower()}_peak_at_s"] = float(g[pt].t_s.iloc[kk])
            srcs.append(SRC(f"out/stress/unload_tc_s_pre_center_{tag}.json",
                            "CalculiX static stress, load-lock cool-down"))
        ax2.axvline(3.5, color=S.DARK, lw=S.LW_REF, ls=(0, (2, 2)))
        ax2.set_xlim(0, 4.2)
        ax2.set_ylim(-0.45, len(rows) - 0.25)
        ax2.set_yticks([])
        ax2.set_xticks([0, 1, 2, 3, 4])
        ax2.set_xlabel("Peak tension, carrier or sled (MPa)", fontsize=S.pt(48), color=S.DARK)
    S.save(fig, "tc_stress", srcs, numbers=nums, out=OUT)


def fig_unload():
    """The carrier in the load lock after the faster stroke out (15 mm/s, 58 s: 379 C on arrival, out/transfer.json;
    305 C after the 87 s stroke at 10 mm/s), in argon and in
    helium, against the robot's 60 C pick limit; the hot-start bound and PR 87's lumped estimate in a note."""
    U = HERE / "out" / "unload"
    names = {"argon": "tc_s_pre_center_AR", "helium": "tc_s_pre_center_HE"}
    if not all((U / f"{v}_stroke379.csv").exists() and (U / f"{v}.json").exists() for v in names.values()):
        return
    d = {g: pd.read_csv(U / f"{v}_stroke379.csv") for g, v in names.items()}
    js = {g: json.loads((U / f"{v}_stroke379.json").read_text()) for g, v in names.items()}
    hot = {g: json.loads((U / f"{v}.json").read_text()) for g, v in names.items()}
    t60 = {g: js[g]["time_carrier_below_60C_min"] for g in names}
    title = (f"The carrier cools to the robot's 60\u00a0°C in {t60['argon']:.0f} minutes in argon and "
             f"{t60['helium']:.0f} in helium")
    fig, ax = S.frame(title, "SIMULATED  |  CalculiX 2.20: radiation and natural convection in the load lock",
                      rect=(0.12, 0.20, 0.62, 0.56))
    ax.axhline(60, color=S.DARK, lw=S.LW_REF, ls=(0, (2, 2)))
    ax.text(12.25, 60, "robot may pick\n(REQ-705)", ha="left", va="center", fontsize=S.pt(48), color=S.DARK,
            linespacing=1.2, clip_on=False)
    for g, col in (("argon", S.GRAY), ("helium", S.EMPH)):
        x = d[g].t_s.to_numpy() / 60.0
        y = np.maximum(d[g].coupon_max_C, d[g].carrier_max_C).to_numpy()
        ax.plot(x, y, color=col, lw=S.LW)
        ax.plot([t60[g]], [60], "o", color=col, ms=14, zorder=4)
        if g == "argon":
            k = int(np.searchsorted(x, 2.0))
            ax.text(x[k] + 0.25, y[k] + 40, f"argon: {t60[g]:.1f} min", ha="left", va="center",
                    fontsize=S.pt(48), color=S.DARK)
        else:
            ax.text(0.3, 112, f"helium:\n{t60[g]:.1f} min", ha="left", va="center", fontsize=S.pt(48),
                    color=S.EMPH, linespacing=1.2)
    ax.text(11.8, 395, f"Arriving at {hot['argon']['T_start_mean_C']:.0f} °C instead (no cooling on the stroke):\n"
                       f"{hot['argon']['time_carrier_below_60C_min']:.1f} min in argon, "
                       f"{hot['helium']['time_carrier_below_60C_min']:.1f} in helium.\n"
                       "PR 87's lumped estimate: 17.2 and 7.4 min.",
            ha="right", va="top", fontsize=S.pt(48), color=S.DARK, linespacing=1.3)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 400)
    ax.set_xlabel("Minutes in the load lock, after a 58 s stroke out (arriving at 379 °C)", fontsize=S.pt(48),
                  color=S.DARK)
    ax.set_ylabel("Carrier, hottest point (°C)", fontsize=S.pt(48), color=S.DARK)
    nums = {f"{g}_from_stroke_min": round(t60[g], 2) for g in names}
    nums.update({f"{g}_from_hot_zone_min": round(hot[g]["time_carrier_below_60C_min"], 2) for g in names})
    nums.update(start_after_stroke_C=379.0, pr87_argon_min=17.2, pr87_helium_min=7.4)
    S.save(fig, "tc_unload", [SRC(f"out/unload/{v}{s}.json", "time to 60 C") for v in names.values()
                              for s in ("", "_stroke379")], numbers=nums, out=OUT)


def fig_cycle(point="center"):
    """The day's ends at the center: heat-up from cold with the gas on (two-way) and the cool-down with the furnaces
    off (two-way), with the end seals from the 1D whole-tube model (tube1d_t.py)."""
    CO = HERE / "out" / "coupled"
    fh, fc, ft = CO / f"tc_heatup_{point}.csv", CO / f"tc_cool_{point}.csv", HERE / "out" / "tube1d" / f"{point}.csv"
    if not (fh.exists() and fc.exists() and ft.exists()):
        return
    h, c, t1 = pd.read_csv(fh), pd.read_csv(fc), pd.read_csv(ft)
    ref = json.loads((CO / f"tc_s_pre_{point}.json").read_text())["final"]["coupon_center_C"]
    th, yh = h.t_s.to_numpy() / 60.0, h.coupon_center_C.to_numpy()
    ok = np.abs(yh - ref) <= 2.0
    i2 = next(i for i in range(len(yh)) if ok[i:].all())
    t2 = float(th[i2])
    tc, yc = np.r_[0.0, c.t_s.to_numpy()] / 60.0, np.r_[float(c.coupon_center_C.iloc[0]), c.coupon_center_C.to_numpy()]
    i3 = int(np.argmax(yc <= 300.0))
    t3 = float(tc[i3])
    seal = t1[["inlet_coupling", "outlet_coupling"]].max(axis=1)
    seal_max = float(seal.max())
    title = (f"From cold at the center, the coupon settles {t2:.0f} minutes after the ramp starts; seals stay below "
             f"{np.ceil(seal_max / 5) * 5:.0f}\u00a0°C")
    fig, ax = S.frame(title, "SIMULATED  |  preCICE (OpenFOAM v2412, CalculiX 2.20); seals: 1D tube model",
                      rect=(0.10, 0.22, 0.36, 0.52))
    ramp = np.minimum(22.0 + 20.0 * np.linspace(0, 50, 201), 750.0)
    ax.plot(np.linspace(0, 50, 201), ramp, color=S.DARK, lw=S.LW_REF, ls=(0, (6, 4)))
    ax.text(17, 470, "furnace", ha="right", va="center", fontsize=S.pt(48), color=S.DARK)
    ax.plot(th, yh, color=S.EMPH, lw=S.LW, zorder=3)
    ax.text(31, 450, "coupon", ha="left", va="top", fontsize=S.pt(48), color=S.EMPH)
    ax.plot([t2], [yh[i2]], "o", color=S.EMPH, ms=14, zorder=4)
    ax.text(t2, 775, f"{t2:.1f} min", ha="center", va="bottom", fontsize=S.pt(48), color=S.EMPH)
    hh = t1[t1.phase == "heatup"]
    ax.plot(hh.t_s / 60.0, hh[["inlet_coupling", "outlet_coupling"]].max(axis=1), color=S.GRAY, lw=S.LW * 0.7)
    ax.text(49, 70, "end seals (1D)", ha="right", va="bottom", fontsize=S.pt(48), color=S.DARK)
    ax.set_xlim(0, 50)
    ax.set_ylim(0, 860)
    ax.set_yticks([0, 200, 400, 600, 800])
    ax.text(0.0, 1.05, "Heat-up from cold", transform=ax.transAxes, ha="left", va="bottom", fontsize=S.pt(48),
            color=S.DARK)
    ax.set_xlabel("Minutes after the ramp starts", fontsize=S.pt(48), color=S.DARK)
    ax.set_ylabel("°C", fontsize=S.pt(48), color=S.DARK)
    ax2 = fig.add_axes((0.56, 0.22, 0.36, 0.52))
    S.style_axes(ax2)
    ax2.plot(tc, yc, color=S.EMPH, lw=S.LW, zorder=3)
    ax2.text(25, 520, "coupon", ha="left", va="bottom", fontsize=S.pt(48), color=S.EMPH)
    ax2.plot([t3], [300.0], "o", color=S.EMPH, ms=14, zorder=4)
    ax2.text(t3 - 1.5, 250, f"below 300 °C\nat {t3:.1f} min", ha="right", va="top", fontsize=S.pt(48),
             color=S.EMPH, linespacing=1.2)
    cc = t1[(t1.phase == "cool") & (t1.t_s <= 3600.0)]
    ax2.plot(np.r_[0.0, cc.t_s / 60.0], np.r_[float(seal[t1.phase == "cool"].iloc[0]),
                                              cc[["inlet_coupling", "outlet_coupling"]].max(axis=1)],
             color=S.GRAY, lw=S.LW * 0.7)
    ax2.set_xlim(0, 60)
    ax2.set_ylim(0, 860)
    ax2.set_yticks([0, 200, 400, 600, 800])
    ax2.text(0.0, 1.05, "Cool-down, furnace off", transform=ax2.transAxes, ha="left", va="bottom",
             fontsize=S.pt(48), color=S.DARK)
    ax2.set_xlabel("Minutes after switch-off", fontsize=S.pt(48), color=S.DARK)
    S.save(fig, "tc_cycle", [SRC(f"out/coupled/tc_heatup_{point}.csv", "two-way heat-up"),
                             SRC(f"out/coupled/tc_cool_{point}.csv", "two-way cool-down"),
                             SRC(f"out/tube1d/{point}.csv", "1D whole tube: end seals")],
           numbers=dict(within_2K_min=round(t2, 2), coupon_steady_C=round(ref, 2), below_300C_min=round(t3, 2),
                        seal_max_C=round(seal_max, 1), ramp_C_per_min=20.0, ramp_end_min=36.4,
                        tau_cool_min=45.0), out=OUT)


def main(which):
    if not which or "load" in which:
        fig_load()
    if not which or "coupling" in which:
        fig_coupling()
    if not which or "switch" in which:
        fig_switch()
    if not which or "full" in which:
        fig_full_run()
    if not which or "stress" in which:
        fig_stress()
    if not which or "unload" in which:
        fig_unload()
    if not which or "cycle" in which:
        fig_cycle()


if __name__ == "__main__":
    main(sys.argv[1:])
