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
    title = (f"A cold carrier loaded into the hot zone comes within 2\u00a0K of its steady temperature after "
             f"{t2 / 60:.1f}\u00a0minutes" if t2 else "A cold carrier loaded into the hot zone heats up over several minutes")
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
    sec = Section(axis=0, y0=0.3)
    picks = frd_temps(run, [60.0])
    tt, temps = picks[0]
    xsection(fig, (0.55, 0.24, 0.24, 0.48), sec, temps, when=f"{tt:.0f} s after arrival")
    scale_bar(fig, (0.57, 0.13, 0.20, 0.03))
    nums.update(section_time_s=tt)
    S.save(fig, "tc_load", [SRC(f"out/coupled/{run}.csv", "two-way load at the center"),
                            SRC(f"out/coupled/{run}.json", "settle times")], numbers=nums, out=OUT)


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
    title = (f"After the switch, the catalyst sees steady gas within {t1:.0f}\u00a0s and the coupon cools "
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
    ax2.text(0.0, 1.06, "Coupon center, change since the switch (K)", transform=ax2.transAxes, ha="left",
             va="bottom", fontsize=S.pt(48), color=S.DARK)
    S.style_axes(ax2) if hasattr(S, "style_axes") else None
    for sp in ("top", "right"):
        ax2.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax2.spines[sp].set_color(S.GRAY)
    ax2.tick_params(labelsize=S.pt(48), colors=S.GRAY, labelcolor=S.DARK)
    ax2.plot(tt, dT, color=S.EMPH, lw=S.LW)
    ax2.axhline(0.0, color=S.LIGHT, lw=S.LW_REF)
    ax2.set_xlim(0, 240)
    ax2.set_ylim(min(-2.5, float(dT.min()) - 0.5), 0.5)
    ax2.set_xlabel("Seconds after the valves switch to the growth gas", fontsize=S.pt(48), color=S.DARK)
    S.end_label(ax2, 240, float(dT[-1]), f"{T_end:.1f} °C", color=S.EMPH)
    S.save(fig, "tc_switch", [SRC(f"out/coupled/{run}.csv", "two-way switch at the center"),
                              SRC(chem, "transient chemistry at the catalyst, center, dry")],
           numbers=dict(C2H4_within_1pct_s=t1, C2H4_within_5pct_s=t5, C6H6_within_5pct_s=tb5,
                        coupon_change_K=round(float(dT[-1]), 2), coupon_start_C=round(T0, 2),
                        coupon_end_C=round(T_end, 2), coupon_within_1K_of_end_s=tT1), out=OUT)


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
    """Peak tension in each quartz part after a cold load at the center: the window flat (behind the camera's slot)
    against its limit, and the cold sled, carrier and coupon."""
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
    ts, ys = parts["SLED"]
    i_s = int(np.argmax(ys))
    title = (f"A cold load stresses the sled most, {ys[i_s]:.1f}\u00a0MPa after {ts[i_s]:.0f}\u00a0s; the window "
             f"stays under {np.ceil(yw.max() * 10) / 10:.1f}\u00a0MPa")
    fig, ax = S.frame(title, "SIMULATED  |  preCICE temperatures; CalculiX 2.20 static stress",
                      rect=(0.12, 0.20, 0.62, 0.56))
    ax.axhline(3.5, color=S.DARK, lw=S.LW_REF, ls=(0, (2, 2)))
    ax.text(298, 3.58, "limit 3.5 MPa, half the 7 MPa design tension", ha="right", va="bottom", fontsize=S.pt(48),
            color=S.DARK)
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
    ax.text(80, 1.75, "quartz sled", ha="left", va="bottom", fontsize=S.pt(48), color=S.DARK)
    ax.text(298, 1.22, f"at their peaks: carrier {nums['carrier_peak_MPa']:.1f} MPa, coupon "
                       f"{nums['coupon_peak_MPa']:.1f} MPa", ha="right", va="bottom", fontsize=S.pt(48), color=S.GRAY)
    ax.set_xlim(0, 300)
    ax.set_ylim(0, 4.2)
    ax.set_xlabel("Seconds after the cold carrier arrives (center point)", fontsize=S.pt(48), color=S.DARK)
    ax.set_ylabel("Peak tension (MPa)", fontsize=S.pt(48), color=S.DARK)
    S.save(fig, "tc_stress", [SRC(f"out/stress/{run}.json", "CalculiX static stress at chosen times")],
           numbers=nums, out=OUT)


def fig_unload():
    rows = {}
    for f in sorted((HERE / "out" / "unload").glob("*.csv")):
        rows[f.stem] = pd.read_csv(f)
    if not rows:
        return
    js = {k: json.loads((HERE / "out" / "unload" / f"{k}.json").read_text()) for k in rows}
    he = [k for k in rows if "_HE" in k and "stroke" in k]
    ar = [k for k in rows if "_AR" in k and "stroke" in k]
    t60 = {k: js[k]["time_carrier_below_60C_min"] for k in rows}
    title = ("In the load lock the carrier cools below the robot's 60 °C limit in "
             f"{t60[ar[0]]:.0f} minutes in argon and {t60[he[0]]:.0f} in helium" if ar and he else
             "The carrier cools in the load lock before the robot may pick it")
    fig, ax = S.frame(title, "SIMULATED  |  CalculiX 2.20: radiation and natural convection in the load lock",
                      rect=(0.12, 0.20, 0.62, 0.56))
    ax.axhline(60, color=S.DARK, lw=S.LW_REF, ls=(0, (2, 2)))
    ax.text(0.3, 64, "robot may pick at 60 °C (REQ-705)", ha="left", va="bottom", fontsize=S.pt(48), color=S.DARK)
    for k, d in rows.items():
        hot = "stroke" not in k
        col = S.EMPH if "_HE" in k else S.GRAY
        y = np.maximum(d.coupon_max_C, d.carrier_max_C)
        ax.plot(d.t_s / 60.0, y, color=col, lw=S.LW * (0.6 if hot else 1.0), ls=(0, (2, 1.5)) if hot else "-")
        if not hot:
            i = int(len(d) * 0.55)
            S.end_label(ax, float(d.t_s.iloc[i]) / 60.0, float(y.iloc[i]) + 25,
                        "helium" if "_HE" in k else "argon", color=col)
    ax.set_xlim(0, 40)
    ax.set_ylim(0, 800)
    ax.set_xlabel("Minutes in the load lock", fontsize=S.pt(48), color=S.DARK)
    ax.set_ylabel("Carrier, hottest point (°C)", fontsize=S.pt(48), color=S.DARK)
    ax.text(39, 700, "dashed: from the run's end,\nsolid: after the stroke out", ha="right", va="top",
            fontsize=S.pt(48), color=S.DARK)
    S.save(fig, "tc_unload", [SRC(f"out/unload/{k}.json", "time to 60 C") for k in rows],
           numbers={k: round(v, 1) for k, v in t60.items()}, out=OUT)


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


if __name__ == "__main__":
    main(sys.argv[1:])
