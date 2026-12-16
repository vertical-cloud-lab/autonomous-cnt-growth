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


def fig_stress(runs=("tc_load_center", "tc_load_high775")):
    """Peak tension in the window flat (behind the camera's slot) and in the carrier after a cold load."""
    rows = []
    for r in runs:
        f = HERE / "out" / "stress" / f"{r}.json"
        if f.exists():
            for x in json.loads(f.read_text())["rows"]:
                rows.append(dict(run=r, **x))
    d = pd.DataFrame(rows)
    if d.empty:
        return
    win = d[d.part == "TUBE"].copy()
    car = d[d.part == "CARRIER"].copy()
    wmax = float(win.window_flat_max_principal_MPa.max())
    title = (f"Loading a cold carrier raises the window's peak tension to {wmax:.1f} MPa, "
             f"{'below' if wmax < 3.5 else 'above'} the 3.5 MPa limit")
    fig, ax = S.frame(title, TAG2 + "; CalculiX static stress", rect=(0.12, 0.20, 0.62, 0.56))
    ax.axhline(3.5, color=S.DARK, lw=S.LW_REF, ls=(0, (2, 2)))
    ax.text(0.2, 3.6, "limit 3.5 MPa (half the 7 MPa design tension)", ha="left", va="bottom", fontsize=S.pt(48),
            color=S.DARK)
    nums = {}
    for r in runs:
        w = win[win.run == r].sort_values("t_s")
        c = car[car.run == r].sort_values("t_s")
        if w.empty:
            continue
        col = S.EMPH if r.endswith("center") else S.GRAY
        ax.plot(w.t_s / 60.0, w.window_flat_max_principal_MPa, color=col, lw=S.LW, marker="o", ms=10)
        ax.plot(c.t_s / 60.0, c.max_principal_MPa, color=col, lw=S.LW * 0.6, ls=(0, (1, 1.5)))
        lab = "1,500 sccm, 750 °C" if r.endswith("center") else "1,700 sccm, 775 °C"
        S.end_label(ax, float(w.t_s.iloc[-1]) / 60.0, float(w.window_flat_max_principal_MPa.iloc[-1]),
                    f"window, {lab}", color=col)
        S.end_label(ax, float(c.t_s.iloc[-1]) / 60.0, float(c.max_principal_MPa.iloc[-1]), "carrier", color=col)
        nums[r] = dict(window_max_MPa=round(float(w.window_flat_max_principal_MPa.max()), 2),
                       window_t_at_max_s=float(w.t_s.iloc[int(np.argmax(w.window_flat_max_principal_MPa.values))]),
                       window_steady_MPa=round(float(w.window_flat_max_principal_MPa.iloc[0]), 2),
                       carrier_max_MPa=round(float(c.max_principal_MPa.max()), 2))
    ax.set_xlim(0, 8.2)
    ax.set_ylim(0, 4.5)
    ax.set_xlabel("Minutes after the carrier arrives", fontsize=S.pt(48), color=S.DARK)
    ax.set_ylabel("Peak tension (MPa)", fontsize=S.pt(48), color=S.DARK)
    S.save(fig, "tc_stress", [SRC(f"out/stress/{r}.json", "stress at chosen times") for r in runs], numbers=nums,
           out=OUT)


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
    if not which or "stress" in which:
        fig_stress()
    if not which or "unload" in which:
        fig_unload()


if __name__ == "__main__":
    main(sys.argv[1:])
